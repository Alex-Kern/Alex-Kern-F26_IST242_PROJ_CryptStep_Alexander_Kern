"""Pure game logic for CryptStep. Decoupled from Pygame."""

from constants import GRID_HEIGHT, GRID_WIDTH

# 15x15 layout with distinct chambers connected by doorways ('+')
DEFAULT_MAP = [
    "###############",
    "#.....#.......#",
    "#.....#.......#",
    "#.....+.......#",
    "#.....#.......#",
    "###+#####+#####",
    "#.......#.....#",
    "#.......+.....#",
    "#.......#.....#",
    "#####+#####+###",
    "#.....#.......#",
    "#.....#.......#",
    "#.....+.......#",
    "#.....#.......#",
    "###############",
]


def parse_walls(layout=DEFAULT_MAP):
    """Extract a set of (x, y) wall coordinate tuples from the map layout."""
    walls = set()
    for y, row in enumerate(layout):
        for x, ch in enumerate(row):
            if ch == "#":
                walls.add((x, y))
    return walls


def create_initial_state(layout=DEFAULT_MAP):
    """Create and return the initial game state dictionary using pure Python data structures."""
    walls = parse_walls(layout)
    return {
        "bounds": (GRID_WIDTH, GRID_HEIGHT),
        "walls": walls,
        "turn": 0,
        "status": "PLAYING",
        "player_pos": (1, 1),
        "player_hp": 10,
        "max_hp": 10,
        "player_attack": 1,
        "exit_pos": (13, 13),
        "relics": {(11, 2), (3, 7), (2, 12)},  # 3 relics in separate chambers
        "relics_collected": 0,
        "total_relics": 3,
        "enemies": [
            {"id": 1, "type": "skeleton", "pos": (10, 3), "hp": 2, "attack": 1},
            {"id": 2, "type": "skeleton", "pos": (12, 8), "hp": 2, "attack": 1},
            {"id": 3, "type": "skeleton", "pos": (9, 11), "hp": 2, "attack": 1},
        ],
        "traps": [
            {"pos": (3, 3), "active": False, "interval": 2},
            {"pos": (5, 6), "active": True, "interval": 2},
            {"pos": (11, 10), "active": False, "interval": 2},
        ],
    }

def render_ascii_map(state):
    """Return a printable 15x15 text view of the current game state."""
    width, height = state["bounds"]
    enemy_positions = {enemy["pos"] for enemy in state["enemies"]}
    active_traps = {t["pos"] for t in state["traps"] if t["active"]}
    inactive_traps = {t["pos"] for t in state["traps"] if not t["active"]}

    rows = []
    for y in range(height):
        line = []
        for x in range(width):
            pos = (x, y)
            if pos == state["player_pos"]:
                line.append("P")
            elif pos in state["walls"]:
                line.append("#")
            elif pos == state["exit_pos"]:
                line.append("X")
            elif pos in enemy_positions:
                line.append("E")
            elif pos in state["relics"]:
                line.append("R")
            elif pos in active_traps:
                line.append("T")
            elif pos in inactive_traps:
                line.append("t")
            else:
                line.append(".")
        rows.append(" ".join(line))
    return "\n".join(rows)

VALID_DIRECTIONS = {(0, -1), (0, 1), (-1, 0), (1, 0)}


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

    state["status"] = check_game_state(
        state["player_pos"],
        state["exit_pos"],
        state["relics_collected"],
        state["total_relics"],
        state["player_hp"],
    )
    return state["status"]

