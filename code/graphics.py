import pygame as pg
from random import randint
from math import floor, ceil, sin
from os.path import join

from settings import *
from weather import Weather
from chunk_manager import ChunkManager

class Graphics:
    def __init__(self, screen, sprite_manager, assets, proc_gen, cam, player, save_data):
        self.screen = screen
        self.sprite_manager = sprite_manager
        self.proc_gen = proc_gen
        self.cam = cam
        self.player = player

        self.terrain_graphics = TerrainGraphics(screen, assets, proc_gen, cam, player, sprite_manager)

        self.tool_animation = ToolAnimation()

        self.weather = Weather(screen, save_data)

    def animate_sprite(self, sprite, dt):
        if sprite.state == 'falling':
            sprite.state = 'jumping' # uses the same image

        if sprite.state not in {'idle', 'mining', 'chopping'}:
            sprite.frame_index += sprite.animation_speed[sprite.state] * dt
            if self.flip_sprite_x(sprite):
                sprite.facing_left = not sprite.facing_left

            frames = sprite.frames.subfolders[sprite.state].files
            sprite.image = pg.transform.flip(frames[int(sprite.frame_index % len(frames))], not sprite.facing_left, False)
        else:
            image = sprite.frames.subfolders['idle'].files[0]
            # added 'and sprite.facing_left' to prevent flipping left after lifting the right key
            sprite.image = image if not self.flip_sprite_x(sprite) and sprite.facing_left else pg.transform.flip(image, True, False)
        
    @staticmethod
    def flip_sprite_x(sprite):
        return (sprite.facing_left and sprite.direction.x > 0) or (not sprite.facing_left and sprite.direction.x < 0)
        
    def render_sprites(self, dt):
        for sprite in sorted(self.sprite_manager.all_sprites, key=lambda sprite: sprite.z):
            self.screen.blit(sprite.image, sprite.rect.topleft - self.cam.offset)
            if groups := self.sprite_manager.get_sprite_groups(sprite): # the sprite isn't just a member of all_sprites
                self.render_group_action(groups, sprite, dt)
            
    def render_group_action(self, groups, sprite, dt):
        if self.sprite_manager.animated_sprites in groups:
            self.animate_sprite(sprite, dt)
        # TODO: this may need to be updated if more sprites can also hold objects
        if self.sprite_manager.villager_sprites in groups:
            self.render_item_held(dt)

    def render_item_held(self, dt):
        # TODO: this is unfinished
        for sprite in self.sprite_manager.villager_sprites:
            if sprite.item_holding:
                if item_category := self.get_item_category(sprite):
                    if item_category in self.item_render_states.keys() and sprite.state in self.item_render_states[item_category]:
                        image = pg.transform.flip(self.graphics[item_category][sprite.item_holding], sprite.facing_left, False)
                        image_frame = self.get_item_animation(sprite, item_category, image, dt) # get the item's animation when in use
                        coords = sprite.rect.center - self.cam.offset + self.get_item_offset(item_category, sprite.facing_left)
                        rect = image_frame.get_rect(center=coords) if image_frame else image.get_rect(center=coords)
                        self.screen.blit(image_frame if image_frame else image, rect)

    @staticmethod
    def get_item_category(sprite):
        return sprite.item_holding.split()[-1] if ' ' in sprite.item_holding else None

    def get_item_animation(self, sprite, category, image, dt):
        match category:
            case 'pickaxe' | 'axe':
                if sprite.state in {'mining', 'chopping'}:
                    image = self.tool_animation.get_rotation(sprite, image, dt)
                    return image
        return image
    
    @staticmethod
    def get_item_offset(category, facing_left):
        '''align the item with the sprite's arm'''
        match category:
            case 'pickaxe':
                return pg.Vector2(3 if facing_left else -3, 6) 
            case 'axe':
                return pg.Vector2(2 if facing_left else -2, -4)

    def update(self, dt):
        self.cam.update(self.player.rect.center)
        self.weather.update() # update the weather before the terrain to keep the sky behind the rest of the world
        self.terrain_graphics.update()

class TerrainGraphics:
    def __init__(self, screen, assets, proc_gen, cam, player, sprite_manager):
        self.screen = screen
        self.assets = assets
        self.proc_gen = proc_gen
        self.player = player
        self.sprite_manager = sprite_manager

        self.current_biome = proc_gen.current_biome # keeping a separate attribute to know when the player enters a new biome
        self.biome_x_offsets = {biome: proc_gen.biome_order[biome] * BIOME_WIDTH * TILE_SIZE for biome in proc_gen.biome_order}
        self.elevation_data = self.get_elevation_data()

        #self.biome_transition = BiomeTransition(self, self.render_bg_images)

        self.chunk_manager = ChunkManager(proc_gen, cam, screen, assets)

    # TODO: this is being called too many times
    def get_tile_type(self, x, y):
        name = self.proc_gen.ids_to_names.get(self.proc_gen.tile_map[x, y])
        if name == 'tree base':
            return 'dirt'
        return name if name in TILES.keys() | RAMPS else None

    def get_terrain_type(self) -> str:
        '''just for getting a specific wall variant but could become more modular'''
        match self.current_biome:
            case 'highlands':
                return 'stone'

            case 'taiga':
                return 'dirt' if randint(0, 10) < 6 else 'stone'

            case 'desert':
                return 'sandstone'

            case 'underworld':
                return 'magma'

    def get_elevation_data(self):
        elev_params = BIOMES[self.current_biome]['elevation']
        top, bottom = elev_params['top'], elev_params['bottom']
        elev_data = {
            'range': (bottom - top) * TILE_SIZE,
            'underground span': (MAP_SIZE[1] * TILE_SIZE) - (bottom * TILE_SIZE), # minimum number of tiles from the bottom of the map to the surface
        }
        elev_data['landscape base'] = (bottom * TILE_SIZE) - (elev_data['range'] // 2.5)
        return elev_data

    def render_bg_images(self, bg_type):
        base_y = self.elevation_data['landscape base']
        images = list(self.assets.get_folder(join('..', 'graphics', 'backgrounds', self.proc_gen.current_biome, bg_type)).files.values())
        num_layers = len(images)
        x_offset = self.biome_x_offsets[self.proc_gen.current_biome]
        for i in range(num_layers):
            image = images[i]
            image_width, image_height = image.get_width(), image.get_height()
            num_images_x = ceil(RES[0] / image_width) + 2

            if bg_type == 'landscape':
                layer_index = num_layers - i - 1
                layer_offset_y = ((image_height // 4) * layer_index) + image_height
                parallax_factor = 1.0 if num_layers < 2 else (i + 1) / num_layers
                scroll_x = self.cam.offset.x * parallax_factor
                start_x = floor((scroll_x - x_offset) / image_width)
                for x in range(start_x, start_x + num_images_x):
                    self.screen.blit(image, ((x_offset + x * image_width) - scroll_x, base_y - layer_offset_y - self.cam.offset.y))  
            else: # underground
                start_x = floor((self.cam.offset.x - x_offset) / image_width)
                dist_y = self.elevation_data['underground span']
                layer_dist_y = ceil(dist_y / num_layers)
                num_images_y = ceil(layer_dist_y / image_height)
                for x in range(start_x, start_x + num_images_x):
                    for y in range(num_images_y):
                        self.screen.blit(image, (x_offset + (image_width * x), base_y + (image_height * y)) - self.cam.offset)
    
    # in a separate method from render_tiles to render in front of the player
    def render_water(self):
        for chunk in self.chunk_mgr.visible_chunks:
            for (x, y) in chunk:
                if self.proc_gen.tile_map[min(MAP_SIZE[0] - 1, x), min(MAP_SIZE[1] - 1, y)] == self.proc_gen.names_to_ids['water']:
                    self.screen.blit(
                        self.assets.get_image(join('..', 'graphics', 'terrain', 'tiles', 'water')), 
                        pg.Vector2(min(MAP_SIZE[0] - 1, x), min(MAP_SIZE[1] - 1, y)) - self.cam.offset
                    )

    def get_mined_tile_image(self, x, y, image=None):
        '''reduce the opacity of a given tile as it's mined away'''
        if not image:
            image = self.assets.get_image(join('..', 'graphics', 'terrain', 'tiles', f'{self.get_tile_type(x, y)}')).copy()
        
        image.set_alpha(170)
        return image

    def get_biome_status(self):
        if self.current_biome != self.proc_gen.current_biome:
            #self.biome_transition.previous_biome = self.current_biome
            self.current_biome = self.proc_gen.current_biome
            #self.biome_transition.active = True
            self.elevation_data = self.get_elevation_data()
            if not self.player.biomes_visited[self.current_biome]:
                self.player.biomes_visited[self.current_biome] = True
                if 'tree probs' in BIOMES[self.current_biome]:
                    self.sprite_manager.init_trees()

    def update(self):
        self.get_biome_status()
        #if self.biome_transition.active:
            #self.biome_transition.run()
        #else:
            #self.render_bg_images('landscape')
            #self.render_bg_images('underground')
        self.chunk_manager.draw()

class BiomeTransition:
    '''fade the new/old graphics in/out when crossing the border between biomes'''
    def __init__(self, assets, render_bg_images):
        self.assets = assets
        self.render_bg_images = render_bg_images

        self.active = False
        self.prev_biome = None
        self.bg_types = ('landscape', 'underground')
        self.alphas_init = False
        self.alpha_factor = 3
        self.current_biome_min_alpha = 50
        
    def init_alphas(self):
        for bg_type in self.bg_types:
            for image in self.asset_mgr.get_folder(join('..', 'graphics', 'backgrounds', self.prev_biome, bg_type)).files.values():
                image.set_alpha(255) 

            for image in self.asset_mgr.get_folder(join('..', 'graphics', 'backgrounds', self.proc_gen.current_biome, bg_type)).files.values():
                image.set_alpha(self.current_biome_min_alpha) 

            self.alphas_init = True

    def run(self):
        if not self.alphas_init:
            self.init_alphas()
            return

        for bg_type in self.bg_types:
            prev_biome_images = list(self.asset_mgr.get_folder(join('..', 'graphics', 'backgrounds', self.prev_biome, bg_type)).files.values())
            cur_biome_images = list(self.asset_mgr.get_folder(join('..', 'graphics', 'backgrounds', self.proc_gen.current_biome, bg_type)).files.values())
            for image in prev_biome_images:
                new_alpha = max(0, image.get_alpha() - self.alpha_factor)
                image.set_alpha(new_alpha)
                self.active = new_alpha > 0 
            
            for image in cur_biome_images:
                new_alpha = min(255, image.get_alpha() + self.alpha_factor)
                image.set_alpha(new_alpha)
                self.active = new_alpha < 255
            
            self.render_bg_images(bg_type, self.proc_gen.current_biome, prev_biome_images)
            self.render_bg_images(bg_type, self.proc_gen.current_biome, cur_biome_images)
            
        if not self.active:
            self.alphas_init = False

class ToolAnimation:    
    @staticmethod
    def get_rotation(sprite, image, dt):
        angle = 45 * sin(dt * 10)
        return pg.transform.rotate(image, -angle if not sprite.facing_left else angle) # negative angles rotate clockwise