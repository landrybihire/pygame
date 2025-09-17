
import pygame
import sys
import random
from ui import *
from ai import AIController
from game import classic_snake_mode
from models import PowerUp, Snake
from config import *
from events import handle_events



def fusion_mode(screen, clock, difficulty):
    base_fps = DIFFICULTY_SPEEDS[difficulty]
    fps = base_fps
    ai_controller = AIController(WINDOW_WIDTH, WINDOW_HEIGHT, SEGMENT_SIZE)

    def reset_game():
        player_color = COLOR_MAP[GAME_DATA["snake_color"]]
        player = Snake((SEGMENT_SIZE * 10, WINDOW_HEIGHT // 2), 'RIGHT', player_color, initial_length=5)
        ai = Snake((WINDOW_WIDTH - SEGMENT_SIZE * 10, WINDOW_HEIGHT // 2), 'LEFT', BLUE, initial_length=5)
        
        occupied = player.trail | ai.trail
        foods = [random_food(occupied)]
        power_ups = []
        active_effects = {"player": {}, "ai": {}}
        
        return player, ai, foods, [0, 0], power_ups, active_effects

    def random_food(taken_pos):
        while True:
            pos = (random.randrange(0, WINDOW_WIDTH, SEGMENT_SIZE), random.randrange(0, WINDOW_HEIGHT, SEGMENT_SIZE))
            if pos not in taken_pos:
                return pos

    def ai_choose_direction(ai, player, food):
        return ai_controller.get_next_direction(ai, player, food, difficulty)

    player, ai, foods, scores, power_ups, active_effects = reset_game()
    game_over, winner = False, None
    last_power_up_time = pygame.time.get_ticks()

    def reset_game_state():
        nonlocal player, ai, foods, scores, power_ups, active_effects, game_over, winner, last_power_up_time
        player, ai, foods, scores, power_ups, active_effects = reset_game()
        game_over, winner = False, None
        last_power_up_time = pygame.time.get_ticks()

    while True:
        current_time = pygame.time.get_ticks()

        action = handle_events(game_over, screen, pause_menu, reset_game_state, lambda: "main_menu", lambda: "quit", player)
        if action == "quit":
            return "quit"
        if action == "main_menu":
            return

        if not game_over:
            # --- Power-Up Management ---
            if current_time - last_power_up_time > 8000 and len(power_ups) < 3: # Every 8s, max 3
                occupied = player.trail | ai.trail | set(f for f in foods) | set(p.position for p in power_ups)
                power_ups.append(PowerUp(occupied))
                last_power_up_time = current_time

            # Deactivate expired effects
            fps = base_fps
            for entity_key in ["player", "ai"]:
                for effect_type, end_time in list(active_effects[entity_key].items()):
                    if current_time > end_time:
                        del active_effects[entity_key][effect_type]
                if "SLOW" in active_effects[entity_key]:
                    fps /= 2


            # --- AI and Player Movement ---
            ai.direction = ai_choose_direction(ai, player, foods[0])
            player.move()
            ai.move()

            # --- Collision Detection ---
            # Check game over collisions
            player_invincible = "INVINCIBLE" in active_effects["player"]
            ai_invincible = "INVINCIBLE" in active_effects["ai"]
            if not player_invincible and (player.check_collision() or player.head in ai.segments):
                if GAME_OVER_SOUND: GAME_OVER_SOUND.play()
                game_over, winner = True, "IA"
            elif not ai_invincible and (ai.check_collision() or ai.head in player.segments):
                if GAME_OVER_SOUND: GAME_OVER_SOUND.play()
                game_over, winner = True, "Joueur"

            # --- Food and Power-Up Collection ---
            entities = {"player": (player, 0), "ai": (ai, 1)}
            for key, (entity, score_idx) in entities.items():
                # Food
                if entity.head in foods:
                    if EAT_SOUND: EAT_SOUND.play()
                    foods.remove(entity.head)
                    score_multiplier = 2 if "DOUBLE_POINTS" in active_effects[key] else 1
                    scores[score_idx] += 1 * score_multiplier
                    entity.grow = True
                    foods.append(random_food(player.trail | ai.trail))
                
                # Power-ups
                for pu in power_ups[:]:
                    if entity.head == pu.position:
                        if POWERUP_SOUND: POWERUP_SOUND.play()
                        duration = 5000 # 5s
                        active_effects[key][pu.type] = current_time + duration
                        if pu.type == "SHRINK":
                            entity.segments = entity.segments[:max(1, len(entity.segments) - 5)]
                        power_ups.remove(pu)

        # --- Drawing ---
        draw_background(screen)
        draw_fusion_mode(screen, player, ai, foods, scores)
        for pu in power_ups:
            pu.draw(screen)

        # Affichage des effets actifs
        p_fx = SCORE_FONT.render(f"FX Joueur: {', '.join(active_effects['player'].keys())}", True, WHITE)
        ai_fx = SCORE_FONT.render(f"FX IA: {', '.join(active_effects['ai'].keys())}", True, WHITE)
        screen.blit(p_fx, (10, 40))
        screen.blit(ai_fx, (WINDOW_WIDTH - ai_fx.get_width() - 10, 40))

        if game_over:
            draw_game_over(screen, "Game Over", f"Gagnant : {winner}")
        
        pygame.display.flip()
        clock.tick(fps)

def settings_menu(screen):
    color_keys = list(COLOR_MAP.keys())
    
    def get_color_option_text():
        return f"Couleur du serpent : < {GAME_DATA['snake_color']} >"

    while True:
        menu = Menu(screen, "Paramètres", [
            (get_color_option_text(), "change_color"),
            ("Retour", "back")
        ])
        action = menu.run()

        if action == "change_color":
            current_index = color_keys.index(GAME_DATA["snake_color"])
            new_index = (current_index + 1) % len(color_keys)
            GAME_DATA["snake_color"] = color_keys[new_index]
        elif action == "back":
            save_data(GAME_DATA)
            return

def select_difficulty_menu(screen):
    menu = Menu(screen, "Choisir la difficulté", [
        ("Facile", "Facile"),
        ("Normal", "Normal"),
        ("Difficile", "Difficile"),
        ("Retour", "back")
    ])
    return menu.run()

# --- Welcome Screen ---
def welcome_screen(screen):
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

        # Drawing
        if BACKGROUND_IMAGE:
            screen.blit(BACKGROUND_IMAGE, (0, 0))
        else:
            screen.fill(BLACK)

        title_surf = WELCOME_TITLE_FONT.render("SNAKE", True, WHITE)
        title_rect = title_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 4))

        prompt_surf = INFO_FONT.render("Appuyez sur n'importe quelle touche pour commencer", True, WHITE)
        prompt_rect = prompt_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 1.8))

        credit_surf = CREDIT_FONT.render("by landryb", True, WHITE)
        credit_rect = credit_surf.get_rect(bottomright=(WINDOW_WIDTH - 20, WINDOW_HEIGHT - 20))

        screen.blit(title_surf, title_rect)
        screen.blit(prompt_surf, prompt_rect)
        screen.blit(credit_surf, credit_rect)

        pygame.display.flip()

# --- Main Loop ---
def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("Snake - Pygame")
    clock = pygame.time.Clock()

    if pygame.mixer.get_init():
        pygame.mixer.music.play(-1)

    welcome_screen(screen)

    while True:
        main_menu = Menu(screen, "SNAKE", [
            ("Mode Classique", "classic"),
            
            ("Mode Battle (vs IA)", "battle"),
            ("Paramètres", "settings"),
            ("Quitter", "quit")
        ])
        choice = main_menu.run()

        if choice == "classic":
            difficulty = select_difficulty_menu(screen)
            if difficulty != "back":
                classic_snake_mode(screen, clock, difficulty)
        
        elif choice == "battle":
            difficulty = select_difficulty_menu(screen)
            if difficulty != "back":
                fusion_mode(screen, clock, difficulty)
        elif choice == "settings":
            settings_menu(screen)
        elif choice == "quit":
            pygame.quit()
            sys.exit()

if __name__ == "__main__":
    main()

