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
Following instructor feedback on Presentation 1 (*fill every chamber, keep things random, add difficulty settings, add replayability such as character upgrades, add character select tied to difficulty, and consider adaptive difficulty*), each point was either built into this prototype or explicitly scoped with a clear rationale:

- **Fill Every Chamber (Implemented):** Divided the 15x15 dungeon into 6 distinct chambers connected by doorways (`+`). `create_initial_state()` ensures every chamber is populated with at least one relic, enemy, or trap while keeping walls, the player start `(1, 1)`, and the exit stairs `(13, 13)` clear.
- **Keep Things Random (Implemented):** Added randomized chamber spawn generation (`randomize=True` in `logic.py`, triggered via `R`) so relic, enemy, and trap coordinates vary across runs for replayability while remaining deterministic when seeded for Pytest.
- **Difficulty Settings (Implemented):** Added three difficulty modes—`Easy` (14 HP, 2 enemies, 2 traps), `Normal` (10 HP, 3 enemies, 3 traps), and `Hard` (7 HP, 4 enemies, 4 traps)—switchable at any time with keys `1`, `2`, and `3`.
- **Replayability & Character Upgrades (Scoped / Deferred to Presentation 3):** Achieved immediate replayability through randomized chamber spawns and difficulty tiers, while intentionally deferring mid-run stat or character upgrades for Presentation 2 so core combat (`player_attack = 1`) and turn balance could be thoroughly tested first.
- **Character Select Tied to Difficulty (Simplified to Direct Difficulty Hotkeys):** Rather than building a separate pre-game character-select menu screen for the prototype, difficulty selection (`1` / `2` / `3`) directly configures the player's starting HP pool alongside enemy and trap counts so players can jump straight into testing the core loop.
- **Adaptive Difficulty (Declined for Prototype):** Chose fixed, player-selected difficulty presets over automatic mid-run adaptive scaling. Because CryptStep is a turn-based grid puzzle, static enemy counts and damage values keep tactical planning predictable for the player and deterministic for automated Pytest edge-case testing.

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

### Current Scope & Known Limitations
- **Single-Floor Layout:** The current prototype features a single 15x15 six-chamber floor layout rather than multi-floor dungeon progression.
- **Single Enemy Archetype:** All enemies currently share the same chase AI and base stats (`HP: 2`, `Attack: 1`), with difficulty scaling via enemy/trap counts and starting player HP.
- **Geometric Placeholder Visuals:** Uses high-contrast Pygame geometric primitives and HUD text rather than custom sprite art or sound effects.
- **Greedy Manhattan Pathing:** Enemies evaluate immediate cardinal neighbors by Manhattan distance rather than full A* pathfinding around multi-wall U-bends.
