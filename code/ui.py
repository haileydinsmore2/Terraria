import pygame as pg
from os.path import join

from settings import RES, TILE_SIZE
from mini_map import MiniMap
from craft_window import CraftWindow
from inventory_ui import InventoryUI

class UI:
    def __init__(self, screen, cam, input, proc_gen, player, assets, save_data):
        self.screen = screen
        self.cam = cam
        self.input = input
        self.player = player
        self.assets = assets

        self.active_item_names = []

        self.mini_map = MiniMap(self, screen, proc_gen, player, save_data)

        self.mouse_grid = MouseGrid(input.mouse, screen, self)

        self.inv_ui = InventoryUI(self, screen, player, input)

        self.craft_window = CraftWindow(self)

        self.heart_surf = assets.get_img(join('..', 'graphics', 'ui', 'icons', 'heart.png'))
        self.heart_width = self.heart_surf.get_width()
        self.heart_y = 5
        self.heart_start_x = RES[0] - self.heart_y
        self.heart_padding = 25

        self.oxygen_icon = assets.get_img(join('..', 'graphics', 'ui', 'icons', 'oxygen.png'))
        self.oxygen_icon_w, self.oxygen_icon_h = self.oxygen_icon.get_size()

    def gen_outline(self, rect, color='black', width=1, padding=None, radius=0):
        if padding is None:
            padding = width

        outline = pg.Rect(rect.topleft - pg.Vector2(padding), rect.size + pg.Vector2(padding * 2))
        pg.draw.rect(self.screen, color, outline, width, radius)

    def gen_bg(self, rect, color, alpha=100):
        img = pg.Surface(rect.size)
        img.fill(color)
        img.set_alpha(alpha)
        self.screen.blit(img, rect)

    def render_inv_item_name(self, rect, name):
        if rect.collidepoint(pg.mouse.get_pos()):
            #font = self.assets['fonts']['item label'].render(name, True, self.assets['colors']['text'])
            #self.screen.blit(font, font.get_rect(topleft = rect.bottomleft))
            pass

    def render_new_item_name(self, item_name, item_rect, amount):
       # color = self.assets['colors']['text']
        #item_total = self.inventory.contents[item_name]['amount']
        #world_coords = pg.Vector2(item_rect.midtop)
        #self.active_item_names.append(
        #    ItemName(item_name, color, 255, self.assets['fonts']['item label'].render(f'+{amount} {item_name} ({item_total})', True, color), self.screen, 
        #             self.cam.offset, world_coords, Alarm(2000)))
        pass

    def update_item_name_data(self):
        for index, cls in enumerate(self.active_item_names):
            cls.update(index)

        self.active_item_names = [cls for cls in self.active_item_names if cls.alarm.running]

    def get_scaled_image(self, img, item_name, width, height, padding=0):
        bounding_box = (width - (padding * 2), height - (padding * 2))
        aspect_ratio = min(img.width / bounding_box[0], img.height / bounding_box[1]) # avoid stretching an image too wide/tall
        scale = (min(bounding_box[0], img.width * aspect_ratio), min(bounding_box[1], img.height * aspect_ratio))
        return pg.transform.scale(img, scale)

    def get_grid_xy(self):
        return ((pg.Vector2(self.input.mouse.xy_world) // TILE_SIZE) * TILE_SIZE) - self.cam.offset
    
    def update_render_states(self):
        keyboard = self.input.keyboard
        if keyboard.pressed_keys[keyboard.key_bindings['expand inv ui']]:
            self.inv_ui.expand = not self.inv_ui.expand
            self.inv_ui.update_dimensions()

        elif keyboard.pressed_keys[keyboard.key_bindings['toggle inv ui']]:
            self.inv_ui.visible = not self.inv_ui.visible

        elif keyboard.pressed_keys[keyboard.key_bindings['toggle craft window ui']]:
            self.craft_window.opened = self.inv_ui.expand = not self.craft_window.opened
            self.inv_ui.update_dimensions()

        elif keyboard.pressed_keys[keyboard.key_bindings['toggle mini map ui']]:
            self.mini_map.visible = not self.mini_map.visible

    def render_item_amount(self, amount, xy, add_x_offset=True):
        #image = self.asset_manager.fonts['number'].render(str(amount), False, self.asset_manager.colors['text'])
        #x_offset = 0
        #if add_x_offset: # making it optional in case the amount will never reach a lengthy value
            #num_digits = len(str(amount))
            #x_offset = 5 * (num_digits - 2) if num_digits > 2 else 0 # move 3+ digit values to the left by 5px for every remaining digit 
        #rect = image.get_rect(center = (coords[0] + x_offset, coords[1] - 2))
       # self.gen_bg(rect)
        #self.screen.blit(image, rect)
        pass

    def render_hearts(self):
        for i in range(self.player.hp):
            self.screen.blit(self.heart_surf, (self.heart_start_x - (self.heart_width + (self.heart_padding * i)), self.heart_y))

    def render_oxygen_icons(self):
        x_padding = self.oxygen_icon_w * (self.player.oxygen_lvl // 2)
        for i in range(self.player.oxygen_lvl):
            self.screen.blit(self.oxygen_icon, self.player.rect.midtop - self.cam.offset + pg.Vector2((self.oxygen_icon_w * i) - x_padding, -self.oxygen_icon_h)) 

    def update(self):
        self.update_render_states()
        self.update_item_name_data()
        self.mouse_grid.update()
        self.mini_map.update()
        self.craft_window.update() # keep above the inventory ui otherwise item names may be rendered behind the window
        self.inv_ui.update()
        self.render_hearts()
        if self.player.underwater:
            self.render_oxygen_icons()
            
class MouseGrid:
    def __init__(self, mouse, screen, ui):
        self.mouse = mouse
        self.screen = screen
        self.ui = ui

        self.tile_w, self.tile_h = 3, 3

    def render_grid(self):
        if self.mouse.moving or self.mouse.buttons_pressed['left']:
            topleft = self.ui.get_grid_xy()
            for x in range(self.tile_w):
                for y in range(self.tile_h):
                    cell_surf = pg.Surface((TILE_SIZE, TILE_SIZE), pg.SRCALPHA)
                    cell_surf.fill((0, 0, 0, 0))
                    pg.draw.rect(cell_surf, (255, 255, 255, 10), (0, 0, TILE_SIZE, TILE_SIZE), 1) # (0, 0) is relative to the topleft of cell_surf 
                    self.screen.blit(cell_surf, cell_surf.get_rect(topleft=topleft + pg.Vector2(x * TILE_SIZE, y * TILE_SIZE)))

    def update(self):
        self.render_grid()

class ItemName:
    def __init__(self, name, color, alpha, font, xy, alarm):
        self.name = name
        self.color = color
        self.alpha = alpha
        self.font = font
        self.xy = xy
        self.alarm = alarm

    def update(self, index):
        if not self.alarm.running:
            self.alarm.start()
            return

        self.alarm.update()    
        self.alpha = max(0, self.alpha - 2)
        self.font.set_alpha(self.alpha)
        self.screen.blit(self.font, self.font.get_rect(midbottom=self.xy))
        self.xy_world[1] -= index + 1 # move north across the screen