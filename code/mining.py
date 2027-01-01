import pygame as pg
from settings import TILES, TILE_SIZE, TILE_REACH_RADIUS, FPS

class Mining:
    def __init__(self, input, proc_gen, spr_mgr):
        self.input = input
        self.proc_gen = proc_gen
        self.spr_mgr = spr_mgr

        self.map = {}
        self.invalid_ids = {proc_gen.names_to_ids[k] for k in ('air', 'water', 'tree base')}

    def mine(self, spr, dt):
        if spr.item_holding and 'pickaxe' in spr.item_holding:
            if self.valid_tile(spr):
                spr.state = 'mining'
                xy = self.input.mouse.xy_tile
                if xy not in self.map:
                    self.map[xy] = {'hardness': TILES[self.proc_gen.get_tile_material(self.proc_gen.tile_map[xy])]['hardness'], 'hits': 0}
                    
                self.update_tile(spr, dt) 
            else:
                if spr.state == 'mining':
                    spr.state = 'idle'

    def valid_tile(self, spr):
        sprite_coords = pg.Vector2(spr.rect.center) // TILE_SIZE 
        xy = self.input.mouse.xy_tile
        return sprite_coords.distance_to(xy) <= TILE_REACH_RADIUS and self.tile_map[xy] not in self.invalid_ids
    
    # TODO: decrease the strength of the current tool as its usage accumulates    
    def update_tile(self, spr, dt):   
        xy = self.input.mouse.xy_tile
        tile_data = self.map[xy]
        tile_data['hits'] += 1 / (FPS * dt)
        tile_data['hardness'] = max(0, tile_data['hardness'] - (self.spr_mgr.get_tool_strength(spr) * tile_data['hits']))
        if tile_data['hardness'] == 0:
            spr.inventory.add_item(self.proc_gen.get_tile_material(self.proc_gen.tile_map[xy]))
            self.tile_map[xy] = self.proc_gen.names_to_ids['air']
            self.update_map(xy, True)
            del self.map[xy]
    
    def update(self, dt):
        if self.input.keyboard.held_keys[self.input.keyboard.key_bindings['mine']]:
            self.mine(self.spr_mgr.player, dt)
        else:
            if self.spr_mgr.player.state == 'mining':
                self.end_action(self.spr_mgr.player)