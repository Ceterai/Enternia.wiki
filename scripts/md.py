import re
import db

def safe(s: str) -> str:
    return s.replace('', '★').replace('оЂ¤', '★').replace(': ', ' ').replace(':_', ' ').replace(':', ' ').replace(':-', ' ').replace('/', ' by ').rstrip()

def up(s: str) -> str:
    return ' '.join([word if word == word.upper() else word.capitalize() for word in s.split(' ')])

def urlf(s: str) -> str:
    return safe(s).replace(' ', '-').replace('_', '-')

def filename(s: str) -> str:
    return f'{urlf(s)}.md'

def icon(s: str) -> str:
    return f'![ ]({s})' if s else ''

def qs(s: str) -> str:
    return f'`{s}`' if s else ''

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
    return safe(s).replace('★', '').lower().replace('\'', '').replace(' ', '').replace('-', '').replace('.', '').replace('_', '')

def compare(s1: str, s2: str) -> str:
    return mini(s1) == mini(s2)

def uid_to_name(s: str) -> str:
    s = s[3:] if s[:3] == 'ct_' else s
    return up(s.replace('_', ' ').replace('-', ' '))

def camel_to_name(s: str) -> str:
    return re.sub(r'([A-Z])', r' \1', s).capitalize()

def clean(s: str, l: str = '', r: str = '') -> str:
    return safe(re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', l + r'\2' + r, s))

def enrich(s: str, obj_lib: list) -> str:
    segments = re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', r'^!sep;\2^!end;^!sep;', s).split('^!sep;')
    for i in range(len(segments)):
        if '^!end;' in segments[i]:
            segments[i] = segment = segments[i][:-6]
            if segments[i] == segment:
                for r in db.RACES:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = item(segments[i], db.RACES[r])
                        break
            if segments[i] == segment:
                for r in db.ELEMENTS:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = db.ELEMENTS[r]
                        break
            if segments[i] == segment:
                for r in db.PAGES:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = item(segments[i], r, icon(db.PAGES[r]))
                        break
            if segments[i] == segment:
                for r in db.ALIASES:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = item(segments[i], db.ALIASES[r], icon(db.ICONS.get(r)))
                        break
            if segments[i] == segment:
                for obj in obj_lib:
                    if compare(obj.name, segment) or compare(obj.name + 's', segment):
                        segments[i] = item(segments[i], obj.name_wiki, obj.icon)
                        break
            if segments[i] == segment:
                for r in db.WIKI_LINKS:
                    if compare(r, segment) or compare(r + 's', segment):
                        segments[i] = db.link(segments[i], db.WIKI_LINKS[r][1], db.WIKI_LINKS[r][2], db.WIKI_LINKS[r][3], db.WIKI_LINKS[r][4])
                        break
            if segments[i] == segment:
                segments[i] = item(segments[i], urlf(segments[i]))
            segments[i] = segments[i].replace('', '★').replace('оЂ¤', '★')
    return ''.join(segments)
