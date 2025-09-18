
import pygame
import sys
from config import *

# Initialisation de Pygame et de la fenêtre (généralement dans main.py)
# Les polices sont initialisées dans config.py

def draw_background(surface):
    if BACKGROUND_IMAGE:
        surface.blit(BACKGROUND_IMAGE, (0,0))
    else:
        surface.fill(BLACK)
    
    # Draw grid
    for x in range(0, WINDOW_WIDTH, SEGMENT_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT))
    for y in range(0, WINDOW_HEIGHT, SEGMENT_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WINDOW_WIDTH, y))

def draw_snake(surface, snake):
    snake_color = COLOR_MAP[GAME_DATA["snake_color"]]
    for segment in snake.segments:
        pygame.draw.rect(surface, snake_color, (segment[0], segment[1], SEGMENT_SIZE, SEGMENT_SIZE))

def draw_food(surface, food):
    pygame.draw.rect(surface, RED, (food.position[0], food.position[1], SEGMENT_SIZE, SEGMENT_SIZE))

def draw_game_over(surface, text, score_text):
    # Fond semi-transparent
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))

    # Textes
    title_surf = TITLE_FONT.render(text, True, WHITE)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 3))

    score_surf = SCORE_FONT.render(score_text, True, WHITE)
    score_rect = score_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
    
    prompt_surf = INFO_FONT.render("Espace pour rejouer, M pour menu", True, WHITE)
    prompt_rect = prompt_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 1.5))

    surface.blit(title_surf, title_rect)
    surface.blit(score_surf, score_rect)
    surface.blit(prompt_surf, prompt_rect)

class Menu:
    def __init__(self, surface, title, items):
        self.surface = surface
        self.title = title
        self.items = items
        self.font_title = TITLE_FONT
        self.font_item = MENU_FONT
        self.selected_item = 0
        self.background_image = BACKGROUND_IMAGE

    def draw(self):
        # Draw background
        if self.background_image:
            self.surface.blit(self.background_image, (0, 0))
        else:
            self.surface.fill(BLACK)

        # Draw title
        title_surf = self.font_title.render(self.title, True, WHITE)
        title_rect = title_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 4))
        self.surface.blit(title_surf, title_rect)

        # Draw menu items
        for i, (text, action) in enumerate(self.items):
            color = MENU_SELECTED_COLOR if i == self.selected_item else MENU_DEFAULT_COLOR
            item_surf = self.font_item.render(text, True, color)
            item_rect = item_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + i * 60))
            self.surface.blit(item_surf, item_rect)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_item = (self.selected_item - 1) % len(self.items)
                    elif event.key == pygame.K_DOWN:
                        self.selected_item = (self.selected_item + 1) % len(self.items)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        return self.items[self.selected_item][1]
                    elif event.key == pygame.K_ESCAPE:
                         # Si l'item "Retour" ou "Reprendre" existe, on le sélectionne
                        back_actions = ["back", "resume", "main_menu"]
                        for item_text, item_action in self.items:
                            if item_action in back_actions:
                                return item_action
            
            self.draw()
            pygame.display.flip()

def pause_menu(screen):
    menu = Menu(screen, "Pause", [
        ("Reprendre", "resume"),
        ("Retour au menu", "main_menu"),
        ("Quitter", "quit")
    ])
    
    return menu.run()



def draw_fusion_mode(surface, player, ai, foods, scores):
    player_color = COLOR_MAP[GAME_DATA["snake_color"]]
    ai_color = BLUE
    
    for segment in player.trail:
        pygame.draw.rect(surface, player_color, (*segment, SEGMENT_SIZE, SEGMENT_SIZE))
    for segment in ai.trail:
        pygame.draw.rect(surface, ai_color, (*segment, SEGMENT_SIZE, SEGMENT_SIZE))
        
    for food in foods:
        pygame.draw.rect(surface, RED, (*food, SEGMENT_SIZE, SEGMENT_SIZE))
        
    score1 = SCORE_FONT.render(f"Joueur : {scores[0]}", True, player_color)
    score2 = SCORE_FONT.render(f"IA : {scores[1]}", True, ai_color)
    surface.blit(score1, (10, 10))
    surface.blit(score2, (WINDOW_WIDTH - score2.get_width() - 10, 10))

