"""
Game configuration constants.
"""

from typing import Tuple

# Window settings
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Game world settings
WORLD_SIZE = 12.0

# Entity sizes
BUNNY_SIZE = 0.3
CARROT_SIZE = 0.2
BEE_SIZE = 0.15
OBSTACLE_SIZE = 0.4
FOX_SIZE = 0.25

# Game mechanics
BUNNY_SPEED = 3.0
FOX_SPEED = 1.5
CARROT_POINTS = 10
BEE_PENALTY = -5
DAMAGE_DURATION = 0.5
STARTING_LIVES = 5

# Entity counts
OBSTACLE_COUNT = 25
CARROT_COUNT = 25
BEE_COUNT = 12
FOX_COUNT = 6

# Animation settings
HOP_SPEED_MULTIPLIER = 8
BUZZ_SPEED_MULTIPLIER = 4

# Spawn settings
MAX_SPAWN_ATTEMPTS = 100
MIN_SPAWN_DISTANCE_FROM_BUNNY = 1.0

# Colors (RGB tuples)
Color = Tuple[float, float, float]

# Environment colors
GRASS_GREEN: Color = (0.4, 0.8, 0.4)
BACKGROUND_COLOR: Color = (0.5, 0.8, 0.5)

# Character colors
BUNNY_PINK: Color = (1.0, 0.8, 0.9)
BUNNY_WHITE: Color = (0.95, 0.95, 0.95)
BUNNY_INNER_EAR: Color = (1.0, 0.7, 0.8)
BUNNY_NOSE: Color = (1.0, 0.4, 0.7)

CARROT_ORANGE: Color = (1.0, 0.5, 0.1)
CARROT_GREEN: Color = (0.2, 0.8, 0.2)

BEE_YELLOW: Color = (1.0, 0.9, 0.1)
BEE_BLACK: Color = (0.1, 0.1, 0.1)
BEE_WING: Color = (0.9, 0.9, 1.0)

TREE_BROWN: Color = (0.4, 0.2, 0.1)
TREE_GREEN: Color = (0.2, 0.6, 0.2)

FOX_ORANGE: Color = (1.0, 0.4, 0.0)
FOX_WHITE: Color = (0.95, 0.95, 0.95)
FOX_BLACK: Color = (0.1, 0.1, 0.1)

# UI colors
UI_BACKGROUND: Color = (0.1, 0.1, 0.1)
UI_TEXT: Color = (1.0, 1.0, 1.0)
UI_BUTTON_BG: Color = (0.2, 0.2, 0.2)
UI_BUTTON_BORDER: Color = (0.6, 0.6, 0.6)
UI_BUTTON_TEXT: Color = (1.0, 1.0, 1.0)
GAME_OVER_BG: Color = (0.8, 0.2, 0.2)
