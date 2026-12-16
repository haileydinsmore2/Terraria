import pygame as pg
from random import randint, choice
from math import ceil

from settings import Z_LAYERS
from sprite_abcs import Sprite
from item_drop import ItemDrop
from alarm import Alarm

class Cloud(Sprite):
    def __init__(self, xy, image, sprite_groups, z, speed):
        super().__init__(xy, image, z, sprite_groups)
        self.speed = speed

    def move(self, dt):  
        self.rect.x -= self.speed * dt
        if self.rect.right <= 0:
            self.kill()
        
    def update(self, dt):
        self.move(dt)

class Tree(Sprite):
    def __init__(self, tile_xy, image, spr_groups, z, tree_map_xy, wood_img, wood_spr_groups, save_data):
        super().__init__(tile_xy, image, spr_groups, z)
        self.image = self.image.copy()
        self.tree_map_xy = tree_map_xy
        self.wood_img = wood_img
        self.wood_spr_groups = wood_spr_groups

        self.max_strength = 50
        self.current_strength = save_data['current strength'] if save_data else self.max_strength
        self.alpha = 255
        self.total_wood = ceil(self.image.height / 25)
        self.delay_alarm = Alarm(500) # prevents cut() from being called every frame

    def check_cut(self, spr):
        if self.input.mouse.buttons_held['left']:
            if spr.item_holding and spr.item_holding.split()[-1] == 'axe':
                if tree := next((t for t in self.spr_mgr.tree_sprites if self.spr_mgr.rect_in_sprite_radius(spr, t.rect) and \
                t.rect.collidepoint(self.input.mouse.xy_screen - self.cam.offset)), None):
                    tree.cut(spr)
    
    def cut(self, spr):
        self.delay_alarm.update()
        if not self.delay_alarm.running:
            spr.state = 'cutting'
            axe_material = spr.item_holding.split()[0]
            tool_strength = self.spr_mgr.get_tool_strength(spr)
            self.current_strength = max(0, self.current_strength - tool_strength)
            self.alpha = max(0, self.alpha - (self.alpha * (1 / (self.max_strength // tool_strength))))
            self.image.set_alpha(self.alpha)

            if self.current_strength == 0 and self.tree_map_xy in self.tree_obj_map:
                self.tree_obj_map.remove(self.tree_map_xy)  
                self.kill()
                spr.state = 'idle'
                self.drop_wood()
                return

            self.delay_alarm.start()
    
    def drop_wood(self):
        for i in range(self.total_wood):
            ItemDrop(
                pg.Vector2(choice([self.rect.left - randint(5, 15), self.rect.right + randint(5, 15)]), self.rect.top + (self.wood_img.height * i)),
                self.wood_img, 
                Z_LAYERS['main'], 
                self.wood_spr_groups, 
                self,
                pg.Vector2(randint(-1, 1), 1), 
                'wood'
            )

    def update(self, spr):
        self.check_cut(spr)

    def get_save_data(self):
        return {'current strength': self.current_strength}