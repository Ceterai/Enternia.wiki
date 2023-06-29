import os
import pyjson5
import re

import config


def get_obj(file_path) -> dict[str, str]:
    with open(file_path, encoding="utf-8") as fp:
        lines = ''.join(fp.readlines())
        lines = re.sub(r'(\/\/.*)\n', r'\n', lines)
        # print(lines)
        lines = lines.replace('\n', ' ')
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
        and '.' in name
    )

def get_files(path: str) -> list[str]:
    dir_path = path
    file_names = os.listdir(dir_path)
    # print(file_names)
    file_paths = [os.path.join(dir_path, file_name) for file_name in file_names if is_obj_file(file_name)]
    [print(file_path) for file_path in file_paths]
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
    return open(os.path.join(config.ROOT_TARGET, path, f'{filename}.md'), 'w', encoding="utf-8")

def convert_str(s: str, l: str = '', r: str = '') -> str:
    return re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', l + r'\2' + r, s).replace('', '★').replace('оЂ¤', '★')

def convert_camel_case_str(s: str) -> str:
    return re.sub(r'([A-Z])', r' \1', s).title()
