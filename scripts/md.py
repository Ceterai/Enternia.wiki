import re
import db

def star(s: str) -> str:
    return s.replace('', '★').replace('оЂ¤', '★').replace('«', '❤')

def safe(s: str) -> str:
    return star(s).replace(': ', ' ').replace(':_', ' ').replace(':', ' ').replace(':-', ' ').replace('/', ' by ').rstrip()

def up(s: str) -> str:
    return ' '.join([word if word == word.upper() else word.capitalize() for word in s.split(' ')])

def urlf(s: str) -> str:
    return safe(s).replace(' ', '-').replace('_', '-')

def filename(s: str) -> str:
    return f'{urlf(s)}.md'

def icon(s: str|list) -> str:
    return (db.img(*s) if type(s) == tuple or type(s) == list else f'![ ]({s})') if s else ''

def qs(s: str) -> str:
    return f'`{s}`' if s else ''

def many(s: str) -> str:
    return '' if not s else (s + 'es' if s[-1] == 's' or s[-1] == 'h' else (s[:-1] + 'ies' if s[-1] == 'y' else s + 's'))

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
    return safe(s).replace('★', '').replace('❤', '').lower().replace('\'', '').replace(' ', '').replace('-', '').replace('.', '').replace('_', '').replace('"', '')

def compare(s1: str, s2: str) -> str:
    return mini(s1) == mini(s2)

def full_compare(s1: str, s2: str) -> str:
    return (compare(s1, s2) or compare(many(s1), s2) or compare(s1, many(s2)))

def uid_to_name(s: str) -> str:
    s = s[3:] if s[:3] == 'ct_' else s
    return up(s.replace('_', ' ').replace('-', ' '))

def camel_to_name(s: str) -> str:
    return re.sub(r'([A-Z])', r' \1', s).capitalize()

def clean(s: str, l: str = '', r: str = '') -> str:
    return safe(re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', l + r'\2' + r, s))

def enrich(s: str, link_lib: dict) -> str:
    segments = re.sub(r'(\^[^\s\;\^]*\;)([^\;\^]*)(\^reset\;)', r'^!sep;\2^!end;^!sep;', s).split('^!sep;')
    for i in range(len(segments)):
        if '^!end;' in segments[i]:
            segments[i] = replace(segments[i][:-6], link_lib)
    return star(''.join(segments))

def replace(s: str, link_lib: dict, uid=False, no_dmg=False) -> str:
    l = lambda s1, s2: s1.title() if uid else s2
    old_s = s
    if s == old_s:
        for r in db.RACES:
            if full_compare(r, old_s):
                s = item(l(r, s), db.RACES[r])
                break
    if s == old_s and not no_dmg:
        for r in db.ELEMENTS:
            if full_compare(r, old_s):
                s = db.ELEMENTS[r]
                break
    if s == old_s and not uid:
        for r in db.PAGES:
            if full_compare(r, old_s):
                s = item(l(r, s), r, icon(db.PAGES[r]))
                break
    if s == old_s and not uid:
        for r in db.ALIASES:
            if full_compare(r, old_s):
                s = item(l(r, s), db.ALIASES[r], icon(db.ICONS.get(r)))
                break
    if s == old_s:
        for obj in link_lib:
            if (full_compare(obj, old_s) and not uid) or (compare(obj, old_s) and uid):
                s = item((link_lib[obj][2] if uid else s), link_lib[obj][0], link_lib[obj][1])
                break
    if s == old_s:
        for r in db.WIKI_LINKS:
            if full_compare(r, old_s):
                s = db.link(l(db.WIKI_LINKS[r][0], s), db.WIKI_LINKS[r][1], db.WIKI_LINKS[r][2], db.WIKI_LINKS[r][3], db.WIKI_LINKS[r][4])
                break
    if s == old_s:
        s = qs(s) if uid else item(s, urlf(s))
    return star(s)
