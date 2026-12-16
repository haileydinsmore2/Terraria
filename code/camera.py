import pygame as pg

from settings import MAP_SIZE, TILE_SIZE, RES

class Camera:
    def __init__(self, x, y): 
        self.offset = pg.Vector2(x, y) - (pg.Vector2(RES) / 2)
        
        self.update_rate = 0.1

    @property
    def tile_offset(self):
        return self.offset / TILE_SIZE

    @property
    def center(self):
        return self.offset + (pg.Vector2(RES) / 2)
        
    def update(self, target_xy):
        x, y = target_xy - (pg.Vector2(RES) / 2)
        self.offset.x = max(0, min(self.offset.x + ((x - self.offset.x) * self.update_rate), MAP_SIZE[0] * TILE_SIZE))
        self.offset.y = max(0, min(self.offset.y + ((y - self.offset.y) * self.update_rate), MAP_SIZE[1] * TILE_SIZE))