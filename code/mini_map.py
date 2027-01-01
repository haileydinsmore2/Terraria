import pygame as pg
import numpy as np
from dataclasses import dataclass
from random import randint, choice
from settings import MAP_SIZE, TILES, TILE_SIZE

class MiniMap:
    def __init__(self, ui, screen, proc_gen, player, save_data):
        self.ui = ui
        self.screen = screen
        self.proc_gen = proc_gen
        self.player = player

        self.tiles_seen = np.array(save_data['visited tiles']) if save_data else np.full(MAP_SIZE, False, dtype=bool) 
        self.not_solid_tiles = {
            'air': {'rgb': (150, 200, 255)}, 
            'water': {'rgb': (30, 136, 229)},
            'lava': {'rgb': (255, 48, 0)},
        }
        self.player_tile = pg.Vector2(self.player.rect.center) // TILE_SIZE
        
        self.num_tiles, self.num_tiles_per_chunk = 64, 16
        self.tile_size = 4
        self.tile_surf = pg.Surface((self.tile_size, self.tile_size))
        self.tile_update_radius = 8

        self.num_chunks = self.num_tiles // self.num_tiles_per_chunk
        self.chunk_px_size = self.num_tiles_per_chunk * self.tile_size
        self.chunk_surf = pg.Surface((self.chunk_px_size, self.chunk_px_size))
        self.chunk_surf_cache, self.chunk_tiles_seen = {}, {} 

        self.outline_width, self.num_outlines = 2, 2
        self.outline_offset = self.outline_width * self.num_outlines 
        self.surf = pg.Surface(pg.Vector2(self.num_tiles * self.tile_size) + pg.Vector2(self.outline_offset * 2)) # * 2 to cover the left/right and top/bottom
        self.rect = self.surf.get_rect(topleft=pg.Vector2(self.outline_offset + 1))
        self.visible = True
        
        self.tree_px_map = np.zeros(MAP_SIZE, dtype=np.int8) # stores the tiles where the tree outline overlaps
        self.tree_obj_map = np.empty(MAP_SIZE, dtype=object) # stores the tree dataclass initialized for a new outline
        self.tree_ids = {
            1: {'name': 'wood', 'rgb': (62, 39, 35)}, 
            2: {'name': 'leaves', 'rgb': (0, 150, 0)}
        }
        self.tree_names_to_ids = {v['name']: k for k, v in self.tree_ids.items()}

    def render_tiles(self): 
        px, py = self.player.rect.center[0] // TILE_SIZE, self.player.rect.center[1] // TILE_SIZE
        if self.player_tile != (px, py):
            self.player_tile = (px, py)
            self.tiles_seen[
                max(0, px - self.tile_update_radius):min(px + self.tile_update_radius, MAP_SIZE[0]),
                max(0, py - self.tile_update_radius):min(py + self.tile_update_radius, MAP_SIZE[1])
            ] = True
            start_chunk_x = max(0, min(px - (self.num_tiles // 2), MAP_SIZE[0] - self.num_tiles_per_chunk)) // self.num_tiles_per_chunk
            start_chunk_y = max(0, min(py - (self.num_tiles // 2), MAP_SIZE[1] - self.num_tiles_per_chunk)) // self.num_tiles_per_chunk
            for x in range(self.num_chunks):
                for y in range(self.num_chunks):
                    chunk_x, chunk_y = start_chunk_x + x, start_chunk_y + y
                    tile_x, tile_y = chunk_x * self.num_tiles_per_chunk, chunk_y * self.num_tiles_per_chunk
                    if (chunk_x, chunk_y) not in self.chunk_surf_cache:
                        self.chunk_surf_cache[chunk_x, chunk_y] = self.get_chunk_surf(tile_x, tile_y)
                        self.chunk_tiles_seen[chunk_x, chunk_y] = self.tiles_seen[
                            tile_x:tile_x + self.num_tiles_per_chunk, tile_y:tile_y + self.num_tiles_per_chunk
                        ].copy()
                    else:
                        old_seen_tiles = self.chunk_tiles_seen.get((chunk_x, chunk_y))
                        new_seen_tiles = self.tiles_seen[tile_x:tile_x + self.num_tiles_per_chunk, tile_y:tile_y + self.num_tiles_per_chunk].copy()
                        if not np.array_equal(old_seen_tiles, new_seen_tiles):
                            self.chunk_surf_cache[chunk_x, chunk_y] = self.update_chunk_surf((chunk_x, chunk_y), tile_x, tile_y, old_seen_tiles, new_seen_tiles)
                            self.chunk_tiles_seen[chunk_x, chunk_y] = new_seen_tiles
                    self.surf.blit(
                        self.chunk_surf_cache[chunk_x, chunk_y], 
                        pg.Vector2(x * self.chunk_px_size, y * self.chunk_px_size) + pg.Vector2(self.outline_offset)
                    )
        self.screen.blit(self.surf, self.rect)
        
    def get_chunk_surf(self, tile_x, tile_y):
        chunk_surf, tile_surf = self.chunk_surf.copy(), self.tile_surf.copy()
        for x in range(self.num_tiles_per_chunk): # keep y first otherwise tree branches to the right get blitted over by the following x index
            for y in range(self.num_tiles_per_chunk):
                tile_xy = min(tile_x + x, MAP_SIZE[0] - 1), min(tile_y + y, MAP_SIZE[1] - 1)
                if self.tiles_seen[tile_xy]:
                    tile_name = self.proc_gen.ids_to_names[self.proc_gen.tile_map[tile_xy]]
                    if color := self.get_tile_color(tile_name, tile_xy):
                        tile_surf.fill(color)
                        chunk_surf.blit(tile_surf, (x * self.tile_size, y * self.tile_size))

                    elif tile_name == 'tree base':
                        pass
                        #self.draw_tree(tile_name, tile_surf, x, y, tile_xy)

                elif (tree_id := self.tree_px_map[tile_xy]) > 0: 
                    tile_surf.fill(self.tree_ids[tree_id]['rgb'])
                    chunk_surf.blit(tile_surf, (x * self.tile_size, y * self.tile_size))
        return chunk_surf
    
    def update_chunk_surf(self, chunk_key, tile_x, tile_y, seen_tiles, new_tiles):
        chunk_surf, tile_surf = self.chunk_surf_cache[chunk_key], self.tile_surf.copy()
        for col, row in np.argwhere(seen_tiles != new_tiles): 
            tile_xy = tile_x + col, tile_y + row
            tile_name = self.proc_gen.ids_to_names[self.proc_gen.tile_map[tile_xy]]
            if color := self.get_tile_color(tile_name, tile_xy):
                tile_surf.fill(color) 
                chunk_surf.blit(tile_surf, (col * self.tile_size, row * self.tile_size))
        
        return chunk_surf
 
    def get_tile_color(self, name, xy):
        if name in TILES:
            return TILES[name]['rgb']

        if name in self.not_solid_tiles and not self.tree_px_map[xy] > 0:
            return self.not_solid_tiles[name]['rgb']

        if 'ramp' in name:
            return TILES[name.split(' ')[0]]['rgb']

        if (tree_id := self.tree_px_map[xy]) > 0:
            return self.tree_ids[tree_id]['rgb']
            
        return None
    
    #def draw_tree(self, img, tile_surf, img_x, img_y, world_xy):
        #tree = Tree(rgb=(62, 39, 35), tile_h=8, num_branches=randint(1, 3), branch_y=None) # TODO: make the tile height proportional to the tree's height
        #if tree.num_branches == 1:
            #tree.branch_y = randint(tree.tile_h // 2, tree.tile_h - 2)
        #else:
            #branch_y1 = randint(2, tree.tile_h - 2)
            #tree.branch_y = (branch_y1, choice(tuple(n for n in range(2, tree.tile_h - 2) if n != branch_y1 and abs(branch_y1 - n) >= 2)))

        #tile_surf.fill(self.tree_ids[self.tree_names_ids['wood']]['rgb'])
        #for y in range(tree.tile_h):
            #img.blit(tile_surf, tile_surf.get_rect(topleft=pygame.Vector2(img_x, img_y - y) * self.tile_size))
            #self.tree_px_map[world_xy[0], world_xy[1] - y] = True
            #self.tree_obj_map[world_xy[0], world_xy[1] - y] = tree
            #if (isinstance(tree.branch_y, int) and y == tree.branch_y) or (isinstance(tree.branch_y, tuple) and y in tree.branch_y):
                #img.blit(tile_surf, tile_surf.get_rect(topleft=pygame.Vector2(img_x - 1, img_y - y) * self.tile_size))
                #self.tree_px_map[world_xy[0] - 1, world_xy[1] - y] = True
                #self.tree_obj_map[world_xy[0] - 1, world_xy[1] - y] = tree
                #img.blit(tile_surf, tile_surf.get_rect(topleft=pygame.Vector2(img_x + 1, img_y - y) * self.tile_size))
                #self.tree_px_map[world_xy[0] + 1, world_xy[1] - y] = True
                #self.tree_obj_map[world_xy[0] + 1, world_xy[1] - y] = tree
                
        #if self.proc_gen.current_biome == 'forest':
            #for x in range(-2, 3):
                #for y in range(-2, 3):
                    #tile_surf.fill(self.tree_ids[self.tree_names_ids['leaves']]['rgb'])
                    #img.blit(tile_surf, tile_surf.get_rect(topleft=pygame.Vector2(img_x + x, img_y - tree.tile_h + y) * self.tile_size))
        
    def update(self):
        if self.visible:
            self.render_tiles()
            self.ui.gen_outline(self.rect, color='darkorchid3', width=self.outline_width, radius=2)
            self.ui.gen_outline(self.rect, color='darkorchid4', width=self.outline_width, padding=self.outline_width * 2, radius=3)

@dataclass 
class Tree:
    rgb: tuple[int, int, int]
    tile_h: int
    num_branches: int
    branch_y: int | tuple[int, int]