import pygame
from setting import *
from timer import *
from support import *
from monster import *
from random import choice
from ui import *


class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("POKEMON LITE")
        self.clock = pygame.time.Clock()
        self.running = True
        self.load_assets()
        self.player_active = True
        self.game_start = 'start'
        self.audio['music'].play(-1)


        self.all_sprites = pygame.sprite.Group()

        monster_names = sample(list(MONSTER_DATA.keys()), 5)
        self.player_monster = []
        for i, name in enumerate(monster_names):
            monster = Monster(name, self.back_surf[name], self.all_sprites)
            if i != 0:
                monster.kill()
            self.player_monster.append(monster)

        self.monster = self.player_monster[0]  # Active monster
        opponent = choice(list(MONSTER_DATA.keys()))
        self.opponent = Opponent(opponent, self.front_surf[opponent], self.all_sprites)
        self.ui = UI(self.monster, self.player_monster, self.simple_surf, self.get_input)
        self.opponent_ui = OpponentUI(self.opponent)
        self.timers = {'player_end': Timer(1000, func=self.opponent_turn),
                       'opponent_end': Timer(1000, func=self.player_turn)}

    def load_assets(self):
        self.back_surf = folder_importer('images', 'back')
        self.front_surf = folder_importer('images', 'front')
        self.bg_surf = folder_importer('images', 'other')
        self.simple_surf = folder_importer('images', 'simple')
        self.attack_frame = tile_importer(4, 'images', 'attacks')
        self.audio = audio_importer('audio')

    def get_input(self, state, data=None):
        if state == 'attack':
            self.apply_attack(self.opponent, data)
            self.player_active = False
            self.timers['player_end'].activate()
        elif state == 'switch':
            self.monster.kill()
            self.monster = data
            self.monster.add(self.all_sprites)
            self.ui.monster = self.monster
        elif state == 'heal':
            self.audio['green'].play()
            self.monster.health += 50
            AnimationSprite(self.monster,self.attack_frame['green'],self.all_sprites)

            self.player_active = False
            self.timers['player_end'].activate()
        elif state == 'escape':
            self.running = False
    def apply_attack(self, target, attack):
        attack_data = ABILITIES_DATA[attack]
        attack_element = attack_data['element']
        attack_multiplier = ELEMENT_DATA[attack_element][target.element]
        damage = attack_data['damage'] * attack_multiplier
        target.health -= damage
        AnimationSprite(target, self.attack_frame[attack_data['animation']], self.all_sprites)
        self.audio[attack_data['animation']].play()

        if target.health < 0:
            target.health = 0
    def opponent_turn(self):
        if self.opponent.health <= 0:
            self.player_active  = True
            self.opponent.kill()
            monster_name = choice(list(MONSTER_DATA.keys()))
            self.opponent = Opponent(monster_name,self.front_surf[monster_name],self.all_sprites)
            self.opponent_ui.monster = self.opponent
        else:
            attack = choice(self.opponent.abilities)
            self.apply_attack(self.monster, attack)
            self.timers['opponent_end'].activate()

    def player_turn(self):
        self.player_active = True
        if self.monster.health <= 0 :
            available_monster = [monster for monster in self.player_monster if monster.health > 0 ]
            if available_monster:
                self.monster.kill()
                self.monster = available_monster[0]
                self.all_sprites.add(self.monster)
                self.ui.monster = self.monster
            else:
                self.running = False

    def update_timer(self):
        for timer in self.timers.values():
            timer.update()

    def monster_floor(self):
        for sprite in self.all_sprites:
            if isinstance(sprite,Creature):
                floor_rect = self.bg_surf['floor'].get_rect(center=sprite.rect.midbottom + pygame.Vector2(0, -10))
                self.display_surface.blit(self.bg_surf['floor'], floor_rect)

    def starting_page(self):
        starting_font = pygame.font.Font(None, 50)
        text_surf = starting_font.render('START GAME', True, 'white')
        text_rect = text_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.display_surface.fill('Black')
        self.display_surface.blit(text_surf, text_rect)
        keys = pygame.key.get_pressed()

    def run(self):
        while self.running:
            dt = self.clock.tick() / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:   
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if self.game_start == 'start':
                        if event.key == pygame.K_SPACE:
                            self.game_start = 'game'
                        elif event.key == pygame.K_ESCAPE:
                            self.running = False

            if self.game_start == 'start':
                self.starting_page()
            elif self.game_start == 'game':
                self.update_timer()
                self.all_sprites.update(dt)

                if self.player_active:
                    self.ui.update()

                self.display_surface.blit(self.bg_surf['bg'], (0, 0))
                self.monster_floor()
                self.all_sprites.draw(self.display_surface)
                self.ui.draw()
                self.opponent_ui.draw()
            pygame.display.update()

        pygame.quit()


if __name__ == "__main__":

    game = Game()
    game.run()


