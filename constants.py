"""
CONSTANTS - shared configuration values (screen size, colors, gameplay
tuning numbers) used across every other module in this game.
"""
import os

# GAME SETUP - canvas size, frame rate, global configuration

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 650
FPS = 60

BLACK      = (16, 16, 20)   #(r,g,b)
BG_DARK    = (24, 24, 30)
GRID_LINE  = (34, 34, 42)
WHITE      = (150, 150, 250) #250 ayaga
GREY       = (95, 95, 108)
DARK_GREY  = (50, 50, 58)
RED        = (220, 60, 60)
DARK_RED   = (140, 30, 30)
BLUE       = (60, 130, 220)
DARK_BLUE  = (30, 70, 140)
GREEN      = (70, 200, 100)
YELLOW     = (240, 200, 60)
ORANGE     = (230, 140, 50)
SHIELD_CLR = (120, 200, 255)

#Tank Status
MAX_HEALTH = 100
BULLET_DAMAGE = 10
TANK_SIZE = 35
BULLET_SIZE = 5

SPEED_BOOST_FRAMES = 6 * FPS
RAPID_FIRE_FRAMES = 6 * FPS
SHIELD_FRAMES = 4 * FPS
COUNTDOWN_FRAMES = 3 * FPS
COMBO_WINDOW_FRAMES = 90     # hits within 1.5s of each other build a combo
FADE_IN_STEP = 15

# tank bullets are the only source of combat damage in the game.

AI_BULLET_SPEED_FACTOR = 0.8      # AI bullets travel slightly slower than player bullets
AI_STUCK_FRAME_LIMIT = 6          # frames blocked before AI picks a new direction

AI_SPAWN_ATTEMPTS = 150           # random-position retries per AI tank before giving up on it
AI_SPAWN_MIN_GAP = 30            # extra padding (px) kept between tanks when spawning

STATS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tank_battle_stats.json")
