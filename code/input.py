import pygame as pg

from settings import TILE_SIZE

class Input:
    def __init__(self, cam_offset):
        self.mouse = Mouse(cam_offset)
        self.keyboard = Keyboard()

    def update(self):
        self.mouse.update_click_states()
        self.keyboard.update()
        
class Keyboard:
    def __init__(self):
        self.held_keys, self.pressed_keys = None, None
        self.num_keys = {pg.K_0 + num for num in range(10)}
        self.key_map = {key: (key - pg.K_0 - 1) % 10 for key in self.num_keys} # maps the ascii value to the number pressed
        self.key_bindings = {
            'move left': pg.K_a,
            'move right': pg.K_d,
            'jump': pg.K_SPACE,
            'mine': pg.K_s,
            'expand inv ui': pg.K_i,
            'toggle inv ui': pg.K_j,
            'toggle craft window ui': pg.K_c,
            'toggle mini map ui': pg.K_m,
            'close ui window': pg.K_u,
            'put item back in inv': pg.K_q,
            'drop item': pg.K_x,
        }

    @property
    def dx(self):
        return self.held_keys[self.key_bindings['move right']] - self.held_keys[self.key_bindings['move left']]

    def update(self):
        self.held_keys = pg.key.get_pressed()
        self.pressed_keys = pg.key.get_just_pressed()

class Mouse:
    def __init__(self, cam_offset):
        self.cam_offset = cam_offset

        self.buttons_pressed, self.buttons_held = {'left': False, 'right': False}, {'left': False, 'right': False}
    
    @property
    def xy_screen(self):
        return pg.Vector2(pg.mouse.get_pos())

    @property
    def xy_world(self):
        return self.xy_screen + self.cam_offset
    
    @property
    def xy_tile(self):
        return self.xy_world // TILE_SIZE
    
    @property
    def moving(self):
        return pg.mouse.get_rel() != (0, 0)
        
    def update_click_states(self):
        clicked, held = pg.mouse.get_just_pressed(), pg.mouse.get_pressed()
        self.buttons_pressed['left'], self.buttons_pressed['right'] = clicked[0], clicked[2]
        self.buttons_held['left'], self.buttons_held['right'] = held[0], held[2]