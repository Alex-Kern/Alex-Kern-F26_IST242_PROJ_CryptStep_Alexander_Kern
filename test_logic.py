# Test cases will be largely AI generated

"""Unit and edge-case tests for CryptStep pure game logic."""

import pytest

from logic import (
    CHAMBER_TILES,
    DEFAULT_MAP,
    attack_enemy_at,
    check_game_state,
    collect_relic,
    create_initial_state,
    move_enemies,
    parse_walls,
    resolve_combat,
    step_turn,
    tick_traps,
    try_move,
    generate_dungeon,
    is_dungeon_connected,
    compute_visible_tiles
)

BOUNDS = (21, 21)


def test_try_move_valid_step():
    """Verify valid orthogonal movement onto open floor tiles."""
    walls = parse_walls(DEFAULT_MAP)
    assert try_move((1, 1), (1, 0), walls, BOUNDS) == (2, 1)
    assert try_move((1, 1), (0, 1), walls, BOUNDS) == (1, 2)


def test_try_move_wall_collision():
    """Verify movement into a wall tile leaves coordinates unchanged."""
    walls = parse_walls(DEFAULT_MAP)
    assert try_move((1, 1), (-1, 0), walls, BOUNDS) == (1, 1)
    assert try_move((1, 1), (0, -1), walls, BOUNDS) == (1, 1)


def test_try_move_out_of_bounds():
    """Verify movement past grid boundaries is blocked even without walls."""
    walls = set()
    assert try_move((0, 0), (-1, 0), walls, BOUNDS) == (0, 0)  # Left edge
    assert try_move((0, 0), (0, -1), walls, BOUNDS) == (0, 0)  # Top edge
    assert try_move((20, 20), (1, 0), walls, BOUNDS) == (20, 20)  # Right edge
    assert try_move((20, 20), (0, 1), walls, BOUNDS) == (20, 20)  # Bottom edge


def test_try_move_rejects_diagonal_and_multi_step():
    """Verify non-cardinal or multi-tile deltas leave position unchanged."""
    walls = set()
    assert try_move((2, 2), (1, 1), walls, BOUNDS) == (2, 2)
    assert try_move((2, 2), (2, 0), walls, BOUNDS) == (2, 2)


def test_resolve_combat_standard_and_overkill_floor():
    """Verify damage subtraction and that HP never drops below 0."""
    assert resolve_combat(10, 3) == 7
    assert resolve_combat(2, 5) == 0


def test_resolve_combat_negative_damage_invalid():
    """Verify negative damage raises ValueError instead of healing."""
    with pytest.raises(ValueError):
        resolve_combat(5, -2)


def test_attack_enemy_at_removes_defeated_enemy():
    """Verify bump-attacking an enemy reduces its HP and removes it at 0 HP."""
    state = create_initial_state()
    state["enemies"] = [{"id": 1, "type": "skeleton", "pos": (3, 1), "hp": 2, "attack": 1}]
    assert attack_enemy_at(state, (3, 1)) is True
    assert state["enemies"][0]["hp"] == 1
    assert attack_enemy_at(state, (3, 1)) is True
    assert len(state["enemies"]) == 0
    assert attack_enemy_at(state, (3, 1)) is False


def test_move_enemies_chases_player_and_avoids_walls():
    """Verify enemy steps closer to player without clipping through walls."""
    state = create_initial_state()
    state["player_pos"] = (1, 1)
    state["enemies"] = [{"id": 1, "type": "skeleton", "pos": (4, 1), "hp": 2, "attack": 1}]
    move_enemies(state)
    assert state["player_hp"] == 10
    assert state["enemies"][0]["pos"] == (3, 1)


def test_move_enemies_adjacent_attacks_without_stacking():
    """Verify adjacent enemy deals damage and stays on its own tile."""
    state = create_initial_state()
    state["player_pos"] = (1, 1)
    state["enemies"] = [{"id": 1, "type": "skeleton", "pos": (2, 1), "hp": 2, "attack": 1}]
    move_enemies(state)
    assert state["player_hp"] == 9
    assert state["enemies"][0]["pos"] == (2, 1)


def test_move_enemies_prevent_enemy_stacking():
    """Verify two enemies cannot occupy the same floor tile during a turn."""
    state = create_initial_state()
    state["player_pos"] = (1, 1)
    state["enemies"] = [
        {"id": 1, "type": "skeleton", "pos": (3, 1), "hp": 2, "attack": 1},
        {"id": 2, "type": "skeleton", "pos": (4, 1), "hp": 2, "attack": 1},
    ]
    move_enemies(state)
    assert state["enemies"][0]["pos"] == (2, 1)
    assert state["enemies"][1]["pos"] == (3, 1)


def test_tick_traps_alternates_and_damages_player():
    """Verify traps toggle state on their interval and damage player only when active."""
    state = create_initial_state()
    state["player_pos"] = (2, 1)
    state["traps"] = [{"pos": (2, 1), "active": False, "interval": 2}]

    # Turn 1: interval=2 does not toggle yet -> stays inactive, 0 damage
    state["turn"] = 1
    tick_traps(state)
    assert state["traps"][0]["active"] is False
    assert state["player_hp"] == 10

    # Turn 2: toggles to active and hits player standing on (2, 1)
    state["turn"] = 2
    tick_traps(state)
    assert state["traps"][0]["active"] is True
    assert state["player_hp"] == 9


def test_collect_relic_increments_and_removes():
    """Verify collecting a relic removes it from the board and increments count."""
    state = create_initial_state()
    state["relics"] = {(2, 1)}
    state["relics_collected"] = 0
    state["player_pos"] = (2, 1)
    assert collect_relic(state) is True
    assert state["relics_collected"] == 1
    assert (2, 1) not in state["relics"]
    assert collect_relic(state) is False


def test_check_game_state_missing_relics():
    """Verify standing on exit without all 3 relics keeps state PLAYING."""
    assert check_game_state((19, 19), (19, 19), 2, 3, 5) == "PLAYING"


def test_check_game_state_win_condition():
    """Verify reaching exit with all relics and positive HP returns WON."""
    assert check_game_state((19, 19), (19, 19), 3, 3, 4) == "WON"


def test_check_game_state_loss_condition():
    """Verify 0 HP returns LOST."""
    assert check_game_state((5, 5), (19, 19), 1, 3, 0) == "LOST"


def test_check_game_state_simultaneous_death_and_exit():
    """Verify death takes priority if HP hits 0 on the exit tile."""
    assert check_game_state((19, 19), (19, 19), 3, 3, 0) == "LOST"


def test_step_turn_collects_relic_and_wins():
    """Verify stepping onto the final relic and then the exit advances turns and wins."""
    state = create_initial_state()
    state["enemies"] = []
    state["traps"] = []
    state["relics"] = {(18, 19)}
    state["relics_collected"] = 2
    state["player_pos"] = (17, 19)
    state["exit_pos"] = (19, 19)

    step_turn(state, (1, 0))
    assert state["turn"] == 1
    assert state["relics_collected"] == 3
    assert state["status"] == "PLAYING"

    step_turn(state, (1, 0))
    assert state["turn"] == 2
    assert state["player_pos"] == (19, 19)
    assert state["status"] == "WON"


def test_create_initial_state_difficulties():
    """Verify difficulty presets configure player HP, enemies, and traps."""
    easy = create_initial_state(difficulty="easy")
    hard = create_initial_state(difficulty="hard")
    assert easy["player_hp"] > hard["player_hp"]
    assert len(hard["enemies"]) > len(easy["enemies"])
    assert len(hard["traps"]) > len(easy["traps"])

    with pytest.raises(ValueError):
        create_initial_state(difficulty="impossible")


def test_create_initial_state_randomized_spawns():
    """Verify randomized spawns populate all 9 chambers without overlapping walls or player."""
    state = create_initial_state(difficulty="hard", randomize=True, seed=42)
    occupied_by_spawns = state["relics"] | {e["pos"] for e in state["enemies"]} | {
        t["pos"] for t in state["traps"]
    }
    assert len(CHAMBER_TILES) == 9
    assert state["player_pos"] not in occupied_by_spawns
    assert state["exit_pos"] not in occupied_by_spawns
    assert occupied_by_spawns.isdisjoint(state["walls"])
    for chamber in CHAMBER_TILES:
        assert any(pos in occupied_by_spawns for pos in chamber)


def test_generate_dungeon_deterministic_and_varied():
    """Verify same seed produces identical wall sets while different seeds vary layouts."""
    walls_a1 = generate_dungeon(seed=101)
    walls_a2 = generate_dungeon(seed=101)
    walls_b = generate_dungeon(seed=202)
    assert walls_a1 == walls_a2
    assert walls_a1 != walls_b


def test_generate_dungeon_connected_across_multiple_seeds():
    """Verify BFS reachability holds across many procedural seeds with player and exit clear."""
    for seed in range(15):
        walls = generate_dungeon(seed=seed)
        assert (1, 1) not in walls
        assert (19, 19) not in walls
        assert is_dungeon_connected(walls, start=(1, 1), exit_pos=(19, 19)) is True


def test_is_dungeon_connected_detects_walled_off_exit():
    """Verify connectivity check returns False if the exit is sealed behind walls."""
    walls = parse_walls(DEFAULT_MAP) | {(18, 19), (19, 18), (18, 18)}
    assert is_dungeon_connected(walls, start=(1, 1), exit_pos=(19, 19)) is False


def test_fog_of_war_hides_distant_rooms_initially():
    """Verify distant chambers like the exit room are neither visible nor explored at start."""
    state = create_initial_state()
    assert (1, 1) in state["visible_tiles"]
    assert (3, 3) in state["visible_tiles"]
    assert (19, 19) not in state["visible_tiles"]
    assert (19, 19) not in state["explored_tiles"]


def test_fog_of_war_retains_explored_history_after_leaving_room():
    """Verify leaving the starting room removes it from visible_tiles while keeping it explored."""
    state = create_initial_state()
    state["enemies"] = []
    state["traps"] = []
    # Step down to y=2 to align with the doorway at (6, 2), then walk east into top-center chamber
    step_turn(state, (0, 1))
    for _ in range(9):
        step_turn(state, (1, 0))

    assert state["player_pos"] == (10, 2)
    assert (1, 1) not in state["visible_tiles"]
    assert (1, 1) in state["explored_tiles"]
    assert (10, 3) in state["visible_tiles"]


def test_compute_visible_tiles_clamps_to_grid_bounds():
    """Verify visibility radius at corner (1, 1) never includes negative coordinates."""
    state = create_initial_state()
    visible = compute_visible_tiles(state)
    assert all(0 <= x < 21 and 0 <= y < 21 for (x, y) in visible)

