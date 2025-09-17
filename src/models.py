
import pygame
import random
from config import *

# --- Particle System ---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.life = 20 # Lifespan in frames

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 2)

particles = []

def create_particles(x, y, color, count=20):
    for _ in range(count):
        particles.append(Particle(x, y, color))

def manage_particles(surface):
    for p in particles[:]:
        p.update()
        p.draw(surface)
        if p.life <= 0:
            particles.remove(p)

class Snake:
    def __init__(self, start_pos, direction, color, initial_length=5):
        self.segments = [(start_pos[0] - i * SEGMENT_SIZE, start_pos[1]) for i in range(initial_length)]
        self.direction = direction
        self.grow = False
        self.color = color
        self.path = []

    @property
    def head(self):
        return self.segments[0]

    @property
    def trail(self):
        return set(self.segments)

    def move(self):
        x, y = self.segments[0]
        if self.direction == 'UP':
            y -= SEGMENT_SIZE
        elif self.direction == 'DOWN':
            y += SEGMENT_SIZE
        elif self.direction == 'LEFT':
            x -= SEGMENT_SIZE
        elif self.direction == 'RIGHT':
            x += SEGMENT_SIZE
        new_head = (x, y)
        self.segments.insert(0, new_head)
        if not self.grow:
            self.segments.pop()
        else:
            self.grow = False

    def change_direction(self, new_dir):
        opposites = {'UP': 'DOWN', 'DOWN': 'UP', 'LEFT': 'RIGHT', 'RIGHT': 'LEFT'}
        if new_dir != opposites.get(self.direction):
            self.direction = new_dir

    def check_collision(self):
        x, y = self.segments[0]
        # Wall collision
        if x < 0 or x >= WINDOW_WIDTH or y < 0 or y >= WINDOW_HEIGHT:
            return True
        # Self collision
        if (x, y) in self.segments[1:]:
            return True
        return False

    def eat(self, food_pos):
        if self.segments[0] == food_pos:
            self.grow = True
            return True
        return False

class Food:
    def __init__(self, snake_segments):
        self.position = self.random_position(snake_segments)

    def random_position(self, snake_segments):
        while True:
            x = random.randrange(0, WINDOW_WIDTH, SEGMENT_SIZE)
            y = random.randrange(0, WINDOW_HEIGHT, SEGMENT_SIZE)
            if (x, y) not in snake_segments:
                return (x, y)



class PowerUp:
    TYPES = {
        "SLOW": {"color": (0, 255, 255), "symbol": "S"}, # Cyan
        "INVINCIBLE": {"color": (255, 255, 255), "symbol": "I"}, # White
        "DOUBLE_POINTS": {"color": (255, 255, 0), "symbol": "2x"}, # Yellow
        "SHRINK": {"color": (128, 0, 128), "symbol": "-5"} # Purple
    }

    def __init__(self, occupied_positions):
        self.type = random.choice(list(self.TYPES.keys()))
        self.position = self.random_position(occupied_positions)
        self.color = self.TYPES[self.type]["color"]
        self.symbol = self.TYPES[self.type]["symbol"]
        self.font = POWERUP_FONT

    def random_position(self, occupied_positions):
        while True:
            x = random.randrange(0, WINDOW_WIDTH, SEGMENT_SIZE)
            y = random.randrange(0, WINDOW_HEIGHT, SEGMENT_SIZE)
            if (x, y) not in occupied_positions:
                return (x, y)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (*self.position, SEGMENT_SIZE, SEGMENT_SIZE), 3) # Draw a border
        symbol_surf = self.font.render(self.symbol, True, self.color)
        symbol_rect = symbol_surf.get_rect(center=(self.position[0] + SEGMENT_SIZE // 2, self.position[1] + SEGMENT_SIZE // 2))
        surface.blit(symbol_surf, symbol_rect)
