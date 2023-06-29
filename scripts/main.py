import config
import load
import resources
import md
from items import WikiObject

import shutil







# INFRASTRUCTURE

def gen_pages_raw(path: str) -> list[WikiObject]:
    return [WikiObject(fp) for fp in load.get_files(path) if fp[-6:] != '.patch']


def generate():
    loot_lib = resources.LootLib()
    recipe_lib = resources.RecipeLib()
    obj_lib: list[WikiObject] = []
    for path in load.get_paths(config.PATHS):
        obj_lib.extend(gen_pages_raw(path))

    objs: dict[str, dict[str, dict[str, list[WikiObject]]]] = {}
    for main_cat in config.CATEGORIES:
        path = load.os.path.join(config.ROOT_TARGET, main_cat)
        if not load.os.path.exists(path):
            load.os.makedirs(path)
        objs[main_cat] = objs.get(main_cat, {})
        for super_cat in config.CATEGORIES[main_cat]:
            objs[main_cat][super_cat] = objs[main_cat].get(super_cat, {})
            for cat in config.CATEGORIES[main_cat][super_cat]:
                objs[main_cat][super_cat][cat] = [obj for obj in obj_lib if obj.cat == cat and obj.name]

    for main_cat in objs:
        total = sum([sum([len(objs[main_cat][super_cat][cat]) for cat in objs[main_cat][super_cat]]) for super_cat in objs[main_cat]])
        with load.open_page(main_cat, md.filename(main_cat)) as all_save:
            if len(objs[main_cat]) > 1:
                all_save.write(f'The mod adds a total of {total} {main_cat}.\n\n## Navigation\n\n')
                if total < 200:
                    for super_cat in objs[main_cat]:
                        super_cat_link = md.safe(super_cat)
                        all_save.write(f'{md.list_link(super_cat_link.title(), md.link(main_cat) + "#" + md.link(super_cat_link))}\n')
                        for cat in objs[main_cat][super_cat]:
                            cat_link = md.safe(f'{config.flat_cats[cat]}s')
                            all_save.write(f'  {md.list_link(cat_link.title(), md.link(main_cat) + "#" + md.link(cat_link))}\n')
                    for super_cat in objs[main_cat]:
                        cats_objs = objs[main_cat][super_cat]
                        sub_total = sum([len(cats_objs[cat]) for cat in cats_objs])
                        all_save.write(f'\n## {md.safe(super_cat).title()}\n\n')
                        all_save.write(f'There are {sub_total} entries in this category.\n')
                        for cat in cats_objs:
                            all_save.write(f'\n### {config.flat_cats[cat].title()}s\n\n')
                            all_save.write(f'The mod adds a total of {len(cats_objs[cat])} {config.flat_cats[cat]}s:\n\n')
                            for obj in cats_objs[cat]:
                                all_save.write(md.list_item(obj.link) + '\n')
                                all_save.writelines([f'  {link}' for link in obj.list_item_upgrades])
                                with load.open_page(main_cat, md.filename(obj.name_wiki)) as save:
                                    save.writelines(obj.get_body(loot_lib, obj_lib, recipe_lib, main_cat))
                else:
                    for super_cat in objs[main_cat]:
                        super_cat_link = md.safe(super_cat)
                        all_save.write(f'{md.list_link(super_cat_link.title(), md.link(super_cat_link))}\n')
                        for cat in objs[main_cat][super_cat]:
                            cat_link = md.safe(f'{config.flat_cats[cat]}s')
                            all_save.write(f'  {md.list_link(cat_link.title(), md.link(super_cat_link) + "#" + md.link(cat_link))} ({len(objs[main_cat][super_cat][cat])} {main_cat})\n')
                    for super_cat in objs[main_cat]:
                        cats_objs = objs[main_cat][super_cat]
                        sub_total = sum([len(cats_objs[cat]) for cat in cats_objs])
                        with load.open_page(main_cat, md.filename(super_cat)) as cat_save:
                            cat_save.write(f'> Main page: {md.build_item(main_cat)}\n\n')
                            cat_save.write(f'The mod adds a total of {sub_total} {super_cat}.\n')
                            for cat in cats_objs:
                                cat_save.write(f'\n## {config.flat_cats[cat].title()}s\n\n')
                                cat_save.write(f'The mod adds a total of {len(cats_objs[cat])} {config.flat_cats[cat]}s:\n\n')
                                for obj in cats_objs[cat]:
                                    cat_save.write(md.list_item(obj.link) + '\n')
                                    cat_save.writelines([f'  {link}' for link in obj.list_item_upgrades])
                                    with load.open_page(main_cat, md.filename(obj.name_wiki)) as save:
                                        save.writelines(obj.get_body(loot_lib, obj_lib, recipe_lib, main_cat))
            else:
                for super_cat in objs[main_cat]:
                    cats_objs = objs[main_cat][super_cat]
                    sub_total = sum([len(cats_objs[cat]) for cat in cats_objs])
                    if total < 200:
                        all_save.write(f'The mod adds a total of {total} {main_cat}.\n')
                        for cat in cats_objs:
                            all_save.write(f'\n## {config.flat_cats[cat].title()}s\n\n')
                            all_save.write(f'The mod adds a total of {len(cats_objs[cat])} {config.flat_cats[cat]}s:\n\n')
                            for obj in cats_objs[cat]:
                                all_save.write(md.list_item(obj.link) + '\n')
                                all_save.writelines([f'  {link}' for link in obj.list_item_upgrades])
                                with load.open_page(main_cat, md.filename(obj.name_wiki)) as save:
                                    save.writelines(obj.get_body(loot_lib, obj_lib, recipe_lib, main_cat))
                    else:
                        all_save.write(f'The mod adds a total of {total} {main_cat}.\n\n## Navigation\n\n')
                        for cat in cats_objs:
                            cat_link = md.safe(f'{config.flat_cats[cat]}s')
                            all_save.write(f'{md.list_link(cat_link.title(), md.link(cat_link))} ({len(cats_objs[cat])} {main_cat})\n')
                            with load.open_page(main_cat, md.filename(cat_link)) as cat_save:
                                cat_save.write(f'> Main page: {md.build_item(main_cat)}\n\n')
                                cat_save.write(f'The mod adds a total of {len(cats_objs[cat])} {cat_link}:\n\n')
                                for obj in cats_objs[cat]:
                                    cat_save.write(md.list_item(obj.link) + '\n')
                                    cat_save.writelines([f'  {link}' for link in obj.list_item_upgrades])
                                    with load.open_page(main_cat, md.filename(obj.name_wiki)) as save:
                                        save.writelines(obj.get_body(loot_lib, obj_lib, recipe_lib, main_cat))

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
