
import pygame
import os
import json

# --- Pygame Initialization ---
pygame.init()
pygame.mixer.init()
info = pygame.display.Info()

# --- Screen Dimensions ---
WINDOW_WIDTH = info.current_w
WINDOW_HEIGHT = info.current_h
SEGMENT_SIZE = 20

# --- Colors ---
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 150, 255)
YELLOW = (255, 255, 0)
PURPLE = (180, 0, 180)
GRID_COLOR = (40, 40, 40)
MENU_SELECTED_COLOR = YELLOW
MENU_DEFAULT_COLOR = WHITE

COLOR_MAP = {
    "GREEN": GREEN,
    "BLUE": BLUE,
    "YELLOW": YELLOW,
    "PURPLE": PURPLE
}

# --- Fonts ---
try:
    WELCOME_TITLE_FONT = pygame.font.Font("fonts/StalinistOne-Regular.ttf", 160)
    TITLE_FONT = pygame.font.Font("fonts/StalinistOne-Regular.ttf", 72)
    MENU_FONT = pygame.font.Font("fonts/Orbitron-Regular.ttf", 48)
    INFO_FONT = pygame.font.Font("fonts/Orbitron-Regular.ttf", 30)
    SCORE_FONT = pygame.font.Font("fonts/Orbitron-Regular.ttf", 36)
    POWERUP_FONT = pygame.font.Font("fonts/Orbitron-Regular.ttf", 20)
    CREDIT_FONT = pygame.font.Font("fonts/Orbitron-Regular.ttf", 18)
except pygame.error as e:
    print(f"Erreur lors du chargement des polices : {e}")
    WELCOME_TITLE_FONT = pygame.font.SysFont(None, 128)
    TITLE_FONT = pygame.font.SysFont(None, 72)
    MENU_FONT = pygame.font.SysFont(None, 48)
    INFO_FONT = pygame.font.SysFont(None, 30)
    SCORE_FONT = pygame.font.SysFont(None, 36)
    POWERUP_FONT = pygame.font.SysFont(None, 20)
    CREDIT_FONT = pygame.font.SysFont(None, 22)

# --- Assets ---
try:
    BACKGROUND_IMAGE = pygame.image.load("img/fond.png")
    BACKGROUND_IMAGE = pygame.transform.scale(BACKGROUND_IMAGE, (WINDOW_WIDTH, WINDOW_HEIGHT))
    EAT_SOUND = pygame.mixer.Sound("sons/eat.mp3")
    POWERUP_SOUND = pygame.mixer.Sound("sons/eat.mp3")
    GAME_OVER_SOUND = pygame.mixer.Sound("sons/game_over.mp3")
    pygame.mixer.music.load("sons/back_sound.mp3")
    pygame.mixer.music.set_volume(0.5)
except pygame.error as e:
    print(f"Erreur lors du chargement des ressources : {e}")
    BACKGROUND_IMAGE = None
    EAT_SOUND = None
    GAME_OVER_SOUND = None

# --- Game Settings ---
DIFFICULTY_SPEEDS = {"Facile": 10, "Normal": 20, "Difficile": 40}
AI_RANDOMNESS = {"Facile": 0.25, "Normal": 0.1, "Difficile": 0}
AI_FLOOD_FILL_LIMIT = 50
DATA_FILE = "game_data.json"
DEFAULT_SETTINGS = {
    "snake_color": "GREEN",
    "high_score": 0,
    "difficulty": "Normal"
}

# --- Data Management ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return DEFAULT_SETTINGS
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            for key, value in DEFAULT_SETTINGS.items():
                if key not in data:
                    data[key] = value
            return data
    except (json.JSONDecodeError, IOError):
        return DEFAULT_SETTINGS

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

GAME_DATA = load_data()
