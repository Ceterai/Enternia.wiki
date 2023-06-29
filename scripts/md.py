import re

def safe(s: str) -> str:
    return s.replace('', '★').replace('оЂ¤', '★').replace(': ', ' ').replace(':_', ' ').replace(':', ' ').replace(':-', ' ').replace('/', ' by ').rstrip()

def link(s: str) -> str:
    return safe(s).title().replace(' ', '-').replace('_', '-')

def filename(s: str) -> str:
    return f'{link(s)}.md'

def item(name: str, link: str, icon: str = None) -> str:
    return (f'{icon} ' if icon else '') + f'[[ {name}|{link} ]]'

def list_item(item: str) -> str:
    return f'- {item}'

def list_link(name: str, link: str, icon: str = None) -> str:
    return list_item(item(name, link, icon))

def build_item(name: str, icon: str = None) -> str:
    return item(safe(name).title(), link(name), icon)

def build_list_link(name: str, icon: str = None) -> str:
    return list_item(build_item(name, icon))
