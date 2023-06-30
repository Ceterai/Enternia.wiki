import config
import load
import resources
import md


class WikiObject:

    def __init__(self, file_path: str, obj: dict = None):
        self.obj = obj if obj else load.get_obj(file_path)
        self.obj_extra = load.get_obj(config.ROOT_SOURCE + '/' + self.obj.get('asset')[1:]) if self.obj.get('asset') else {}

        self.uid = (self.obj.get('itemName') or self.obj.get('objectName') or self.obj.get('name') or self.obj.get('type')) if file_path[-6:] != '.codex' else self.obj['id'] + '-codex'
        self.cat = get_cat(file_path, self.obj.get('category'), self.obj)
        self.rarity = get_attr((self.obj, self.obj.get('itemConfig', {}),), ('rarity',))
        self.level = self.obj.get('level')
        self.price = get_price((self.obj, self.obj.get('itemConfig', {}),), self.level or 1)
        self.tags = self.obj.get('itemTags', []) or self.obj.get('colonyTags', [])
        self.loot_uids = self.get_loot_uids()

        self.name = get_name((self.obj, self.obj_extra,))
        self.desc = get_desc((self.obj, self.obj_extra,))
        self.name_wiki = md.urlf(self.name)

        self.file_path = file_path
        self.file_path_relative = '/'.join(file_path.replace((config.ROOT_SOURCE + '/'), '').replace('\\', '/').split('/')[:-1])
        self.icon = get_icon(get_icon_link(self.obj, self.uid, self.file_path_relative))
        self.link = md.item(self.name, self.name_wiki, self.icon)

        self.abils: dict[str, dict] = {}
        for abil in ('primary', 'alt', 'passive',):
            if abil_obj := get_attr((self.obj, self.obj_extra,), (abil + 'Ability',), {}):
                self.abils[abil] = abil_obj.copy()
        self.obj_upgrades: list[WikiObject] = []
        if upgrade := self.obj.get('upgradeParameters'):
            self.obj_upgrades.append(get_child(self.obj.copy(), self.file_path, 'upgradeParameters', upgrade))
        for variant in self.obj.get('variants', []):
            self.obj_upgrades.append(get_child(self.obj.copy(), self.file_path, 'variants', variant))
        self.list_item_upgrades = [f'{md.list_link(obj.name, self.name_wiki, obj.icon)}\n' for obj in self.obj_upgrades]

    def get_loot_uids(self):
        loot_uids: dict = (self.obj_extra.get('dropPools') or [{}])[0]
        loot_uids.update({'treasure': self.obj.get('treasure', {}).get('pool', '')})
        loot_uids.update({'harvest': [stage.get('harvestPool', '') for stage in (self.obj.get('stages') or [{}])][-1]})
        loot_uids.update({'smash': self.obj.get('smashDropPool'), 'break': self.obj.get('breakDropPool')})
        return {uid: loot_uids[uid] for uid in loot_uids if loot_uids[uid]}



    def get_body(self, loot_lib: resources.LootLib, obj_lib: list, recipe_lib: resources.RecipeLib, cat: str) -> str:
        self.body = self.get_headline(cat, obj_lib)
        # Racial descriptions
        self.races = [(k1, k2) for k1, k2 in [(key.replace('Description', ''), self.obj[key]) for key in self.obj if 'Description' in key] if k1 in config.RACES]
        if self.races:
            self.body = self.body + f'\nRace descriptions:\n\n' + '\n'.join(f'- {md.item(k1.title(), config.RACES[k1])}: {k2}' for k1, k2 in self.races) + '\n'
        # Shield params
        shield = [self.obj.get('baseShieldHealth', 0), self.obj.get('minActiveTime', 0.0), self.obj.get('cooldownTime', 0.0), self.obj.get('knockback', 0)]
        if shield[0]:
            self.body = self.body + f'\nShield parameters:\n\n- health: {shield[0]}\n- min time: {shield[1]}\n- cooldown: {shield[2]}\n- knockback: {shield[3]}\n'
        # Effect params
        if stat := self.obj.get('blockingStat'): self.body = self.body + f'\nBlocking stat: `{stat}`\n'
        if stat := self.obj.get('defaultDuration'): self.body = self.body + f'\nDefault duration: `{stat}`\n'
        if effect_params := self.obj.get('effectConfig'):
            effect_params = '\n'.join([f'- {load.convert_camel_case_str(k)}: `{effect_params[k]}`' for k in effect_params])
            self.body = self.body + f'\nEffect parameters:\n\n{effect_params}\n'
        # Abilities
        for abil in self.abils:
            if self.abils[abil]:
                self.body = self.body + f'\n### {abil.capitalize()} Ability\n'
                self.body = self.body + f'\n**{self.abils[abil].get("name")}**: {md.enrich(get_desc([self.abils[abil]]), obj_lib) or "This ability has no description."}\n'
        # Codex
        self.codex = self.obj.get('contentPages', [])
        if self.codex:
            codex = md.clean('\n\n'.join(['\n'.join(page.split('  ')) for page in self.codex]))
            self.body = self.body + f'\nContains following information:  \n```\n{codex}\n```\n'
        # Upgrades
        if self.obj_upgrades:
            self.body = self.body + f'\n### Item Upgrades\n'
            for obj in self.obj_upgrades:
                self.body = self.body + f'\n{obj.get_headline(cat, obj_lib)}'
                for abil in obj.abils:
                    if obj.abils[abil]:
                        self.body = self.body + f'\n#### Upgraded {abil.capitalize()} Ability\n'
                        self.body = self.body + f'\n**{obj.abils[abil].get("name")}**: {md.enrich(get_desc([obj.abils[abil]]), obj_lib) or "This ability has no description."}\n'
        if self.file_path[-12:] != '.monstertype':
            # Crafting
            self.bps = recipe_lib.find_recipes_of_obj(self.uid)
            self.uses = recipe_lib.find_recipes_that_use_obj(self.uid)
            if self.bps or self.uses:
                self.body = self.body + f'\n### Crafting\n'
            if self.bps:
                self.body = self.body + f'\nCan be crafted:\n\n'
                for bp in self.bps:
                    sources = ', '.join(recipe_lib.get_crafting_tables(bp))
                    self.body = self.body + f'  - {sources} (duration {recipe_lib.get_duration(bp)}, outputs {self.icon} {self.name} x*{recipe_lib.get_output_amount(bp)}*):\n'
                    input_objs = recipe_lib.get_inputs(bp)
                    for input_obj in input_objs:
                        item_uid = input_obj.get('item', '')
                        self.body = self.body + get_body_list_item(item_uid, resources.find_obj(item_uid, obj_lib), recipe_lib.get_amount(input_obj), prefix='    ')
            if self.uses:
                self.body = self.body + f'\nCan be used to craft:\n\n'
                for use in self.uses:
                    item_uid = recipe_lib.get_output_uid(use)
                    self.body = self.body + get_body_list_item(item_uid, resources.find_obj(item_uid, obj_lib))
            if learned := self.obj.get('learnBlueprintsOnPickup', []):
                self.body = self.body + f'\nUnlocks following blueprints/recipes on pickup:\n\n'
                for bp in learned:
                    self.body = self.body + get_body_list_item(bp, resources.find_obj(bp, obj_lib))
            # Loot
            self.loot_tables = {**loot_lib.find_loot_of_obj(self.loot_uids), **loot_lib.find_obj_loot_of_obj(self.obj)}
            self.loot_sources = loot_lib.find_loot_that_drops_obj(self.uid)
            self.loot_sources_objects = loot_lib.find_objs_that_drop_obj(self.uid, obj_lib)
            if self.loot_tables or self.loot_sources or self.loot_sources_objects:
                self.body = self.body + f'\n### Loot\n'
            if self.loot_tables:
                for loot_table_name in self.loot_tables:
                    self.body = self.body + f'\nContains following **{loot_table_name}** loot:\n\n'
                    self.body = self.body + get_loot_list(loot_lib, obj_lib, self.loot_tables[loot_table_name])
            if self.loot_sources or self.loot_sources_objects:
                self.body = self.body + f'\nCan be found as loot in:\n\n'
                all_objs = []
                for item_uid in self.loot_sources:
                    item_objs = resources.find_objs(item_uid, obj_lib, loot_lib, is_pool=True)
                    if not item_objs:
                        self.body = self.body + get_body_list_item(item_uid)
                    else:
                        all_objs.extend(item_objs)
                for item_obj in resources.get_sorted_objs(resources.get_unique_objs(all_objs)):
                    self.body = self.body + get_body_list_item('', item_obj)
                for item_uid in self.loot_sources_objects:
                    item_objs = resources.find_objs(item_uid, obj_lib)
                    for item_obj in item_objs:
                        self.body = self.body + get_body_list_item(item_uid, item_obj)
        # Other
        self.body = self.body + f'\n### Technical Information\n\n'
        if self.tags:
            self.body = self.body + f'Tags: `{"` `".join(self.tags)}`  \n'
        if self.level:
            self.body = self.body + f'Level: {self.level}  \n'
        if race := self.obj.get('race'):
            self.body = self.body + f'Race: {md.item(race.title(), config.RACES[race]) if race in config.RACES else race.title()}  \n'
        if self.loot_uids:
            self.body = self.body + f'Loot table ID(s): `{"` `".join(self.loot_uids.values())}`  \n'
        self.body = self.body + f'In-game ID: `{self.uid}`  \n'
        return self.body

    def get_headline(self, cat: str, obj_lib: list) -> str:
        pixels = '<img src="https://starbounder.org/mediawiki/images/2/21/Pixel.png" width="12" height="16"/> [pixels](https://starbounder.org/Pixel)'
        element = self.obj.get('elementalType')
        element = config.ELEMENTS[element] + ' ' if element else ''
        hand = self.obj.get('twoHanded')
        hand = '' if hand is None else ('2-handed ' if hand else '1-handed ')
        rarity = config.RARITIES[self.rarity] if self.rarity else 'a'
        level = f' lvl.{self.level}' if self.level else ''
        headline = f'{self.icon} **{self.name}** is {rarity}{level} {hand}{element}{cat}.'
        long_desc = (md.enrich(self.obj.get('longdescription'), obj_lib) + '  \n') if self.obj.get('longdescription') else ''
        return headline + (f'  \nCan be sold for *{int(self.price/5)}* {pixels}.  \n' if self.price else '  \n') + f'{md.enrich(self.desc, obj_lib)}  \n' + long_desc

# CREATE OBJ

def get_attr(objs: list[dict], attr_names: list[str], default = None):
    for obj in [obj for obj in objs if obj]:
        for name in attr_names:
            if obj.get(name):
                return obj[name]
    return default

def get_name(objs: list[dict]) -> str:
    return md.clean(get_attr(objs, ('shortDescription', 'shortdescription', 'title', 'label', 'friendlyName',), ''))

def get_desc(objs: list[dict]) -> str:
    return get_attr(objs, ('description',), '')

def get_cat(file_path: str, cat: str, obj: dict) -> str:
    if cat == 'throwableItem' and 'spawner' in (obj.get('itemTags', [])): return 'monsterspawner'
    if cat == 'mysteriousReward' and 'loot' in (obj.get('itemTags', [])): return 'lootcrate'
    if cat == 'mysteriousReward' and 'gsr' in (obj.get('itemTags', [])): return 'gsrpod'
    if cat == 'mysteriousReward' and 'set' in (obj.get('itemTags', [])): return 'set'
    if file_path[-6:] == '.codex': return 'codex'
    elif file_path[-6:] == '.biome': return 'planetarybiome' if obj.get('weather') else 'minibiome' if obj.get('surfacePlaceables') else 'cavebiome'
    elif file_path[-13:] == '.statuseffect': return 'statuseffect'
    elif file_path[-12:] == '.monstertype': return obj.get('baseParameters', {}).get('statusSettings', {}).get('statusProperties', {}).get('targetMaterialKind', 'organic') + 'monster'
    else: return cat

def get_price(objs: list[dict], level: int):
    price = get_attr(objs, ('price',))
    return int(price * ((level / 2) + 0.5)) if price is not None else price

def get_icon_link(obj: dict, uid: str, file_path_relative: str) -> str:
    icon = (obj.get('icon') or obj.get('inventoryIcon') or '').split(':')[0]
    if not icon:
        if not obj.get('category'): return icon
        else: icon = uid + '.png'
    icon = icon if icon[0] == '/' else f'/{file_path_relative}/{icon}'
    return f'{config.ROOT_REPO}{icon}'.replace(' ', '_')

def get_icon(s: str) -> str:
    return f'![ ]({s})' if s else ''

def get_child(obj: dict, file_path: str, child_params: str, child_params_obj: dict):
    new_obj = {**(obj.copy())}
    for key in child_params_obj:
        if new_obj.get(key) and type(new_obj[key]) == dict:
            new_obj[key].update(child_params_obj[key])
        else:
            new_obj[key] = child_params_obj[key]
    new_obj.pop(child_params)
    if child_params == 'upgradeParameters':
        new_obj['level'] = 6
    return WikiObject(file_path, new_obj)

# CREATE BODY

def get_body_list_item(uid: str, obj: WikiObject = None, n: int = None, w: str = None, prefix='  ', suffix='\n', list_md='- '):
    msg = obj.link if obj else (config.WIKI_LINKS[uid] if uid in config.WIKI_LINKS else f'`{uid}`')
    return prefix + list_md + msg + (f' x*{n}*' if n else '') + (f' (weight: {w})' if w else '') + suffix

def get_loot_list(loot_lib: resources.LootLib, obj_lib: list, loot_tables: list, prefix=''):
    result = ''
    for loot in loot_tables:
        rounds = ', '.join([f'x*{f[1]}* (weight: {f[0]})' for f in loot_lib.get_loot_values(loot).get('poolRounds', [])])
        result = result + prefix + f'- for level **{loot_lib.get_loot_level(loot)}+**' + (f' (pool rounds: {rounds})' if rounds else '') + ':\n'
        for f in loot_lib.get_fill_items(loot_lib.get_loot_values(loot)):
            item_uid = loot_lib.get_item_uid(f)
            amount = loot_lib.get_item_amount(f)
            item_obj = resources.find_obj(item_uid, obj_lib, loot_lib, loot_lib.is_pool(f))
            if loot_lib.is_pool(f) and item_uid in loot_lib.tables:
                result = result + prefix + f'- loot pool `{item_uid}`' + (f' x*{amount}*' if amount else '') + ' (weight: always present):\n'
                result = result + get_loot_list(loot_lib, obj_lib, loot_lib.tables[item_uid], prefix + '    ')
            else:
                result = result + prefix + get_body_list_item(item_uid, item_obj, amount, 'always present', '')
        for f in loot_lib.get_pool_items(loot_lib.get_loot_values(loot)):
            item_uid = loot_lib.get_item_uid(f)
            amount = loot_lib.get_item_amount(f)
            item_obj = resources.find_obj(item_uid, obj_lib, loot_lib, loot_lib.is_pool(f))
            if loot_lib.is_pool(f) and item_uid in loot_lib.tables:
                result = result + prefix + f'- loot pool `{item_uid}`' + (f' x*{amount}*' if amount else '') + f' (weight: {f.get("weight", 0.0)}):\n'
                result = result + get_loot_list(loot_lib, obj_lib, loot_lib.tables[item_uid], prefix + '    ')
            else:
                result = result + prefix + get_body_list_item(item_uid, item_obj, amount, f.get('weight', 0.0), '')
    return result
