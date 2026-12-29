# Tank-Battle-Arena-

A 2-player local multiplayer tank battle game built with **Python** and **Pygame**. Battle against each other and computer-controlled enemy tanks across five progressively challenging levels. Dodge bullets, destroy crates, collect power-ups, and try to achieve the highest score.

## Table of Contents

- [About the Game](#about-the-game)
- [Features](#features)
- [Technologies and Requirements](#technologies-and-requirements)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [Controls](#controls)
- [Power-Ups](#power-ups)
- [Levels](#levels)
- [Project Structure](#project-structure)
- [Game Statistics](#game-statistics)
- [AI Assistance](#ai-assistance)
- [Troubleshooting](#troubleshooting)
- [Future Improvements](#future-improvements)

## About the Game

Tank Battle Arena is a top-down tank combat game designed for two players sharing one keyboard. Players control red and blue tanks and compete while computer-controlled enemy tanks become more challenging as the levels progress.

The game includes destructible obstacles, health and temporary power-ups, combo scoring, particle effects, synthesized sound effects, and a statistics system that saves match results locally.

## Features

- **Local 2-player multiplayer:** Two players can play on the same computer using separate keyboard controls.
- **Five progressive levels:** Each level introduces a more challenging arena and stronger enemy behaviour.
- **Enemy tank AI:** Computer-controlled tanks move around the arena, track players, lead shots toward moving targets, and adjust their accuracy and reaction time by level.
- **Destructible crates:** Shoot certain obstacles to destroy them and open new paths.
- **Power-ups:** Collect health, speed, rapid-fire, and shield bonuses.
- **Combo scoring:** Consecutive hits can build a score multiplier.
- **Visual effects:** Particle explosions, bullet trails, shield effects, muzzle flashes, and smooth tank rotation.
- **Game screens:** Main menu, countdown, pause, level-complete, game-over, and victory states.
- **Sound effects:** Sound effects are generated in code; no external audio files are required. NumPy is needed for generated audio.
- **Persistent statistics:** The game stores the high score, matches played, and player win counts in a local JSON file.
- **Resizable window:** The game scales its display when the window is resized.

## Game Statistics

The game saves the following information in `tank_battle_stats.json`:

- Highest score
- Total matches played
- Player 1 wins
- Player 2 wins

The statistics file is stored in the project directory so results can be loaded the next time the game starts.

## AI Assistance

This project was developed with assistance from **Claude AI**. AI assistance was used during the development process for ideas, code suggestions, debugging, and improving parts of the game. The project was reviewed and assembled by the author.

## Troubleshooting

**1. `ModuleNotFoundError: No module named 'pygame'`**

Install Pygame:

```bash
python -m pip install pygame
```

**2. The game runs but there is no sound**

- Install NumPy: `python -m pip install numpy`
- Check that your computer's audio output is working.
- Press `M` in the game to check the mute setting.
- Some environments may not provide audio hardware; the game can continue without sound.

**3. `ModuleNotFoundError` for a project module such as `game` or `tank`**

Make sure all project `.py` files are in the same folder and start the game from that folder using `python main.py`.

**4. The `python` command is not recognised**

Install Python and make sure it is added to your system PATH. On Windows, you can also try:

```bash
py main.py
```

## Future Improvements

Possible future enhancements include:

- Sound and music settings.
- More maps, levels, and power-ups.
- Additional game modes.
- Improved enemy AI and difficulty options.
- Online multiplayer support.
- A packaged executable for easier installation.

---

**Enjoy playing Tank Battle Arena!**


## Technologies and Requirements

| Technology / Library | Requirement | Use |
|---|---|---|
| Python 3 | Required | Main programming language |
| Pygame | Required | Game window, graphics, keyboard input, collision and audio playback |
| NumPy | Optional | Generates the game's synthesized sound effects |
| JSON | Built into Python | Saves local game statistics |
| `math`, `random`, `os`, `sys` | Built into Python | Game calculations, random behaviour and system operations |

### Prerequisites

- Python 3 installed on your computer.
- `pip` available for installing Python packages.
- A keyboard. Two players share the same keyboard.
- A desktop environment capable of opening a Pygame window.

## Installation

### 1. Download or clone the repository

Clone it using Git:

```bash
git clone https://github.com/YOUR-USERNAME/tank-battle-arena.git
```

Or download the repository as a ZIP file from GitHub and extract it.

### 2. Open the project folder

```bash
cd tank-battle-arena
```

Make sure `main.py`, `game.py`, `tank.py`, and the other Python modules are in the same project folder.

### 3. (Recommended) Create a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install the required library

Install Pygame:

```bash
python -m pip install -r requirements.txt
```

If you are not using the included requirements file, you can install it directly:

```bash
python -m pip install pygame
```

### 5. Install NumPy for sound effects (optional)

```bash
python -m pip install numpy
```

Without NumPy, the game should still run, but its synthesized sound effects will be unavailable.

## How to Run

Run the following command from the project folder:

```bash
python main.py
```

On some macOS or Linux systems, use:

```bash
python3 main.py
```

The game window will open at the main menu. Press **ENTER** to start playing.

## Controls

### Player 1 — Red Tank

| Action | Key |
|---|---|
| Move up | `W` |
| Move down | `S` |
| Move left | `A` |
| Move right | `D` |
| Shoot | `SPACE` |

### Player 2 — Blue Tank

| Action | Key |
|---|---|
| Move up | `↑` |
| Move down | `↓` |
| Move left | `←` |
| Move right | `→` |
| Shoot | `RIGHT CTRL` |

### General Controls

| Action | Key |
|---|---|
| Start / Continue / Restart | `ENTER` |
| Pause / Resume | `P` |
| Mute / Unmute sound | `M` |
| Quit the game | `ESC` |

## Power-Ups

Collect power-ups by moving a tank over them.

| Symbol | Power-up | Effect |
|---|---|---|
| H | Health | Restores 30 health points |
| S | Speed Boost | Increases movement speed for 6 seconds |
| R | Rapid Fire | Increases firing speed for 6 seconds |
| D | Shield | Protects the tank from damage for 4 seconds |

## Levels

The game contains five levels with increasing difficulty:

1. **Training Grounds**
2. **Crossfire Corridor**
3. **The Closing Vault**
4. **Twin Towers**
5. **Final Siege**

Difficulty increases through changes to the arena layout, number of enemy tanks, AI movement, aiming accuracy, reaction time, and arena shrinking on later levels.

## Project Structure

Keep all these files together in the same project directory:

```text
tank-battle-arena/
│
├── main.py                  # Program entry point
├── game.py                  # Main game loop, game states, updates and drawing
├── tank.py                  # Player and AI tank behaviour
├── entities.py              # Walls, bullets, particles and power-ups
├── levels.py                # Level layouts and difficulty settings
├── constants.py             # Screen settings, colours and gameplay constants
├── sound.py                 # Synthesized sound effects
├── requirements.txt         # Required Python packages
├── .gitignore               # Files excluded from Git
└── tank_battle_stats.json   # Created locally to store game statistics
```

The statistics JSON file is generated/updated by the game when it saves match results. It is local game data, not required source code.


