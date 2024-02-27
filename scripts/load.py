import os
import pyjson5
import re

import config


def get_obj(file_path) -> dict[str, str]:
    with open(file_path, encoding="utf-8") as fp:
        lines = ''.join(fp.readlines())
        lines = re.sub(r'((?<!:)\/\/.*)\n', r'\n', lines)
        # print(lines)
        lines = lines.replace('\n', '  ')
        return pyjson5.loads(lines)

def is_obj_file(name: str) -> bool:
    return (name[-14:] != '.weaponability'
        and name[-12:] != '.monsterpart'
        and name[-10:] != '.animation'
        and name[-9:] != '.parallax'
        and name[-7:] != '.frames'
        and name[-7:] != '.config'
        and name[-4:] != '.png'
        and name[-4:] != '.lua'
        and name[-4:] != '.txt'
        and name[-11:] != '.raceeffect'
        and name[-8:] != '.default'
        and '.' in name
    )

def get_files(path: str) -> list[str]:
    dir_path = path
    file_names = os.listdir(dir_path)
    # print(file_names)
    file_paths = [os.path.join(dir_path, file_name) for file_name in file_names if is_obj_file(file_name)]
    # [print(file_path) for file_path in file_paths]  <------------------------------------------------------------------------
    return file_paths

def get_paths(roots: list[str]) -> list[str]:
    paths = []
    for path in roots:
        paths.extend([r[0] for r in list(os.walk(config.ROOT_SOURCE + '/' + path))])
    return paths

def get_objects(path: str) -> list[dict]:
    return [get_obj(fp) for fp in get_files(path)]

def get_objects_flat(paths: list[str]) -> list[dict]:
    obj_list = []
    for path in paths:
        obj_list.extend(get_objects(path))
    return obj_list

def open_page(path: str, filename: str):
    return open(os.path.join(config.ROOT_TARGET, path or '', filename), 'w', encoding="utf-8")

def get_ext(path: str):
    return path.split('.')[-1]

def get_patches(obj):
    if len(obj) > 0 and type(obj[0]) == list:
        return obj[0]
    return obj

def get_patches_or_records(path):
    obj = get_obj(path)
    return get_patches(obj) if get_ext(path) == 'patch' else obj


class AbstractLib:

    def get_path(self, patch: dict) -> str:
        return patch.get('path', '')

    def get_pathname(self, patch: dict) -> str:
        return self.get_path(patch).replace('/', '')

    def get_value(self, patch: dict, default={}) -> dict:
        return patch.get('value', default)


class CockpitLib(AbstractLib):

    def __init__(self):
        self.patches = get_patches(get_obj(config.COCKPIT_CONFIG))
        self.tables = self.get_all_tables()
        self.weather = self.get_weather()
        print(f'- Generated {len(self.weather)} weather entries')

    def is_weather(self, path: str):
        return path[:17] == '/displayWeathers/'

    def get_all_tables(self):
        tables: dict[str] = {}
        for patch in self.patches:
            tables.update({self.get_path(patch): self.get_value(patch)})
        return tables

    def get_weather(self):
        return { k.replace('/displayWeathers/', ''): self.tables[k] for k in self.tables if self.is_weather(k)}


class ChestLib(AbstractLib):

    def __init__(self):
        self.patches = get_patches(get_obj(config.CHESTS_CONFIG))
        self.tables = self.get_all_tables()
        print(f'- Generated {len(self.tables)} chests')

    def get_all_tables(self):
        tables: dict[str, list[dict]] = {}
        for patch in self.patches:
            tables.update({self.get_pathname(patch): self.get_value(patch)})
        return tables

    def get_loot(self):
        return { k: { { r.get('minimumLevel'): r.get('treasurePool') } for r in self.tables[k] } for k in self.tables }

    def get_objs_per_chest(self):
        result = {}
        for k in self.tables:
            chests = []
            for r in self.tables[k]:
                chests.extend(r.get('containers'))
            result.update({k: chests})
        return result

    def get_objs_flat(self):
        chests = []
        for r in (k := self.get_objs_per_chest()):
            chests.extend(k[r])
        return chests

    def get_chests_per_obj(self):
        result = {}
        for k in self.tables:
            for r in self.tables[k]:
                for c in r.get('containers'):
                    result[c] = result.get(c, []) + [k]
        return result

    def get_pools_per_obj(self):
        result: dict[str, dict[str, dict[str, list[str]]]] = {}
        for k in self.tables:
            for r in self.tables[k]:
                for c in r.get('containers'):
                    result[c] = result.get(c, {})
                    result[c][k] = result[c].get(k, {})
                    result[c][k][r.get('minimumLevel')] = result[c][k].get(r.get('minimumLevel'), [])
                    result[c][k][r.get('minimumLevel')] = result[c][k][r.get('minimumLevel')] + [r.get('treasurePool')]
        return result

    def get_objs_by_chest(self, chest_uid: str) -> list[str]:
        return self.get_objs_per_chest().get(chest_uid, [])

    def get_pools_by_obj(self, uid: str):
        return self.get_pools_per_obj().get(uid, {})

    def get_pools_by_obj_flat(self, uid: str):
        result: list[str] = []
        pools = self.get_pools_by_obj(uid)
        for chest_uid in pools:
            for level in pools[chest_uid]:
                result.extend(pools[chest_uid][level])
        return result


class RadioLib(AbstractLib):

    def __init__(self):
        self.patches = get_patches(get_obj(config.RADIO_CONFIG))
        self.tables = self.get_all_tables()
        print(f'- Generated {len(self.tables)} radio messages')

    def get_all_tables(self):
        return {self.get_pathname(patch): self.get_value(patch).get('text') for patch in self.patches}
