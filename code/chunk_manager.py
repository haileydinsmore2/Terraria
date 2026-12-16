from math import ceil

import pygame as pg
from settings import TILE_SIZE, RES, LIQUIDS, MAP_SIZE

class ChunkManager:
    def __init__(self, proc_gen, cam, screen, assets):
        self.proc_gen = proc_gen
        self.cam = cam
        self.screen = screen
        self.assets = assets

        self.ids_ignore = {proc_gen.names_to_ids[tile] for tile in ('air', *LIQUIDS, 'tree base')} # adding liquids because they're rendered at a layer in front of sprites
        
        self.tiles_per_chunk = 32
        self.chunk_px_size = self.tiles_per_chunk * TILE_SIZE
        self.screen_chunks = (ceil(RES[0] / self.chunk_px_size) + 5, ceil(RES[1] / self.chunk_px_size) + 5) # anything less than +5 shows missing chunks to the right??
        self.visible_chunks = []
        self.chunk_cache = {}

        self.prev_cam_offset = pg.Vector2()

    def get_visible_chunks(self, offset_x, offset_y):
        start_x = max(0, min(int(offset_x) // self.chunk_px_size, MAP_SIZE[0] * TILE_SIZE // self.chunk_px_size))
        start_y = max(0, min(int(offset_y) // self.chunk_px_size, MAP_SIZE[1] * TILE_SIZE // self.chunk_px_size))
        return [
            ((start_x + x) * self.chunk_px_size, (start_y + y) * self.chunk_px_size) 
            for x in range(-1, self.screen_chunks[0]) for y in range(-1, self.screen_chunks[1])
        ]
        
    def draw(self):
        offset_x, offset_y = self.cam.offset
        if pg.Vector2(offset_x, offset_y) != self.prev_cam_offset:
            self.visible_chunks = self.get_visible_chunks(offset_x, offset_y)
            self.prev_cam_offset = pg.Vector2(offset_x, offset_y)

        for xy in self.visible_chunks:
            self.screen.blit(self.chunk_cache[xy] if xy in self.chunk_cache else self.get_chunk_img(*xy), pg.Vector2(xy) - (offset_x, offset_y))

    def get_chunk_img(self, chunk_x, chunk_y):
        img = pg.Surface((
            max(0, min(self.chunk_px_size, MAP_SIZE[0] * TILE_SIZE - chunk_x)), 
            max(0, min(self.chunk_px_size, MAP_SIZE[1] * TILE_SIZE - chunk_y))
        ), pg.SRCALPHA)
        
        tile_x, tile_y = chunk_x // TILE_SIZE, chunk_y // TILE_SIZE
        for x in range(img.width // TILE_SIZE):
            for y in range(img.height // TILE_SIZE):
                tile_id = self.proc_gen.tile_map[tile_x + x, tile_y + y]
                if tile_id not in self.ids_ignore: 
                    img.blit(self.assets.get_img(self.get_img_path(tile_id)), (x * TILE_SIZE, y * TILE_SIZE))

        self.chunk_cache[(chunk_x, chunk_y)] = img
        return img
    
    def get_img_path(self, tile_id):
        img_name = self.proc_gen.ids_to_names[tile_id]
        if 'ramp' in img_name:
            return f'../graphics/terrain/tiles/ramps/{img_name}.png'
        else:
            return f'../graphics/terrain/tiles/{img_name}.png'