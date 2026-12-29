import numpy as np
from noise import pnoise1, pnoise2
from random import randint, choice
from dataclasses import dataclass
from math import pi, cos
from settings import *

class WorldGen:
    def __init__(self, save_data):
        self.save_data = save_data

        self.names_to_ids = {name: i for i, name in enumerate(('air', 'tree base', *TILES, *RAMPS, *LIQUIDS))}
        self.ids_to_names = {i: name for name, i in self.names_to_ids.items()}
        self.ramp_ids = {self.names_to_ids[k] for k in self.names_to_ids if 'ramp' in k}
        self.liquid_ids = {self.names_to_ids[k] for k in LIQUIDS}

        self.cursed_biome = choice(('corruption', 'crimson'))
        self.biome_order = {'desert': 0, 'jungle': 1, 'forest': 2, 'snow': 3, self.cursed_biome: 4}
        self.current_biome = 'forest'
        self.biome_list = list(self.biome_order)

        self.tile_map = np.zeros(MAP_SIZE, dtype=np.uint8) 
        self.seed = 228 # TODO: add the option to enter a custom seed
        self.height_map = self.get_height_map()

        #self.cave_gen = CaveGen(self)
        self.place_tiles()

        #self.lake_gen = LakeGen(self)

        self.tree_gen = TreeGen(self)

    def get_height_map(self):
        height_map = np.empty(MAP_SIZE[0], dtype=np.float32)
        y_range = MAX_SURFACE_Y - MIN_SURFACE_Y
        for biome, i in self.biome_order.items():
            start_x = i * BIOME_WIDTH
            end_x = start_x + BIOME_WIDTH
            for x in range(start_x, end_x):
                height_map[x] = MIN_SURFACE_Y + (y_range * self.get_height_noise(i, x))
        return np.rint(height_map)

    def get_height_noise(self, biome_idx, world_x):
        biome_noise = self.get_noise(biome_idx, world_x)
        biome_x = world_x % BIOME_WIDTH
        biome_lerp_range = NOISE_LERP_RANGE // 2 
        if (biome_idx > 0 and biome_x <= biome_lerp_range) or (biome_idx < len(self.biome_list) - 1 and BIOME_WIDTH - biome_x <= biome_lerp_range):
            if biome_x <= biome_lerp_range:
                n1 = self.get_noise(biome_idx - 1, world_x)
                n2 = self.get_noise(biome_idx, world_x)
                lerp_t = 0.5 + (biome_x / NOISE_LERP_RANGE)
            else:
                n1 = self.get_noise(biome_idx, world_x)
                n2 = self.get_noise(biome_idx + 1, world_x)
                lerp_t = 0.5 - ((BIOME_WIDTH - biome_x) / NOISE_LERP_RANGE)
            return self.cos_lerp(n1, n2, lerp_t)
        else:
            return biome_noise

    def get_noise(self, biome_idx, x, y=None):
        params = BIOMES[self.biome_list[biome_idx]]['terrain noise']
        if y is None:
            noise = pnoise1(
                x / params['scale'], 
                params['octaves'], 
                params['persistence'], 
                params['lacunarity'], 
                base=self.seed
            )
        else:
            noise = pnoise2(
                x / params['scale'], 
                y / params['scale'], 
                params['octaves'], 
                params['persistence'], 
                params['lacunarity'], 
                base=self.seed
            )
        return (noise + 1) / 2
        
    def cos_lerp(self, a, b, t):
        t_ = (1 - cos(t * pi)) / 2
        return a * (1 - t_) + b * t_

    def place_tiles(self):
        tile_map_noise = self.get_tile_map_noise()
        for biome, i in self.biome_order.items(): 
            start_x = i * BIOME_WIDTH
            end_x = start_x + BIOME_WIDTH
            for depth_range in BIOMES[biome]['tile probs']:
                start_y = int(MAP_SIZE[1] * depth_range[0])
                end_y = int(MAP_SIZE[1] * depth_range[1])
                noise_slice = tile_map_noise[start_x:end_x, start_y:end_y]
                tile_map_slice = self.tile_map[start_x:end_x, start_y:end_y]
                for tile, (noise_min, noise_max) in BIOMES[biome]['tile probs'][depth_range].items():
                    try:
                        tile_map_slice[(noise_slice >= noise_min) & (noise_slice < noise_max)] = self.names_to_ids[tile]
                    except KeyError:
                        pass # missing tile graphic
    
    def get_tile_map_noise(self):
        noise_arr = np.full(MAP_SIZE, -1, dtype=np.float32)
        for x in range(MAP_SIZE[0]):
            params = BIOMES[self.biome_list[x // BIOME_WIDTH]]['terrain noise']
            for y in range(int(self.height_map[x]), MAP_SIZE[1]):
                noise_arr[x, y] = (
                    pnoise2(
                        x / params['scale'], 
                        y / params['scale'], 
                        params['octaves'], 
                        params['persistence'], 
                        params['lacunarity'], 
                        base=self.seed
                    ) + 1
                ) / 2
        return noise_arr

    def place_ramps(self):
        elev_diffs = np.diff(self.surface_lvls)
        r_ramp_x = np.where(elev_diffs > 0)[0]
        l_ramp_x = np.where(elev_diffs < 0)[0] + 1
        self.tile_map[r_ramp_x, self.surface_lvls[r_ramp_x]] = np.array([
            self.names_to_ids[f'{self.get_biome_tile(self.idxs_to_biomes[x // BIOME_WIDTH])} ramp right'] for x in r_ramp_x
        ])
        self.tile_map[l_ramp_x, self.surface_lvls[l_ramp_x]] = np.array([
            self.names_to_ids[f'{self.get_biome_tile(self.idxs_to_biomes[x // BIOME_WIDTH])} ramp left'] for x in l_ramp_x
        ])

    def valid_spawn_point(self, x, y):
        return all(self.tile_map[min(x + dx, MAP_SIZE[0] - 1), y] not in {self.names_to_ids['air'], self.names_to_ids['water']} for dx in (-1, 0, 1)) and \
               all(self.tile_map[min(x + dx, MAP_SIZE[0] - 1), min(y + dy, MAP_SIZE[1] - 1)] == self.names_to_ids['air'] for dx, dy in ((-1, -1), (0, -1), (1, -1)))
    
    def get_player_spawn_point(self):
        center_x = MAP_SIZE[0] // 2
        y = int(self.height_map[center_x])
        if self.valid_spawn_point(center_x, y): 
            return (center_x * TILE_SIZE, y * TILE_SIZE)
        else:
            valid_coords = []
            for x in range(1, MAP_SIZE[0] - 1):
                xy = (x, int(self.height_map[x]))
                if self.valid_spawn_point(*xy):
                    valid_coords.append(xy)
            if valid_coords:
                spawn_point = min(valid_coords, key=lambda xy: abs(xy[0] - center_x)) # take the closest coordinate to the map center
                return (spawn_point[0] * TILE_SIZE, spawn_point[1] * TILE_SIZE)
            else:
                return (center_x * TILE_SIZE, y * TILE_SIZE)

    def get_tile_material(self, tile_id):
        name = self.terrain.ids_to_names[tile_id]
        return name.split(' ')[0] if tile_id in self.ramp_ids else name

    def make_save(self):
        return {
            'tile map': self.tile_map.tolist(),
            'height map': self.height_map.tolist(),
            'tree map': [list(xy) for xy in self.tree_gen.map],
            'cave maps': {biome: arr if isinstance(arr, list) else arr.tolist() for biome, arr in self.cave_gen.map.items()},
            'biome order': self.biome_order
        }

    def load_save_data(self):
        self.tile_map = np.array(self.save_data['tile map'], dtype=np.uint8)
        self.height_map = np.array(self.save_data['height map'], dtype=np.float32)
        self.tree_map = self.save_data['tree map']
        self.cave_maps = self.save_data['cave maps']
        self.biome_order = self.save_data['biome order']
        self.idxs_to_biomes = {i: biome for biome, i in self.biome_order.items()}
        self.current_biome = self.save_data['current biome']

class CaveGen:
    def __init__(self, world_gen):
        self.world_gen = world_gen
        self.maps = {}

    def gen_map(self, biome) -> None:
        cave_map = np.zeros(MAP_SIZE, dtype=bool)
        params = BIOMES[biome]['cave map']
        screen_tiles_y = RES[1] // TILE_SIZE
        min_y = randint(screen_tiles_y // 2, screen_tiles_y) # out of view until you dig 1 tile down at minimum
        for x in range(MAP_SIZE[0]):
            surface_level = int(self.world_gen.height_map[x])
            for y in range(surface_level + min_y, MAP_SIZE[1]):
                n = noise.pnoise2(
                    x / params['scale'], 
                    y / params['scale'], 
                    params['octaves'], 
                    params['persistence'], 
                    params['lacunarity'], 
                    repeatx=-1, 
                    repeaty=-1, 
                    base=self.world_gen.seed
                )
                cave_map[x, y] = (n + 1) / 2 > params['threshold'] # convert to a range of 0-1 before comparing
        self.maps[biome] = cave_map

@dataclass(slots=True)
class MapSlice:
    start_x: int
    start_y: int
    end_x: int
    end_y: int

class LakeGen:
    def __init__(self, world_gen):
        self.world_gen = world_gen
        self.ramp_ids = {self.world_gen.names_to_ids[k] for k in self.world_gen.names_to_ids if 'ramp' in k}
        self.map = np.zeros(MAP_SIZE, dtype=bool)
        self.min_width, self.max_width = 8, (RES[0] // TILE_SIZE) // 2 
        self.min_depth, self.max_depth = 4, 16
        self.lake_biomes = [b for b in self.world_gen.biome_order if 'lake prob' in list(BIOMES)[b]]
        self.gen_map()
        self.world_gen.tile_map[self.map == True] = self.world_gen.names_to_ids['water']

    def gen_map(self):
        for map_slice in self.get_valley_locations():
            fill_peak = max(map_slice.start_y, map_slice.end_y)
            if self.world_gen.tile_map[map_slice.start_x if fill_peak == map_slice.start_y else map_slice.end_x, fill_peak] in self.ramp_ids: 
                fill_peak += 1  # only fill the lake up to the next highest tile
            floor = fill_peak + randint(self.min_depth, self.max_depth)
            for x in range(map_slice.start_x, map_slice.end_x):
                self.map[x, fill_peak:floor] = True  
                self.world_gen.tile_map[x, :fill_peak] = self.world_gen.names_to_ids['air']

    def get_valley_locations(self):
        valleys = []
        for biome in self.lake_biomes:
            start_x = self.world_gen.biome_order[biome] * BIOME_WIDTH
            end_x = start_x + BIOME_WIDTH
            start_y = self.world_gen.surface_lvls[start_x]
            for x in range(start_x + 1, end_x):
                y = self.world_gen.surface_lvls[x]
                if x - start_x > self.max_width:
                    start_x, start_y = x, y # skip the valley, too wide
                    continue
                if y < start_y: 
                    if x - start_x >= self.min_width and randint(0, 100) < BIOMES[biome]['lake prob']:
                        prev_val = None if not valleys else valleys[-1]
                        if prev_val is None or start_x - prev_val.end_x >= prev_val.end_x - prev_val.start_x: # small lakes can be close together but larger lakes get spaced out
                            valleys.append(MapSlice(start_x, start_y, x, y))
                    start_x, start_y = x, y
                    continue
        return valleys
            
class TreeGen:
    def __init__(self, world_gen):
        self.world_gen = world_gen
        self.map = {b: set() for b in self.world_gen.biome_order}
        self.get_tree_locations()

    def get_tree_locations(self):
        for name, idx in ((k, i) for k, i in self.world_gen.biome_order.items() if 'tree probs' in BIOMES[k].keys()):
            start_x = idx * BIOME_WIDTH
            for x in range(start_x, start_x + BIOME_WIDTH):
                y = int(self.world_gen.height_map[x])
                if self.world_gen.valid_spawn_point(x, y) and not self.get_tree_neighbors(x, y, 2, True, True) and randint(0, 100) <= self.get_tree_prob(name, x, y):
                    self.map[name].add((x, y))
                    self.world_gen.tile_map[x, y] = self.world_gen.names_to_ids['tree base']

    def get_tree_prob(self, current_biome, x, y):
        default_prob = BIOMES[current_biome]['tree probs']
        scale_factor = default_prob // 10
        return default_prob + scale_factor * self.get_tree_neighbors(x, y, 10, True, False)
        
    def get_tree_neighbors(self, x, y, sample_size, check_left=True, check_right=True):
        num_neighbors = 0
        if check_left: # search a given number of tiles left of the starting point
            num_neighbors += sum(1 for dx in range(1, sample_size + 1) if (x - dx, y) in self.map[self.world_gen.current_biome])
        if check_right:
            num_neighbors += sum(1 for dx in range(1, sample_size + 1) if (x + dx, y) in self.map[self.world_gen.current_biome])
        return num_neighbors