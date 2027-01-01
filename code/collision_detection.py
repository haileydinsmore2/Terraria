import pygame as pg
from settings import TILE_SIZE, MAP_SIZE, LIQUIDS

class CollisionDetection:
    def __init__(self, sprite_movement, collision_map, world_gen):
        self.sprite_movement = sprite_movement
        self.collision_map = collision_map
        self.world_gen = world_gen
    
    def check_tile_collision(self, sprite, axis):
        if not sprite.solid_tiles_near: 
            if not sprite.state == 'jumping':
                sprite.state = 'falling'
                sprite.direction.y = 1
                sprite.on_ground = False
            return

        for tile in [t for t in sprite.solid_tiles_near if sprite.rect.colliderect(t)]:
            tile_id = self.world_gen.tile_map[tile.x // TILE_SIZE, tile.y // TILE_SIZE]
            if tile_id in self.world_gen.ramp_ids:
                self.ramp_collision(sprite, tile, axis, self.world_gen.ids_to_names[tile_id].split(' ')[-1])
                continue
            if axis == 'x':
                self.tile_collision_x(sprite, tile)
            else:
                self.tile_collision_y(sprite, tile)
                if sprite.underwater or tile_id in self.world_gen.liquid_ids:
                    self.check_sprite_underwater(sprite)
            
    def tile_collision_x(self, sprite, tile):
        if self.sprite_movement.step_over_tile(sprite, tile.x // TILE_SIZE, tile.y // TILE_SIZE):
            if sprite.on_ground: # prevents some glitchy movement from landing on the side of a tile
                if sprite.direction.x > 0:
                    sprite.rect.bottomright = tile.topleft
                else:
                    sprite.rect.bottomleft = tile.topright
        else:
            if sprite.direction.x > 0:
                sprite.rect.right = tile.left
            else:
                sprite.rect.left = tile.right

        sprite.direction.x = 0
        
    @staticmethod
    def tile_collision_y(sprite, tile):
        if sprite.direction.y < 0: 
            sprite.rect.top = tile.bottom
            sprite.direction.y = 1
        else: 
            sprite.rect.bottom = tile.top
            sprite.on_ground = True
            sprite.direction.y = 0
            sprite.state = 'idle'

        sprite.velocity = 1

    def ramp_collision(self, sprite, tile, axis, ramp_dir):
        if axis == 'x':
            if ramp_dir == 'left':
                if sprite.direction.x > 0:
                    rel_x = max(0, min(sprite.rect.right - tile.left, TILE_SIZE)) 
                    sprite.rect.bottom = tile.top + (TILE_SIZE - rel_x)
                else:
                   sprite.rect.left = tile.right
                   sprite.direction.x = 0
            else:
                if sprite.direction.x < 0:
                    rel_x = max(0, min(sprite.rect.left - tile.left, TILE_SIZE))
                    sprite.rect.bottom = tile.top + rel_x
                else:
                    sprite.rect.right = tile.left
                    sprite.direction.x = 0
        else: 
            if sprite.direction.y < 0:
                sprite.rect.top = tile.bottom
                sprite.direction.y = 1
            else:
                if ramp_dir == 'left':
                    rel_x = max(0, min(sprite.rect.right - tile.left, TILE_SIZE)) 
                    sprite.rect.bottom = tile.top + (TILE_SIZE - rel_x)
                else:
                    rel_x = max(0, min(sprite.rect.left - tile.left, TILE_SIZE))
                    sprite.rect.bottom = tile.top + rel_x
                    
                if not sprite.on_ground:
                    sprite.on_ground = True
                    sprite.direction.y = 0
                    sprite.state = 'walking' if sprite.direction.x else 'idle'
    
    def get_y_at_ramp_x(self):
        pass

    def check_sprite_underwater(self, sprite):
        sprite_tile_w, sprite_tile_h = pg.Vector2(sprite.rect.size) // TILE_SIZE
        sprite_tile_x, sprite_tile_y = sprite.rect.midtop[0] // TILE_SIZE, sprite.rect.midtop[1] // TILE_SIZE
        sprite.underwater = all(
            self.world_gen.tile_map[sprite_tile_x + x, sprite_tile_y + y] == self.world_gen.names_to_ids['water']
            for x in range(int(sprite_tile_w)) for y in range(int(sprite_tile_h) - 1)
        )
        if sprite.underwater:
            if sprite.gravity == sprite.default_gravity:
                sprite.gravity //= 10

            if sprite.jump_height == sprite.default_jump_height:
                sprite.jump_height *= 0.4
        else:
            sprite.gravity = sprite.default_gravity
            sprite.jump_height = sprite.default_jump_height
            sprite.oxygen_lvl = sprite.max_oxygen_lvl

class CollisionMap:
    def __init__(self, world_gen):
        self.world_gen = world_gen

        self.map = self.init_map()

    def init_map(self):
        map = {}
        for x in range(MAP_SIZE[0]):
            for y in range(MAP_SIZE[1]):
                if self.world_gen.tile_map[x, y] != self.world_gen.names_to_ids['air']:
                    map[x, y] = pg.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        return map

    def get_solid_tiles_near(self, sprite):
        rects = []
        min_tile_xy, max_tile_xy = pg.Vector2(sprite.rect.topleft) // TILE_SIZE, pg.Vector2(sprite.rect.bottomright) // TILE_SIZE
        for tile_x in range(int(min_tile_xy.x), int(max_tile_xy.x) + 1):
            for tile_y in range(int(min_tile_xy.y), int(max_tile_xy.y) + 1):
                if (tile_x, tile_y) in self.map:
                    rects.append(self.map[(tile_x, tile_y)])
        return rects

    def update_map(self, tile_coords, add_tile=False, remove_tile=False):
        rect = pg.Rect(tile_coords[0] * TILE_SIZE, tile_coords[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE)    
        if tile_coords in self.map: 
            if add_tile and rect not in self.map[tile_coords]:
                self.map[tile_coords].append(rect)

            elif remove_tile and rect in self.map[tile_coords]:
                # sprites could occasionally pass through tiles with a graphic still being rendered
                if self.world_gen.tile_map[tile_coords] == self.world_gen.names_to_ids['air']:
                    self.map[tile_coords].remove(rect)