import pygame
import sys
import random

from config import *
from models import *
from ui import *
from events import handle_events

# --- Game Modes ---
def classic_snake_mode(screen, clock, difficulty):
    base_fps = DIFFICULTY_SPEEDS[difficulty]
    fps = base_fps

    def reset_game():
        player_color = COLOR_MAP[GAME_DATA["snake_color"]]
        start_x = WINDOW_WIDTH // 2 // SEGMENT_SIZE * SEGMENT_SIZE
        start_y = WINDOW_HEIGHT // 2 // SEGMENT_SIZE * SEGMENT_SIZE
        snake = Snake((start_x, start_y), 'RIGHT', player_color, initial_length=5)
        food = Food(snake.segments)
        power_ups = []
        active_effects = {}
        return snake, food, 0, power_ups, active_effects

    snake, food, score, power_ups, active_effects = reset_game()
    game_over = False
    last_power_up_time = pygame.time.get_ticks()

    def reset_game_state():
        nonlocal snake, food, score, power_ups, active_effects, game_over, last_power_up_time
        snake, food, score, power_ups, active_effects = reset_game()
        game_over = False
        last_power_up_time = pygame.time.get_ticks()

    while True:
        current_time = pygame.time.get_ticks()

        action = handle_events(game_over, screen, pause_menu, reset_game_state, lambda: "main_menu", lambda: "quit", snake)
        if action == "quit":
            return "quit"
        if action == "main_menu":
            return

        if not game_over:
            # --- Power-Up Management ---
            # Spawn new power-up
            if current_time - last_power_up_time > 10000 and len(power_ups) < 2: # Every 10s, max 2 on screen
                occupied = snake.segments + [food.position] + [p.position for p in power_ups]
                power_ups.append(PowerUp(occupied))
                last_power_up_time = current_time

            # Deactivate expired effects
            for effect_type, end_time in list(active_effects.items()):
                if current_time > end_time:
                    del active_effects[effect_type]
                    if effect_type == "SLOW":
                        fps = base_fps # Restore speed

            # --- Game Logic ---
            snake.move()

            # Check for power-up collision
            for pu in power_ups[:]:
                if snake.segments[0] == pu.position:
                    if POWERUP_SOUND: POWERUP_SOUND.play()
                    duration = 5000 # 5 seconds
                    active_effects[pu.type] = current_time + duration
                    if pu.type == "SLOW":
                        fps = base_fps / 2
                    elif pu.type == "SHRINK":
                        snake.segments = snake.segments[:max(1, len(snake.segments) - 5)]
                    power_ups.remove(pu)

            # Check for food collision
            if snake.eat(food.position):
                if EAT_SOUND: EAT_SOUND.play()
                score += 1
                food = Food(snake.segments)

            # Check for game over collision
            is_invincible = "INVINCIBLE" in active_effects
            if not is_invincible and snake.check_collision():
                if GAME_OVER_SOUND: GAME_OVER_SOUND.play()
                game_over = True
                if score > GAME_DATA['high_score']:
                    GAME_DATA['high_score'] = score
                    save_data(GAME_DATA)

        # --- Drawing ---
        draw_background(screen)
        draw_snake(screen, snake)
        draw_food(screen, food)
        for pu in power_ups:
            pu.draw(screen)
        
        # Affichage du score
        score_surf = SCORE_FONT.render(f"Score : {score}", True, WHITE)
        hs_surf = SCORE_FONT.render(f"High Score : {GAME_DATA['high_score']}", True, WHITE)
        screen.blit(score_surf, (20, 20))
        screen.blit(hs_surf, (20, 60))

        # Affichage des effets actifs
        y_offset = 100
        for effect, end_time in active_effects.items():
            remaining = (end_time - current_time) / 1000
            effect_surf = SCORE_FONT.render(f"{effect}: {remaining:.1f}s", True, PowerUp.TYPES[effect]["color"])
            screen.blit(effect_surf, (20, y_offset))
            y_offset += 40

        if game_over:
            draw_game_over(screen, "Game Over", f"Score final : {score}")
        
        pygame.display.flip()
        clock.tick(fps)