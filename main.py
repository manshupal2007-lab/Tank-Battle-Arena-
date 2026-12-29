"""
TANK BATTLE ARENA :- A 2-Player Local Multiplayer Game built with Python & Pygame

FIELD PROJECT - PYTHON GAME DEVELOPMENT
S.Y.B.Sc. (Computer Science) - SEM III

GAME FEATURES:
- 2-Player local multiplayer (split keyboard controls)

- 5 progressively harder levels: more obstacles -> an AI enemy
  tank appears -> a SECOND AI tank joins and the arena shrinks 
  -> a THIRD AI tank joins for a genuine final "boss gauntlet" level

- Destructible crates: some walls can be shot open after a few
  hits, revealing shortcuts and giving bullets real tactical value
  beyond just damaging tanks

- Enemy AI: it leads its shots at a moving target instead
  of aiming where the target currently is, un-sticks itself
  immediately if it gets blocked by a wall instead of stalling, and
  scales its move speed, aim accuracy, and reaction time per level
  (see LEVELS) so difficulty rises through *behavior*, not damage

- Power-ups: Health, Speed Boost, Rapid Fire, Shield
- Combo scoring: consecutive hits landed within ~1.5 seconds of
  each other build a multiplier and pop up "+X COMBO" text

- Particle explosions, glowing shield effect,
  bullet trails, smooth tank-turn animation, a level-start fade-in,
  and a 3-2-1 countdown before each level

- Simple synthesized sound effects (no external audio files use)
  for shooting, hits, explosions, power-ups, and a
  level-complete fanfare - with an in-game mute toggle

- Persistent high score / match stats saved to a small local
  JSON file, shown on the main menu across sessions

- Health bars, hit-based scoring, and clear win/lose conditions

- Clean, user-friendly interface: menu, pause, level-complete,
  and game-over screens

CONTROLS:
  Player 1 (RED tank)  : W A S D  = move,  SPACE      = shoot
  Player 2 (BLUE tank) : Arrow keys = move, RIGHT CTRL = shoot
  P    = Pause / Resume
  M    = Mute / Unmute sound
  ENTER = Start / Continue / Restart (on menu screens)
  ESC  = Quit

POWER-UPS (pick up by driving over them):
  Green  "H" = Heal +30 HP
  Yellow "S" = Speed Boost (6 seconds)
  Orange "R" = Rapid Fire  (6 seconds)
  Blue   "D" = Shield / Damage Immunity (4 seconds)

HOW TO RUN:
    pip install pygame numpy
    python main.py

(numpy is optional - only used to generate sound effects)


PROJECT LAYOUT (split from a single file into modules):
    constants.py - screen size, colors, and all tuning constants
    sound.py     - SoundEngine (synthesized sound effects)
    entities.py  - Wall, Particle, PowerUp, Bullet
    tank.py      - Tank (shared by both players and AI)
    levels.py    - per-level arena layouts + the LEVELS config list
    game.py      - Game (state machine, main loop, update, drawing)
    main.py      - this file: the entry point that starts the game

"""

from game import Game
# ----------------------------------------------------------------------
# ENTRY POINT
# ----------------------------------------------------------------------
if __name__ == "__main__":
    game = Game()
    game.run()


