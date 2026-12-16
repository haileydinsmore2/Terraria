import pygame as pg
from sprite_abcs import Sprite
from settings import GRAVITY

class ItemDrop(Sprite):
    def __init__(self, xy, image, z, sprite_groups, sprite_manager, direction, name, spr=None):
        super().__init__(xy, image, z, sprite_groups)
        self.sprite_movement = sprite_manager.sprite_movement
        self.pick_up_item = sprite_manager.pick_up_item
        self.direction = direction
        self.name = name
        self.amount = spr.inventory.contents[name]['amount'] if spr else 1
        self.move_speed = 1
        self.gravity = GRAVITY // 3

    def update(self, dt):
        self.sprite_manager.sprite_movement.move_sprite(self, self.direction.x, dt)
        if self.direction.x and int(self.direction.y) == 0:
            self.direction.x = 0
        self.pick_up_item(self, self.name, self.amount)

    def get_save_data(self):
        return {'xy': list(self.rect.topleft)}