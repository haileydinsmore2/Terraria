import pygame as pg
from abc import ABC

from settings import TILE_SIZE, GRAVITY, Z_LAYERS

class Sprite(pg.sprite.Sprite, ABC):
    def __init__(self, xy, image, sprite_groups, z=Z_LAYERS['main']):
        super().__init__(*sprite_groups)
        self.xy = xy
        self.image = image
        self.rect = image.get_rect(topleft=xy)
        self.z = z

class AnimatedSprite(pg.sprite.Sprite, ABC):
    def __init__(self, xy, frames, sprite_groups, gravity=GRAVITY):
        super().__init__(*sprite_groups)
        self.xy = xy
        self.frames = frames
        self.gravity = gravity

        self.state = 'idle'
        self.frame_index = 0
        self.image = frames.subfolders[self.state].files[self.frame_index]
        self.rect = self.image.get_rect(topleft=xy) 

        self.direction = pg.Vector2()
        self.tile_xy = (xy[0] // TILE_SIZE, xy[1] // TILE_SIZE)