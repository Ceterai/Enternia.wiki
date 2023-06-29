import re
import config

def safe(s: str) -> str:
    return s.replace('', '★').replace('оЂ¤', '★').replace(': ', ' ').replace(':_', ' ').replace(':', ' ').replace(':-', ' ').replace('/', ' by ').rstrip()

def up(s: str) -> str:
    return ' '.join([word if word == word.upper() else word.capitalize() for word in s.split(' ')])

def urlf(s: str) -> str:
    return safe(s).replace(' ', '-').replace('_', '-')

def filename(s: str) -> str:
    return f'{urlf(s)}.md'

def item(name: str, link: str, icon: str = None) -> str:
    return (f'{icon} ' if icon else '') + (f'[[ {name}|{link} ]]' if link[:8] != 'https://' and link[:7] != 'http://' else f'[{name}]({link})')

def list_item(item: str) -> str:
    return f'- {item}'

def list_link(name: str, link: str, icon: str = None) -> str:
    return list_item(item(name, link, icon))

def build_item(name: str, icon: str = None) -> str:
    return item(up(safe(name)), urlf(name), icon)

def build_list_link(name: str, icon: str = None) -> str:
    return list_item(build_item(name, icon))

def mini(s: str) -> str:
    return s.lower().replace('\'', '').replace(' ', '').replace('-', '').replace('.', '').replace('_', '')

def compare(s1: str, s2: str) -> str:
    return mini(s1) == mini(s2)

def enrich(s: str, obj_lib: list) -> str:
    segments = re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', r'^!sep;\2^!end;^!sep;', s).split('^!sep;')
    for i in range(len(segments)):
        if '^!end;' in segments[i]:
            segments[i] = segment = segments[i][:-6]
            for obj in obj_lib:
                if compare(obj.name, segment) or compare(obj.name + 's', segment):
                    segments[i] = item(segments[i], obj.name_wiki, obj.icon)
                    break
            if segments[i] == segment:
                for r in config.RACES:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = item(segments[i], config.RACES[r])
                        break
            if segments[i] == segment:
                for r in config.ELEMENTS:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = config.ELEMENTS[r]
                        break
            if segments[i] == segment:
                segments[i] = item(segments[i], urlf(segments[i]))
    return ''.join(segments)

def clean(s: str, l: str = '', r: str = '') -> str:
    return safe(re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', l + r'\2' + r, s))
