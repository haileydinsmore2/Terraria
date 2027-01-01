from sprite_abcs import Sprite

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