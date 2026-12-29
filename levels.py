"""
LEVELS - per-level arena layouts (walls/crates, safe zones) and the
LEVELS configuration list that centralizes every level's difficulty
and gameplay settings (see the "AI DIFFICULTY FIELDS" note below).
"""
import pygame

from constants import *
from entities import Wall

# ----------------------------------------------------------------------
# LEVEL DEFINITIONS - defines walls, speed, and difficulty
# ----------------------------------------------------------------------
def build_walls_level_1():
    walls = [Wall(r) for r in (
        pygame.Rect(400, 150, 100, 20),
        pygame.Rect(400, 450, 100, 20),
        pygame.Rect(200, 300, 20, 120),
        pygame.Rect(680, 300, 20, 120),
    )]
    # a single breakable crate in the middle - shoot it open for a shortcut
    walls.append(Wall(pygame.Rect(SCREEN_WIDTH / 2 - 15, SCREEN_HEIGHT / 2 - 15, 30, 30),
                       destructible=True, hp=2))
    return walls


def build_walls_level_2():
    # NOTE: tanks spawn at y = SCREEN_HEIGHT / 2 (325) with a 34px body,
    # occupying roughly y:308-342. The gap between the top and bottom
    # wall segments below is kept wide (270-380) and centered on that
    # spawn band so tanks never start overlapping a wall.
    walls = [Wall(r) for r in (
        pygame.Rect(150, 120, 20, 150),
        pygame.Rect(730, 120, 20, 150),
        pygame.Rect(150, 380, 20, 200),
        pygame.Rect(730, 380, 20, 200),
        pygame.Rect(400, 75, 100, 20),
        pygame.Rect(400, 530, 100, 20),
    )]
    # breakable crates guarding the two side shortcuts
    walls.append(Wall(pygame.Rect(430, 280, 40, 20), destructible=True, hp=2))
    walls.append(Wall(pygame.Rect(430, 350, 40, 20), destructible=True, hp=2))
    return walls


def build_walls_level_3():
    walls = [Wall(r) for r in (
        pygame.Rect(120, 100, 20, 150),
        pygame.Rect(120, 400, 20, 150),
        pygame.Rect(760, 100, 20, 150),
        pygame.Rect(760, 400, 20, 150),
        pygame.Rect(300, 200, 20, 250),
        pygame.Rect(580, 200, 20, 250),
        pygame.Rect(400, 90, 100, 20),
        pygame.Rect(400, 540, 100, 20),
    )]
    walls.append(Wall(pygame.Rect(430, 300, 40, 60), destructible=True, hp=3))
    return walls


def build_walls_level_4():
    # "Twin Towers": two thick indestructible pillars with a breakable
    # crate blocking the middle path between them. (Side walls were
    # deliberately kept clear of x=150/750 - that's exactly where the
    # players spawn, and a wall there would reproduce the Level 2
    # movement-lock bug fixed earlier.)
    walls = [Wall(r) for r in (
        pygame.Rect(280, 60, 40, 220),
        pygame.Rect(580, 60, 40, 220),
        pygame.Rect(280, 370, 40, 220),
        pygame.Rect(580, 370, 40, 220),
    )]
    walls.append(Wall(pygame.Rect(SCREEN_WIDTH / 2 - 20, SCREEN_HEIGHT / 2 - 15, 40, 30),
                       destructible=True, hp=3))
    return walls


def build_walls_level_5():
    # "Final Siege": open-ish center for 3-tank chaos, ringed with cover,
    # plus a couple of breakable crates for last-resort escape routes.
    walls = [Wall(r) for r in (
        pygame.Rect(120, 90, 20, 170),
        pygame.Rect(760, 90, 20, 170),
        pygame.Rect(120, 390, 20, 170),
        pygame.Rect(760, 390, 20, 170),
        pygame.Rect(400, 90, 100, 20),
        pygame.Rect(400, 540, 100, 20),
    )]
    walls.append(Wall(pygame.Rect(250, 300, 30, 50), destructible=True, hp=2))
    walls.append(Wall(pygame.Rect(620, 300, 30, 50), destructible=True, hp=2))
    return walls


#   ai_move_speed   - AI speed as a fraction of that level's tank_speed
#                      (higher = AI moves more quickly/purposefully)
#   ai_fire_rate    - frames between AI shots (lower = fires more often)
#   ai_accuracy     - 0..1, how close the AI's aim is to dead-on
#                      (1.0 = perfect lead-shot, lower = random aim jitter)
#   ai_reaction     - frames the AI keeps its last aim before re-aiming
#                      at the target's new position (lower = reacts faster)
#   ai_aggressive_targeting - if True, AI prefers to focus whichever
#                      player has the lowest health instead of just the
#                      nearest one (used on the harder levels)
# All difficulty growth here comes from AI behavior, not extra damage -
# normal bullet damage (BULLET_DAMAGE) is unchanged across every level.

LEVELS = [
    
    {
        "name": "Level 1 - Training Grounds",
        "walls": build_walls_level_1,
        "tank_speed": 3.5,
        "bullet_speed": 8,
        "ai_count": 1,
        "ai_move_speed": 0.45,
        "ai_fire_rate": 80,
        "ai_accuracy": 0.40,
        "ai_reaction": 50,
        "ai_aggressive_targeting": False,
        "shrink_arena": False,
        "fire_cooldown": 5,
        "powerups": True,
        "powerup_max_active": 5,
        "powerup_spawn_range": (5 * FPS, 9 * FPS),
    },
    {
        "name": "Level 2 - Crossfire Corridor",
        "walls": build_walls_level_2,
        "tank_speed": 3.9,
        "bullet_speed": 9,
        "ai_count": 1,
        "ai_move_speed": 0.55,
        "ai_fire_rate": 70,
        "ai_accuracy": 0.50,
        "ai_reaction": 40,
        "ai_aggressive_targeting": False,
        "shrink_arena": False,
        "fire_cooldown": 18,
        "powerups": True,
        "powerup_max_active": 5,
        "powerup_spawn_range": (5 * FPS, 9 * FPS),
    },
    {
        "name": "Level 3 - The Closing Vault",
        "walls": build_walls_level_3,
        "tank_speed": 4.4,
        "bullet_speed": 10,
        "ai_count": 2,
        "ai_move_speed": 0.65,
        "ai_fire_rate": 60,
        "ai_accuracy": 0.65,
        "ai_reaction": 30,
        "ai_aggressive_targeting": False,
        "shrink_arena": True,
        "fire_cooldown": 18,
        "powerups": True,
        "powerup_max_active": 5,
        "powerup_spawn_range": (5 * FPS, 9 * FPS),
    },
    {
        "name": "Level 4 - Twin Towers",
        "walls": build_walls_level_4,
        "tank_speed": 4.7,
        "bullet_speed": 10.5,
        "ai_count": 3,
        "ai_move_speed": 0.75,
        "ai_fire_rate": 50,
        "ai_accuracy": 0.85,
        "ai_reaction": 20,
        "ai_aggressive_targeting": True,
        "shrink_arena": True,
        "fire_cooldown": 16,
        "powerups": True,
        "powerup_max_active": 3,
        "powerup_spawn_range": (4 * FPS, 7 * FPS),
    },
    {
        "name": "Level 5 - Final Siege",
        "walls": build_walls_level_5,
        "tank_speed": 5.0,
        "bullet_speed": 11,
        "ai_count": 4,
        "ai_move_speed": 0.80,
        "ai_fire_rate": 40,
        "ai_accuracy": 0.97,
        "ai_reaction": 12,
        "ai_aggressive_targeting": True,
        "shrink_arena": True,
        "fire_cooldown": 15,
        "powerups": True,
        "powerup_max_active": 3,
        "powerup_spawn_range": (4 * FPS, 7 * FPS),
    },
]
