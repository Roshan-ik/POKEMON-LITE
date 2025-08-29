import pygame.key

from setting import *


class UI:
    def __init__(self, monster, player_monster, simple_surf, get_input):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(None, 40)
        self.left = WINDOW_WIDTH / 2 - 100
        self.top = WINDOW_HEIGHT / 2 + 50
        self.monster = monster
        self.player_monster = player_monster
        self.simple_surf = simple_surf
        self.get_input = get_input

        self.last_key_time = 0
        self.key_delay = 200

        self.general_text = ['attack', 'heal', 'switch', 'escape', ]

        self.general_index = {'col': 0, 'row': 0}
        self.attack_index = {'col': 0, 'row': 0}
        self.switch_index = 0
        self.state = 'general'
        self.visible_monsters = 4

    def input(self):
        current_time = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()

        if self.state == 'general':
            if current_time - self.last_key_time > self.key_delay:
                moved = False
                if keys[pygame.K_DOWN]:
                    self.general_index['row'] += 1
                    moved = True
                elif keys[pygame.K_UP]:
                    self.general_index['row'] -= 1
                    moved = True
                elif keys[pygame.K_RIGHT]:
                    self.general_index['col'] += 1
                    moved = True
                elif keys[pygame.K_LEFT]:
                    self.general_index['col'] -= 1
                    moved = True
                elif keys[pygame.K_SPACE]:
                    # Handle space press for state change
                    selected_action = self.general_text[self.general_index['col'] + self.general_index['row'] * 2]
                    self.state = selected_action
                    moved = True

                if moved:
                    self.last_key_time = current_time

            self.general_index['row'] = max(0, min(self.general_index['row'], 1))  # Fixed: should be 1, not 2
            self.general_index['col'] = max(0, min(self.general_index['col'], 1))

        elif self.state == 'attack':
            if current_time - self.last_key_time > self.key_delay:
                moved = False
                if keys[pygame.K_DOWN]:
                    self.attack_index['row'] += 1
                    moved = True
                elif keys[pygame.K_UP]:
                    self.attack_index['row'] -= 1
                    moved = True
                elif keys[pygame.K_RIGHT]:
                    self.attack_index['col'] += 1
                    moved = True
                elif keys[pygame.K_LEFT]:
                    self.attack_index['col'] -= 1
                    moved = True
                elif keys[pygame.K_SPACE]:
                    attack = self.monster.abilities[self.attack_index['col'] + self.attack_index['row'] * 2]
                    self.get_input(self.state, attack)
                    self.state = 'general'
                    moved = True
                elif keys[pygame.K_ESCAPE] or keys[pygame.K_BACKSPACE]:
                    self.state = 'general'
                    moved = True

                if moved:
                    self.last_key_time = current_time

            self.attack_index['row'] = max(0, min(self.attack_index['row'], 1))
            self.attack_index['col'] = max(0, min(self.attack_index['col'], 1))

        elif self.state == 'switch':
            if self.available_monster:
                if current_time - self.last_key_time > self.key_delay:
                    moved = False
                    if keys[pygame.K_DOWN]:
                        self.switch_index += 1
                        moved = True
                    elif keys[pygame.K_UP]:
                        self.switch_index -= 1
                        moved = True
                    elif keys[pygame.K_SPACE]:
                        self.get_input(self.state, self.player_monster[self.switch_index])
                        self.state = 'general'
                        moved = True
                    elif keys[pygame.K_ESCAPE] or keys[pygame.K_BACKSPACE]:
                        # Allow going back to general menu
                        self.state = 'general'
                        moved = True

                    if moved:
                        self.last_key_time = current_time

                self.switch_index = max(0, min(self.switch_index, len(self.player_monster) - 1))

        elif self.state == 'heal':
            if current_time - self.last_key_time > self.key_delay:
                self.get_input('heal')
                self.state = 'general'
                self.last_key_time = current_time

        elif self.state == 'escape':
            if current_time - self.last_key_time > self.key_delay:
                self.get_input('escape')
                self.last_key_time = current_time

    def general(self, index, options):
        rect = pygame.Rect(self.left + 40, self.top + 60, 400, 200)
        pygame.draw.rect(self.display_surface, COLORS['white'], rect, 0, 4)
        pygame.draw.rect(self.display_surface, COLORS['gray'], rect, 5, 4)

        cols, rows = 2, 2
        for col in range(cols):
            for row in range(rows):
                i = col + 2 * row
                if i >= len(options):
                    continue

                x = rect.left + rect.width / 4 + rect.width / 2 * col
                y = rect.top + rect.height / 4 + rect.height / 2 * row

                color = COLORS['gray'] if col == index['col'] and row == index['row'] else COLORS['black']

                text_surf = self.font.render(options[i], True, color)
                text_rect = text_surf.get_rect(center=(x, y))
                self.display_surface.blit(text_surf, text_rect)

    def switch(self):
        # bg
        rect = pygame.Rect(self.left + 40, self.top - 300, 400, 400)
        pygame.draw.rect(self.display_surface, COLORS['white'], rect, 0, 4)
        pygame.draw.rect(self.display_surface, COLORS['gray'], rect, 4, 4)
        item_height = rect.height / self.visible_monsters

        # menu
        if self.switch_index >= self.visible_monsters:
            scroll_offset = -(self.switch_index - self.visible_monsters + 1) * item_height
        else:
            scroll_offset = 0

        for i in range(len(self.player_monster)):
            x = rect.centerx
            y = rect.top + item_height / 2 + item_height * i + scroll_offset

            color = COLORS['gray'] if i == self.switch_index else COLORS['black']
            name = self.player_monster[i].name
            simple_surf = self.simple_surf[name]
            simple_surf_rect = simple_surf.get_rect(center=(x - 100, y))

            text_surf = self.font.render(name, True, color)
            text_rect = text_surf.get_rect(midleft=(x, y))
            if rect.collidepoint(text_rect.center):
                self.display_surface.blit(text_surf, text_rect)
                self.display_surface.blit(simple_surf, simple_surf_rect)
    def stats(self):
        rect = pygame.Rect(self.left,self.top,250,80)
        pygame.draw.rect(self.display_surface,COLORS['white'],rect,0,4)
        pygame.draw.rect(self.display_surface, COLORS['gray'], rect, 4, 4)

        font_surf = self.font.render(self.monster.name,True,COLORS['black'])
        font_rect = font_surf.get_rect(topleft = rect.topleft + pygame.Vector2(rect.width * 0.05,12))
        self.display_surface.blit(font_surf,font_rect)

        health_rect = pygame.Rect(font_rect.left,font_rect.bottom + 10 ,rect.width * 0.9,20)
        pygame.draw.rect(self.display_surface,COLORS['gray'],health_rect)
        self.draw_bar(health_rect,self.monster.health,self.monster.max_health)
    def draw_bar(self,rect,value,max_value):
        ratio = rect.width / max_value
        progress_rect = pygame.Rect(rect.topleft,(value *ratio ,rect.height))
        pygame.draw.rect(self.display_surface,COLORS['red'],progress_rect)


    def update(self):
        self.input()
        self.available_monster = [monster for monster in self.player_monster if monster != self.monster and monster.health > 0 ]

    def draw(self):
        if self.state == 'general':
            self.general(self.general_index, self.general_text)
        elif self.state == 'attack':
            self.general(self.attack_index, self.monster.abilities)
        elif self.state == 'switch':
            self.switch()
        elif self.state == 'escape':
            pass
        if self.state != 'switch':
            self.stats()
class OpponentUI:
    def __init__(self,monster):
        self.display_surface  = pygame.display.get_surface()
        self.monster = monster
        self.font = pygame.font.Font(None,40)
    def draw(self):
        rect = (pygame.Rect((0,0),(250,80)))
        rect.midleft = (500, self.monster.rect.centery)
        pygame.draw.rect(self.display_surface, COLORS['white'], rect, 0, 4)
        pygame.draw.rect(self.display_surface, COLORS['gray'], rect, 4, 4)

        name_surf = self.font.render(self.monster.name,True,COLORS['black'])
        name_rect = name_surf.get_rect(topleft = rect.topleft + pygame.Vector2(rect.width * 0.05, 12))
        self.display_surface.blit(name_surf,name_rect)
        health_rect = pygame.Rect(name_rect.left, name_rect.bottom + 10, rect.width * 0.9, 20)
        pygame.draw.rect(self.display_surface, COLORS['gray'], health_rect)
        self.draw_bar(health_rect, self.monster.health, self.monster.max_health)

    def draw_bar(self, rect, value, max_value):
        ratio = rect.width / max_value
        progress_rect = pygame.Rect(rect.topleft, (value * ratio, rect.height))
        pygame.draw.rect(self.display_surface, COLORS['red'], progress_rect)
