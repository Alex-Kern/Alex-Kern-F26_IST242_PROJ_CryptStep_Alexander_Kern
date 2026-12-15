# CryptStep

A turn-based grid puzzle and dungeon crawler built in Python using Pygame-CE.


## Core Concept
- **Genre:** Top-down turn-based grid crawler
- **Core Loop:** Explore a 21x21, 9-chamber dungeon under fog-of-war visibility; every valid player step or bump-attack triggers spider enemy turn-queue movement and alternating spike trap ticks.
- **Win Condition:** Collect all 3 treasure relics across the chambers and reach the exit stairs with positive HP.
- **Loss Condition:** Player HP drops to 0.
- **Difficulty & Procedural Replayability:** Supports `Easy`, `Normal`, and `Hard` presets alongside a seeded procedural dungeon generator (`generate_dungeon`) that varies doorway positions, cover pillars, and entity spawns across all nine chambers while guaranteeing path connectivity.

## Screenshots & Test Verification

[Watch CryptStep Gameplay Demo (MP4)](CryptStep_Demo.mp4)

### Final Gameplay Preview (Pixel Art, 9 Chambers & Fog of War)
![CryptStep Presentation 3 Gameplay](<Gameplay Pres3 CryptStep.png>)

### Automated Pytest Suite (25/25 Passing)
![CryptStep Presentation 3 Pytest Results](<Pytest CryptStep Pres 3.png>)

## Presentation 2 Feedback & Final Iteration
Following instructor and peer feedback on Presentation 2 (*add pixel art sets by downloading, make entryways wider / more space to move around, add more rooms, build a map randomizer, add vision-based room knowledge / fog of war, and consider a map creator*), every item was either implemented or explicitly scoped with a clear rationale:

- **More Rooms (Implemented):** Expanded the dungeon grid from `15x15` (6 chambers) to `21x21` (9 chambers arranged in a 3×3 room layout), increasing exploration depth and tactical routing options.
- **Wider Entryways & More Space to Move Around (Implemented):** Widened chamber entryways from single-tile bottlenecks to **3-tile wide openings** and expanded room interiors so players can maneuver around spider enemies without getting trapped in 1-tile corridors.
- **Map Randomizer (Implemented):** Built `generate_dungeon(seed)` in `logic.py` to procedurally randomize doorway placements along chamber dividers, place interior cover pillars, and distribute spawns across all 9 rooms, paired with `is_dungeon_connected()` (BFS flood-fill verification) so generated layouts remain solvable and deterministic when seeded.
- **Vision-Based Room Knowledge / Fog of War (Implemented):** Added `compute_visible_tiles(state)` in `logic.py` along with `visible_tiles` and `explored_tiles` tracking. Unvisited rooms remain hidden in dark fog until entered or approached; previously explored rooms remain visible in dimmed memory while active enemies and traps are only revealed within current sight range.
- **Downloaded Pixel Art Sets (Implemented):** Integrated 16×16 dungeon sprites from Kenney's *Tiny Dungeon* pack (`assets/`), scaled cleanly to `TILE_SIZE` in `rendering.py` with automatic fog-of-war shading and geometric fallback rendering if any sprite file is absent.
- **Map Creator (Declined / Out of Scope):** Declined building a manual interactive level-editor UI in favor of the procedural dungeon randomizer. A custom map creator would require dedicated editor UI tooling and solvability validation for user-drawn maps, whereas `generate_dungeon()` automatically provides fresh, BFS-verified layouts at the press of `[R]` while keeping `logic.py` completely free of UI code.

## Architecture & Module Separation
- `logic.py` — Pure Python game state and rules (`parse_walls`, `generate_dungeon`, `is_dungeon_connected`, `compute_visible_tiles`, `create_initial_state`, `try_move`, `resolve_combat`, `attack_enemy_at`, `move_enemies`, `tick_traps`, `collect_relic`, `check_game_state`, and `step_turn`) with zero Pygame imports.
- `rendering.py` — Pygame-CE sprite loader and renderer (`load_sprites`, `draw_hud`, `draw_game`) handling pixel art blitting, fog-of-war shading, HUD status bar, and win/loss overlays.
- `main.py` — Application entry point, keyboard input handling, and main game loop.
- `constants.py` — Grid dimensions (`21x21`), tile size (`32px`), HUD height (`56px`), and frame rate configuration.
- `test_logic.py` — 25 Pytest unit and edge-case tests covering movement boundaries, invalid input handling, combat damage clamping, enemy collision avoidance, trap intervals, win/loss priority, procedural dungeon determinism and BFS connectivity, and fog-of-war visibility bounds.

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
- **Arrow Keys / WASD:** Move one tile (North, South, East, West) or bump-attack an adjacent spider
- **1 / 2 / 3:** Switch difficulty (`Easy`, `Normal`, `Hard`) and generate a new run
- **R:** Generate a new procedural dungeon run
- **ESC:** Quit game

## Asset Credits
- **Pixel Art Sprites:** *Tiny Dungeon* tileset by **Kenney** (`https://kenney.nl/assets/tiny-dungeon`), licensed under **CC0 1.0 Universal (Public Domain)**.
