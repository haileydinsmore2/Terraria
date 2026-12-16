import pygame as pg
import sys
import os
import json
from collections import defaultdict
import cProfile
import pstats

from settings import RES, FPS, MAP_SIZE, TILE_SIZE, BIOME_WIDTH
from world_gen import WorldGen
from graphics import Graphics
from camera import Camera
from assets import Assets
from sprite_manager import SpriteManager
from input import Input
from ui import UI
from player import Player

class Main:
    def __init__(self):
        pg.init()
        pg.display.set_caption('Terraria')
        self.running = True
        self.clock = pg.time.Clock()
        self.screen = pg.display.set_mode(RES)
        self.save_data = self.get_save_data()

        self.assets = Assets()

        self.world_gen = WorldGen(self.save_data)

        player_x = (BIOME_WIDTH * self.world_gen.biome_order[self.world_gen.current_biome]) + (BIOME_WIDTH // 2)
        player_xy = (player_x, int(self.world_gen.height_map[player_x]))
        self.cam = Camera(*player_xy)

        self.input = Input(self.cam.offset)

        self.sprite_manager = SpriteManager(self.assets, self.cam, self.world_gen, self.input, self.save_data)

        player_spr_groups = [getattr(self.sprite_manager, f'{group}_sprites') for group in ('all', 'active', 'villager', 'animated')]
        self.player = Player(
            player_xy, 
            self.assets.graphics['player'], 
            player_spr_groups, 
            self.world_gen, 
            self.input, 
            self.screen, 
            self.cam, 
            self.save_data
        )
        self.sprite_manager.player = self.player

        self.graphics = Graphics(self.screen, self.sprite_manager, self.assets, self.world_gen, self.cam, self.player, self.save_data)

        self.ui = UI(self.screen, self.cam, self.input, self.world_gen, self.player, self.assets, self.save_data) 
        self.sprite_manager.ui = self.ui

        #self.item_placement = ItemPlacement(self)

    def make_save(self, file):
        visited_tiles = self.ui.mini_map.visited_tiles
        data = defaultdict(list, {
            **self.world_gen.make_save(), 
            'current biome': self.player.current_biome,
            'visited tiles': visited_tiles if isinstance(visited_tiles, list) else visited_tiles.tolist(), 
            'weather': self.graphics_eng.weather.sky.make_save(), 
            'sprites': defaultdict(list)
        })
        self.load_sprite_data(data)
        with open(file, 'w') as f:
            json.dump(data, f)

    def load_sprite_data(self, data):
        for sprite in [s for s in self.sprite_manager.all_sprites if hasattr(s, 'get_save_data')]:
            data['sprites'][self.sprite_manager.cls_name_to_str(sprite)].append(sprite.get_save_data())

    def get_save_data(self):
        data = None
        if os.path.exists('save.json'):
            with open('save.json', 'r') as f:
                data = json.load(f)
        return data
    
    def update(self, dt):
        self.input.update()
        self.graphics.update(dt) 
        self.sprite_manager.update(dt)
        self.graphics.render_sprites(dt)
        #self.graphics_engine.terrain_graphics.render_water()
        self.ui.update()

    def run(self):
        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                   #self.make_save('save.json')
                    self.running = False   
            self.update(self.clock.tick(FPS) / 1000)
            pg.display.flip()
        pg.quit()
        sys.exit()
        
if __name__ == '__main__':
    #profiler = cProfile.Profile()
    #profiler.enable()
    main = Main()
    main.run()
    #profiler.disable()
    #stats = pstats.Stats(profiler)
    #stats.sort_stats('cumtime')  
    #stats.print_stats(50) 