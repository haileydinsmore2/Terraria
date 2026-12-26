import pygame as pg
from random import choice, randint
import re
from os.path import join
from settings import TILE_SIZE, TOOLS, Z_LAYERS, RES
from player import Player
from mining import Mining
from crafting import Crafting
from nature_sprites import Tree, Cloud
from sprite_movement import SpriteMovement

class SpriteManager:
    def __init__(self, assets, cam, world_gen, input, save_data):
        self.assets = assets
        self.cam = cam
        self.world_gen = world_gen
        self.player = None # not initialized yet
        self.save_data = save_data

        self.all_sprites = pg.sprite.Group()
        self.active_sprites = pg.sprite.Group() # has an update method
        self.animated_sprites = pg.sprite.Group()
        self.villager_sprites = pg.sprite.Group()
        self.nature_sprites = pg.sprite.Group()
        self.cloud_sprites = pg.sprite.Group()
        self.tree_sprites = pg.sprite.Group()
        self.item_sprites = pg.sprite.Group()
        self.all_groups = {k: v for k, v in vars(self).items() if isinstance(v, pg.sprite.Group)}

        self.sprite_movement = SpriteMovement(world_gen, input.keyboard, self.player)

        self.mining = Mining(input, world_gen, self)
        
        self.crafting = Crafting()
    
    def init_trees(self):
        imgs = list(self.assets.load_folder(join('..', 'graphics', 'terrain', 'trees', self.world_gen.current_biome)).values())
        wood_img = self.assets.get_img('../graphics/materials/wood.png') #TODO: add different wood graphics depending on the biome
        for tile_xy in self.save_data['tree map'][self.world_gen.current_biome] if self.save_data else self.world_gen.tree_gen.map[self.world_gen.current_biome]:
            Tree(
                pg.Vector2(tile_xy) * TILE_SIZE,
                choice(imgs), 
                (self.all_sprites, self.nature_sprites, self.tree_sprites), 
                Z_LAYERS['bg'], 
                tile_xy,
                wood_img, 
                (self.all_sprites, self.active_sprites, self.nature_sprites, self.item_sprites), 
                self.save_data
            )

    def init_placed_items(self):
        for item, tiles_covered in self.item_placement.items(): 
            for xy in tiles_covered:
               self.items_init_when_placed[item](**self.get_cls_init_params(item, xy))

    def update_clouds(self):
        if not self.cloud_sprites:
            surface_lvl = int(self.world_gen.height_map[self.player.rect.x // TILE_SIZE]) # converting to an int to avoid an integer out of bounds error when moving the clouds up
            if self.player.rect.y // TILE_SIZE < surface_lvl:
                imgs = self.assets.get_folder(join('..', 'graphics', 'weather', 'clouds')).files
                start_x = self.player.rect.x + (RES[0] // 2)
                for i in range(randint(10, 15)):
                    Cloud(
                        pg.Vector2(start_x + (50 * (i + 1)), surface_lvl + randint(-2000, -1500)),
                        imgs[randint(0, len(imgs) - 1)],
                        Z_LAYERS['clouds'], 
                        [self.all_sprites, self.nature_sprites, self.cloud_sprites], 
                        randint(1, 3),
                    )

    @staticmethod
    def get_tool_strength(spr):
        if spr.item_holding:
            material, tool = spr.item_holding.split()
            return TOOLS[tool][material]['strength']
        return spr.arm_strength
    
    @staticmethod
    def end_action(spr):
        spr.state = 'idle'
        idle_img = spr.frames['idle'][0]
        spr.image = idle_img if spr.facing_left else pg.transform.flip(idle_img, True, False)

    def pick_up_item(self, obj, name, amount=1):
        for spr in self.get_sprites_in_radius(obj.rect, self.human_sprites):
            inv = spr.inventory
            if spr.rect.colliderect(obj.rect) and not (name in inv.contents.keys() and inv.contents[name]['amount'] == inv.slot_capacity[name]):
                inv.add_item(name, amount)
                self.ui.render_new_item_name(name, obj.rect, amount)
                obj.kill()
                return

    def get_sprites_in_radius(self, rect, group, x_dist=(RES[0] // 2), y_dist=(RES[1] // 2)):
        return [spr for spr in group if self.rect_in_sprite_radius(spr, rect, x_dist, y_dist)]
    
    def rect_in_sprite_radius(self, spr, rect, x_dist, y_dist, spr_world_space=True, rect_world_space=True):
        spr_xy = spr.rect.center if spr_world_space else spr.rect.center + self.cam_offset
        rect_xy = rect.center if rect_world_space else rect.center + self.cam_offset
        return abs(spr_xy[0] - rect_xy[0]) < x_dist and abs(spr_xy[1] - rect_xy[1]) < y_dist
    
    def get_sprite_groups(self, sprite):
        return set(group for group in self.all_groups.values() if sprite in group)

    def check_dir_flip(self, sprite):
        if sprite.rect.collidepoint(self.mouse.xy_world) and self.keyboard.pressed_keys[self.keyboard.key_bindings['rotate item']]:
            sprite.image = pg.transform.flip(sprite.image, True, False)
            sprite.direction = 'left' if sprite.direction in {'right', None} else 'right'

    def get_cls_init_params(self, name, tiles_covered, save_idx=None):
        tile_x, tile_y = tiles_covered if isinstance(tiles_covered, tuple) else tiles_covered[0] # only extract the topleft coordinate for multi-tile items
        params = {
            'save_data': self.save_data['sprites'][name][save_idx] if self.save_data else None,
            'xy': (tile_x * TILE_SIZE, tile_y * TILE_SIZE), 
            'image': self.assets['graphics'][name], 
            'sprite_groups': [self.all_sprites, self.active_sprites, self.mech_sprites, self.sprites_with_ui], 
        }
        return params
    
    @staticmethod
    def cls_name_to_str(cls):
        return re.sub(r'(?<!^)(?=[A-Z])', ' ', cls.__name__).lower()

    def update(self, dt):
        for sprite in self.active_sprites:
            sprite.update(dt)
            self.sprite_movement.update(sprite, dt)

        self.mining.update(dt)
        self.update_clouds()