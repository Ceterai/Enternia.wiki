import config
import load
import wiki
import db


class RecipeLib:

    def __init__(self):
        self.recipes = load.get_objects_flat(load.get_paths(config.RECIPE_PATHS))

    def find_recipes_of_obj(self, obj_uid: str):
        result = []
        for recipe in self.recipes:
            output_uid = self.get_output_uid(recipe)
            if obj_uid == output_uid:
                if self.get_crafting_tables(recipe) != ['none']:
                    result.append(recipe)
        return result

    def find_recipes_that_use_obj(self, obj_uid: str):
        result = []
        for recipe in self.recipes:
            input_objs: list[dict] = recipe.get('input', [])
            for input_obj in input_objs:
                item_uid: str = input_obj.get('item')
                if obj_uid == item_uid:
                    append = True
                    for old in result:
                        if self.get_output_uid(old) == self.get_output_uid(recipe):
                            append = False
                    if append:
                        result.append(recipe)
        return result

    def get_crafting_tables(self, recipe: dict):
        tags = recipe.get('groups', [])
        sources = []
        for source in db.RECIPE_SOURCES:
            for tag in tags:
                if tag in db.RECIPE_SOURCES[source]:
                    sources.append(source)
                    break
        return sources or ['Other Crafting Tables']

    def get_duration(self, recipe: dict) -> float:
        return recipe.get('duration', 0.0)

    def get_output_amount(self, recipe: dict):
        return self.get_amount(recipe.get('output', {}))

    def get_output_uid(self, recipe: dict) -> str:
        return recipe.get('output', {}).get('item', '')

    def get_inputs(self, recipe: dict) -> list[dict]:
        return recipe.get('input', [])

    def get_amount(self, input: dict) -> int:
        return input.get('count', 1)



class LootLib:

    def __init__(self):
        self.patches = load.get_objects_flat(load.get_paths(config.LOOT_PATHS))
        self.tables = self.get_all_tables()

    def find_loot_of_obj(self, loot_uids: dict[str, str]):
        result = {}
        for name in loot_uids:
            for table in self.tables:
                if loot_uids[name] == table:
                    result[name] = self.tables[table]
        return result

    def find_obj_loot_of_obj(self, obj: dict):
        result = {}
        for i, option in enumerate(obj.get('breakDropOptions', []) + obj.get('smashDropOptions', [])):
            result.update({f'drop option {i + 1}': [[0, {'pool': [{'weight':1.0,'item':item} for item in option], 'poolRounds':[[1.0, 1]]}]]})
        for i, option in enumerate(obj.get('dropConfig', {}).get('drops', [])):
            result.update({f'drop option {i + 1}': [[0, {'pool': [{'weight':1.0,'item':[item.get('item'), item.get('count', 1)]} for item in option], 'poolRounds':[[1.0, 1]]}]]})
        return result

    def find_loot_that_drops_obj(self, obj_uid: str) -> list[str]:
        result = []
        for table in self.tables:
            for loot_selection in self.tables[table]:
                if type(loot_selection) == list and len(loot_selection) == 2:
                    source_uid = None
                    for f in self.get_all_items(self.get_loot_values(loot_selection)):
                        if obj_uid == self.get_item_uid(f):
                            source_uid = table
                            break
                    if source_uid:
                        result.append(source_uid)
                        break
        return result

    def find_objs_that_drop_obj(self, obj_uid: str, obj_lib: list) -> list[str]:
        result = []
        for obj in obj_lib:
            for option in (obj.obj.get('breakDropOptions', []) + obj.obj.get('smashDropOptions', []) + obj.obj.get('dropConfig', {}).get('drops', [])):
                item_uid = None
                for item in option:
                    item = item[0] if type(item) == list else (item.get('item') if type(item) == dict else item)
                    if obj_uid == item:
                        item_uid = item
                        break
                if item_uid:
                    result.append(obj.uid)
                    break
        return result

    def find_pool_uids_of_obj(self, loot_uids: list[str]):
        result = []
        for loot_uid in loot_uids:
            if loot_uid in self.tables:
                for loot_selection in self.tables[loot_uid]:
                    if type(loot_selection) == list and len(loot_selection) == 2:
                        for f in self.get_all_items(self.get_loot_values(loot_selection)):
                            if self.is_pool(f) and self.get_item_uid(f) in self.tables:
                                result.extend(self.find_pool_uids_of_obj([self.get_item_uid(f)]))
        return list(set(result + loot_uids))

    def get_uid(self, patch: dict):
        return patch.get('path', '')[1:]

    def get_loot_pools(self, patch: dict) -> list[dict]:
        return patch.get('value', [])

    def get_loot_values(self, loot: list) -> dict:
        return loot[1]

    def get_loot_level(self, loot: list) -> float:
        return loot[0]

    def get_all_tables(self):
        tables = {}
        for patch_list in self.patches:
            for patch in patch_list:
                tables.update({self.get_uid(patch): self.get_loot_pools(patch)})
        return tables

    def get_fill_items(self, loot: dict) -> list[dict]:
        return loot.get('fill', [])

    def get_pool_items(self, loot: dict) -> list[dict]:
        return loot.get('pool', [])

    def get_all_items(self, loot: dict) -> list[dict]:
        return self.get_fill_items(loot) + self.get_pool_items(loot)

    def get_item_uid(self, loot_item: dict) -> str:
        item_uid: str = loot_item.get('item') or loot_item.get('pool')
        return item_uid[0] if type(item_uid) == list else item_uid

    def get_item_amount(self, loot_item: dict) -> int:
        item_uid: str = loot_item.get('item') or loot_item.get('pool')
        return item_uid[1] if type(item_uid) == list else 1

    def is_pool(self, loot_item: dict) -> list[dict]:
        return bool(loot_item.get('pool'))


class Library:

    def __init__(self, obj_lib: list[wiki.Page], names: dict[list] = {}):
        self.bps = RecipeLib()
        self.loot = LootLib()
        self.names = {}
        self.uids = {}
        self.tags = {}
        self.wids = {}
        for obj in obj_lib:
            self.names.update(obj.aliases)
            self.uids.update({obj.uid: (obj.name_wiki, obj.icon, obj.name)})
            self.wids.update({obj.wid: (obj.name_wiki, obj.icon, obj.name)})
            for tag in obj.tags:
                self.tags[tag] = self.tags[tag] + 1 if self.tags.get(tag) else 1
        self.names.update(names)
        self.tags = dict(sorted(self.tags.items()))
        self.names = dict(sorted(self.names.items()))
        self.uids = dict(sorted(self.uids.items()))
        self.wids = dict(sorted(self.wids.items()))
        self.full = {**self.names, **self.uids}
        self.obj = obj_lib.copy()
        self.obj.reverse()
        self.radios = load.RadioLib().tables
        # [print(l, names[l]) for l in names]
        # [print(l, self.tags[l]) for l in self.tags]


def find_objs(uid: str, obj_lib: list[wiki.Page], loot_lib: LootLib=None, is_pool=False, first=False):
    objs = []
    for obj in obj_lib:
        if (not is_pool and obj.uid == uid) or (is_pool and uid in loot_lib.find_pool_uids_of_obj(list(obj.loot_uids.values()))):
            objs.append(obj)
            if first:
                break
    return sort(unique(objs))

def find_obj(uid, obj_lib: list[wiki.Page], loot_lib: LootLib=None, is_pool=False):
    objs = find_objs(uid, obj_lib, loot_lib, is_pool=is_pool, first=True)
    return objs[0] if objs else None

def unique(objs: list[wiki.Page]):
    seen = set()
    seen_add = seen.add
    return [x for x in objs if not (x in seen or seen_add(x))]

def sort(objs: list[wiki.Page]):
    return sorted(objs, key=lambda x: x.name_wiki)
