from settings import TILE_SIZE, MAP_SIZE
from collision_detection import CollisionDetection, CollisionMap

from math import ceil

class SpriteMovement:
    def __init__(self, world_gen, keyboard, player):
        self.world_gen = world_gen
        self.keyboard = keyboard
        self.player = player

        self.collision_map = CollisionMap(world_gen)

        self.collision_detection = CollisionDetection(self, self.collision_map, world_gen)

        self.velocity_update_rate = 0.1
        self.max_velocity = 5

    #TODO: update only the tiles in get_tiles_near that changed instead of recalculating all the surrounding tiles
    def move_sprite(self, sprite, dt):
        if sprite.on_ground:
            self.check_jump(sprite, dt)
        
        sprite.direction.x = self.keyboard.dx
        if sprite.direction.x:
            if sprite.underwater:
                sprite.direction.x *= 0.3

            if not sprite.direction.y:
                sprite.state = 'walking'

            self.move_sprite_x(sprite, dt)
        else:
            if sprite.state == 'walking':
                sprite.state = 'idle'
                sprite.frame_index = 0

        if sprite.direction.y:
            self.move_sprite_y(sprite, dt)
        
    def move_sprite_x(self, sprite, dt):
        if sprite.direction.x > 0:
            sprite.rect.right = min(sprite.rect.right + (sprite.direction.x * sprite.move_speed * dt), MAP_SIZE[0] * TILE_SIZE)
        else:
            sprite.rect.left = max(0, sprite.rect.left + (sprite.direction.x * sprite.move_speed * dt))
    
        if abs(sprite.rect.x - sprite.xy_at_last_tile_check[0]) >= TILE_SIZE:
            sprite.xy_at_last_tile_check[0] = sprite.rect.x
            sprite.solid_tiles_near = self.collision_map.get_solid_tiles_near(sprite)

        self.collision_detection.check_tile_collision(sprite, 'x')
    
    def move_sprite_y(self, sprite, dt):
        sprite.velocity = min(sprite.velocity + self.velocity_update_rate, self.max_velocity)
        if sprite.state == 'jumping':
            sprite.current_jump_height = sprite.jump_start_y - sprite.rect.bottom
            if sprite.current_jump_height >= sprite.jump_height:
                sprite.direction.y = 1
                sprite.state = 'falling'
                sprite.velocity = 1
                sprite.current_jump_height = 0

        sprite.rect.bottom = min(sprite.rect.bottom + (sprite.direction.y * sprite.velocity * sprite.gravity * dt), MAP_SIZE[1] * TILE_SIZE)
        if abs(sprite.rect.y - sprite.xy_at_last_tile_check[1]) >= TILE_SIZE:
            sprite.xy_at_last_tile_check[1] = sprite.rect.y
            sprite.solid_tiles_near = self.collision_map.get_solid_tiles_near(sprite)

        self.collision_detection.check_tile_collision(sprite, 'y')
       
    def check_jump(self, sprite, dt):
        if self.keyboard.pressed_keys[self.keyboard.key_bindings['jump']] and sprite.on_ground:
            sprite.direction.y = -1
            sprite.on_ground = False
            sprite.state = 'jumping'
            sprite.jump_start_y = sprite.rect.bottom

    def step_over_tile(self, sprite, tile_x, tile_y):
        if not sprite.direction.y:
            above_tiles = []
            for i in range(1, ceil(sprite.rect.height / TILE_SIZE)):
                above_tiles.append(self.world_gen.tile_map[tile_x, tile_y - i]) 

            return all(tile_id == self.world_gen.names_to_ids['air'] for tile_id in above_tiles)
        return False

    def update(self, sprite, dt):
        self.move_sprite(sprite, dt)