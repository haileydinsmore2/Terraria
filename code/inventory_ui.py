import pygame as pg

from settings import TILE_SIZE
from item_drag import ItemDrag

class InventoryUI:
    def __init__(self, ui, screen, player, input):  
        self.ui = ui
        self.screen = screen
        self.player = player

        self.num_cols, self.num_slots = 8, player.inv.num_slots
        self.num_rows, self.num_rows_visible = self.num_slots // self.num_cols, 1
        self.slot_outline_width = 1
        self.slot_size = ui.mini_map.rect.width // self.num_cols
        self.slot_bg_alpha = 100
        self.icon_padding = pg.Vector2(self.slot_size - TILE_SIZE) // 2
        self.slot_outline_color, self.slot_shadow_color = 'darkorchid4', 'mediumorchid'

        self.slot_highlight_surf = pg.Surface(pg.Vector2(self.slot_size) - pg.Vector2(self.slot_outline_width * 2))
        self.slot_highlight_surf.fill('mediumpurple1')
        self.slot_highlight_surf.set_alpha(125)
        
        self.visible, self.expand = True, False
        self.outline_rect = pg.Rect(
            pg.Vector2(ui.mini_map.rect.bottomleft) + pg.Vector2(0, ui.mini_map.outline_offset + self.slot_outline_width), 
            pg.Vector2(self.slot_size * self.num_cols, self.slot_size * self.num_rows_visible)
        )
        
        #self.item_drag = ItemDrag(ui, self, input)

    def update_dimensions(self):
        if self.expand:
            self.num_rows_visible = self.num_rows
            self.outline_rect.height = self.num_rows_visible * self.slot_size
        else:
            self.num_rows_visible = 1
            self.outline_rect.height = self.slot_size

    def render_slots(self):
        for x in range(self.num_cols):
            for y in range(self.num_rows_visible):
                slot = pg.Rect(self.outline_rect.topleft + pg.Vector2(x * self.slot_size, y * self.slot_size), (self.slot_size, self.slot_size))
                pg.draw.rect(self.screen, 'darkorchid4', slot, self.slot_outline_width, border_radius=2)
                if slot.collidepoint(pg.mouse.get_pos()):
                    self.screen.blit(self.slot_highlight_surf, self.slot_highlight_surf.get_rect(topleft=slot.topleft))
                slot_shadow = pg.Rect(slot.topleft + pg.Vector2(self.slot_outline_width), slot.size)
                pg.draw.rect(self.screen, self.slot_shadow_color, slot_shadow, self.slot_outline_width, border_radius=2)
        
    def render_icons(self):
        inv_contents = list(self.player.inv.contents.items()) # storing in a list to avoid the 'dictionary size changed during iteration' error when removing placed items
        for item_name, item_data in inv_contents if self.expand else inv_contents[:self.max_idx_closed]:
            try:
                surf = self.get_item_surf(item_name)
                row, col = divmod(item_data['idx'], self.num_cols) # determine the slot an item corresponds to
                topleft = self.outline_rect.topleft + pg.Vector2(col * self.slot_size, row * self.slot_size)
                padding = (pg.Vector2(self.slot_size, self.slot_size) - surf.get_size()) // 2
                rect = surf.get_rect(topleft=topleft + padding)
                self.screen.blit(surf, rect)
                self.render_item_amount(item_data['amount'], topleft + padding)
                self.render_inv_item_name(rect, item_name)
            except KeyError:
                pass

    #def get_item_surf(self, name):
        #surf = self.game.asset_mgr.get_image(name)
        #return surf if surf.get_size() == self.icon_size else self.get_scaled_image(surf, name, *self.icon_size)

    def update(self):
        if self.visible:
            self.ui.gen_bg(self.outline_rect, self.slot_outline_color)
            self.render_slots()
            #self.render_icons()
            #self.item_drag.update()