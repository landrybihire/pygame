import pygame

def handle_events(game_over, screen, pause_menu_func, reset_func, main_menu_func, quit_func, player):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return quit_func()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                result = pause_menu_func(screen)
                if result == "quit":
                    return quit_func()
                if result == "main_menu":
                    return main_menu_func()
            elif game_over:
                if event.key == pygame.K_SPACE:
                    reset_func()
                elif event.key == pygame.K_m:
                    return main_menu_func()
            elif not game_over:
                if event.key == pygame.K_UP:
                    player.change_direction('UP')
                elif event.key == pygame.K_DOWN:
                    player.change_direction('DOWN')
                elif event.key == pygame.K_LEFT:
                    player.change_direction('LEFT')
                elif event.key == pygame.K_RIGHT:
                    player.change_direction('RIGHT')