import wiki
import resources
import md
import db


def get_body(wp: wiki.Page, lib: resources.Library, cat: str) -> str:
    wp.body = get_headline(wp, cat, lib)
    if banner := wp.wiki.get('banner'):
        wp.body = f'![ ]({banner})\n\n' + wp.body
    if parents := wp.wiki.get('parents', []):
        wp.body = f'> Main pages: {", ".join([md.replace(i, lib.names) for i in parents])}\n\n' + wp.body
    # Racial descriptions
    if races := [(k1, k2) for k1, k2 in [(key.replace('Description', ''), wp.obj[key]) for key in wp.obj if 'Description' in key] if k1 in db.RACES]:
        wp.body = wp.body + f'\nRace descriptions:\n\n' + '\n'.join(f'- {md.item(k1.title(), db.RACES[k1])}: {md.enrich(k2, lib.names)}' for k1, k2 in races) + '\n'
    if custom := wp.wiki.get('md'):
        wp.body = wp.body + ''.join(tuple('\n' + section + '\n\n' + md.enrich(custom[section], lib.names) + '\n' for section in custom))
    # Object params
    if wiki.get_attr((wp.obj,), ('smashable', 'smashOnBreak', 'breakDropOptions')) != None: wp.body = wp.body + f'\nThis object **doesn\'t drop itself** when broken.  \n'
    # Shield params
    if (shield := [wp.obj.get('baseShieldHealth', 0), wp.obj.get('minActiveTime', 0.0), wp.obj.get('cooldownTime', 0.0), wp.obj.get('knockback', 0)])[0]:
        wp.body = wp.body + f'\nShield parameters:\n\n- health: {shield[0]}\n- min time: {shield[1]}\n- cooldown: {shield[2]}\n- knockback: {shield[3]}\n'
    wp.body = wp.body + get_stats(wp.obj, lib, (
        {'slotCount': {}},  # Object params
        {'threat': {'name': 'Threat level'}},  # Weather params
        {'blockingStat': {}, 'defaultDuration': {'metric': 's'}, 'effectConfig': {'name': 'Effect parameters'}},  # Effect params
        {'statusEffects': {}},
        {'health': {}, 'shape': {}, 'middleMinSize': {}, 'middleMaxSize': {}},  # Plant params
        {'fixedStem': {'name': 'Stem/Stipe'}, 'fixedFoliage': {'name': 'Foliage/Cap'}},  # Sapling params
        {'mainBlock': {'no_dmg': True}, 'subBlocks': {'name': 'Secondary block options', 'no_dmg': True, 'non_empty': True}},  # Biome params
    ))
    if wp.surface.get('all'):
        wp.body = wp.body + '\n### Surface\n' + get_placeable_desc(wp.surface, lib)
    if wp.caves.get('all'):
        wp.body = wp.body + '\n### Underground\n' + get_placeable_desc(wp.caves, lib)
    # Abilities
    wp.body = wp.body + get_abils_desc(wp, lib, '### ')
    # Codex
    if pages := wp.obj.get('contentPages', []):
        if wp.wiki.get('preserveContents'):
            codex = '  \n```\n' + md.clean('\n\n'.join(['\n'.join(page.split('  ')) for page in pages])) + '\n```\n'
        else:
            codex = '\n\n' + md.enrich('\n\n'.join(['  \n'.join(page.split('  ')) for page in pages]), lib.names) + '\n'
        wp.body = wp.body + f'\nContains following information:{codex}'
    # Upgrades
    if wp.obj_upgrades:
        wp.body = wp.body + '\n### Item Upgrades\n\n' + '\n'.join([get_headline(obj, cat, lib) + get_abils_desc(obj, lib, '#### Upgraded ') for obj in wp.obj_upgrades])
    if wp.ext not in ('monstertype', 'projectile', 'biome', 'statuseffect', 'weather', 'bush', 'grass'):
        # Crafting
        if (bps := lib.bps.find_recipes_of_obj(wp.uid)) + (uses := lib.bps.find_recipes_that_use_obj(wp.uid)):
            wp.body = wp.body + f'\n### Crafting\n'
            if bps:
                body = ''
                for bp in bps:
                    sources = ', '.join(lib.bps.get_crafting_tables(bp))
                    body = body + f'- {sources} (takes {lib.bps.get_duration(bp)}s, outputs {wp.icon} {wp.name} x*{lib.bps.get_output_amount(bp)}*):\n'
                    body = body + ''.join([find_list_item(obj.get('item', ''), lib.obj, n=lib.bps.get_amount(obj), prefix='  ') for obj in lib.bps.get_inputs(bp)])
                wp.body = wp.body + get_expand(body, 'Can be crafted:', len(bps), 3)
            if uses:
                body = ''.join(get_item_list(tuple(lib.bps.get_output_uid(use) for use in uses), lib.obj, prefix=''))
                wp.body = wp.body + get_expand(body, 'Can be used to craft:', len(uses))
        if lbps := wp.obj.get('learnBlueprintsOnPickup', []):
            body = ''.join(get_item_list(lbps, lib.obj, prefix=''))
            wp.body = wp.body + get_expand(body, 'Unlocks following blueprints/recipes on pickup:', len(lbps), 10)
        # Loot
        loot_tables = {**lib.loot.find_loot_of_obj(wp.loot_uids), **lib.loot.find_obj_loot_of_obj(wp.obj)}
        loot_sources = lib.loot.find_loot_that_drops_obj(wp.uid)
        loot_sources_objects = lib.loot.find_objs_that_drop_obj(wp.uid, lib.obj)
        if loot_tables or loot_sources or loot_sources_objects or wp.chest:
            wp.body = wp.body + f'\n### Loot\n'
        if loot_tables or wp.chest:
            wp.body = wp.body + f'\n<details>\n<summary>Full list of possible loot: (Expand)</summary>\n\n'
        if loot_tables:
            for loot_table_name in loot_tables:
                wp.body = wp.body + f'\nContains following **{loot_table_name}** loot:\n\n'
                wp.body = wp.body + get_loot_list(lib.loot, lib.obj, loot_tables[loot_table_name])
        if wp.chest:
            for chest in wp.chest:
                wp.body = wp.body + f'\nContains following `{chest}` treasure:\n'
                for l in wp.chest[chest]:
                    wp.body = wp.body + f'- for planet level **{l}+**:\n'
                    for pool in wp.chest[chest][l]:
                        wp.body = wp.body + f'  - loot pool `{pool}`:\n'
                        wp.body = wp.body + get_loot_list(lib.loot, lib.obj, lib.loot.find_loot_of_obj({l: pool})[l], '    ')
        if loot_tables or wp.chest:
            wp.body = wp.body + f'\n</details>\n\n'
        if all_uids := list(set(loot_sources + loot_sources_objects)):
            body = ''
            all_objs = []
            for item_uid in all_uids:
                item_objs = []
                if item_uid in loot_sources:
                    item_objs.extend(resources.find_objs(item_uid, lib.obj, lib.loot, is_pool=True))
                if item_uid in loot_sources_objects:
                    item_objs.extend(resources.find_objs(item_uid, lib.obj))
                if not item_objs:
                    body = body + get_list_item(item_uid)
                else:
                    all_objs.extend(item_objs)
            for item_obj in resources.get_sorted_objs(resources.get_unique_objs(all_objs)):
                body = body + get_list_item('', item_obj)
            wp.body = wp.body + get_expand(body, 'Can be found as loot in:', len(all_uids))
    if found := get_biomes(wp.uid, lib.obj):
        wp.body = wp.body + '\n### Found In Biomes\n\n- ' + '\n- '.join(found) + '\n'
    # Other
    wp.body = wp.body + f'\n### Technical Information\n\n'
    if wp.tags: wp.body = wp.body + f'Tags: `{"` `".join(wp.tags)}`  \n'
    if wp.level: wp.body = wp.body + f'Level: {wp.level}  \n'
    if race := wp.obj.get('race'): wp.body = wp.body + f'Race: {md.item(race.title(), db.RACES[race]) if race in db.RACES else race.title()}  \n'
    if wp.loot_uids: wp.body = wp.body + f'Loot table ID(s): `{"` `".join(wp.loot_uids.values())}`  \n'
    wp.body = wp.body + f'In-game ID: `{wp.uid}`  \n'
    wp.body = wp.body + f'File path (GitHub link): [/{wp.file_path}]({wp.file_link})  \n'
    if rel := wp.wiki.get('related', {}):
        wp.body = wp.body + '\n---\n\n## Related Resources\n'
        for item in rel:
            wp.body = wp.body + f'\n{item}\n'
            if type(rel[item]) == list:
                wp.body = wp.body + '\n'
                for i in rel[item]:
                    if type(i) == str:
                        wp.body = wp.body + md.list_item(md.replace(i, lib.full)) + '\n'
                    else:
                        for j in i:
                            wp.body = wp.body + '  ' + md.list_item(md.replace(j, lib.full)) + '\n'
            else:
                for item2 in rel[item]:
                    wp.body = wp.body + f'\n{item2}\n\n'
                    for i in rel[item][item2]:
                        if type(i) == str:
                            wp.body = wp.body + md.list_item(md.replace(i, lib.full)) + '\n'
                        else:
                            for j in i:
                                wp.body = wp.body + '  ' + md.list_item(md.replace(j, lib.full)) + '\n'
    return wp.body

def get_headline(wp: wiki.Page, cat: str, lib: resources.Library) -> str:
    pixels = '<img src="https://starbounder.org/mediawiki/images/2/21/Pixel.png" width="12" height="16"/> [pixels](https://starbounder.org/Pixel)'
    element = db.ELEMENTS[e] + ' ' if (e := wp.element) else ''
    hand = '' if (h := wp.obj.get('twoHanded')) is None else ('2-handed ' if h else '1-handed ')
    rarity = db.RARITIES[wp.rarity] if wp.rarity else 'a'
    level = f' lvl.{wp.level}' if wp.level else ''
    headline = f'{wp.icon} **{wp.name}** is {rarity}{level} {hand}{element}{cat}.  \n'
    price = f'Can be sold for *{int(wp.price/5)}* {pixels}.  \n' if wp.price else ''
    long_desc = (md.enrich(l, lib.names) + '  \n') if (l := wp.obj.get('longdescription')) else ''
    return f'{headline}{price}{md.enrich(wp.desc, lib.names)}  \n{long_desc}'

def get_abils_desc(wp: wiki.Page, lib: resources.Library, prefix: str = '##### ', def_desc: str = 'This ability has no description.'):
    body = ''
    for abil in wp.abils:
        name = f'**{name}**: ' if (name := wp.abils[abil].get('name')) else ''
        body = body + f'\n{prefix}{abil.title()} Ability\n\n{name}{md.enrich(wiki.get_desc([wp.abils[abil]]), lib.names) or def_desc}\n'
    return body

def get_list_item(uid: str, obj: wiki.Page = None, n: int = None, w: str = None, prefix='  ', suffix='\n', list_md='- '):
    msg = obj.link if obj else (db.link(*(db.WIKI_LINKS[uid])) if uid in db.WIKI_LINKS else f'`{uid}`')
    return prefix + list_md + msg + (f' x*{n}*' if n else '') + (f' (weight: {w})' if w else '') + suffix

def find_list_item(uid: str, obj_lib: list[wiki.Page], **kwargs):
    return get_list_item(uid, resources.find_obj(uid, obj_lib), **kwargs)

def get_item_list(uids: list[str], obj_lib: list[wiki.Page], **kwargs):
    all_results = tuple(resources.find_obj(uid, obj_lib) or uid for uid in uids)
    items = resources.get_sorted_objs(tuple(item for item in all_results if type(item) != str))
    uids = sorted(tuple(item for item in all_results if type(item) == str))
    return tuple(get_list_item(item.uid, item, **kwargs) for item in items) + tuple(get_list_item(uid, **kwargs) for uid in uids)

def get_loot_list(loot_lib: resources.LootLib, obj_lib: list[wiki.Page], loot_tables: list, prefix=''):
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
                result = result + prefix + get_list_item(item_uid, item_obj, amount, 'always present', '')
        for f in loot_lib.get_pool_items(loot_lib.get_loot_values(loot)):
            item_uid = loot_lib.get_item_uid(f)
            amount = loot_lib.get_item_amount(f)
            item_obj = resources.find_obj(item_uid, obj_lib, loot_lib, loot_lib.is_pool(f))
            if loot_lib.is_pool(f) and item_uid in loot_lib.tables:
                result = result + prefix + f'- loot pool `{item_uid}`' + (f' x*{amount}*' if amount else '') + f' (weight: {f.get("weight", 0.0)}):\n'
                result = result + get_loot_list(loot_lib, obj_lib, loot_lib.tables[item_uid], prefix + '    ')
            else:
                result = result + prefix + get_list_item(item_uid, item_obj, amount, f.get('weight', 0.0), '')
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

def empty(val, non_empty: bool):
    return bool(val) if non_empty else (val != None)

def get_stat_desc(obj: dict, lib: resources.Library, stat_name: str, name: str = None, metric: str = '', prefix: str = '', no_dmg=False, non_empty=False):
    return f'{prefix}{name or md.camel_to_name(stat_name)}: {get_stat_val(stat, lib, metric, no_dmg)}  \n' if empty(stat := obj.get(stat_name), non_empty) else ''

def get_stats(obj: dict, lib: resources.Library, stat_groups: list[dict[str, dict[str, str]]], body=''):
    for stat_group in stat_groups:
        if tuple(True for stat in stat_group if obj.get(stat) != None):
            body = body + '\n' + ''.join([get_stat_desc(obj, lib, stat, **(stat_group[stat])) for stat in stat_group])
    return body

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
            body = body + '- **[[ Grasses|Plants#grasses ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('grasses')))]) + '\n'
        if items.get('treetops'):
            body = body + '- **[[ Foliage|Plants#foliages ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('treetops')))]) + '\n'
        if items.get('treestems'):
            body = body + '- **[[ Stems|Plants#stems ]]**: ' + ', '.join([md.replace(obj, lib.uids, True) for obj in sorted(set(items.get('treestems')))]) + '\n'
    return body

def get_biomes(uid: str, obj_lib: list[wiki.Page]):
    biome_objs = resources.get_sorted_objs(tuple(obj for obj in obj_lib if uid in (obj.surface.get('all', []) + obj.caves.get('all', []))))
    return tuple(obj.link for obj in biome_objs)

def get_expand(body: str, header: str, size: int, min_size=5):
    body = (f'\n<details>\n<summary>{header} (Expand)</summary>\n\n' if size >= min_size else f'\n{header}\n\n') + body
    return body + (f'\n</details>\n' if size >= min_size else '')
