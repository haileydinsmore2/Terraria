RES = (1280, 720)
FPS = 60

TILE_SIZE = 16
MAP_SIZE = (1024, 256)

BIOMES = { 
    'highlands': {
        'height map': {'scale': 325, 'octaves': 5, 'persistence': 1.6, 'lacunarity': 2.1},
        'cave map': {'scale': 30.0, 'octaves': 5, 'persistence': 2.0, 'lacunarity': 2.3, 'threshold': 0.4},
        'elevation': {'top': 0, 'bottom': 70}, 
        'tile probs': {'stone': 40, 'dirt': 20, 'coal': 15, 'iron': 13, 'copper': 10},
        'liquid probs': {'water': 3, 'lava': 5},
    }, 

    'desert': {
        'height map': {'scale': 425, 'octaves': 4, 'persistence': 0.9, 'lacunarity': 1.4},
        'cave map': {'scale': 60.0, 'octaves': 3, 'persistence': 0.7, 'lacunarity': 0.9, 'threshold': 0.6},
        'elevation': {'top': 50, 'bottom': 90},
        'tile probs': {'sand': 40, 'sandstone': 20, 'clay': 3, 'dirt': 10, 'copper': 12, 'iron': 8},
        'liquid probs': {'oil': 7, 'lava': 5},
    },

    'forest': {
        'height map': {'scale': 400, 'octaves': 3, 'persistence': 1.2, 'lacunarity': 2.0},
        'cave map': {'scale': 30.0, 'octaves': 4, 'persistence': 1.6, 'lacunarity': 1.3, 'threshold': 0.55},
        'elevation': {'top': 70, 'bottom': 110},
        'tile probs': {'dirt': 35, 'stone': 25, 'clay': 7, 'coal': 9, 'iron': 11, 'copper': 8},
        'liquid probs': {'water': 7, 'lava': 2},
        'tree probs': 30,
        'lake prob': 35
    },

    'taiga': {
        'height map': {'scale': 375, 'octaves': 4, 'persistence': 1.3, 'lacunarity': 1.6},
        'cave map': {'scale': 40.0, 'octaves': 4, 'persistence': 1.6, 'lacunarity': 1.9, 'threshold': 0.4},
        'elevation': {'top': 35, 'bottom': 90},
        'tile probs': {'stone': 35, 'dirt': 25, 'clay': 4, 'ice': 15, 'coal': 13, 'iron': 8},
        'liquid probs': {'water': 5},
        'tree probs': 20,
        'lake prob': 25
    },

    'tundra': {
        'height map': {'scale': 450, 'octaves': 3, 'persistence': 1.2, 'lacunarity': 1.5},
        'cave map': {'scale': 70.0, 'octaves': 2, 'persistence': 0.6, 'lacunarity': 1.8, 'threshold': 0.35},
        'elevation': {'top': 90, 'bottom': 125},
        'tile probs': {'ice': 30, 'stone': 25, 'dirt': 15, 'coal': 11, 'copper': 6, 'iron': 11},
        'liquid probs': {'water': 5, 'oil': 7}
    }, 
}
BIOME_WIDTH = MAP_SIZE[0] // (len(BIOMES) - 1) # -1 since the underworld spans the entire map
TREE_BIOMES = {'forest', 'taiga'}

TILES = {
    'dirt': {'hardness': 100, 'rgb': (93, 64, 55)},
    'ice': {'hardness': 200, 'rgb': (179, 229, 252)},
    'sand': {'hardness': 100, 'rgb': (255, 224, 178)},
    'clay': {'hardness': 150, 'rgb': (255, 138, 101)},
    'stone': {'hardness': 300, 'rgb': (117, 117, 117)},
    'coal': {'hardness': 450, 'rgb': (66, 66, 66)},
    'sandstone': {'hardness': 500, 'rgb': (255, 112, 67)},
    'silver': {'ore': True, 'hardness': 500, 'rgb': (224, 224, 224)},
    'copper': {'ore': True, 'hardness': 550, 'rgb': (245, 127, 23)},
    'gold': {'ore': True, 'hardness': 600, 'rgb': (251, 192, 45)},
    'iron': {'ore': True, 'hardness': 750, 'rgb': (251, 233, 231)},
    'obsidian': {'hardness': 1000, 'rgb': (32, 23, 43)},
}
TILE_REACH_RADIUS = 5
RAMPS = tuple(f'{material} ramp {dir}' for material in ('dirt', 'sand', 'stone', 'ice') for dir in ('right', 'left'))

LIQUIDS = {'water', 'lava', 'honey'}

GRAVITY = 150

Z_LAYERS = {'clouds': 0, 'bg': 1, 'main': 2, 'player': 3}

TOOLS = {
    'pickaxe': {
        'stone': {'recipe': {'wood': 2, 'stone': 6}, 'strength': 15, 'craft stations': {'player', 'workbench', 'anvil'}},
        'iron': {'recipe': {'wood': 2, 'iron bar': 4}, 'strength': 50, 'craft stations': {'player', 'workbench', 'anvil'}},
        'copper': {'recipe': {'wood': 2, 'copper bar': 4}, 'strength': 30, 'craft stations': {'player', 'workbench', 'anvil'}},
        'silver': {'recipe': {'wood': 2, 'silver bar': 4}, 'strength': 40, 'craft stations': {'player', 'workbench', 'anvil'}},
        'gold': {'recipe': {'wood': 2, 'gold bar': 4}, 'strength': 35, 'craft stations': {'player', 'workbench', 'anvil'}},
    },
    'axe': {
        'stone': {'recipe': {'wood': 3, 'stone': 4}, 'strength': 10, 'craft stations': {'player', 'workbench', 'anvil'}},
        'iron': {'recipe': {'wood': 3, 'iron bar': 2}, 'strength': 25, 'craft stations': {'player', 'workbench', 'anvil'}},
        'copper': {'recipe': {'wood': 3, 'stone': 2}, 'strength': 10, 'craft stations': {'player', 'workbench', 'anvil'}},
    },
    'torch': {
        'wood': {'recipe': {'wood': 1}, 'craft stations': {'player', 'workbench'}}
    },
}

DECOR = {
    'walls': {'materials': ['wood', 'stone', 'iron', 'copper', 'silver', 'gold']},
    'doors': {'materials': ['wood', 'glass', 'stone', 'iron']},
    'tables': {'materials': ['wood', 'glass', 'sandstone', 'ice']},
    'chairs': {'materials': ['wood', 'glass', 'ice']},
}

PLACEABLE_ITEMS = {
    *TILES, 'wood torch'
}