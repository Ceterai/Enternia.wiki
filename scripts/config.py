def link(name: str, url: str, img: str, w: int = 16, h: int = 16):
    return f'<img src="{img}" width="{w}" height="{h}"/> [{name}]({url})'
def lnk(name: str, img: str, w: int = 16, h: int = 16):
    source = 'https://starbounder.org/'
    return f'<img src="{img}" width="{w}" height="{h}"/> [{name}]({source}{name.replace(" ", "_")})'
# <img src="([^\s]*)" width="([^\s]*)" height="([^\s]*)"\/> \[(.*)\]\(([^\s]*)\)'
# {link("$4", "$5", "$1", $2, $3)}'

MOD_NAME = 'My Enternia'

CATEGORIES = {
    'items': {
        'generic items': {
            'craftingMaterial': 'crafting material',
            'cookingIngredient': 'cooking ingredient',
        },
        'enhancement items': {
            'eppAugment': 'EPP augment',
            'petCollar': 'pet collar',
        },
        'consumable items': {
            'food': 'food item',
            'medicine': 'medicine item',
            'preparedFood': 'prepared food item',
            'drink': 'drink',
        },
        'throwable items': {
            'throwableItem': 'throwable item',
            'monsterspawner': 'monster spawner',
        },
        'loot items': {
            'mysteriousReward': 'reward item',
            'lootcrate': 'loot crate item',
            'gsrpod': 'special loot pod',
            'set': 'equipment set',
        },
        'active items': {
            'shield': 'shield',

            'uniqueWeapon': 'unique weapon',
            'shotgun': 'shotgun',
            'rocketLauncher': 'rocket launcher',
            'grenadeLauncher': 'grenade launcher',
            'sniperRifle': 'sniper rifle',
            'machinePistol': 'machine pistol',
            'assaultRifle': 'assault rifle',
            'pistol': 'pistol',
            'chakram' : 'chakram',
            'boomerang' : 'boomerang',
            'toy' : 'toy',
            'tool' : 'tool',

            'spear': 'spear',
            'broadsword': 'broadsword',
            'axe': 'axe',
            'whip': 'whip',
        },
        'clothing': {
            'chestarmour': 'chest armor',
            'headarmour': 'head armor',
            'legarmour': 'leg armor',
            'chestwear': 'chestwear',
            'headwear': 'headwear',
            'legwear': 'legwear',
            'backwear': 'backwear',
            'enviroProtectionPack': 'EPP',
        },
        'codexes': {
            'codex': 'codex item',
        },
    },
    'objects': {
        'object list': {
            'breakable': 'breakable',
            'trap': 'trap',
            'seed': 'farmable',
            'other': 'other',
            'storage': 'storage object',
            'fridgeStorage': 'fridge',
            'decorative': 'decorative object',
            'furniture': 'furniture object',
            'door': 'door',
            'wire': 'wired object',
            'light': 'light',
            'crafting': 'crafting object',
            'teleporter': 'teleporter',
            'teleportMarker': 'teleportation marker',
            'actionFigure': 'action figure',
        },
    },
    'status-effects': {
        'status effect list': {
            'statuseffect': 'status effect',
        },
    },
    'monsters': {
        'monster list': {
            'organicmonster': 'organic monster',
            'roboticmonster': 'robotic monster',
        },
    },
    'biomes': {
        'biome list': {
            'planetarybiome': 'planetary biome',
            'minibiome': 'minibiome',
            'cavebiome': 'cave minibiome',
        },
    },
}
flat_cats: dict[str, str] = {}
for m in CATEGORIES:
    for s in CATEGORIES[m]:
        flat_cats.update(CATEGORIES[m][s])

PATHS = [
    'stats',
    'objects',
    'items',
    'codex',
    'biomes',
    'monsters',
]

LOOT_PATHS = [
    'treasure',
]

RECIPE_PATHS = [
    'recipes',
]

RECIPE_SOURCES = {
    '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/objects/alta/crafting/constructor/icon1.png) [[ Alta Constructor|Alta-Constructor ]]': [
        'alta_constructor1', 'alta_constructor2', 'alta_constructor3', 'alta_constructor4', 'alta_constructor5', 'alta_constructor6',
    ],
    '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/objects/alta/crafting/crafting_station/icon1.png) [[ Alta Crafting Station|Alta-Crafting-Station ]]': [
        'alta_tier1', 'alta_tier2', 'alta_tier3', 'alta_tier4', 'alta_tier5', 'alta_tier6',
    ],
    '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/objects/alta/crafting/datacenter/icon.png) [[ Alta Datacenter|Alta-Datacenter ]]': [
        'alta_codex',
    ],
    '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/objects/alta/crafting/deprecation_station/icon.png) [[ Deprecation Station|Deprecation-Station ]]': [
        'ct_deprecation_station',
    ],
    '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/objects/alta/crafting/upgrade_station/icon1.png) [[ Alta Upgrade Station|Alta-Upgrade-Station ]]': [
        'ct_alta_upg1', 'ct_alta_upg2',
    ],
    f'{link("Cooking Stations", "https://starbounder.org/Cooking#Meal_Prep_Stations", "https://starbounder.org/mediawiki/images/b/b2/Chic_Cooking_Table.png", 12, 8)}': [
        'craftingfood',
    ],
    f'{link("Inventor`s Table", "https://starbounder.org/Inventor%27s_Table", "https://starbounder.org/mediawiki/images/3/3f/Inventor%27s_Table.png", 12, 14)}': [
        'inventorstable',
    ],
    f'{link("Refinery", "https://starbounder.org/Refinery", "https://starbounder.org/mediawiki/images/2/2a/Refinery.gif", 12, 12)}': [
        'refinery',
    ],
}

ROOT_SOURCE = 'D://Apps/Steam/steamapps/common/Starbound/mods/Enternia'
ROOT_TARGET = 'D://Dev/Enternia.wiki'
ROOT_REPO = 'https://raw.githubusercontent.com/Ceterai/Enternia/main'

WIKI_LINKS = {
    'prisiliteore': link("Prism Shard", "https://starbounder.org/Prism_Shard", "https://starbounder.org/mediawiki/images/c/c0/Prism_Shard.png", 10, 10),
    'crystal': link("Crystal", "https://starbounder.org/Crystal", "https://starbounder.org/mediawiki/images/3/31/Crystal.png", 12, 16),
    'diamond': link("Diamond", "https://starbounder.org/Diamond", "https://starbounder.org/mediawiki/images/e/ea/Diamond.png", 16, 16),
    'tungstenore': link('Tungsten Ore', 'https://starbounder.org/Tungsten_Ore', 'https://starbounder.org/mediawiki/images/6/6f/Tungsten_Ore.png', 10, 9),
    'titaniumore': link("Titanium", "https://starbounder.org/Titanium_Ore", "https://starbounder.org/mediawiki/images/3/34/Titanium_Ore.png", 16, 16),
    'durasteelore': link("Durasteel", "https://starbounder.org/Durasteel_Ore", "https://starbounder.org/mediawiki/images/d/d5/Durasteel_Ore.png", 16, 16),
    'aegisaltore': link("Aegisalt", "https://starbounder.org/Aegisalt_Ore", "https://starbounder.org/mediawiki/images/7/78/Aegisalt_Ore.png", 16, 16),
    'feroziumore': link("Ferozium", "https://starbounder.org/Ferozium_Ore", "https://starbounder.org/mediawiki/images/b/b8/Ferozium_Ore.png", 16, 16),
    'violiumore': link("Violium", "https://starbounder.org/Violium_Ore", "https://starbounder.org/mediawiki/images/3/3a/Violium_Ore.png", 16, 16),

    'titaniumbar': link("Titanium Bar", "https://starbounder.org/Titanium_Bar", "https://starbounder.org/mediawiki/images/9/94/Titanium_Bar.png", 14, 13),
    'durasteelbar': link("Durasteel Bar", "https://starbounder.org/Durasteel_Bar", "https://starbounder.org/mediawiki/images/0/09/Durasteel_Bar.png", 14, 13),
    'logblock': link('Wooden Log', 'https://starbounder.org/Wooden_Log', 'https://starbounder.org/mediawiki/images/d/d8/Wooden_Log.png', 16, 9),
    'plantfibre': link('Plant Fibre', 'https://starbounder.org/Plant_Fibre', 'https://starbounder.org/mediawiki/images/4/4f/Plant_Fibre.png', 14, 15),
    'greenslime': link('Slime Blob', 'https://starbounder.org/Slime_Blob', 'https://starbounder.org/mediawiki/images/d/dc/Slime_Blob.png', 10, 14),
    'volatilepowder': link('Volatile Powder', 'https://starbounder.org/Volatile_Powder', 'https://starbounder.org/mediawiki/images/b/b4/Volatile_Powder.png', 15, 12),

    'liquidwater': link("Water", "https://starbounder.org/Water", "https://starbounder.org/mediawiki/images/9/9d/Water.png", 16, 16),
    'liquidpoison': link("Poison", "https://starbounder.org/Poison", "https://starbounder.org/mediawiki/images/0/05/Poison.png", 16, 16),
    'liquidfuel': link("Liquid Erchius Fuel", "https://starbounder.org/Liquid_Erchius_Fuel", "https://starbounder.org/mediawiki/images/5/55/Liquid_Erchius_Fuel.png", 10, 14),
    
    'crystalplant': link("Crystal Plant", "https://starbounder.org/Crystal_Plant", "https://starbounder.org/mediawiki/images/f/f2/Crystal_Plant.png", 13, 12),
    'crystalplantseed': link("Crystal Plant Seed", "https://starbounder.org/Crystal_Plant_Seed", "https://starbounder.org/mediawiki/images/0/01/Crystal_Plant_Crop.png", 15, 14),
    'crystalChestTreasure': link("Crystal Chest Treasure", "https://starbounder.org/Crystal_Chest", "https://starbounder.org/mediawiki/images/d/de/Crystal_Chest.png", 12, 10.5),
    'geode': link("Geode", "https://starbounder.org/Geode", "https://starbounder.org/mediawiki/images/4/43/Geode.png", 12, 11),
    'crystalbackpackback': link("Crystal Backpack", "https://starbounder.org/Crystal_Backpack", "https://starbounder.org/mediawiki/images/9/93/Crystal_Backpack_Icon.png", 16, 16),

    'largecooler1': link('Large Cooler', 'https://starbounder.org/Large_Cooler', 'https://starbounder.org/mediawiki/images/1/10/Large_Cooler.png', 12, 6),
    'tier3chair': link('Titanium Chair', 'https://starbounder.org/Titanium_Chair', 'https://starbounder.org/mediawiki/images/9/9e/Titanium_Chair.png', 9, 8),
    'tier3door': link('Titanium Door', 'https://starbounder.org/Titanium_Door', 'https://starbounder.org/mediawiki/images/1/1c/Titanium_Door.png', 5, 10),
    'tier3switch': link('Titanium Console', 'https://starbounder.org/Titanium_Console', 'https://starbounder.org/mediawiki/images/4/47/Titanium_Console.gif', 8.5, 6),
    'tier3table': link('Titanium Table', 'https://starbounder.org/Titanium_Table', 'https://starbounder.org/mediawiki/images/2/22/Titanium_Table.png', 15, 6),
    'tier3bed': link('Titanium Bed', 'https://starbounder.org/Titanium_Bed', 'https://starbounder.org/mediawiki/images/3/3f/Titanium_Bed.png', 18, 5.25),
    'prismlamp1': link('Prism Magenta Lamp', 'https://starbounder.org/Prism_Magenta_Lamp', 'https://starbounder.org/mediawiki/images/3/3e/Prism_Magenta_Lamp.png', 6, 10.5),
    'prismlamp2': link('Prism Emerald Lamp', 'https://starbounder.org/Prism_Emerald_Lamp', 'https://starbounder.org/mediawiki/images/0/07/Prism_Emerald_Lamp.png', 6, 8),
    'prismlamp3': link('Prism Cyan Lamp', 'https://starbounder.org/Prism_Cyan_Lamp', 'https://starbounder.org/mediawiki/images/9/93/Prism_Cyan_Lamp.png', 6, 10.5),

    'podchest': link('Pod Chest', 'https://starbounder.org/Pod_Chest', 'https://starbounder.org/mediawiki/images/0/00/Pod_Chest.png', 8.75, 5),
    'apextablelamp': link('Green Lamp Pod', 'https://starbounder.org/Green_Lamp_Pod', 'https://starbounder.org/mediawiki/images/f/fd/Green_Lamp_Pod.png', 8, 8),
    'futurelight': link('Cheap Light', 'https://starbounder.org/Cheap_Light', 'https://starbounder.org/mediawiki/images/c/cf/Cheap_Light.png', 6, 9),
    'electricdoor': link('Electrical Barrier', 'https://starbounder.org/Electrical_Barrier', 'https://starbounder.org/mediawiki/images/d/d3/Electrical_Barrier.gif', 3, 15),
    'outpoststandingdesk': link('Standing Desk', 'https://starbounder.org/Standing_Desk', 'https://starbounder.org/mediawiki/images/e/e4/Standing_Desk.png', 6, 6),
    'outposttable': link('Basic Metal Table', 'https://starbounder.org/Basic_Metal_Table', 'https://starbounder.org/mediawiki/images/9/9e/Basic_Metal_Table.png', 17.25, 6),
    'bluelight': link('Blue Light', 'https://starbounder.org/Blue_Light', 'https://starbounder.org/mediawiki/images/f/f9/Blue_Light.png', 6, 0.75),

    'hivebed': link('Hive Bed', 'https://starbounder.org/Hive_Bed', 'https://starbounder.org/mediawiki/images/3/35/Hive_Bed.png', 18.5, 5.5),
    'hivechair': link('Hive Chair', 'https://starbounder.org/Hive_Chair', 'https://starbounder.org/mediawiki/images/2/2d/Hive_Chair.png', 11.25, 7.5),
    'hivedoor': link('Hive Door', 'https://starbounder.org/Hive_Door', 'https://starbounder.org/mediawiki/images/f/f0/Hive_Door.png', 4.5, 15),
    'hivelamp': link('Hive Lamp', 'https://starbounder.org/Hive_Lamp', 'https://starbounder.org/mediawiki/images/e/e0/Hive_Lamp.png', 5.25, 10.5),
    'hivetable': link('Hive Table', 'https://starbounder.org/Hive_Table', 'https://starbounder.org/mediawiki/images/1/14/Hive_Table.png', 15, 6),
    'crystallamp': link('Crystal Lamp', 'https://starbounder.org/Crystal_Lamp', 'https://starbounder.org/mediawiki/images/0/0b/Crystal_Lamp.png', 6, 9),

    'bluedye': link('Blue Dye', 'https://starbounder.org/Blue_Dye', 'https://starbounder.org/mediawiki/images/c/c9/Blue_Dye.png', 8, 12),
    'greendye': link('Green Dye', 'https://starbounder.org/Green_Dye', 'https://starbounder.org/mediawiki/images/b/be/Green_Dye.png', 8, 12),
    'purpledye': link('Purple Dye', 'https://starbounder.org/Purple_Dye', 'https://starbounder.org/mediawiki/images/9/99/Purple_Dye.png', 8, 12),
    'reddye': link('Red Dye', 'https://starbounder.org/Red_Dye', 'https://starbounder.org/mediawiki/images/c/c1/Red_Dye.png', 8, 12),
    'whitedye': link('White Dye', 'https://starbounder.org/White_Dye', 'https://starbounder.org/mediawiki/images/9/91/White_Dye.png', 8, 12),

    'money': link('Pixel', 'https://starbounder.org/Pixel', 'https://starbounder.org/mediawiki/images/2/21/Pixel.png', 12, 16),

    'syringe': link('Medical Syringe', 'https://starbounder.org/Medical_Syringe', 'https://starbounder.org/mediawiki/images/0/00/Medical_Syringe.png', 7, 15),
    'greenstim': link('Green Stim Pack', 'https://starbounder.org/Green_Stim_Pack', 'https://starbounder.org/mediawiki/images/0/04/Green_stim_pack.png', 7, 14),
    'bluestim': link('Blue Stim Pack', 'https://starbounder.org/Blue_Stim_Pack', 'https://starbounder.org/mediawiki/images/3/3a/Blue-Stim-Pack.png', 7, 14),

    'energyjavelin': link('Energy Javelin', 'https://starbounder.org/Energy_Javelin', 'https://starbounder.org/mediawiki/images/9/92/Energy_Javelin.png', 27, 3),
    'javelin': link('Javelin', 'https://starbounder.org/Javelin', 'https://starbounder.org/mediawiki/images/1/1d/Javelin.png', 27, 3),
    'throwingspear': link('Iron Hunting Spear', 'https://starbounder.org/Iron_Hunting_Spear', 'https://starbounder.org/mediawiki/images/1/19/Iron_Hunting_Spear.png', 16, 5),
    'throwingblock': link('Throwing Block', 'https://starbounder.org/Throwing_Block', 'https://starbounder.org/mediawiki/images/d/d3/Throwing_Block.png', 10, 10),

    'cloudblock': link("Cloud", "https://starbounder.org/Cloud", "https://starbounder.org/mediawiki/images/d/d2/Cloud.png", 16, 16),
    'obsidian': link("Obsidian", "https://starbounder.org/Obsidian", "https://starbounder.org/mediawiki/images/2/23/Obsidian.png", 10, 10),

    'biosample': link("Bio Sample", "https://starbounder.org/Bio_Sample", "https://starbounder.org/mediawiki/images/4/40/Bio_Sample.png", 12, 9),
    'toxicwaste': link("Toxic Waste", "https://starbounder.org/Toxic_Waste", "https://starbounder.org/mediawiki/images/9/94/Toxic_Waste.png", 12, 13),
    'luminousCaveChestTreasure': link("Luminous Cave Chest Treasure", "https://starbounder.org/Treasure/Biome/Underground#Underground_Luminous_Chest_Treasure", "https://starbounder.org/mediawiki/images/e/e9/Glow_Chest.png", 12, 10.5),
    'glowfibre': link("Glow Fibre", "https://starbounder.org/Glow_Fibre", "https://starbounder.org/mediawiki/images/f/f8/Glow_Fibre.png", 15, 14),

    'silk': link("Silk", "https://starbounder.org/Silk", "https://starbounder.org/mediawiki/images/8/83/Silk.png", 14, 14),
    'milk': link("Milk", "https://starbounder.org/Milk", "https://starbounder.org/mediawiki/images/9/92/Milk.png", 8, 15),
    'nanowrap': link("Nanowrap Bandage", "https://starbounder.org/Nanowrap_Bandage", "https://starbounder.org/mediawiki/images/7/7c/Nanowrap_Bandage.png", 16, 10),
    'alienwoodsap': link("Alien Wood Sap", "https://starbounder.org/Alien_Wood_Sap", "https://starbounder.org/mediawiki/images/9/95/Alien_Wood_Sap.png", 10, 14),

    'cryonicextract': link("Cryonic Extract", "https://starbounder.org/Cryonic_Extract", "https://starbounder.org/mediawiki/images/d/d0/Cryonic_Extract.png", 8, 16),
    'venomsample': link("Venom Sample", "https://starbounder.org/Venom_Sample", "https://starbounder.org/mediawiki/images/3/3d/Venom_Sample.png", 12, 13),
    'phasematter': link("Phase Matter", "https://starbounder.org/Phase_Matter", "https://starbounder.org/mediawiki/images/5/51/Phase_Matter.png", 13, 13),
    'livingroot': link("Living Root", "https://starbounder.org/Living_Root", "https://starbounder.org/mediawiki/images/c/c8/Living_Root.png", 14, 13),
    'staticcell': link("Static Cell", "https://starbounder.org/Static_Cell", "https://starbounder.org/mediawiki/images/6/6a/Static_Cell.png", 9, 14),
    'hardenedcarapace': link("Hardened Carapace", "https://starbounder.org/Hardened_Carapace", "https://starbounder.org/mediawiki/images/f/f2/Hardened_Carapace.png", 14, 10),
    'scorchedcore': link("Scorched Core", "https://starbounder.org/Scorched_Core", "https://starbounder.org/mediawiki/images/b/b1/Scorched_Core.png", 12, 11),

    'moondust': link("Moondust", "https://starbounder.org/Moondust", "https://starbounder.org/mediawiki/images/f/fc/Moondust.png", 10, 10),
    'moonrock': link("Moonrock", "https://starbounder.org/Moonrock", "https://starbounder.org/mediawiki/images/b/b8/Moonrock.png", 10, 10),
    'moonstone': link("Moonstone", "https://starbounder.org/Moonstone", "https://starbounder.org/mediawiki/images/b/b6/Moonstone.png", 10, 10),

    'platinumdrill': link('Platinum Drill', 'https://starbounder.org/Platinum_Drill', 'https://starbounder.org/mediawiki/images/6/67/Platinum_Drill.png', 24, 11.25),
    'spaceorgan': link('Space Synth', 'https://starbounder.org/Space_Synth', 'https://starbounder.org/mediawiki/images/5/5c/Space_Synth.png', 18, 15),
    'squarewave': link('Square Wave', 'https://starbounder.org/Square_Wave', 'https://starbounder.org/mediawiki/images/1/1b/Square_Wave.png', 18, 15),

    'manipulatormodule': link('Manipulator Module', 'https://starbounder.org/Manipulator_Module', 'https://starbounder.org/mediawiki/images/6/68/Manipulator_Module.png', 10, 16),
    'techcard': link('Tech Card', 'https://starbounder.org/Tech_Card', 'https://starbounder.org/mediawiki/images/6/6f/Tech_Card.png', 14, 10),
    'upgrademodule': link('Upgrade Module', 'https://starbounder.org/Upgrade_Module', 'https://starbounder.org/mediawiki/images/2/2e/Upgrade_Module.png', 16, 15),

    'weapon': link('Weapon Treasure', 'https://starbounder.org/Treasure#Weapon', 'https://starbounder.org/mediawiki/images/2/20/Weapon_Chest.png', 18, 10.5),
    'costume': link('Costume Treasure', 'https://starbounder.org/Treasure#Costume', 'https://starbounder.org/mediawiki/images/9/93/Crystal_Backpack_Icon.png', 16, 16),
    'tool': link('Instrument Treasure', 'https://starbounder.org/Tool_(treasure)', 'https://starbounder.org/mediawiki/images/6/67/Platinum_Drill.png', 24, 11.25),

}

RARITIES = {
    'Common': 'a common',
    'Uncommon': 'an uncommon',
    'Rare': 'a rare',
    'Legendary': 'a legendary',
}

ELEMENTS = {
    'physical': '[physical](https://starbounder.org/Damage)',
    'electric': f'{link("electric", "https://starbounder.org/Weapons#Elemental_Damage", "https://starbounder.org/mediawiki/images/1/15/Electric_%28Attack%29.png", 16, 16)}',
    'fire': f'{link("fire", "https://starbounder.org/Weapons#Elemental_Damage", "https://starbounder.org/mediawiki/images/8/82/Fire_%28Attack%29.png", 16, 16)}',
    'ice': f'{link("ice", "https://starbounder.org/Weapons#Elemental_Damage", "https://starbounder.org/mediawiki/images/3/35/Frost_%28Attack%29.png", 16, 16)}',
    'poison': f'{link("poison", "https://starbounder.org/Weapons#Elemental_Damage", "https://starbounder.org/mediawiki/images/d/dd/Poison_%28Attack%29.png", 16, 16)}',
    'water': '[water](https://starbounder.org/Weapons#Elemental_Damage)',
    'impulse': '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/damage/ct_impulse.png) [impulse](Ceternia#Damage)',
    'plasma': '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/damage/ct_plasma.png) [plasma](Alternia#Damage)',
    'ionic': '![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/damage/ct_ionic.png) [ionic](Enternia#Damage)',
}

RACES = {
    'alta': 'Alta',
    'apex': 'https://starbounder.org/Apex',
    'avian': 'https://starbounder.org/Avian',
    'floran': 'https://starbounder.org/Floran',
    'glitch': 'https://starbounder.org/Glitch',
    'human': 'https://starbounder.org/Human',
    'hylotl': 'https://starbounder.org/Hylotl',
    'novakid': 'https://starbounder.org/Novakid',
    'generic': 'https://starbounder.org/Perfectly_Generic_Item',
    'ancient': 'https://starbounder.org/Ancient',
    'agaran': 'https://starbounder.org/Agaran',
    'alpaca': 'https://starbounder.org/Alpaca',
    'deadbeat': 'https://starbounder.org/Deadbeat',
    'fenerox': 'https://starbounder.org/Fenerox',
    'frogg': 'https://starbounder.org/Frogg',
    'penguin': 'https://starbounder.org/Penguin',
    'shadow': 'https://starbounder.org/Shadow',
}
