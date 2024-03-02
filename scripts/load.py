import os
import pyjson5
import re

import config


def single_root(file_path: str, root=config.ROOT_SOURCE) -> str:
    return root + file_path.replace(root, '')


def text(file_path: str, root=config.ROOT_SOURCE) -> str:
    if file_path:
        with open(single_root(file_path, root), encoding='utf-8') as fp:
            return ''.join(fp.readlines())
    return ''

def json(file_path: str, root=config.ROOT_SOURCE) -> dict[str]:
    if raw := text(file_path, root):
        lines = re.sub(r'((?<!:)\/\/.*)\n', r'\n', raw).replace('\n', '  ')
        return pyjson5.loads(lines)
    return {}

def md(file_path: str, root=config.ROOT_SOURCE, **kwargs) -> str:
    if md := text(file_path, root):
        for arg in kwargs:
            md = md.replace('<%%' + arg + '%%>', kwargs[arg])
        return md
    return ''

def ext_is_allowed(name: str, skipped_exts=tuple()) -> bool:
    return '.' in name and ext(name) not in (config.SKIPPED_EXTS + skipped_exts)

def dirs(roots: list[str]) -> list[str]:
    dir_paths = []
    for path in roots:
        dir_paths.extend([r[0] for r in list(os.walk(config.ROOT_SOURCE + '/' + path))])
    return dir_paths

def filepaths_in_dir(dir_path: str, skipped_exts=tuple()) -> list[str]:
    return [os.path.join(dir_path, fn) for fn in os.listdir(dir_path) if ext_is_allowed(fn, skipped_exts)]

def filepaths_in_dirs(dir_paths: list[str], skipped_exts=tuple()) -> list[str]:
    filepath_list = []
    for dir_path in dir_paths:
        filepath_list.extend(filepaths_in_dir(dir_path, skipped_exts))
    return filepath_list

def json_in_dir(dir_path: str, skipped_exts=tuple()) -> list[dict]:
    return [json(fp) for fp in filepaths_in_dir(dir_path, skipped_exts)]

def json_in_dirs(dir_paths: list[str], skipped_exts=tuple()) -> list[dict]:
    obj_list = []
    for dir_path in dir_paths:
        obj_list.extend(json_in_dir(dir_path, skipped_exts))
    return obj_list

def open_page(path: str, filename: str):
    return open(os.path.join(config.ROOT_TARGET, path or '', filename), 'w', encoding="utf-8")

def ext(path: str):
    return path.split('.')[-1]

def get_filename(path: str):
    return os.path.basename(path)

def get_name(path: str):
    return '.'.join(get_filename(path).split('.')[:-1])

def get_patches(obj):
    if len(obj) > 0 and type(obj[0]) == list:
        return obj[0]
    return obj

# WIP
def get_patches_or_records(path):
    obj = json(path)
    return get_patches(obj) if ext(path) == 'patch' else obj


class AbstractLib:

    def get_path(self, patch: dict) -> str:
        return patch.get('path', '')

    def get_pathname(self, patch: dict) -> str:
        return self.get_path(patch).replace('/', '')

    def get_value(self, patch: dict, default={}) -> dict:
        return patch.get('value', default)


class CockpitLib(AbstractLib):

    def __init__(self):
        self.patches = get_patches(json(config.COCKPIT_CONFIG))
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
        self.patches = get_patches(json(config.CHESTS_CONFIG))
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
        self.patches = get_patches(json(config.RADIO_CONFIG))
        self.tables = self.get_all_tables()
        print(f'- Generated {len(self.tables)} radio messages')

    def get_all_tables(self):
        return {self.get_pathname(patch): self.get_value(patch).get('text') for patch in self.patches}
