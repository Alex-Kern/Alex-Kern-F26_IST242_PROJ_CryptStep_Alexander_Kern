"""Pure Python game state and turn-based logic for CryptStep."""

from collections import deque
import random

from constants import GRID_HEIGHT, GRID_WIDTH

VALID_DIRECTIONS = {(0, -1), (0, 1), (-1, 0), (1, 0)}

# 21x21 dungeon divided into 9 spacious 5x5 chambers connected by 3-tile wide entryways (+)
DEFAULT_MAP = [
    "#####################",
    "#.....#.......#.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....#.......#.....#",
    "#.+++.#..+++..#.+++.#",
    "#.....#.......#.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....#.......#.....#",
    "#.+++.#..+++..#.+++.#",
    "#.....#.......#.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....+.......+.....#",
    "#.....#.......#.....#",
    "#.....#.......#.....#",
    "#.....#.......#.....#",
    "#####################",
]


def parse_walls(layout=DEFAULT_MAP):
    """Return a set of (x, y) wall coordinates from an ASCII map layout."""
    walls = set()
    for y, row in enumerate(layout):
        for x, cell in enumerate(row):
            if cell == "#":
                walls.add((x, y))
    return walls


def is_dungeon_connected(walls, start=(1, 1), exit_pos=(19, 19), bounds=(GRID_WIDTH, GRID_HEIGHT)):
    """Return True if all open floor tiles in the dungeon are reachable from start."""
    width, height = bounds
    all_open = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if (x, y) not in walls
    }
    if start not in all_open or exit_pos not in all_open:
        return False

    visited = {start}
    queue = deque([start])
    while queue:
        cx, cy = queue.popleft()
        for dx, dy in VALID_DIRECTIONS:
            nxt = (cx + dx, cy + dy)
            if nxt in all_open and nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    return visited == all_open


def compute_visible_tiles(state):
    """Return a set of (x, y) coordinates currently visible to the player.

    Visibility includes a close-range radius around the player plus the full interior
    and enclosing walls of whichever chamber(s) the player is currently inside or adjacent to.
    """
    px, py = state["player_pos"]
    width, height = state["bounds"]
    visible = set()

    # 1. Immediate proximity vision (5x5 area centered on player)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            nx, ny = px + dx, py + dy
            if 0 <= nx < width and 0 <= ny < height:
                visible.add((nx, ny))

    # 2. Full room reveal if the player is inside (or on the threshold of) a chamber
    for chamber in CHAMBER_TILES:
        chamber_set = set(chamber)
        if (px, py) in chamber_set or any(
            abs(px - cx) + abs(py - cy) == 1 for (cx, cy) in chamber_set
        ):
            for cx, cy in chamber_set:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < width and 0 <= ny < height:
                            visible.add((nx, ny))

    return visible


def generate_dungeon(seed=None):
    """Generate a randomized 21x21 9-chamber wall set with 3-tile wide entryways."""
    rng = random.Random(seed)
    walls = set()

    # Outer perimeter walls
    for x in range(GRID_WIDTH):
        walls.add((x, 0))
        walls.add((x, GRID_HEIGHT - 1))
    for y in range(GRID_HEIGHT):
        walls.add((0, y))
        walls.add((GRID_WIDTH - 1, y))

    # Internal chamber divider walls at columns 6, 14 and rows 6, 12
    for y in range(1, GRID_HEIGHT - 1):
        walls.add((6, y))
        walls.add((14, y))
    for x in range(1, GRID_WIDTH - 1):
        walls.add((x, 6))
        walls.add((x, 12))

    # Carve 3-tile wide entryways at randomized offsets along each chamber border
    row_bands = [(1, 5), (7, 11), (13, 19)]
    for band_start, band_end in row_bands:
        for wall_x in (6, 14):
            door_start = rng.randint(band_start, band_end - 2)
            for dy in range(3):
                walls.discard((wall_x, door_start + dy))

    col_bands = [(1, 5), (7, 13), (15, 19)]
    for band_start, band_end in col_bands:
        for wall_y in (6, 12):
            door_start = rng.randint(band_start, band_end - 2)
            for dx in range(3):
                walls.discard((door_start + dx, wall_y))

    # Add up to 4 single-tile interior cover pillars in spacious chambers without blocking doors
    pillar_candidates = [
        (3, 3), (10, 3), (17, 3),
        (3, 9), (10, 9), (17, 9),
        (3, 16), (10, 16), (17, 16),
    ]
    for pos in rng.sample(pillar_candidates, k=3):
        walls.add(pos)

    if not is_dungeon_connected(walls):
        return parse_walls(DEFAULT_MAP)

    return walls



DIFFICULTY_SETTINGS = {
    "easy": {"player_hp": 14, "enemies": 3, "traps": 3},
    "normal": {"player_hp": 10, "enemies": 5, "traps": 4},
    "hard": {"player_hp": 8, "enemies": 7, "traps": 6},
}

# Interior floor tiles grouped by the 9 dungeon chambers (3x3 grid of rooms)
CHAMBER_TILES = [
    [(x, y) for x in range(1, 6) for y in range(1, 6) if (x, y) != (1, 1)],        # Top-left
    [(x, y) for x in range(7, 14) for y in range(1, 6)],                           # Top-center
    [(x, y) for x in range(15, 20) for y in range(1, 6)],                          # Top-right
    [(x, y) for x in range(1, 6) for y in range(7, 12)],                           # Mid-left
    [(x, y) for x in range(7, 14) for y in range(7, 12)],                          # Mid-center
    [(x, y) for x in range(15, 20) for y in range(7, 12)],                         # Mid-right
    [(x, y) for x in range(1, 6) for y in range(13, 20)],                          # Bottom-left
    [(x, y) for x in range(7, 14) for y in range(13, 20)],                         # Bottom-center
    [(x, y) for x in range(15, 20) for y in range(13, 20) if (x, y) != (19, 19)],  # Bottom-right
]


def create_initial_state(layout=DEFAULT_MAP, difficulty="normal", randomize=False, seed=None):
    """Create and return the initial game state dictionary using pure Python data structures."""
    key = difficulty.lower()
    if key not in DIFFICULTY_SETTINGS:
        raise ValueError(f"Unknown difficulty '{difficulty}'. Choose easy, normal, or hard.")

    settings = DIFFICULTY_SETTINGS[key]
    walls = generate_dungeon(seed) if randomize else parse_walls(layout)
    player_pos = (1, 1)
    exit_pos = (19, 19)

    if not randomize:
        relics = {(17, 3), (3, 10), (10, 17)}
        all_enemies = [
            {"id": 1, "type": "skeleton", "pos": (10, 3), "hp": 2, "attack": 1},
            {"id": 2, "type": "skeleton", "pos": (17, 9), "hp": 2, "attack": 1},
            {"id": 3, "type": "skeleton", "pos": (10, 9), "hp": 2, "attack": 1},
            {"id": 4, "type": "skeleton", "pos": (3, 16), "hp": 2, "attack": 1},
            {"id": 5, "type": "skeleton", "pos": (16, 16), "hp": 2, "attack": 1},
            {"id": 6, "type": "skeleton", "pos": (12, 15), "hp": 2, "attack": 1},
            {"id": 7, "type": "skeleton", "pos": (4, 8), "hp": 2, "attack": 1},
        ]
        all_traps = [
            {"pos": (3, 3), "active": False, "interval": 2},
            {"pos": (9, 4), "active": True, "interval": 2},
            {"pos": (16, 10), "active": False, "interval": 2},
            {"pos": (9, 15), "active": True, "interval": 2},
            {"pos": (17, 14), "active": False, "interval": 2},
            {"pos": (2, 14), "active": True, "interval": 2},
        ]
        enemies = all_enemies[: settings["enemies"]]
        traps = all_traps[: settings["traps"]]
    else:
        rng = random.Random(seed)
        used = {player_pos, exit_pos} | walls

        # Guarantee at least 1 spawn per chamber across all 9 rooms
        chamber_picks = []
        for chamber in CHAMBER_TILES:
            candidates = [pos for pos in chamber if pos not in used]
            pick = rng.choice(candidates)
            used.add(pick)
            chamber_picks.append(pick)

        rng.shuffle(chamber_picks)
        relics = set(chamber_picks[:3])
        remaining_picks = chamber_picks[3:]

        all_open = [
            (x, y)
            for y in range(1, GRID_HEIGHT - 1)
            for x in range(1, GRID_WIDTH - 1)
            if (x, y) not in used
        ]
        rng.shuffle(all_open)
        extra_pool = remaining_picks + all_open

        enemies = []
        for idx in range(settings["enemies"]):
            pos = extra_pool.pop(0)
            enemies.append({"id": idx + 1, "type": "skeleton", "pos": pos, "hp": 2, "attack": 1})

        traps = []
        for idx in range(settings["traps"]):
            pos = extra_pool.pop(0)
            traps.append({"pos": pos, "active": idx % 2 == 1, "interval": 2})

    state = {
        "bounds": (GRID_WIDTH, GRID_HEIGHT),
        "walls": walls,
        "difficulty": key,
        "turn": 0,
        "status": "PLAYING",
        "player_pos": player_pos,
        "player_hp": settings["player_hp"],
        "max_hp": settings["player_hp"],
        "player_attack": 1,
        "exit_pos": exit_pos,
        "relics": relics,
        "relics_collected": 0,
        "total_relics": 3,
        "enemies": enemies,
        "traps": traps,
    }
    initial_visible = compute_visible_tiles(state)
    state["visible_tiles"] = initial_visible
    state["explored_tiles"] = set(initial_visible)
    return state


def try_move(pos, direction, walls, bounds):
    """Attempt to move an entity by (dx, dy) within grid bounds and wall constraints.

    Returns the new (x, y) position if valid, or the original pos if blocked or invalid.
    """
    if direction not in VALID_DIRECTIONS:
        return pos

    x, y = pos
    dx, dy = direction
    new_x, new_y = x + dx, y + dy
    width, height = bounds

    if not (0 <= new_x < width and 0 <= new_y < height):
        return pos

    new_pos = (new_x, new_y)
    if new_pos in walls:
        return pos

    return new_pos


def resolve_combat(player_hp, damage):
    """Apply damage to health, raising ValueError on negative damage and flooring at 0."""
    if damage < 0:
        raise ValueError("Damage cannot be negative.")
    return max(0, player_hp - damage)


def attack_enemy_at(state, target_pos):
    """If an enemy occupies target_pos, deal player attack damage and remove if defeated.

    Returns True if an enemy was attacked (consuming the player's move), False otherwise.
    """
    for enemy in list(state["enemies"]):
        if enemy["pos"] == target_pos:
            enemy["hp"] = resolve_combat(enemy["hp"], state["player_attack"])
            if enemy["hp"] == 0:
                state["enemies"].remove(enemy)
            return True
    return False


def _manhattan_distance(pos_a, pos_b):
    """Return grid Manhattan distance between two (x, y) tuples."""
    return abs(pos_a[0] - pos_b[0]) + abs(pos_a[1] - pos_b[1])


def move_enemies(state):
    """Advance each enemy one tile toward the player in a turn queue without stacking."""
    player_pos = state["player_pos"]
    walls = state["walls"]
    bounds = state["bounds"]

    for enemy in state["enemies"]:
        occupied = {other["pos"] for other in state["enemies"] if other is not enemy}
        current_pos = enemy["pos"]
        current_dist = _manhattan_distance(current_pos, player_pos)

        best_step = current_pos
        best_dist = current_dist

        # Evaluate cardinal steps in deterministic order
        for direction in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            candidate = try_move(current_pos, direction, walls, bounds)
            if candidate == current_pos or candidate in occupied:
                continue

            # Bump-attack player if adjacent rather than overlapping player's tile
            if candidate == player_pos:
                state["player_hp"] = resolve_combat(state["player_hp"], enemy["attack"])
                best_step = current_pos
                break

            dist = _manhattan_distance(candidate, player_pos)
            if dist < best_dist:
                best_dist = dist
                best_step = candidate

        enemy["pos"] = best_step


def tick_traps(state):
    """Toggle trap active states on their turn interval and damage player if standing on an active trap."""
    turn = state["turn"]
    for trap in state["traps"]:
        interval = trap.get("interval", 2)
        if interval > 0 and turn % interval == 0:
            trap["active"] = not trap["active"]

        if trap["active"] and trap["pos"] == state["player_pos"]:
            state["player_hp"] = resolve_combat(state["player_hp"], 1)


def collect_relic(state):
    """Pick up a relic if the player is standing on one, updating collected count."""
    pos = state["player_pos"]
    if pos in state["relics"]:
        state["relics"].remove(pos)
        state["relics_collected"] += 1
        return True
    return False


def check_game_state(player_pos, exit_pos, relics_collected, total_relics, player_hp):
    """Return current game status: 'PLAYING', 'WON', or 'LOST'."""
    if player_hp <= 0:
        return "LOST"
    if player_pos == exit_pos and relics_collected >= total_relics:
        return "WON"
    return "PLAYING"


def step_turn(state, direction):
    """Advance the game by one full turn: player action, enemy movement, trap ticks, and state check."""
    if state["status"] != "PLAYING":
        return state["status"]

    current_pos = state["player_pos"]
    target_pos = try_move(current_pos, direction, state["walls"], state["bounds"])
    if target_pos == current_pos:
        return state["status"]

    if not attack_enemy_at(state, target_pos):
        state["player_pos"] = target_pos
        collect_relic(state)

    state["turn"] += 1
    move_enemies(state)
    tick_traps(state)

    visible = compute_visible_tiles(state)
    state["visible_tiles"] = visible
    state["explored_tiles"].update(visible)

    state["status"] = check_game_state(
        state["player_pos"],
        state["exit_pos"],
        state["relics_collected"],
        state["total_relics"],
        state["player_hp"],
    )
    return state["status"]
