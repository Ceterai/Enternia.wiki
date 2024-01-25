import config
import load
import md
import db


class Page:

    def __init__(self, file_path: str, lib_cp: load.CockpitLib, lib_cl: load.ChestLib, obj: dict = None):
        self.obj = obj.copy() if obj else load.get_obj(file_path)
        self.obj2 = obj.copy() if obj else load.get_obj(file_path)  # backup
        self.objs = ((load.get_obj(config.ROOT_SOURCE + ast) if (ast := self.obj.get('asset')) else {}), self.obj, self.obj.get('itemConfig', {}),)
        self.wiki: dict[str] = dict(get_attr(self.objs, ('wiki',), {}) or {})
        self.ext = file_path.split('.')[-1]

        self.uid = get_uid((self.obj,)) if self.ext != 'codex' else self.obj['id'] + '-codex'
        self.cat = self.wiki.get('category') or get_cat(self.ext, self.obj.get('category'), self.obj)
        self.wid = self.uid if '-' in self.uid else (f'{self.uid}-{self.cat}')
        self.bid = self.uid if self.ext not in ('bush', 'grass', 'modularstem', 'modularfoliage') else self.wid
        self.rarity = get_attr(self.objs, ('rarity',))
        self.level = get_attr(self.objs, ('level',))
        self.price = get_price(self.objs, self.level or 1)
        self.element = get_element(self.obj)
        self.tags = get_tags(self.objs, self.rarity, self.element)
        self.pickup = get_pickup_msgs(self.obj.get('radioMessagesOnPickup', []), self.tags)
        self.loot_uids = self.get_loot_uids()
        self.pit = lib_cp.weather.get(self.uid, {}) if self.ext == 'weather' else {}
        self.chest = lib_cl.get_pools_by_obj(self.uid)
        self.chest_loot_uids = lib_cl.get_pools_by_obj_flat(self.uid)
        self.smashable = get_attr(self.objs, ('smashable', 'smashOnBreak', 'breakDropOptions'))

        self.name = get_name(self.objs) or self.pit.get('displayName') or md.uid_to_name(str(self.uid) + '_' + str(self.cat or ''))
        self.desc = get_desc(self.objs)
        self.name_wiki = md.urlf(self.name)

        self.file_path_full = file_path
        self.file_path = file_path.replace((config.ROOT_SOURCE + '/'), '').replace('\\', '/')
        self.dir_path = '/'.join(self.file_path.split('/')[:-1])
        self.icon = md.icon(get_obj_icon_link(self.obj, self.uid, self.dir_path, self.pit))
        self.link = md.item(self.name, self.name_wiki, self.icon)
        self.file_link = f'{config.ROOT_REPO_FILES}/{self.file_path}'.replace(' ', '%20')

        self.surface = get_placeables(self.obj.get('surfacePlaceables', {}), lib_cl)
        self.caves = get_placeables(self.obj.get('undergroundPlaceables', {}), lib_cl)
        self.abils = {abil: obj.copy() for abil in ('primary', 'alt', 'passive',) if (obj := get_attr(self.objs, (abil + 'Ability',)))}
        self.upgrades = get_upgrades(self.obj.copy(), self.file_path_full, lib_cp, lib_cl)
        self.list_item_upgrades = [f'{md.list_link(obj.name, self.name_wiki, obj.icon)}\n' for obj in self.upgrades]
        upgs = get_upgrades(self.obj2.copy(), self.file_path_full, lib_cp, lib_cl, False)
        self.aliases = get_aliases(self.name, self.name_wiki, self.icon, self.obj, upgs, self.wiki, self.dir_path)
        self.cmd = self.wiki.get('md', '')
        self.trivia = self.wiki.get('trivia', [])
        self.body = ''

    def get_loot_uids(self):
        loot_uids: dict = (self.objs[0].get('dropPools') or [{}])[0]
        loot_uids.update({'treasure': self.obj.get('treasure', {}).get('pool', '')})
        loot_uids.update({'harvest': [stage.get('harvestPool', '') for stage in (self.obj.get('stages') or [{}])][-1]})
        loot_uids.update({'smash': self.obj.get('smashDropPool'), 'break': self.obj.get('breakDropPool')})
        return {uid: loot_uids[uid] for uid in loot_uids if loot_uids[uid]}

# CREATE OBJ

def get_attr(objs: list[dict], attr_names: list[str], default = None):
    for obj in [obj for obj in objs if obj]:
        for name in attr_names:
            if obj.get(name):
                return obj[name]
    return default

def get_uid(objs: list[dict]) -> str:
    return get_attr(objs, ('itemName', 'objectName', 'name', 'type', 'projectileName', 'kind',), '')

def get_name(objs: list[dict]) -> str:
    return md.clean(get_attr(objs, ('shortDescription', 'shortdescription', 'title', 'label', 'friendlyName', 'kind',), ''))

def get_desc(objs: list[dict]) -> str:
    return ''.join(tuple((f'{d}  \n' if (d := get_attr(objs, (key,), '')) else d) for key in ('description', 'longdescription',)))

def get_cat(ext: str, cat: str, obj: dict) -> str:
    tags = obj.get('itemTags', [])
    if cat == 'throwableItem' and 'spawner' in tags: return 'spawner'
    if cat == 'mysteriousReward' and 'loot' in tags: return 'loot'
    if cat == 'mysteriousReward' and 'gsr' in tags: return 'gsr'
    if cat == 'mysteriousReward' and 'set' in tags: return 'set'
    if ext == 'codex': return 'codex'
    if ext == 'biome': return 'planetarybiome' if obj.get('weather') else 'minibiome' if obj.get('surfacePlaceables') else 'cavebiome'
    if ext == 'statuseffect': return 'statuseffect'
    if ext == 'monstertype' and obj.get('baseParameters', {}).get('persistent'): return 'othermonster'
    if ext == 'monstertype': return obj.get('baseParameters', {}).get('statusSettings', {}).get('statusProperties', {}).get('targetMaterialKind', 'organic') + 'monster'
    if ext == 'weather': return 'weather'
    if ext == 'projectile': return 'projectile'
    if ext == 'modularstem': return 'treestem'
    if ext == 'modularfoliage': return 'treetop'
    if ext == 'bush': return 'bush'
    if ext == 'grass': return 'grass'
    if ext == 'species': return 'species'
    else: return cat

def get_price(objs: list[dict], level: int):
    return int(price * ((level / 2) + 0.5)) if (price := get_attr(objs, ('price',))) is not None else price

def get_element(obj: dict):
    if element := obj.get('elementalType'): return element
    if kind := obj.get('damageKind'):
        for el in db.ELEMENTS:
            if el in kind: return el

def get_tags(objs: list[dict], rarity: str, el: str):
    return sorted(tuple(i.lower() for i in set(get_attr(objs, ('itemTags', 'colonyTags',), []) + [rarity, el, get_attr(objs, ('race',))]) if i))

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

def get_upgrades(obj: dict, path: str, cp, cl, skip=True):
    return get_children('upgradeParameters', obj, path, cp, cl, skip=skip) + get_children('presets', obj, path, cp, cl, True, skip=skip)

def get_children(key: str, obj: dict, path: str, lib_cp, lib_cl, multi = False, skip = True):
    presets = obj.get(key, {}) if multi else ({'0': upg} if (upg := obj.get(key)) else {})
    cs = [get_child(obj, path, key, presets[p], lib_cp, lib_cl) for p in presets]
    return [c for c in cs if not skip or not c.wiki.get('skip')]

def get_child(obj: dict, file_path: str, child_params: str, child_params_obj: dict, lib_cp: load.CockpitLib, lib_cl: load.ChestLib):
    new_obj = {**(obj.copy())}
    for key in child_params_obj:
        if new_obj.get(key) and type(new_obj[key]) == dict and child_params_obj[key] != None:
            new_obj[key].update(child_params_obj[key])
        else:
            new_obj[key] = child_params_obj[key]
    new_obj.pop(child_params)
    if child_params == 'upgradeParameters':
        new_obj['level'] = 6
    return Page(file_path, lib_cp, lib_cl, new_obj)

def get_placeables(obj: dict, lib_cl: load.ChestLib):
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
                if bush: bushes.append(bush.get('name') + '-bush')
        if 'grasses' in item:
            for grass in item['grasses']:
                if grass: grasses.append(grass + '-grass')
        if 'treeFoliageList' in item:
            for grass in item['treeFoliageList']:
                if grass: treetops.append(grass + '-treetop')
        if 'treeStemList' in item:
            for grass in item['treeStemList']:
                if grass: treestems.append(grass + '-treestem')
        if 'treasureBoxSets' in item:
            for grass in item['treasureBoxSets']:
                for chest in lib_cl.get_objs_by_chest(grass):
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

def get_aliases(name: str, name_wiki: str, icon: str, obj: dict, upgrades: list[Page], wiki: dict, dirp: str):
    aliases = {name: (name_wiki, icon), **{obj.name: (name_wiki, obj.icon) for obj in upgrades}}
    if alkey := obj.get('alkey'): aliases.update({alkey: (name_wiki, icon)})
    for a in (als := wiki.get('aliases', {})):
        icn = als[a].get('icon')
        anchor = (('#' + anc) if (anc := als[a].get('anchor')) else '')
        if icn == 'none':
            aliases.update({a: (name_wiki + anchor, None)})
        elif (size := als[a].get('icon_size')):
            aliases.update({a: (name_wiki + anchor, md.icon((icn, *size),))})
        else:
            aliases.update({a: (name_wiki + anchor, (md.icon(get_icon_link(icn, dirp)) if icn else icon))})
    return aliases

def get_pickup_msgs(msgs: list=[], tags: list=[]):
    for v in tags:
        if v == 'gsr': msgs.append('ct_gsr_msg')
        if v == 'set': msgs.append('ct_set_msg')
        if v == 'loot': msgs.append('ct_loot_crate_msg')
        if v == 'datamass': msgs.append('ct_datamass_msg')
        if v == 'ebook': msgs.append('ct_ebook_msg')
        if v == 'faradea': msgs.append('ct_faradea_msg')
        if v == 'haven': msgs.append('ct_haven_msg')
        if v == 'warped': msgs.append('ct_warped_msg')
        if v == 'eds': msgs.append('ct_eds_msg')
        if v == 'shield': msgs.append('ct_alta_shield_msg')
        if v == 'weapon': msgs.append('ct_alta_weapon_msg')
        if v == 'energy_shielder': msgs.append('ct_energy_shielder_msg')
        if v == 'drone' or v == 'droid': msgs.append('ct_robot_spawner_msg')
    return sorted(set(msgs))
