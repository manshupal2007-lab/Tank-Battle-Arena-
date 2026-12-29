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

