import pygame as pg
from collections import defaultdict

from settings import TILES, TOOLS

class SpriteInventory:
    def __init__(self, sprite, save_data):
        self.sprite = sprite
        if save_data:
            self.contents = save_data['contents']
            self.index = save_data['index']
        else:
            self.contents = {}
            self.index, self.last_idx_with_item = 0, 0

        self.num_slots = 50
        self.slot_capacity = defaultdict(lambda: 999)
        self.set_slot_capacity()
        
    def set_slot_capacity(self):
        for tile in TILES.keys():
            self.slot_capacity[tile] = 9999 

        for tool in TOOLS.keys():
            self.slot_capacity[tool] = 99   

    def add_item(self, item, amount=1):
        items = self.contents.keys()
        if item not in items:
            if self.last_idx_with_item < self.num_slots:
                self.last_idx_with_item += 1
                self.contents[item] = {'amount': amount, 'index': self.last_idx_with_item}
        else:
            max_amount = amount
            if item in self.slot_capacity.keys():
                max_amount = min(amount, self.slot_capacity['item'] - self.contents[item]['amount'])
            self.contents[item]['amount'] += max_amount

        if not self.sprite.item_holding:
            self.sprite.item_holding = item
            self.index = self.contents[item]['index']
            
    def remove_item(self, item=None, amount=1):
        if item is None:
            item = self.sprite.item_holding
        if self.contents[item]['amount'] - amount >= 1:
            self.contents[item]['amount'] -= amount
        else:
            self.sprite.item_holding = None
            del self.contents[item]
            for i, (name, data) in enumerate(self.contents.items()):
                data['index'] = i

class PlayerInventory(SpriteInventory):
    def __init__(self, sprite, save_data):
        super().__init__(sprite, save_data)
         
    def get_idx_selection(self, keyboard):
        for key in keyboard.num_keys:
            if keyboard.pressed_keys[key]:
                self.index = keyboard.key_map[key]
                items = list(self.contents.keys())
                self.sprite.item_holding = items[self.index] if self.index < len(items) else None
                return