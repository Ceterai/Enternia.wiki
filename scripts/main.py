import config
import load
import resources
import md
from wiki import Page
from body import get_body


COCKPIT_LIB = load.CockpitLib()
CHEST_LIB = load.ChestLib()

import shutil







# INFRASTRUCTURE

def gen_pages_raw(path: str) -> list[Page]:
    return [page for page in [Page(fp, COCKPIT_LIB, CHEST_LIB) for fp in load.get_files(path) if fp[-6:] != '.patch'] if not page.wiki.get('skip')]


def write_objs(cat_objs: list[Page], path: str, cat: str, lib: resources.Library):
    item_list = []
    for obj in cat_objs:
        item_list.append(md.list_item(obj.link) + '\n')
        item_list.extend([f'  {link}' for link in obj.list_item_upgrades])
        with load.open_page(path, md.filename(obj.name_wiki)) as save:
            save.writelines(get_body(obj, lib, cat))
    return item_list


def get_total(main_cat: str, objs: dict):
    return sum([get_subtotal(objs[main_cat][super_cat]) for super_cat in objs[main_cat]])


def get_subtotal(cats_objs: dict):
    return sum([len(cats_objs[cat]) for cat in cats_objs])


def generate(subdirs=False):
    print(f'Creating page objects...')
    obj_lib: list[Page] = []
    for path in load.get_paths(config.PATHS):
        obj_lib.extend(gen_pages_raw(path))

    print(f'Sorting page objects...')
    obj_lib.sort(key=lambda x: x.name_wiki)

    print(f'Categorizing page objects...')
    objs: dict[str, dict[str, dict[str, list[Page]]]] = {}
    for main_cat in config.CATEGORIES:
        if subdirs:
            path = load.os.path.join(config.ROOT_TARGET, main_cat)
            if not load.os.path.exists(path): load.os.makedirs(path)
        objs[main_cat] = objs.get(main_cat, {})
        for super_cat in config.CATEGORIES[main_cat]:
            objs[main_cat][super_cat] = objs[main_cat].get(super_cat, {})
            for cat in config.CATEGORIES[main_cat][super_cat]:
                objs[main_cat][super_cat][cat] = [obj for obj in obj_lib if obj.cat == cat and obj.name]

    print(f'Initializing library...')
    links = {}
    for main_cat in objs:
            links.update({md.up(main_cat): (md.up(main_cat), None)})
            total = get_total(main_cat, objs)
            if len(objs[main_cat]) > 1:
                if total < 200:
                    for super_cat in objs[main_cat]:
                        links.update({md.up(md.safe(super_cat)): (md.urlf(main_cat) + "#" + md.urlf(super_cat), None)})
                        for cat in objs[main_cat][super_cat]:
                            cat_link = md.safe(md.many(config.flat_cats[cat]))
                            links.update({md.up(cat_link): (md.urlf(main_cat) + "#" + md.urlf(cat_link), None)})
                else:
                    for super_cat in objs[main_cat]:
                        links.update({md.up(md.safe(super_cat)): (md.urlf(super_cat), None)})
                        for cat in objs[main_cat][super_cat]:
                            cat_link = md.safe(md.many(config.flat_cats[cat]))
                            links.update({md.up(cat_link): (md.urlf(super_cat) + "#" + md.urlf(cat_link), None)})
            else:
                for super_cat in objs[main_cat]:
                    cats_objs = objs[main_cat][super_cat]
                    if total < 200:
                        for cat in cats_objs:
                            cat_link = md.safe(md.many(config.flat_cats[cat]))
                            links.update({md.up(cat_link): (md.urlf(main_cat + "#" + cat_link), None)})
                    else:
                        for cat in cats_objs:
                            cat_link = md.safe(md.many(config.flat_cats[cat]))
                            links.update({md.up(cat_link): (md.urlf(cat_link), None)})
    lib = resources.Library(obj_lib, links)

    print(f'Creating pages...')
    for main_cat in objs:
        total = get_total(main_cat, objs)
        with load.open_page(main_cat if subdirs else None, md.filename(md.up(main_cat))) as all_save:
            if len(objs[main_cat]) > 1:
                all_save.write(f'The mod adds a total of {total} {main_cat}.\n\n## Navigation\n\n')
                if total < 200:
                    for super_cat in objs[main_cat]:
                        all_save.write(f'{md.list_link(md.up(md.safe(super_cat)), md.urlf(main_cat) + "#" + md.urlf(super_cat))}\n')
                        for cat in objs[main_cat][super_cat]:
                            if len(objs[main_cat][super_cat][cat]):
                                cat_link = md.safe(f'{md.many(config.flat_cats[cat])}')
                                cat_icon = objs[main_cat][super_cat][cat][0].icon
                                all_save.write(f'  {md.list_link(md.up(cat_link), md.urlf(main_cat) + "#" + md.urlf(cat_link), cat_icon)}\n')
                    for super_cat in objs[main_cat]:
                        cats_objs = objs[main_cat][super_cat]
                        all_save.write(f'\n## {md.up(md.safe(super_cat))}\n\n')
                        all_save.write(f'There are {get_subtotal(cats_objs)} entries in this category.\n')
                        for cat in cats_objs:
                            if len(cats_objs[cat]):
                                all_save.write(f'\n### {md.up(md.many(config.flat_cats[cat]))}\n\n')
                                all_save.write(f'The mod adds a total of {len(cats_objs[cat])} {md.many(config.flat_cats[cat])}:\n\n')
                                cat_link = md.safe(config.flat_cats[cat])
                                cat_link = md.item(cat_link, md.urlf(main_cat) + "#" + md.urlf(md.many(cat_link)))
                                all_save.writelines(write_objs(cats_objs[cat], main_cat if subdirs else None, cat_link, lib))
                        print(f'- Created all {super_cat}...')
                else:
                    for super_cat in objs[main_cat]:
                        all_save.write(f'{md.list_link(md.up(md.safe(super_cat)), md.urlf(super_cat))}\n')
                        for cat in objs[main_cat][super_cat]:
                            if len(objs[main_cat][super_cat][cat]):
                                cat_link = md.safe(f'{md.many(config.flat_cats[cat])}')
                                cat_icon = objs[main_cat][super_cat][cat][0].icon
                                all_save.write(f'  {md.list_link(md.up(cat_link), md.urlf(super_cat) + "#" + md.urlf(cat_link), cat_icon)} ({len(objs[main_cat][super_cat][cat])} {main_cat})\n')
                    for super_cat in objs[main_cat]:
                        cats_objs = objs[main_cat][super_cat]
                        with load.open_page(main_cat if subdirs else None, md.filename(md.up(super_cat))) as cat_save:
                            cat_save.write(f'> Main page: {md.build_item(main_cat)}\n\n')
                            cat_save.write(f'The mod adds a total of {get_subtotal(cats_objs)} {super_cat}.\n')
                            for cat in cats_objs:
                                if len(cats_objs[cat]):
                                    cat_save.write(f'\n## {md.up(md.many(config.flat_cats[cat]))}\n\n')
                                    cat_save.write(f'The mod adds a total of {len(cats_objs[cat])} {md.many(config.flat_cats[cat])}:\n\n')
                                    cat_link = md.safe(config.flat_cats[cat])
                                    cat_link = md.item(cat_link, md.urlf(super_cat) + "#" + md.urlf(md.many(cat_link)))
                                    cat_save.writelines(write_objs(cats_objs[cat], main_cat if subdirs else None, cat_link, lib))
                        print(f'- Created all {super_cat}...')
            else:
                for super_cat in objs[main_cat]:
                    cats_objs = objs[main_cat][super_cat]
                    if total < 200:
                        if len(cats_objs) > 1:
                            all_save.write(f'The mod adds a total of {total} {main_cat}.\n')
                        for cat in cats_objs:
                            if len(cats_objs[cat]):
                                if len(cats_objs) > 1:
                                    all_save.write(f'\n## {md.up(md.many(config.flat_cats[cat]))}\n\n')
                                    all_save.write(f'The mod adds a total of {len(cats_objs[cat])} {md.many(config.flat_cats[cat])}:\n\n')
                                else:
                                    all_save.write(f'The mod adds a total of {total} {main_cat}.\n')
                                cat_link = md.safe(config.flat_cats[cat])
                                cat_link = md.item(cat_link, md.urlf(main_cat))
                                all_save.writelines(write_objs(cats_objs[cat], main_cat if subdirs else None, cat_link, lib))
                    else:
                        all_save.write(f'The mod adds a total of {total} {main_cat}.\n\n## Navigation\n\n')
                        for cat in cats_objs:
                            if len(cats_objs[cat]):
                                cat_link = md.safe(f'{md.many(config.flat_cats[cat])}')
                                cat_icon = objs[main_cat][super_cat][cat][0].icon
                                all_save.write(f'{md.list_link(md.up(cat_link), md.urlf(cat_link), cat_icon)} ({len(cats_objs[cat])} {main_cat})\n')
                                with load.open_page(main_cat if subdirs else None, md.filename(md.up(cat_link))) as cat_save:
                                    cat_save.write(f'> Main page: {md.build_item(main_cat)}\n\n')
                                    cat_save.write(f'The mod adds a total of {len(cats_objs[cat])} {cat_link}:\n\n')
                                    cat_link = md.safe(config.flat_cats[cat])
                                    cat_link = md.item(cat_link, md.up(md.urlf(md.many(cat_link))))
                                    cat_save.writelines(write_objs(cats_objs[cat], main_cat if subdirs else None, cat_link, lib))
        print(f'Created all {main_cat}...')
    # Pasting manually written pages on top of generated ones
    pages = load.os.path.join(config.ROOT_TARGET, 'pages', 'manual')
    mds = [load.os.path.join(pages, f) for f in load.os.listdir(pages) if f[-3:] == '.md']
    for f in mds:
        shutil.copy(f, config.ROOT_TARGET)
    print(f'Copied manual pages ({len(mds)})...')
    """
    print(f'Creating homepage...')
    with load.open_page('', 'Home.md') as home:
        home.write(f'# {config.MOD_NAME}\n\nWelcome to the mod wiki! Here you can find all information and lore related to it.\n\n## Navigation\n\n<table> <tbody valign="top">\n<tr valign="middle">')
        for main_cat in objs:
            home.write(f'<th>\n\n{md.item(md.up(md.safe(main_cat)), md.urlf(main_cat))}\n</th>')
        home.write(f'</tr>\n<tr>')
        for main_cat in objs:
            home.write(f'<td>\n\n')
            if len(objs[main_cat]) > 1:
                for super_cat in objs[main_cat]:
                    if total < 200:
                        home.write(f'{md.list_link(md.up(md.safe(super_cat)), md.urlf(main_cat) + "#" + md.urlf(super_cat))}\n')
                    else:
                        home.write(f'{md.list_link(md.up(md.safe(super_cat)), md.urlf(super_cat))}\n')
                    for cat in objs[main_cat][super_cat]:
                        if len(objs[main_cat][super_cat][cat]):
                            cat_link = md.safe(f'{md.many(config.flat_cats[cat])}')
                            cat_icon = objs[main_cat][super_cat][cat][0].icon
                            if total < 200:
                                home.write(f'  {md.list_link(md.up(cat_link), md.urlf(main_cat) + "#" + md.urlf(cat_link), cat_icon)}\n')
                            else:
                                home.write(f'  {md.list_link(md.up(cat_link), md.urlf(super_cat) + "#" + md.urlf(cat_link), cat_icon)}\n')
            else:
                for super_cat in objs[main_cat]:
                    cats_objs = objs[main_cat][super_cat]
                    for cat in cats_objs:
                        if len(cats_objs[cat]):
                            cat_link = md.safe(f'{md.many(config.flat_cats[cat])}')
                            cat_icon = objs[main_cat][super_cat][cat][0].icon
                            if total < 200:
                                home.write(f'{md.list_link(md.up(cat_link), md.urlf(main_cat) + "#" + md.urlf(cat_link), cat_icon)}\n')
                            else:
                                home.write(f'{md.list_link(md.up(cat_link), md.urlf(cat_link), cat_icon)}\n')
            home.write(f'\n</td>')
    """

def compile():
    pages = load.os.path.join(config.ROOT_TARGET, 'pages')
    paths = [r[0] for r in list(load.os.walk(config.ROOT_TARGET))]
    for path in paths:
        mds = [load.os.path.join(path, f) for f in load.os.listdir(path) if f[-3:] == '.md']
        for f in mds:
            # shutil.copy(f, pages + f.replace(path, ''))
            pass

# compile() MOVES FILES!!!
generate()
