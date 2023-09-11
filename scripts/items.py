import config
import load
import resources
import md
import db


COCKPIT_LIB = resources.CockpitLib()
CHEST_LIB = resources.ChestLib()


class WikiObject:

    def __init__(self, file_path: str, obj: dict = None):
        self.obj = obj if obj else load.get_obj(file_path)
        self.obj_extra = load.get_obj(config.ROOT_SOURCE + '/' + self.obj.get('asset')[1:]) if self.obj.get('asset') else {}
        self.wiki: dict[str] = dict(get_attr((self.obj, self.obj_extra,), ('wiki',), {}) or {})

        self.uid = get_uid((self.obj,)) if file_path[-6:] != '.codex' else self.obj['id'] + '-codex'
        self.cat = self.wiki.get('category') or get_cat(file_path, self.obj.get('category'), self.obj)
        self.rarity = get_attr((self.obj, self.obj.get('itemConfig', {}),), ('rarity',))
        self.level = self.obj.get('level')
        self.price = get_price((self.obj, self.obj.get('itemConfig', {}),), self.level or 1)
        self.tags = self.obj.get('itemTags', []) or self.obj.get('colonyTags', [])
        self.loot_uids = self.get_loot_uids()
        self.pit = COCKPIT_LIB.weather.get(self.uid, {}) if file_path[-8:] == '.weather' else {}
        self.chest = CHEST_LIB.get_pools_by_obj(self.uid)

        self.name = get_name((self.obj_extra, self.obj,)) or self.pit.get('displayName') or md.uid_to_name(self.uid + '_' + self.cat)
        self.desc = get_desc((self.obj_extra, self.obj,))
        self.name_wiki = md.urlf(self.name)

        self.file_path_full = file_path
        self.file_path = file_path.replace((config.ROOT_SOURCE + '/'), '').replace('\\', '/')
        self.dir_path = '/'.join(self.file_path.split('/')[:-1])
        self.icon = md.icon(get_obj_icon_link(self.obj, self.uid, self.dir_path, self.pit))
        self.link = md.item(self.name, self.name_wiki, self.icon)
        self.file_link = f'{config.ROOT_REPO_FILES}/{self.file_path}'.replace(' ', '_')

        self.surface = get_placeables(self.obj.get('surfacePlaceables', {}))
        self.caves = get_placeables(self.obj.get('undergroundPlaceables', {}))
        self.abils: dict[str, dict] = {}
        for abil in ('primary', 'alt', 'passive',):
            if abil_obj := get_attr((self.obj, self.obj_extra,), (abil + 'Ability',)):
                self.abils[abil] = abil_obj.copy()
        self.obj_upgrades: list[WikiObject] = []
        if upgrade := self.obj.get('upgradeParameters'):
            self.obj_upgrades.append(get_child(self.obj.copy(), self.file_path_full, 'upgradeParameters', upgrade))
        for variant in self.obj.get('variants', []):
            self.obj_upgrades.append(get_child(self.obj.copy(), self.file_path_full, 'variants', variant))
        self.list_item_upgrades = [f'{md.list_link(obj.name, self.name_wiki, obj.icon)}\n' for obj in self.obj_upgrades]
        self.aliases = {self.name: (self.name_wiki, self.icon), **{obj.name: (self.name_wiki, obj.icon) for obj in self.obj_upgrades}}
        for a in (als := self.wiki.get('aliases', {})):
            icon = als[a].get('icon')
            anchor = (('#' + als[a].get('anchor')) if als[a].get('anchor') else '')
            if icon == 'none':
                self.aliases.update({a: (self.name_wiki + anchor, None)})
            elif (size := als[a].get('icon_size')):
                self.aliases.update({a: (self.name_wiki + anchor, md.icon((icon, size[0], size[1]),))})
            else:
                self.aliases.update({a: (self.name_wiki + anchor, (md.icon(get_icon_link(icon, self.dir_path)) if icon else self.icon))})

    def get_loot_uids(self):
        loot_uids: dict = (self.obj_extra.get('dropPools') or [{}])[0]
        loot_uids.update({'treasure': self.obj.get('treasure', {}).get('pool', '')})
        loot_uids.update({'harvest': [stage.get('harvestPool', '') for stage in (self.obj.get('stages') or [{}])][-1]})
        loot_uids.update({'smash': self.obj.get('smashDropPool'), 'break': self.obj.get('breakDropPool')})
        return {uid: loot_uids[uid] for uid in loot_uids if loot_uids[uid]}



    def get_body(self, lib: resources.Library, cat: str) -> str:
        self.body = self.get_headline(cat, lib)
        if banner := self.wiki.get('banner'):
            self.body = f'![ ]({banner})\n\n' + self.body
        if parents := self.wiki.get('parents', []):
            self.body = f'> Main pages: {", ".join([md.replace(i, lib.names) for i in parents])}\n\n' + self.body
        # Racial descriptions
        if races := [(k1, k2) for k1, k2 in [(key.replace('Description', ''), self.obj[key]) for key in self.obj if 'Description' in key] if k1 in db.RACES]:
            self.body = self.body + f'\nRace descriptions:\n\n' + '\n'.join(f'- {md.item(k1.title(), db.RACES[k1])}: {k2}' for k1, k2 in races) + '\n\n'
        # Object params
        if get_attr((self.obj,), ('smashable', 'smashOnBreak', 'breakDropOptions')) != None: self.body = self.body + f'\nThis object **doesn\'t drop itself** when broken.  \n'
        self.body = self.body + get_stat_desc(self.obj, lib, 'slotCount')
        # Shield params
        shield = [self.obj.get('baseShieldHealth', 0), self.obj.get('minActiveTime', 0.0), self.obj.get('cooldownTime', 0.0), self.obj.get('knockback', 0)]
        if shield[0]:
            self.body = self.body + f'\nShield parameters:\n\n- health: {shield[0]}\n- min time: {shield[1]}\n- cooldown: {shield[2]}\n- knockback: {shield[3]}\n'
        # Weather params
        self.body = self.body + get_stat_desc(self.obj, lib, 'threat', 'Threat level')
        # Effect params
        self.body = self.body + get_stat_desc(self.obj, lib, 'blockingStat')
        self.body = self.body + get_stat_desc(self.obj, lib, 'defaultDuration', metric='s')
        self.body = self.body + get_stat_desc(self.obj, lib, 'effectConfig', 'Effect parameters')
        self.body = self.body + get_stat_desc(self.obj, lib, 'statusEffects')
        # Plant params
        self.body = self.body + get_stat_desc(self.obj, lib, 'health')
        self.body = self.body + get_stat_desc(self.obj, lib, 'shape')
        self.body = self.body + get_stat_desc(self.obj, lib, 'middleMinSize')
        self.body = self.body + get_stat_desc(self.obj, lib, 'middleMaxSize')
        # Sapling params
        self.body = self.body + get_stat_desc(self.obj, lib, 'fixedStem', 'Stem/Stipe')
        self.body = self.body + get_stat_desc(self.obj, lib, 'fixedFoliage', 'Foliage/Cap')
        # Biome params
        self.body = self.body + get_stat_desc(self.obj, lib, 'mainBlock', no_dmg=True)
        if self.obj.get('subBlocks'):
            self.body = self.body + get_stat_desc(self.obj, lib, 'subBlocks', 'Secondary block options', no_dmg=True)
        if self.surface.get('all'):
            self.body = self.body + '\n### Surface\n' + get_placeable_desc(self.surface, lib)
        if self.caves.get('all'):
            self.body = self.body + '\n### Underground\n' + get_placeable_desc(self.caves, lib)
        # Abilities
        self.body = self.body + self.get_abils_desc(lib, '### ')
        # Codex
        if pages := self.obj.get('contentPages', []):
            if self.wiki.get('preserveContents'):
                codex = md.clean('\n\n'.join(['\n'.join(page.split('  ')) for page in pages]))
                self.body = self.body + f'\nContains following information:  \n```\n{codex}\n```\n'
            else:
                codex = md.enrich('\n\n'.join(['  \n'.join(page.split('  ')) for page in pages]), lib.names)
                self.body = self.body + f'\nContains following information:\n\n{codex}\n'
        # Upgrades
        if self.obj_upgrades:
            self.body = self.body + '\n### Item Upgrades\n\n' + '\n'.join([obj.get_headline(cat, lib) + obj.get_abils_desc(lib, '#### Upgraded ') for obj in self.obj_upgrades])
        if self.file_path_full[-12:] != '.monstertype' and self.file_path_full[-11:] != '.projectile':
            # Crafting
            self.bps = lib.bps.find_recipes_of_obj(self.uid)
            self.uses = lib.bps.find_recipes_that_use_obj(self.uid)
            if self.bps or self.uses:
                self.body = self.body + f'\n### Crafting\n'
            if self.bps:
                self.body = self.body + f'\nCan be crafted:\n\n'
                for bp in self.bps:
                    sources = ', '.join(lib.bps.get_crafting_tables(bp))
                    self.body = self.body + f'- {sources} (duration {lib.bps.get_duration(bp)}, outputs {self.icon} {self.name} x*{lib.bps.get_output_amount(bp)}*):\n'
                    input_objs = lib.bps.get_inputs(bp)
                    for input_obj in input_objs:
                        item_uid = input_obj.get('item', '')
                        self.body = self.body + get_body_list_item(item_uid, resources.find_obj(item_uid, lib.obj), lib.bps.get_amount(input_obj), prefix='  ')
            if self.uses:
                self.body = self.body + f'\nCan be used to craft:\n\n'
                for use in self.uses:
                    item_uid = lib.bps.get_output_uid(use)
                    self.body = self.body + get_body_list_item(item_uid, resources.find_obj(item_uid, lib.obj))
            if learned := self.obj.get('learnBlueprintsOnPickup', []):
                self.body = self.body + f'\nUnlocks following blueprints/recipes on pickup:\n\n'
                for bp in learned:
                    self.body = self.body + get_body_list_item(bp, resources.find_obj(bp, lib.obj))
            # Loot
            self.loot_tables = {**lib.loot.find_loot_of_obj(self.loot_uids), **lib.loot.find_obj_loot_of_obj(self.obj)}
            self.loot_sources = lib.loot.find_loot_that_drops_obj(self.uid)
            self.loot_sources_objects = lib.loot.find_objs_that_drop_obj(self.uid, lib.obj)
            if self.loot_tables or self.loot_sources or self.loot_sources_objects or self.chest:
                self.body = self.body + f'\n### Loot\n'
            if self.loot_tables:
                for loot_table_name in self.loot_tables:
                    self.body = self.body + f'\nContains following **{loot_table_name}** loot:\n\n'
                    self.body = self.body + get_loot_list(lib.loot, lib.obj, self.loot_tables[loot_table_name])
            if self.chest:
                for chest in self.chest:
                    self.body = self.body + f'\nContains following `{chest}` treasure:\n'
                    for l in self.chest[chest]:
                        self.body = self.body + f'- for planet level **{l}+**:\n'
                        for pool in self.chest[chest][l]:
                            self.body = self.body + f'  - loot pool `{pool}`:\n'
                            self.body = self.body + get_loot_list(lib.loot, lib.obj, lib.loot.find_loot_of_obj({l: pool})[l], '    ')
            if self.loot_sources or self.loot_sources_objects:
                self.body = self.body + f'\nCan be found as loot in:\n\n'
                all_objs = []
                for item_uid in list(set(self.loot_sources + self.loot_sources_objects)):
                    item_objs = []
                    if item_uid in self.loot_sources:
                        item_objs.extend(resources.find_objs(item_uid, lib.obj, lib.loot, is_pool=True))
                    if item_uid in self.loot_sources_objects:
                        item_objs.extend(resources.find_objs(item_uid, lib.obj))
                    if not item_objs:
                        self.body = self.body + get_body_list_item(item_uid)
                    else:
                        all_objs.extend(item_objs)
                for item_obj in resources.get_sorted_objs(resources.get_unique_objs(all_objs)):
                    self.body = self.body + get_body_list_item('', item_obj)
        if found := get_biomes(self.uid, lib.obj):
            self.body = self.body + '\n### Found In Biomes\n\n- ' + '\n- '.join([md.replace(f, lib.uids, True) for f in found]) + '\n'
        # Other
        self.body = self.body + f'\n### Technical Information\n\n'
        if self.tags: self.body = self.body + f'Tags: `{"` `".join(self.tags)}`  \n'
        if self.level: self.body = self.body + f'Level: {self.level}  \n'
        if race := self.obj.get('race'): self.body = self.body + f'Race: {md.item(race.title(), db.RACES[race]) if race in db.RACES else race.title()}  \n'
        if self.loot_uids: self.body = self.body + f'Loot table ID(s): `{"` `".join(self.loot_uids.values())}`  \n'
        self.body = self.body + f'In-game ID: `{self.uid}`  \n'
        self.body = self.body + f'File path (GitHub link): [/{self.file_path}]({self.file_link})  \n'
        if rel := self.wiki.get('related', {}):
            self.body = self.body + '\n---\n\n## Related Resources\n'
            for item in rel:
                self.body = self.body + f'\n{item}\n'
                if type(rel[item]) == list:
                    self.body = self.body + '\n'
                    for i in rel[item]:
                        if type(i) == str:
                            self.body = self.body + md.list_item(md.replace(i, lib.full)) + '\n'
                        else:
                            for j in i:
                                self.body = self.body + '  ' + md.list_item(md.replace(j, lib.full)) + '\n'
                else:
                    for item2 in rel[item]:
                        self.body = self.body + f'\n{item2}\n\n'
                        for i in rel[item][item2]:
                            if type(i) == str:
                                self.body = self.body + md.list_item(md.replace(i, lib.full)) + '\n'
                            else:
                                for j in i:
                                    self.body = self.body + '  ' + md.list_item(md.replace(j, lib.full)) + '\n'
        return self.body

    def get_headline(self, cat: str, lib: resources.Library) -> str:
        pixels = '<img src="https://starbounder.org/mediawiki/images/2/21/Pixel.png" width="12" height="16"/> [pixels](https://starbounder.org/Pixel)'
        element = db.ELEMENTS[e] + ' ' if (e := get_element(self.obj)) else ''
        hand = '' if (h := self.obj.get('twoHanded')) is None else ('2-handed ' if h else '1-handed ')
        rarity = db.RARITIES[self.rarity] if self.rarity else 'a'
        level = f' lvl.{self.level}' if self.level else ''
        headline = f'{self.icon} **{self.name}** is {rarity}{level} {hand}{element}{cat}.  \n'
        price = f'Can be sold for *{int(self.price/5)}* {pixels}.  \n' if self.price else ''
        long_desc = (md.enrich(l, lib.names) + '\n\n') if (l := self.obj.get('longdescription')) else ''
        return f'{headline}{price}{md.enrich(self.desc, lib.names)}  \n{long_desc}'

    def get_abils_desc(self, lib: resources.Library, prefix: str = '##### ', def_desc: str = 'This ability has no description.'):
        body = ''
        for abil in self.abils:
            name = f'**{name}**: ' if (name := self.abils[abil].get('name')) else ''
            body = body + f'\n{prefix}{abil.title()} Ability\n\n{name}{md.enrich(get_desc([self.abils[abil]]), lib.names) or def_desc}\n'
        return body

# CREATE OBJ

def get_attr(objs: list[dict], attr_names: list[str], default = None):
    for obj in [obj for obj in objs if obj]:
        for name in attr_names:
            if obj.get(name):
                return obj[name]
    return default

def get_uid(objs: list[dict]) -> str:
    return get_attr(objs, ('itemName', 'objectName', 'name', 'type', 'projectileName',), '')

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
    elif file_path[-12:] == '.monstertype' and obj.get('baseParameters', {}).get('persistent'): return 'othermonster'
    elif file_path[-12:] == '.monstertype': return obj.get('baseParameters', {}).get('statusSettings', {}).get('statusProperties', {}).get('targetMaterialKind', 'organic') + 'monster'
    if file_path[-8:] == '.weather': return 'weather'
    if file_path[-11:] == '.projectile': return 'projectile'
    if file_path[-12:] == '.modularstem': return 'treestem'
    if file_path[-15:] == '.modularfoliage': return 'treetop'
    if file_path[-5:] == '.bush': return 'bush'
    if file_path[-6:] == '.grass': return 'grass'
    else: return cat

def get_price(objs: list[dict], level: int):
    price = get_attr(objs, ('price',))
    return int(price * ((level / 2) + 0.5)) if price is not None else price

def get_element(obj: dict):
    if element := obj.get('elementalType'): return element
    if kind := obj.get('damageKind'):
        for el in db.ELEMENTS:
            if el in kind: return el
    return None

def get_obj_icon_link(obj: dict, uid: str, file_path_relative: str, pit: dict = {}) -> str:
    icon = (obj.get('icon') or obj.get('inventoryIcon') or obj.get('damageKindImage') or pit.get('icon') or '').split(':')[0]
    if not icon:
        if obj.get('shape'): icon = f'/{file_path_relative}/saplingicon.png'
        elif not obj.get('category'): return icon
        else: icon = uid + '.png'
    return get_icon_link(icon, file_path_relative)

def get_icon_link(icon: str, file_path_relative: str) -> str:
    if icon in db.WIKI_ICONS: return db.WIKI_ICONS[icon]
    icon = icon if icon[0] == '/' else f'/{file_path_relative}/{icon}'
    return f'{config.ROOT_REPO}{icon}'.replace(' ', '_')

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
    msg = obj.link if obj else (db.link(*(db.WIKI_LINKS[uid])) if uid in db.WIKI_LINKS else f'`{uid}`')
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

def get_stat_val(stat, lib: resources.Library, metric: str = '', no_dmg=False):
    if type(stat) in (int, float):
        return str(stat) + ((metric) if metric.replace(' ', '') else '')
    if type(stat) == dict:
        return '\n\n' + ''.join([get_stat_desc(stat, lib, stat_name, metric='  ', prefix=metric+'- ', no_dmg=no_dmg) for stat_name in stat])
    if type(stat) == str:
        return md.replace(stat, lib.uids, True, no_dmg)
    if type(stat) == list:
        return ', '.join([get_stat_val(s, lib, no_dmg=no_dmg) for s in [stat[i] for i in range(len(stat)) if i == stat.index(stat[i])]])
    return md.qs(str(stat))

def get_stat_desc(obj: dict, lib: resources.Library, stat_name: str, name: str = None, metric: str = '', prefix: str = '', no_dmg=False):
    return f'{prefix}{name or md.camel_to_name(stat_name)}: {get_stat_val(stat, lib, metric, no_dmg)}  \n' if (stat := obj.get(stat_name)) != None else ''

def get_placeables(obj: dict):
    items: list[dict[str]] = obj.get('items', [])
    objects = []
    bushes = []
    grasses = []
    treetops = []
    treestems = []
    treasure = []
    for item in items:
        if 'objectSets' in item:
            for obj_set in item['objectSets']:
                for obj in obj_set.get('pool', []):
                    objects.append(obj[1])
        if 'bushes' in item:
            for bush in item['bushes']:
                if bush: bushes.append(bush.get('name'))
        if 'grasses' in item:
            for grass in item['grasses']:
                if grass: grasses.append(grass)
        if 'treeFoliageList' in item:
            for grass in item['treeFoliageList']:
                if grass: treetops.append(grass)
        if 'treeStemList' in item:
            for grass in item['treeStemList']:
                if grass: treestems.append(grass)
        if 'treasureBoxSets' in item:
            for grass in item['treasureBoxSets']:
                for chest in CHEST_LIB.get_objs_by_chest(grass):
                    treasure.append(chest)
    return {
        'objects': objects,
        'bushes': bushes,
        'grasses': grasses,
        'treetops': treetops,
        'treestems': treestems,
        'treasure': treasure,
        'all': objects + bushes + grasses + treetops + treestems + treasure,
    }

def get_placeable_desc(items: dict, lib: resources.Library):
    body = ''
    if items.get('objects'):
        body = body + '\n**Objects**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('objects')))]) + '  '
    if items.get('treasure'):
        body = body + '\n**Treasure**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('treasure')))]) + '  '
    if items.get('bushes') or items.get('grasses') or items.get('treetops') or items.get('treestems'):
        body = body + '\n**Plants**:\n'
        if items.get('bushes'):
            body = body + '\n- **[[ Bushes|Plants#bushes ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('bushes')))]) + '\n'
        if items.get('grasses'):
            body = body + '\n- **[[ Grasses|Plants#grasses ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('grasses')))]) + '\n'
        if items.get('treetops'):
            body = body + '\n- **[[ Foliage|Plants#foliages ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('treetops')))]) + '\n'
        if items.get('treestems'):
            body = body + '\n- **[[ Stems|Plants#stems ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('treestems')))]) + '\n'
    return body

def get_biomes(uid: str, obj_lib: list):
    biomes = [obj.uid for obj in obj_lib if uid in (obj.surface.get('all', []) + obj.caves.get('all', []))]
    return list(set(biomes))
