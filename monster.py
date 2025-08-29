from random import sample
from setting import *
class Creature:
    def get_data(self, name):
        self.name = name
        self.element = MONSTER_DATA[name]['element']
        self._health = self.max_health = MONSTER_DATA[name]['health']
        self.abilities = sample(list(ABILITIES_DATA.keys()), 4)

    @property
    def health(self):
        return self._health
    @health.setter
    def health(self,value):
        self._health = min(self.max_health,max(0,value))



class Monster(pygame.sprite.Sprite, Creature):
    def __init__(self, name, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(bottomleft=(100, WINDOW_HEIGHT))
        self.get_data(name)


    def __repr__(self):
        return f'{self.name}: {self.health} / {self.max_health}'


class Opponent(pygame.sprite.Sprite, Creature):
    def __init__(self, name, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(midbottom=(WINDOW_WIDTH - 250, 300))
        self.get_data(name)
class AnimationSprite(pygame.sprite.Sprite):
    def __init__(self,target,frames ,groups):
        super().__init__(groups)
        self.frame,self.frame_index = frames,0
        self.image = self.frame[self.frame_index]
        self.rect = self.image.get_rect(center = target.rect.center)

    def update(self,dt):
        self.frame_index += 5 * dt
        if self.frame_index < len(self.frame):
            self.image = self.frame[int(self.frame_index)]
        else:
            self.kill()
