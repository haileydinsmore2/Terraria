import pygame as pg
from os.path import join

from settings import Z_LAYERS, RES
from villager import Villager
from inventory import PlayerInventory

class Player(Villager):
    def __init__(self, xy, frames, spr_groups, proc_gen, input, screen, cam, save_data):  
        super().__init__(xy, frames, spr_groups, proc_gen, cam, save_data)
        self.input = input
        self.screen = screen

        self.inv = PlayerInventory(self, None if not save_data else save_data['inventory data'])

        self.item_flip_dir = None 
        self.z = Z_LAYERS['player']

        self.biomes_visited = {b: False for b in proc_gen.biome_order}

    def respawn(self):
        self.hp = self.max_hp
        self.oxygen_lvl = self.max_oxygen_lvl
        self.underwater = False
        self.alarms['lose oxygen'].running = False
        self.rect.center = self.spawn_point
        self.frame_idx = 0
        self.direction = pg.Vector2()
        self.on_ground = False
        self.inv.contents.clear()
        self.item_holding = None
    
    def update(self, dt):
        super().update(dt)
        self.inv.get_idx_selection(self.input.keyboard)