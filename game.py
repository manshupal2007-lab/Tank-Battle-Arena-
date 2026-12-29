"""
GAME - overall game state machine (menu / countdown / playing / paused
/ level-complete / game-over / victory), the main loop, update logic,
and all drawing/UI. This is the class every other module feeds into.
"""
import json
import math
import os
import random
import sys

import pygame

from constants import *
from sound import SoundEngine
from entities import Particle, PowerUp, Bullet, POWERUP_TYPES
from tank import Tank
from levels import LEVELS

# GAME STATE - start/playing/paused/level-complete/game-over/
# victory, win-condition detection (check_round_end), and restart flow.

class Game:
    STATE_MENU = "menu"
    STATE_COUNTDOWN = "countdown"
    STATE_PLAYING = "playing"
    STATE_PAUSED = "paused"
    STATE_LEVEL_COMPLETE = "level_complete"
    STATE_GAME_OVER = "game_over"
    STATE_VICTORY = "victory"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Tank Battle Arena")
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("arial", 50, bold=True)
        self.font_med = pygame.font.SysFont("arial", 28, bold=True)
        self.font_small = pygame.font.SysFont("arial", 19)
        self.font_tiny = pygame.font.SysFont("arial", 16, bold=True)

        self.sound = SoundEngine()
        self.game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        self.state = self.STATE_MENU
        self.level_index = 0
        self.score_p1 = 0
        self.score_p2 = 0
        self.winner_text = ""
        self.countdown_timer = COUNTDOWN_FRAMES

        self.frame_count = 0
        self.fade_alpha = 0
        self.popups = []       # floating combo/bonus text: {text,x,y,color,timer,max_timer}

        self.stats = self.load_stats()

        self.reset_level()

    # -------------------- PERSISTENCE --------------------

    def load_stats(self):
        default = {"high_score": 0, "matches_played": 0, "p1_wins": 0, "p2_wins": 0}
        try:
            if os.path.exists(STATS_FILE):
                with open(STATS_FILE, "r") as f:
                    data = json.load(f)
                    default.update(data)
        except Exception:
            pass
        return default

    def save_stats(self):
        try:
            with open(STATS_FILE, "w") as f:
                json.dump(self.stats, f)
        except Exception:
            pass  # non-fatal: game just won't remember stats this run

    # -------------------- LEVEL SETUP --------------------

    def reset_level(self):
        level = LEVELS[self.level_index]
        self.walls = level["walls"]()
        self.tank_speed = level["tank_speed"]
        self.bullet_speed = level["bullet_speed"]
        self.fire_cooldown = level["fire_cooldown"]
        self.ai_count = level["ai_count"]
        self.ai_move_speed = level["ai_move_speed"]
        self.ai_fire_rate = level["ai_fire_rate"]
        self.ai_accuracy = level["ai_accuracy"]
        self.ai_reaction = level["ai_reaction"]
        self.ai_aggressive_targeting = level["ai_aggressive_targeting"]
        self.shrink_arena = level["shrink_arena"]
        self.powerups_enabled = level["powerups"]
        self.powerup_max_active = level["powerup_max_active"]
        self.powerup_spawn_range = level["powerup_spawn_range"]
        self.arena_rect = pygame.Rect(60, 80, SCREEN_WIDTH - 120, SCREEN_HEIGHT - 160)
        self.arena_shrink_timer = 1
        self.bullets = []
        self.particles = []
        self.powerups = []
        self.popups = []
        self.powerup_spawn_timer = random.randint(*self.powerup_spawn_range)

        p1_controls = {"up": pygame.K_w, "down": pygame.K_s,
                        "left": pygame.K_a, "right": pygame.K_d, "fire": pygame.K_SPACE}
        p2_controls = {"up": pygame.K_UP, "down": pygame.K_DOWN,
                        "left": pygame.K_LEFT, "right": pygame.K_RIGHT, "fire": pygame.K_RCTRL}

        self.p1 = Tank(150, SCREEN_HEIGHT / 2, RED, DARK_RED, p1_controls, "p1")
        self.p2 = Tank(SCREEN_WIDTH - 150, SCREEN_HEIGHT / 2, BLUE, DARK_BLUE, p2_controls, "p2")

        # Build up to level["ai_count"] AI tanks (any number, no hardcoded
        # cap) at random validated positions - see spawn_ai_tanks().
        self.ai_tanks = self.spawn_ai_tanks(self.ai_count) if self.ai_count > 0 else []

        self.countdown_timer = COUNTDOWN_FRAMES

    # -------------------- AI SPAWNING --------------------
    def _ai_spawn_rect_valid(self, cand_rect, occupied_rects):
       
        if not self.arena_rect.contains(cand_rect):
            return False
        if any(w.rect.colliderect(cand_rect) for w in self.walls):
            return False
        if any(cand_rect.colliderect(occ) for occ in occupied_rects):
            return False
        return True

    def spawn_ai_tanks(self, count):
        """Places up to `count` AI tanks spawn random positions
        that are validated to be: fully inside the arena boundary, and
        kept a minimum distance from both players and every other AI
        tank already placed this call. Each tank gets AI_SPAWN_ATTEMPTS
        random tries; if the arena genuinely doesn't have room for the
        full requested count, spawning stops early and only however many
        tanks safely fit are returned - never an overlapping/off-arena
        spawn. Uses self.arena_rect at call time, so it also works
        correctly on levels where the arena later shrinks (spawning
        always happens once, at the arena's starting size, before any
        shrink timer runs)."""
        half = TANK_SIZE / 2
        gap = AI_SPAWN_MIN_GAP
        occupied_rects = [self.p1.get_rect().inflate(30, 30),
                           self.p2.get_rect().inflate(30, 30)]
        spawned = []
        for i in range(count):
            placed = False
            for _ in range(AI_SPAWN_ATTEMPTS):
                x = random.uniform(self.arena_rect.left + half, self.arena_rect.right - half)
                y = random.uniform(self.arena_rect.top + half, self.arena_rect.bottom - half)
                cand_rect = pygame.Rect(int(x - half), int(y - half), TANK_SIZE, TANK_SIZE)
                if self._ai_spawn_rect_valid(cand_rect, occupied_rects):
                    spawned.append(Tank(x, y, ORANGE, (150, 90, 20), {}, f"ai{i + 1}", is_ai=True))
                    occupied_rects.append(cand_rect.inflate(gap, gap))
                    placed = True
                    break
            if not placed:
                # No safe space left for another tank - stop rather than
                # force an overlapping/off-arena spawn; whatever fit so
                # far is returned.
                break
        return spawned

    def finalize_match(self):
        """Called once when a match ends (either a draw, or all levels
        cleared) so results are written to the persistent stats file."""
        self.stats["matches_played"] += 1
        best = max(self.score_p1, self.score_p2)
        if best > self.stats["high_score"]:
            self.stats["high_score"] = best
        if self.score_p1 > self.score_p2:
            self.stats["p1_wins"] += 1
        elif self.score_p2 > self.score_p1:
            self.stats["p2_wins"] += 1
        self.save_stats()

    def spawn_popup(self, text, x, y, color):
        self.popups.append({"text": text, "x": x, "y": y, "color": color,
                             "timer": 60, "max_timer": 60})

    # -------------------- MAIN LOOP --------------------
    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            running = self.handle_events()

            if self.state == self.STATE_COUNTDOWN:
                self.countdown_timer -= 1
                if self.countdown_timer <= 0:
                    self.state = self.STATE_PLAYING
                    self.fade_alpha = 255
            elif self.state == self.STATE_PLAYING:
                self.update_playing()

            self.draw()

        pygame.quit()
        sys.exit()

    # -------------------- EVENTS --------------------
    def start_countdown(self):
        self.countdown_timer = COUNTDOWN_FRAMES
        self.state = self.STATE_COUNTDOWN

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.VIDEORESIZE:
                # Window was resized or maximized/restored by the OS.
                # Actual content still renders at a fixed logical resolution
                # and gets scaled to fit this in draw() - see _blit_scaled_to_window().
                self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if event.key == pygame.K_m:
                    self.sound.muted = not getattr(self.sound, "muted", False)

                if self.state == self.STATE_MENU and event.key == pygame.K_RETURN:
                    self.start_countdown()

                elif self.state == self.STATE_PLAYING and event.key == pygame.K_p:
                    self.state = self.STATE_PAUSED
                elif self.state == self.STATE_PAUSED and event.key == pygame.K_p:
                    self.state = self.STATE_PLAYING

                elif self.state == self.STATE_LEVEL_COMPLETE and event.key == pygame.K_RETURN:
                    self.level_index += 1
                    if self.level_index >= len(LEVELS):
                        self.state = self.STATE_VICTORY
                        self.finalize_match()
                    else:
                        self.reset_level()
                        self.start_countdown()

                elif event.key == pygame.K_RETURN and self.state in (
                    self.STATE_GAME_OVER, self.STATE_VICTORY
                ):
                    self.level_index = 0
                    self.score_p1 = 0
                    self.score_p2 = 0
                    self.reset_level()
                    self.state = self.STATE_MENU

                if self.state == self.STATE_PLAYING:
                    if event.key == self.p1.controls["fire"]:
                        b = self.p1.fire(self.bullet_speed, self.fire_cooldown)
                        if b:
                            self.bullets.append(b)
                            self.spawn_muzzle_flash(self.p1)
                            self.sound.play("shoot")
                    if event.key == self.p2.controls["fire"]:
                        b = self.p2.fire(self.bullet_speed, self.fire_cooldown)
                        if b:
                            self.bullets.append(b)
                            self.spawn_muzzle_flash(self.p2)
                            self.sound.play("shoot")
        return True

    # -------------------- HELPERS --------------------
    def spawn_explosion(self, x, y, color, count=26):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def spawn_big_explosion(self, x, y):
        """A destroyed tank gets a richer, layered burst instead of one
        flat color: a bright core, an outer ring, and lingering smoke."""
        self.spawn_explosion(x, y, RED, count=30)
        self.spawn_explosion(x, y, YELLOW, count=14)
        for _ in range(10):
            smoke = Particle(x, y, DARK_GREY, speed_range=(0.3, 1.2),
                              life_range=(40, 70), size_range=(4, 7))
            self.particles.append(smoke)

    def spawn_muzzle_flash(self, tank):
        """A tiny bright burst at the barrel tip when a shot is fired -
        cheap to add, makes shooting feel more immediate."""
        bx = tank.x + math.cos(tank.angle) * (tank.size / 2 + 16)
        by = tank.y + math.sin(tank.angle) * (tank.size / 2 + 16)
        for _ in range(5):
            self.particles.append(Particle(bx, by, YELLOW, speed_range=(0.5, 2),
                                            life_range=(6, 12), size_range=(2, 3)))

    def all_tanks(self, alive_only=True):
        tanks = [self.p1, self.p2, *self.ai_tanks]
        return [t for t in tanks if t.alive] if alive_only else tanks

    def spawn_powerup(self):
        for _ in range(20):
            x = random.randint(self.arena_rect.left + 40, self.arena_rect.right - 40)
            y = random.randint(self.arena_rect.top + 40, self.arena_rect.bottom - 40)
            rect = pygame.Rect(x - 16, y - 16, 32, 32)
            if any(w.rect.colliderect(rect) for w in self.walls):
                continue
            ptype = random.choice(list(POWERUP_TYPES.keys()))
            self.powerups.append(PowerUp(x, y, ptype))
            return

    # -------------------- UPDATE --------------------
    def update_playing(self):
        self.frame_count += 1
        keys = pygame.key.get_pressed()

        if self.p1.alive:
            self.p1.handle_input(keys, self.tank_speed, self.walls, self.arena_rect)
        if self.p2.alive:
            self.p2.handle_input(keys, self.tank_speed, self.walls, self.arena_rect)
        self.p1.update_effects()
        self.p2.update_effects()

        # ---- AI tanks (behavior scales per level) ----
        players_alive = [p for p in (self.p1, self.p2) if p.alive]
        for ai in self.ai_tanks:
            if not ai.alive:
                continue
            # Target selection: on the harder levels the AI focuses
            # whichever player is weakest (more aggressive, harder to
            # revive a losing fight); easier levels just pick whoever
            # is nearest.
            target = None
            if players_alive:
                if self.ai_aggressive_targeting and len(players_alive) > 1:
                    target = min(players_alive, key=lambda p: (p.health, math.hypot(p.x - ai.x, p.y - ai.y)))
                else:
                    target = min(players_alive, key=lambda p: math.hypot(p.x - ai.x, p.y - ai.y))
            ai.ai_update(self.tank_speed * self.ai_move_speed, self.walls, self.arena_rect,
                         target, accuracy=self.ai_accuracy, reaction_frames=self.ai_reaction)
            ai.update_effects()
            b = ai.fire(self.bullet_speed * AI_BULLET_SPEED_FACTOR, self.ai_fire_rate)
            if b:
                self.bullets.append(b)
                self.spawn_muzzle_flash(ai)
                self.sound.play("shoot")

        if self.shrink_arena:
            self.arena_shrink_timer += 0.5
            if self.arena_shrink_timer % 60 == 0 and self.arena_rect.width > 150:
                self.arena_rect.inflate_ip(-2, -2)

        if self.fade_alpha > 0:
            self.fade_alpha = max(0, self.fade_alpha - FADE_IN_STEP)

        # ---- power-ups ----
        if self.powerups_enabled:
            self.powerup_spawn_timer -= 1
            if self.powerup_spawn_timer <= 0 and len(self.powerups) < self.powerup_max_active:
                self.spawn_powerup()
                self.powerup_spawn_timer = random.randint(*self.powerup_spawn_range)

            for pu in self.powerups[:]:
                pu.update()
                for tank in self.all_tanks():
                    if pu.get_rect().colliderect(tank.get_rect()):
                        tank.apply_powerup(pu.ptype)
                        color, letter, _ = POWERUP_TYPES[pu.ptype]
                        self.spawn_explosion(pu.x, pu.y, color, count=14)
                        self.spawn_popup(letter, pu.x, pu.y - 20, color)
                        self.sound.play("powerup")
                        self.powerups.remove(pu)
                        break

        # ---- particles & popups ----
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)
        for popup in self.popups[:]:
            popup["y"] -= 0.6
            popup["timer"] -= 1
            if popup["timer"] <= 0:
                self.popups.remove(popup)

        # ---- bullets ----
        for bullet in self.bullets[:]:
            bullet.update(self.walls, self.arena_rect)
            if not bullet.alive:
                if bullet.hit_wall is not None and bullet.hit_wall.destructible:
                    wall = bullet.hit_wall
                    destroyed = wall.take_hit()
                    self.spawn_explosion(bullet.x, bullet.y, (150, 100, 60), count=10)
                    if destroyed:
                        if wall in self.walls:
                            self.walls.remove(wall)
                        self.spawn_explosion(wall.rect.centerx, wall.rect.centery, ORANGE, count=22)
                        self.sound.play("explosion")
                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                continue

            b_rect = bullet.get_rect()
            for tank in self.all_tanks():
                if bullet.owner == tank.name:
                    continue
                if b_rect.colliderect(tank.get_rect()):
                    destroyed = tank.take_damage(BULLET_DAMAGE)
                    if tank.has_shield():
                        self.spawn_explosion(tank.x, tank.y, SHIELD_CLR, count=8)
                    else:
                        self.spawn_explosion(bullet.x, bullet.y, tank.color, count=10)
                        self.sound.play("hit")
                        self.register_hit(bullet.owner, tank)
                    if destroyed:
                        self.spawn_big_explosion(tank.x, tank.y)
                        self.sound.play("explosion")
                    bullet.alive = False
                    break
            if not bullet.alive and bullet in self.bullets:
                self.bullets.remove(bullet)

        self.check_round_end()

    def register_hit(self, owner_name, target_tank):

        """Tracks hit and count point per hit)."""

        shooter = self.p1 if owner_name == "p1" else (self.p2 if owner_name == "p2" else None)
        if shooter is None:
            return  # AI hits don't build combos / bonus score

        shooter.hits_landed += 1
        if self.frame_count - shooter.last_hit_frame <= COMBO_WINDOW_FRAMES:
            shooter.combo_count += 1
        else:
            shooter.combo_count = 1
        shooter.last_hit_frame = self.frame_count

        bonus = 5 * shooter.combo_count
        if shooter is self.p1:
            self.score_p1 += bonus
        else:
            self.score_p2 += bonus

        label = f"+{bonus}" if shooter.combo_count == 1 else f"+{bonus}  COMBO x{shooter.combo_count}!"
        self.spawn_popup(label, target_tank.x, target_tank.y - 30, shooter.color)

    def check_round_end(self):
        # Remove any AI tanks destroyed this frame first, and award the
        # small per-kill bonus (this is independent of who wins the level).
        for ai in self.ai_tanks[:]:
            if not ai.alive:
                self.ai_tanks.remove(ai)
                if self.p1.alive:
                    self.score_p1 += 10
                if self.p2.alive:  #Bonus if both are alive and ai_tank is not alive then both get 10 points.
                    self.score_p2 += 10

        p1_dead = not self.p1.alive
        p2_dead = not self.p2.alive

        if p1_dead and p2_dead:
            self.winner_text = "DRAW! Both players were destroyed - no winner this level."
            self.state = self.STATE_GAME_OVER
            self.finalize_match()
            return

        # A player only wins the level once EVERY AI tank AND the other
        # player are both defeated. Simply having the other player die
        # player still has to finish off the remaining AI tanks themselves.

        if self.ai_tanks:
            return  # AI enemies still alive - level isn't decided yet

        if p1_dead and self.p2.alive:
            self.score_p2 += 50
            self.winner_text = "PLAYER 2 WINS THE LEVEL!  (Player 1 was defeated)"
            self.state = self.STATE_LEVEL_COMPLETE
            self.sound.play_sequence("level_up")
        elif p2_dead and self.p1.alive:
            self.score_p1 += 50
            self.winner_text = "PLAYER 1 WINS THE LEVEL!  (Player 2 was defeated)"
            self.state = self.STATE_LEVEL_COMPLETE
            self.sound.play_sequence("level_up")
        # else: all AI cleared and both players still alive -> pure PvP continues

    # -------------------- DRAWING --------------------
    def draw(self):
        self.game_surface.fill(BLACK) #Main UI color

        if self.state == self.STATE_MENU:
            self.draw_menu()
        elif self.state == self.STATE_COUNTDOWN:
            self.draw_arena()
            count = self.countdown_timer // FPS + 1
            label = "GO!" if self.countdown_timer <= 0 else str(count)
            self.draw_overlay_text(label, "Get ready...", big=True)
        elif self.state in (self.STATE_PLAYING, self.STATE_PAUSED):
            self.draw_arena()
            if self.state == self.STATE_PAUSED:
                self.draw_overlay_text("PAUSED", "Press P to Resume")
        elif self.state == self.STATE_LEVEL_COMPLETE:
            self.draw_arena()
            self.draw_overlay_text(self.winner_text, "Press ENTER for next level")
        elif self.state == self.STATE_GAME_OVER:
            self.draw_arena()
            self.draw_overlay_text(self.winner_text, "Press ENTER to return to Menu")
        elif self.state == self.STATE_VICTORY:
            self.draw_overlay_text("ALL LEVELS COMPLETE!", "Press ENTER to return to Menu", big=True)

        self._blit_scaled_to_window()
        pygame.display.flip()

    def _blit_scaled_to_window(self):
        """Scales the fixed 900x650 game_surface to fit however big the
        actual window currently is (resized or maximized)."""
        win_w, win_h = self.screen.get_size()
        scale = min(win_w / SCREEN_WIDTH, win_h / SCREEN_HEIGHT)
        scaled_w = max(1, int(SCREEN_WIDTH * scale))
        scaled_h = max(1, int(SCREEN_HEIGHT * scale))

        self.screen.fill(BLACK)
        if (scaled_w, scaled_h) == (SCREEN_WIDTH, SCREEN_HEIGHT):
            scaled = self.game_surface
        else:
            scaled = pygame.transform.smoothscale(self.game_surface, (scaled_w, scaled_h))
        blit_x = (win_w - scaled_w) // 2
        blit_y = (win_h - scaled_h) // 2
        self.screen.blit(scaled, (blit_x, blit_y))

    # UI - menu, health bars, score,
    # pause/level-complete/game-over screens
    def draw_menu(self):
        surf = self.game_surface
        for gx in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(surf, GRID_LINE, (gx, 0), (gx, SCREEN_HEIGHT))
        for gy in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.line(surf, GRID_LINE, (0, gy), (SCREEN_WIDTH, gy))

        bob = math.sin(pygame.time.get_ticks() / 900) * 15
        for tx, color in ((120, DARK_RED), (SCREEN_WIDTH - 120, DARK_BLUE)):
                    # distance in x-axis,UI tank color                  # UI tank color
            silhouette = pygame.Rect(0, 0, TANK_SIZE, TANK_SIZE)
            silhouette.center = (tx + bob, SCREEN_HEIGHT - 90)
            pygame.draw.rect(surf, color, silhouette, border_radius=6)
            pygame.draw.circle(surf, color, silhouette.center, int(TANK_SIZE * 0.28))

        title_bob = math.sin(pygame.time.get_ticks() / 900) * 6 # UI tank battle arena levitation
        title = self.font_big.render("TANK BATTLE ARENA", True, YELLOW)
        surf.blit(title, title.get_rect(center=(SCREEN_WIDTH / 2, 100 + title_bob)))
        sub = self.font_small.render("", True, YELLOW)
        surf.blit(sub, sub.get_rect(center=(SCREEN_WIDTH / 2, 150)))

        lines = [
            "2-Player Local Multiplayer  -  5 Levels",
            "",
            "Player 1 (RED):  W A S D to move,  SPACE to shoot",
            "Player 2 (BLUE): Arrow keys to move,  RIGHT CTRL to shoot",
            "P = Pause      ESC = Quit",
            "",
            "POWER-UPS:",
            "Green H = Heal    Yellow S = Speed    Orange R = Rapid Fire    Blue D = Shield",
        ]
        y = 200 # UI white content height
        for line in lines:
            text = self.font_small.render(line, True, WHITE)
            surf.blit(text, text.get_rect(center=(SCREEN_WIDTH / 2, y)))
            y += 30 

        stats_line = (
            f"All-Time Best Score: {self.stats['high_score']}    |    "
            f"Matches Played: {self.stats['matches_played']}    |    "
            f"P1 Wins: {self.stats['p1_wins']}    P2 Wins: {self.stats['p2_wins']}"
        )
        stats_text = self.font_tiny.render(stats_line, True, GREY) # Score color
        surf.blit(stats_text, stats_text.get_rect(center=(SCREEN_WIDTH / 2, y + 5)))

        mute_line = "SOUND: MUTED (press M to unmute)" if self.sound.muted else "SOUND: ON (press M to mute)"
        mute_text = self.font_tiny.render(mute_line, True, GREY)
        surf.blit(mute_text, mute_text.get_rect(center=(SCREEN_WIDTH / 2, y + 28)))

        blink = int(pygame.time.get_ticks() / 400) % 2 == 0 # blink hota hai
        if blink:
            prompt = self.font_med.render("Press ENTER to Start", True, YELLOW)
            surf.blit(prompt, prompt.get_rect(center=(SCREEN_WIDTH / 2, y + 70))) # height in y 

    def draw_arena(self):
        surf = self.game_surface
        surf.fill(BG_DARK) # Game Background Color

        for gx in range(0, SCREEN_WIDTH, 40): # column grid change
            pygame.draw.line(surf, GRID_LINE, (gx, 0), (gx, SCREEN_HEIGHT))
        for gy in range(0, SCREEN_HEIGHT, 40): # Row grid change
            pygame.draw.line(surf, GRID_LINE, (0, gy), (SCREEN_WIDTH, gy))

        level = LEVELS[self.level_index]
        pygame.draw.rect(surf, GREY, self.arena_rect, 4, border_radius=8)
                            #Game level Border color
        for wall in self.walls:
            wall.draw(surf)

        for pu in self.powerups:
            pu.draw(surf, self.font_tiny)

        for bullet in self.bullets:
            bullet.draw(surf)

        self.p1.draw(surf)
        self.p2.draw(surf)
        for ai in self.ai_tanks:
            ai.draw(surf)

        for p in self.particles:
            p.draw(surf)

        for popup in self.popups:
            fade = popup["timer"] / popup["max_timer"]
            text_surf = self.font_small.render(popup["text"], True, popup["color"])
            text_surf.set_alpha(int(255 * fade))
            surf.blit(text_surf, text_surf.get_rect(center=(int(popup["x"]), int(popup["y"]))))

        # HUD - drawn on small translucent panels instead of bare text
        # directly on the arena, so it stays readable over any background
        self.draw_panel(surf, 12, 12, 260, 55)
        hud_level = self.font_small.render(level["name"], True, WHITE)
        surf.blit(hud_level, (20, 18))
        hud_score = self.font_small.render(
            f"P1: {self.score_p1}   |   P2: {self.score_p2}", True, WHITE)
        surf.blit(hud_score, (20, 40))

        right_panel_w = 200
        self.draw_panel(surf, SCREEN_WIDTH - right_panel_w - 12, 12, right_panel_w, 50)
        hits = self.font_small.render(
            f"Hits - P1: {self.p1.hits_landed}  P2: {self.p2.hits_landed}", True, GREY)
        surf.blit(hits, (SCREEN_WIDTH - right_panel_w - 4, 18))
        mute_hint = self.font_tiny.render("M: Mute" if not self.sound.muted else "M: Unmute", True, GREY)
        surf.blit(mute_hint, (SCREEN_WIDTH - right_panel_w - 4, 40))

        self.draw_effect_badges(surf, self.p1, 20, SCREEN_HEIGHT - 30)
        self.draw_effect_badges(surf, self.p2, SCREEN_WIDTH - 220, SCREEN_HEIGHT - 30)

        # fade-in when a level starts, so the action doesn't pop in abruptly
        if self.fade_alpha > 0:
            fade_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade_overlay.fill((0, 0, 0, self.fade_alpha))
            surf.blit(fade_overlay, (0, 0))

    def draw_panel(self, surf, x, y, w, h):
        """Small translucent rounded-rect background, used behind HUD text
        so it stays legible regardless of what's happening underneath."""
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (10, 10, 14, 140), panel.get_rect(), border_radius=10)
        surf.blit(panel, (x, y))

    def draw_effect_badges(self, surf, tank, x, y):
        labels = []
        if "speed" in tank.effects:
            labels.append(("SPEED", YELLOW, tank.effects["speed"]))
        if "rapid" in tank.effects:
            labels.append(("RAPID", ORANGE, tank.effects["rapid"]))
        if "shield" in tank.effects:
            labels.append(("SHIELD", SHIELD_CLR, tank.effects["shield"]))
        for i, (name, color, frames) in enumerate(labels):
            seconds = frames // FPS + 1
            text = self.font_tiny.render(f"{name} {seconds}s", True, color)
            surf.blit(text, (x + i * 90, y))

    def draw_overlay_text(self, main_text, sub_text, big=False):
        surf = self.game_surface
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surf.blit(overlay, (0, 0))

        font_main = self.font_big if big else self.font_med
        main_surf = font_main.render(main_text, True, YELLOW)
        surf.blit(main_surf, main_surf.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 20)))

        sub_surf = self.font_small.render(sub_text, True, WHITE)
        surf.blit(sub_surf, sub_surf.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 30)))


