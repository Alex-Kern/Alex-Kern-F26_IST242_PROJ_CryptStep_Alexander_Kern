# CryptStep

A turn-based grid puzzle and dungeon crawler built in Python using Pygame-CE.

## Core Concept
- **Genre:** Top-down turn-based grid crawler
- **Core Loop:** Navigate a 15x15 chambered dungeon; every valid player step or bump-attack triggers enemy turn-queue movement and alternating trap ticks.
- **Win Condition:** Collect all 3 relics across the chambers and reach the exit stairs with positive HP.
- **Loss Condition:** Player HP drops to 0.
- **Difficulty & Replayability:** Supports `Easy`, `Normal`, and `Hard` difficulty presets alongside randomized chamber spawns so every run distributes relics, enemies, and traps across all six rooms.

## Screenshots & Test Verification

### Gameplay Preview
![CryptStep Gameplay](<Gameplay Pres2 CryptStep.png>)

### Automated Pytest Suite (19/19 Passing)
![CryptStep Pytest Results](<Pytest CryptStep Pres 2.png>)

## Presentation 1 Feedback & Iteration
Following feedback on the initial Presentation 1 design proposal, these specific adjustments were built into the playable prototype:

- **Difficulty Presets Instead of Scope Creep:** Based on Presentation 1 feedback to keep progression manageable and testable rather than over-scoping into complex upgrade systems, added `Easy` (14 HP, 2 enemies, 2 traps), `Normal` (10 HP, 3 enemies, 3 traps), and `Hard` (7 HP, 4 enemies, 4 traps) presets selectable with keys `1`, `2`, and `3`.
- **Populated Multi-Chamber Dungeon:** To avoid empty hallways and ensure active gameplay across the 15x15 grid, structured the map into 6 distinct chambers connected by doorways (`+`) and ensured every room spawns at least one relic, enemy, or trap while keeping walls, the player start `(1, 1)`, and the exit `(13, 13)` clear.
- **Randomized Run Replayability:** Added randomized chamber spawn generation (`randomize=True` in `logic.py`, triggered via `R`) so each run varies hazard and relic locations without breaking solvability.

## Architecture
- `logic.py` — Pure Python game state, chambered map parser, movement/wall collision, bump combat, non-stacking enemy turn queue, trap ticks, and win/loss evaluation (zero Pygame imports).
- `rendering.py` — Pygame-CE high-contrast grid rendering, HUD status bar, and win/loss overlays.
- `main.py` — Application entry point, keyboard input mapping, and primary game loop.
- `constants.py` — Grid dimensions (`15x15`), tile size (`40px`), HUD height, and frame rate configuration.
- `test_logic.py` — 19 Pytest unit and edge-case tests covering movement boundaries, combat damage validation, enemy collision avoidance, trap intervals, win/loss states, and randomized chamber coverage.

## Setup & Controls
1. Install dependencies:
   ```bash
   pip install pygame-ce pytest
   ```
2. Run the game:
   ```bash
   python main.py
   ```
3. Run the automated test suite:
   ```bash
   python -m pytest -v
   ```

### Controls
- **Arrow Keys / WASD:** Move one tile (North, South, East, West) or bump-attack an adjacent enemy
- **1 / 2 / 3:** Switch difficulty (`Easy`, `Normal`, `Hard`) and start a new run
- **R:** Generate a new randomized dungeon run
- **ESC:** Quit game
