"""
ENTITIES - the small supporting game objects: Wall (incl. destructible
crates), Particle (explosions/sparks),
PowerUp, and Bullet. Grouped together since they are all simple,
mostly self-contained classes used by both Tank and Game.
"""
import math
import random
import pygame

from constants import *

# WALL - now a small class instead of a raw Rect, so some walls can be
# destructible "crates" that break after a few hits and open new paths.
# ARENA / MAP - walls, obstacles, boundaries

class Wall:
    def __init__(self, rect, destructible=False, hp=2):
        self.rect = rect
        self.destructible = destructible
        self.max_hp = hp if destructible else None
        self.hp = hp if destructible else None

    def take_hit(self):
        """Reduces durability by one hit. Returns True if this destroys it.
        Indestructible walls always return False (they never break)."""
        if not self.destructible:
            return False
        self.hp -= 1
        return self.hp <= 0

    def draw(self, surface):
        if self.destructible:
            ratio = self.hp / self.max_hp if self.max_hp else 1.0
            base = (230, 140, 50)
            color = tuple(int(c * (0.45 + 0.55 * ratio)) for c in base)
            pygame.draw.rect(surface, color, self.rect, border_radius=3)
            pygame.draw.rect(surface, (90, 60, 30), self.rect, 2, border_radius=3)
        else:
            pygame.draw.rect(surface, GREY, self.rect, border_radius=3)

# Powers Type and color
POWERUP_TYPES = {
    # name: (color, letter, duration_in_frames or None for instant)
    "health": (GREEN, "H", None),
    "speed": (YELLOW, "S", SPEED_BOOST_FRAMES),
    "rapid": (ORANGE, "R", RAPID_FIRE_FRAMES),
    "shield": (SHIELD_CLR, "D", SHIELD_FRAMES),
}
# PARTICLE EFFECTS - explosions, hit sparks, pickup bursts

# PARTICLE - a single fading dot used for explosions, sparks, and
# muzzle flashes. Deliberately simple: just position, velocity, and a
# countdown "life" that controls both size and fade-out.

class Particle:
    def __init__(self, x, y, color, speed_range=(1, 5), life_range=(18, 38), size_range=(2, 4)):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(*speed_range)
        self.x, self.y = x, y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(*life_range)
        self.max_life = self.life
        self.color = color
        self.size = random.uniform(*size_range)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.95
        self.vy *= 0.95
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        fade = self.life / self.max_life
        size = max(1, int(self.size * fade))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), size)

# POWER-UP

class PowerUp:
    def __init__(self, x, y, ptype):
        self.x, self.y = x, y
        self.ptype = ptype
        self.radius = 14
        self.pulse = random.uniform(0, 2 * math.pi)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                            self.radius * 2, self.radius * 2)

    def update(self):
        self.pulse += 0.12

    def draw(self, surface, font):
        color, letter, _ = POWERUP_TYPES[self.ptype]
        r = self.radius + math.sin(self.pulse) * 2
        pygame.draw.circle(surface, (*color,), (int(self.x), int(self.y)), int(r))
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), int(r), 2)
        text = font.render(letter, True, BLACK)
        surface.blit(text, text.get_rect(center=(int(self.x), int(self.y))))

# BULLET and PROJECTILES - bullet creation, movement, collision, damage
class Bullet:
    def __init__(self, x, y, angle, speed, owner):
        self.x, self.y = x, y
        self.angle = angle
        self.speed = speed
        self.owner = owner
        self.radius = BULLET_SIZE
        self.alive = True
        self.trail = []
        self.hit_wall = None   # set to the Wall object it collided with, if any

    def update(self, walls, arena_rect):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        rect = self.get_rect()

        self.hit_wall = None
        if not arena_rect.contains(rect):
            self.alive = False
            return
        for wall in walls:
            if wall.rect.colliderect(rect):
                self.alive = False
                self.hit_wall = wall
                return

    def get_rect(self):
        return pygame.Rect(int(self.x - self.radius), int(self.y - self.radius),
                            self.radius * 2, self.radius * 2)

    def draw(self, surface):
        for i, (tx, ty) in enumerate(self.trail):
            fade = (i + 1) / (len(self.trail) + 1)
            r = max(1, int(self.radius * fade * 0.8))
            color = tuple(int(c * fade) for c in YELLOW)
            pygame.draw.circle(surface, color, (int(tx), int(ty)), r)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius)


