"""
TANK - the single class used for both player-controlled and AI tanks.
Movement, shooting, health, and collision are identical either way;
only *how a direction is chosen* differs (handle_input vs ai_update).
"""
import math
import random

import pygame

from constants import *
from entities import Bullet, POWERUP_TYPES

# PLAYER TANK + AI TANKS
# Both share this one Tank class rather than two separate classes -
# movement, shooting, health, and collision are identical for a player
# or an AI tank; only *how a direction is chosen* differs:
# - handle_input()  = PLAYER control (reads the keyboard)
# - ai_update()     = AI control (wanders + aims + un-sticks itself)
# Everything else below (movement physics, shooting, health/damage,
# drawing) HEALTH SYSTEM plus shared tank behavior, usedby both. 
# Splitting this into two duplicate classes would double the
# collision/shooting/health code for zero behavioral difference.

class Tank:
    def __init__(self, x, y, color, dark_color, controls, name, is_ai=False):
        self.x, self.y = x, y
        self.color = color
        self.dark_color = dark_color
        self.controls = controls
        self.angle = -math.pi / 2 if y > SCREEN_HEIGHT / 2 else math.pi / 2
        self.health = MAX_HEALTH
        self.size = TANK_SIZE
        self.name = name
        self.is_ai = is_ai
        self.cooldown_timer = 0
        self.hits_landed = 0
        self.alive = True
        self.ai_decision_timer = 0.5
        self.ai_move_angle = random.uniform(0, 2 * math.pi)
        self.ai_stuck_timer = 0.5
        self.ai_aim_timer = 1   # counts down to the AI's next re-aim (see ai_reaction)
        self.effects = {}   # e.g. {"speed": frames_left, "shield": frames_left}

        # target_angle is set instantly by input/AI; angle eases toward it
        # each frame for a smooth turret/hull turn instead of a hard snap.
        self.target_angle = self.angle

        # velocity is measured each frame (used by enemy AI to lead its shots)
        self.last_x, self.last_y = x, y
        self.vx, self.vy = 0.0, 0.0

        # combo tracking for the scoring system
        self.combo_count = 0
        self.last_hit_frame = -999999

    # ---------------- geometry ----------------
    def get_rect(self):
        return pygame.Rect(int(self.x - self.size / 2), int(self.y - self.size / 2),
                            self.size, self.size)

    def try_move(self, dx, dy, walls, arena_rect):
        half = self.size / 2

        def wall_blocks(rect, current_rect):
            for wall in walls:
                wr = wall.rect
                if wr.colliderect(rect):
                    # Safety net: if we're already overlapping this wall
                    # (e.g. a spawn point placed too close to it), still
                    # allow the move as long as it shrinks the overlap -
                    # i.e. we're escaping rather than pushing further in.
                    if wr.colliderect(current_rect):
                        old_overlap = current_rect.clip(wr)
                        new_overlap = rect.clip(wr)
                        if (new_overlap.width * new_overlap.height) < (old_overlap.width * old_overlap.height):
                            continue
                    return True
            return False

        # Move X and Y independently. This is the key fix: testing both
        # axes together as one combined step meant that if only the X
        # side of a diagonal move hit a wall, the WHOLE move (including
        # the perfectly fine Y side) got rejected - freezing the tank
        # solid the instant it touched any wall or arena corner. Testing
        # each axis separately lets a tank slide smoothly along whatever
        # it's pressed against instead.
        if dx:
            new_x = max(arena_rect.left + half, min(arena_rect.right - half, self.x + dx))
            test_rect = pygame.Rect(int(new_x - half), int(self.y - half), self.size, self.size)
            if not wall_blocks(test_rect, self.get_rect()):
                self.x = new_x

        if dy:
            new_y = max(arena_rect.top + half, min(arena_rect.bottom - half, self.y + dy))
            test_rect = pygame.Rect(int(self.x - half), int(new_y - half), self.size, self.size)
            if not wall_blocks(test_rect, self.get_rect()):
                self.y = new_y

    # ---------------- effects ----------------
    def apply_powerup(self, ptype):
        _, _, duration = POWERUP_TYPES[ptype]
        if ptype == "health":
            self.health = min(MAX_HEALTH, self.health + 30)
        else:
            self.effects[ptype] = duration

    def update_effects(self):
        for key in list(self.effects.keys()):
            self.effects[key] -= 1
            if self.effects[key] <= 0:
                del self.effects[key]

    def has_shield(self):
        return "shield" in self.effects

    def effective_speed(self, base_speed):
        return base_speed * 1.6 if "speed" in self.effects else base_speed

    def effective_cooldown(self, base_cooldown):
        return max(4, base_cooldown // 2) if "rapid" in self.effects else base_cooldown

    # ---------------- PLAYER TANK control (reads keyboard) ----------------
    def handle_input(self, keys, base_speed, walls, arena_rect):
        speed = self.effective_speed(base_speed)
        dx = dy = 0
        if keys[self.controls["left"]]:
            dx = -speed
            self.target_angle = math.pi
        if keys[self.controls["right"]]:
            dx = speed
            self.target_angle = 0
        if keys[self.controls["up"]]:
            dy = -speed
            self.target_angle = -math.pi / 2
        if keys[self.controls["down"]]:
            dy = speed
            self.target_angle = math.pi / 2

        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        if dx or dy:
            self.try_move(dx, dy, walls, arena_rect)

        self._update_rotation()
        self._update_velocity()
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1

    # ---------------- AI TANK control (wanders/aims/un-sticks itself) ----------------
    def ai_update(self, base_speed, walls, arena_rect, target, accuracy=1.0, reaction_frames=1):
        """Wanders semi-randomly, aims (leading a moving target) at the
        nearest player, and un-sticks itself quickly if a wall blocks it
        for too many frames in a row (instead of grinding along it).

        accuracy (0..1) and reaction_frames implement the level's aiming
        difficulty (see LEVELS ): lower accuracy adds random
        aim jitter, and a larger reaction_frames delay makes the AI keep
        its old aim longer before tracking the target's new position.
        Both come from the current level's settings, not from damage."""
        speed = self.effective_speed(base_speed)
        self.ai_decision_timer -= 1
        if self.ai_decision_timer <= 0:
            self.ai_decision_timer = random.randint(30, 70)
            self.ai_move_angle = random.uniform(0, 2 * math.pi)

        pre_x, pre_y = self.x, self.y
        dx = math.cos(self.ai_move_angle) * speed * 0.6
        dy = math.sin(self.ai_move_angle) * speed * 0.6
        self.try_move(dx, dy, walls, arena_rect)

        if self.x == pre_x and self.y == pre_y:
            self.ai_stuck_timer += 1
            if self.ai_stuck_timer > AI_STUCK_FRAME_LIMIT:
                self.ai_move_angle = random.uniform(0, 2 * math.pi)
                self.ai_decision_timer = random.randint(20, 40)
                self.ai_stuck_timer = 0
        else:
            self.ai_stuck_timer = 0

        if target is not None:
            self.ai_aim_timer -= 1
            if self.ai_aim_timer <= 0:
                self.ai_aim_timer = max(1, reaction_frames)
                dist = math.hypot(target.x - self.x, target.y - self.y)
                lead_time = dist / 9.0  # rough bullet-speed estimate in frames
                predicted_x = target.x + target.vx * lead_time
                predicted_y = target.y + target.vy * lead_time
                aim_angle = math.atan2(predicted_y - self.y, predicted_x - self.x)
                # Lower accuracy adds random aim error so easier levels miss
                # more often - difficulty via behavior, never extra damage.
                aim_error = (1.0 - accuracy) * random.uniform(-0.5, 0.5)
                self.target_angle = aim_angle + aim_error

        self._update_rotation()
        self._update_velocity()
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1

    def _update_rotation(self):
        """Eases self.angle toward self.target_angle for a smooth turn"""
        diff = (self.target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
        self.angle += diff * 0.35

    def _update_velocity(self):
        self.vx = self.x - self.last_x
        self.vy = self.y - self.last_y
        self.last_x, self.last_y = self.x, self.y

    def fire(self, bullet_speed, base_cooldown):
        cooldown = self.effective_cooldown(base_cooldown)
        if self.cooldown_timer <= 0 and self.alive:
            self.cooldown_timer = cooldown
            bx = self.x + math.cos(self.angle) * (self.size / 2 + 6)
            by = self.y + math.sin(self.angle) * (self.size / 2 + 6)
            # Each tank's bullets are tagged with its own unique name
            # ("p1", "p2", "ai1", "ai2", ...) so the self-hit check in the
            # bullet-collision loop (bullet.owner == tank.name) correctly
            # skips a tank's own bullets - including AI tanks, which
            # previously all shared the generic tag "ai" and could
            # therefore damage themselves.
            owner_tag = self.name
            return Bullet(bx, by, self.angle, bullet_speed, owner_tag)
        return None

    # HEALTH SYSTEM (single source of truth for both playerand AI tanks - bullets,
    #  zone damage, and power-up healing all
    # route through this same take_damage()/health attribute, so there
    # is only ever one health system in the whole game).
    # ================================================================
    def take_damage(self, amount):
        """Returns True if the tank was destroyed by this hit."""
        if self.has_shield():
            return False
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.alive = False
            return True
        return False

    # ---------------- drawing ----------------
    def draw(self, surface):
        if not self.alive:
            return
        rect = self.get_rect()

        # soft ground shadow for a bit of depth, drawn before anything else
        shadow = pygame.Surface((self.size + 12, self.size * 0.6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
        surface.blit(shadow, (self.x - shadow.get_width() / 2, self.y - shadow.get_height() / 2 + self.size / 2 - 4))

        if self.has_shield():
            pulse = 4 + 2 * math.sin(pygame.time.get_ticks() / 100)
            pygame.draw.circle(surface, SHIELD_CLR, (int(self.x), int(self.y)),
                                int(self.size / 2 + 8 + pulse), 3)

        # tracks
        pygame.draw.rect(surface, DARK_GREY, rect.inflate(6, -10), border_radius=4)
        # hull
        pygame.draw.rect(surface, self.dark_color, rect, border_radius=6)
        pygame.draw.rect(surface, self.color, rect.inflate(-8, -8), border_radius=4)
        # turret
        pygame.draw.circle(surface, self.dark_color, (int(self.x), int(self.y)), int(self.size * 0.28))

        barrel_len = self.size / 2 + 14
        end_x = self.x + math.cos(self.angle) * barrel_len
        end_y = self.y + math.sin(self.angle) * barrel_len
        pygame.draw.line(surface, WHITE, (self.x, self.y), (end_x, end_y), 5)

        if "speed" in self.effects:
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y) - int(self.size / 2) - 22), 3)
        if "rapid" in self.effects:
            pygame.draw.circle(surface, ORANGE, (int(self.x) + 8, int(self.y) - int(self.size / 2) - 22), 3)

        # health bar - segmented into 5 blocks with a dark border, so
        # remaining health reads clearly at a glance even mid-combat
        bar_w, bar_h = self.size, 7
        bar_x, bar_y = self.x - bar_w / 2, self.y - self.size / 2 - 16
        pygame.draw.rect(surface, DARK_GREY, (bar_x - 1, bar_y - 1, bar_w + 2, bar_h + 2), border_radius=2)
        health_color = GREEN if self.health > 50 else (YELLOW if self.health > 20 else RED)
        segments = 5
        seg_w = bar_w / segments
        filled_segments = self.health / MAX_HEALTH * segments
        for i in range(segments):
            fill_amount = max(0.0, min(1.0, filled_segments - i))
            if fill_amount <= 0:
                continue
            seg_rect = (bar_x + i * seg_w + 1, bar_y, seg_w * fill_amount - 1, bar_h)
            pygame.draw.rect(surface, health_color, seg_rect)



