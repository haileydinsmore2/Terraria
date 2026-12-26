RES = (1280, 720)
FPS = 60

TILE_SIZE = 16
MAP_SIZE = (1280, 256)
BIOMES = { 
    'forest': {
        'terrain noise': {'scale': 100, 'octaves': 3, 'persistence': 1.2, 'lacunarity': 2.0},
        'cave noise': {'scale': 30.0, 'octaves': 4, 'persistence': 1.6, 'lacunarity': 1.3, 'threshold': 0.55},
        'tile probs': {
            (0.0, 0.2): {'stone': (0.0, 0.45), 'coal': (0.45, 0.65), 'amber': (0.65, 0.8), 'iron': (0.8, 0.92), 'emerald': (0.92, 1.0)},
            (0.2, 0.4): {'stone': (0.0, 0.45), 'coal': (0.45, 0.65), 'iron': (0.65, 0.85), 'amber': (0.85, 0.95), 'emerald': (0.95, 1.0)},
            (0.4, 0.6): {'stone': (0.0, 0.45), 'coal': (0.45, 0.7), 'clay': (0.7, 0.85), 'iron': (0.85, 0.97), 'amber': (0.97, 1.0)},
            (0.6, 0.8): {'dirt': (0.0, 0.45), 'stone': (0.45, 0.75), 'clay': (0.75, 0.9), 'amber': (0.9, 1.0)},
            (0.8, 1.0): {'dirt': (0.0, 0.55), 'stone': (0.55, 0.8), 'clay': (0.8, 1.0)},
        },
        'liquid probs': {'water': 7, 'lava': 2},
        'tree probs': 30,
        'lake prob': 35
    },

    'snow': {
        'terrain noise': {'scale': 175, 'octaves': 4, 'persistence': 1.3, 'lacunarity': 1.6},
        'cave noise': {'scale': 40.0, 'octaves': 4, 'persistence': 1.6, 'lacunarity': 1.9, 'threshold': 0.4},
        'tile probs': {
            (0.0, 0.2): {
                'stone': (0.0, 0.35), 'coal': (0.35, 0.55), 'amber': (0.55, 0.7), 'fossil': (0.7, 0.82), 'iron': (0.82, 0.92), 'silver': (0.92, 0.98), 
                'emerald': (0.98, 1.0)
            },
            (0.2, 0.4): {'stone': (0.0, 0.35), 'coal': (0.35, 0.6), 'amber': (0.6, 0.75), 'iron': (0.75, 0.9), 'silver': (0.9, 0.98), 'emerald': (0.98, 1.0)},
            (0.4, 0.6): {'stone': (0.0, 0.4), 'coal': (0.4, 0.65), 'amber': (0.65, 0.8), 'iron': (0.8, 0.95), 'fossil': (0.95, 1.0)},
            (0.6, 0.8): {'dirt': (0.0, 0.4), 'stone': (0.4, 0.75), 'ice': (0.75, 0.9), 'amber': (0.9, 1.0)},
            (0.8, 1.0): {'dirt': (0.0, 0.6), 'stone': (0.6, 0.9), 'ice': (0.9, 1.0)},
        },
        'liquid probs': {'water': 5},
        'tree prob': 20,
        'lake prob': 25
    },

    'desert': {
        'terrain noise': {'scale': 195, 'octaves': 4, 'persistence': 0.9, 'lacunarity': 1.4},
        'cave map': {'scale': 60.0, 'octaves': 3, 'persistence': 0.7, 'lacunarity': 0.9, 'threshold': 0.6},
        'tile probs': {
            (0.0, 0.2): {'stone': (0.0, 0.25), 'copper': (0.25, 0.5), 'fossil': (0.5, 0.65), 'gold': (0.65, 0.82), 'topaz': (0.82, 0.94), 'ruby': (0.94, 1.0)},
            (0.2, 0.4): {'stone': (0.0, 0.35), 'copper': (0.35, 0.6), 'gold': (0.6, 0.82), 'topaz': (0.82, 0.95), 'ruby': (0.95, 1.0)},
            (0.4, 0.6): {'sandstone': (0.0, 0.4), 'stone': (0.4, 0.65), 'copper': (0.65, 0.85), 'fossil': (0.85, 1.0)},
            (0.6, 0.8): {'sandstone': (0.0, 0.45), 'sand': (0.45, 0.65), 'clay': (0.65, 0.8), 'copper': (0.8, 1.0)},
            (0.8, 1.0): {'sand': (0.0, 0.65), 'sandstone': (0.65, 0.9), 'clay': (0.9, 1.0)},
        },
        'liquid probs': {'oil': 7, 'lava': 5},
    },

    'jungle': {
        'terrain noise': {'scale': 175, 'octaves': 3, 'persistence': 1.6, 'lacunarity': 1.6},
        'tile probs': {
            (0.0, 0.2): {'stone': (0.0, 0.3), 'copper': (0.3, 0.5), 'gold': (0.5, 0.68), 'emerald': (0.68, 0.82), 'amethyst': (0.82, 0.92), 'ruby': (0.92, 1.0)},
            (0.2, 0.4): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'copper': (0.6, 0.8), 'emerald': (0.8, 0.94), 'amethyst': (0.94, 1.0)},
            (0.4, 0.6): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'clay': (0.6, 0.75), 'copper': (0.75, 0.92), 'gold': (0.92, 1.0)},
            (0.6, 0.8): {'dirt': (0.0, 0.45), 'clay': (0.45, 0.7), 'stone': (0.7, 0.9), 'coal': (0.9, 1.0)},
            (0.8, 1.0): {'dirt': (0.0, 0.55), 'clay': (0.55, 0.8), 'stone': (0.8, 0.9), 'sand': (0.9, 1.0)},
        },
    },

    'corruption': {
        'terrain noise': {'scale': 155, 'octaves': 3, 'persistence': 1.6, 'lacunarity': 1.6},
        'tile probs': {
            (0.0, 0.2): {'stone': (0.0, 0.3), 'copper': (0.3, 0.5), 'gold': (0.5, 0.68), 'emerald': (0.68, 0.82), 'amethyst': (0.82, 0.92), 'ruby': (0.92, 1.0)},
            (0.2, 0.4): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'copper': (0.6, 0.8), 'emerald': (0.8, 0.94), 'amethyst': (0.94, 1.0)},
            (0.4, 0.6): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'clay': (0.6, 0.75), 'copper': (0.75, 0.92), 'gold': (0.92, 1.0)},
            (0.6, 0.8): {'dirt': (0.0, 0.45), 'clay': (0.45, 0.7), 'stone': (0.7, 0.9), 'coal': (0.9, 1.0)},
            (0.8, 1.0): {'dirt': (0.0, 0.55), 'clay': (0.55, 0.8), 'stone': (0.8, 0.9), 'sand': (0.9, 1.0)},
        },
    },

    'crimson': {
        'terrain noise': {'scale': 155, 'octaves': 3, 'persistence': 1.6, 'lacunarity': 1.6},
        'tile probs': {
            (0.0, 0.2): {'stone': (0.0, 0.3), 'copper': (0.3, 0.5), 'gold': (0.5, 0.68), 'emerald': (0.68, 0.82), 'amethyst': (0.82, 0.92), 'ruby': (0.92, 1.0)},
            (0.2, 0.4): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'copper': (0.6, 0.8), 'emerald': (0.8, 0.94), 'amethyst': (0.94, 1.0)},
            (0.4, 0.6): {'stone': (0.0, 0.4), 'coal': (0.4, 0.6), 'clay': (0.6, 0.75), 'copper': (0.75, 0.92), 'gold': (0.92, 1.0)},
            (0.6, 0.8): {'dirt': (0.0, 0.45), 'clay': (0.45, 0.7), 'stone': (0.7, 0.9), 'coal': (0.9, 1.0)},
            (0.8, 1.0): {'dirt': (0.0, 0.55), 'clay': (0.55, 0.8), 'stone': (0.8, 0.9), 'sand': (0.9, 1.0)},
        },
    },

    'underworld': {},
}
BIOME_WIDTH = MAP_SIZE[0] // (len(BIOMES) - 2) # -2 to ignore the underworld + either the corruption/crimson
NOISE_LERP_RANGE = BIOME_WIDTH // 10
MIN_SURFACE_Y, MAX_SURFACE_Y = MAP_SIZE[1] // 4, MAP_SIZE[1] // 2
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