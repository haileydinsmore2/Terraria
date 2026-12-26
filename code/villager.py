import pygame as pg
from os.path import join
from random import choice

from sprite_abcs import AnimatedSprite
from inventory import SpriteInventory
from item_drop import ItemDrop
from settings import Z_LAYERS, GRAVITY, TILE_SIZE, BIOME_WIDTH
from alarm import Alarm

class Villager(AnimatedSprite):
    def __init__(self, xy, frames, spr_groups, world_gen, cam, save_data):  
        super().__init__(xy, frames, spr_groups)
        self.spawn_point = xy
        self.world_gen = world_gen
        self.cam = cam

        self.inv = SpriteInventory(self, None if not save_data else save_data['inventory data'])

        self.alarm_manager = AlarmManager(self)
        
        self.animation_speed = {'walking': 8, 'mining': 4, 'jumping': 0}
        self.move_speed = 1000
        self.direction.y = 1 # makes the movement system check if they spawned just above a tile and adjust their position if needed
        self.facing_left = True
        self.solid_tiles_near = []
        self.xy_at_last_tile_check = [0, 0]

        self.on_ground = False
        self.gravity = GRAVITY
        self.velocity = 1
        self.jump_height = 75
        self.current_jump_height, self.jump_start_y = 0, 0

        self.item_holding = save_data['item holding'] if save_data else None
        self.arm_strength = 4

        self.hp, self.max_hp = save_data['hp'] if save_data else 8, 8

        self.underwater = False
        self.oxygen_lvl, self.max_oxygen_lvl = 8, 8
    
    def update_current_biome(self):
        if self.direction.x:
            biome = list(self.world_gen.biome_order)[(self.rect.x // TILE_SIZE) // BIOME_WIDTH]
            if not self.world_gen.current_biome or self.world_gen.current_biome != biome:
                self.world_gen.current_biome = biome
    
    def die(self): 
        self.drop_inventory()
        if self.z == Z_LAYERS['player']: 
            self.respawn()
        else:
            self.kill()

    def drop_inventory(self):
        for item_name in self.inventory.contents:
            ItemDrop(
                self.rect.center,
                self.graphics[item_name],
                Z_LAYERS['main'],
                [self.sprite_manager.all_sprites, self.sprite_manager.active_sprites],
                self.sprite_manager,
                pg.Vector2(choice((-1, 1)), 1),
                item_name,
                self
            )

    def update(self, dt):
        self.update_current_biome()
        self.alarm_manager.update()

    def get_save_data(self):
        return {
            'xy': self.spawn_point, 
            'current biome': self.current_biome, 
            'inventory data': {'contents': self.inventory.contents, 'index': self.inventory.index},
            'hp': self.hp, 
            'item holding': self.item_holding
        }

class AlarmManager:
    def __init__(self, sprite):
        self.sprite = sprite

        self.alarms = {
            'lose oxygen': Alarm(2500, self.lose_oxygen), 
            'regen hp': Alarm(10_000, self.regen_hp), 
        }

    def regen_hp(self):
        self.sprite.hp += 1

    def lose_oxygen(self):
        if self.sprite.oxygen_lvl >= 1:
            self.sprite.oxygen_lvl -= 1
        else:
            self.sprite.hp -= 1
            if not self.sprite.hp:
                self.sprite.die()

    def update(self):
        if self.sprite.hp < self.sprite.max_hp and not self.sprite.underwater and not self.alarms['regen hp'].running:
            self.alarms['regen hp'].start()

        if self.sprite.underwater:
            if not self.alarms['lose oxygen'].running:
                self.alarms['lose oxygen'].start()

        for alarm in [a for a in self.alarms.values() if a.running]:
            alarm.update()