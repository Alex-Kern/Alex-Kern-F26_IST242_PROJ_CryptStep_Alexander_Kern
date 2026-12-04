# Test cases will be largely AI generated

"""Pytest unit and edge-case test suite for CryptStep pure game logic."""

from logic import (
    CHAMBER_TILES,
    attack_enemy_at,
    check_game_state,
    collect_relic,
    create_initial_state,
    move_enemies,
    resolve_combat,
    step_turn,
    tick_traps,
    try_move,
)


import pytest

from logic import (
    attack_enemy_at,
    check_game_state,
    collect_relic,
    create_initial_state,
    move_enemies,
    resolve_combat,
    step_turn,
    tick_traps,
    try_move,
)

BOUNDS = (15, 15)


def test_try_move_valid_directions():
    """Verify valid 4-directional steps update coordinates accurately."""
    walls = set()
    assert try_move((5, 5), (0, -1), walls, BOUNDS) == (5, 4)  # North
    assert try_move((5, 5), (0, 1), walls, BOUNDS) == (5, 6)   # South
    assert try_move((5, 5), (-1, 0), walls, BOUNDS) == (4, 5)  # West
    assert try_move((5, 5), (1, 0), walls, BOUNDS) == (6, 5)   # East


def test_try_move_wall_collision():
    """Verify moving into a wall tile leaves position unchanged."""
    walls = {(5, 4), (6, 5)}
    assert try_move((5, 5), (0, -1), walls, BOUNDS) == (5, 5)
    assert try_move((5, 5), (1, 0), walls, BOUNDS) == (5, 5)


def test_try_move_out_of_bounds():
    """Verify stepping past any of the four 15x15 edges is blocked."""
    walls = set()
    assert try_move((0, 0), (-1, 0), walls, BOUNDS) == (0, 0)    # Left edge
    assert try_move((0, 0), (0, -1), walls, BOUNDS) == (0, 0)    # Top edge
    assert try_move((14, 14), (1, 0), walls, BOUNDS) == (14, 14) # Right edge
    assert try_move((14, 14), (0, 1), walls, BOUNDS) == (14, 14) # Bottom edge


def test_try_move_invalid_diagonal():
    """Verify diagonal and zero-displacement inputs are rejected."""
    walls = set()
    assert try_move((5, 5), (1, 1), walls, BOUNDS) == (5, 5)
    assert try_move((5, 5), (-1, -1), walls, BOUNDS) == (5, 5)
    assert try_move((5, 5), (0, 0), walls, BOUNDS) == (5, 5)
    assert try_move((5, 5), (2, 0), walls, BOUNDS) == (5, 5)   # Multi-tile jump


def test_resolve_combat_normal_damage():
    """Verify standard damage subtracts cleanly from current HP."""
    assert resolve_combat(10, 3) == 7
    assert resolve_combat(5, 0) == 5


def test_resolve_combat_exact_zero():
    """Verify damage equal to current HP lands cleanly on 0."""
    assert resolve_combat(4, 4) == 0


def test_resolve_combat_overkill_floor():
    """Verify damage exceeding current HP floors at 0 rather than going negative."""
    assert resolve_combat(3, 10) == 0


def test_resolve_combat_negative_damage():
    """Verify negative attack values raise ValueError instead of healing."""
    with pytest.raises(ValueError):
        resolve_combat(10, -2)


def test_attack_enemy_at_removes_defeated_enemy():
    """Verify bump-attacking an enemy damages it and removes it at 0 HP."""
    state = create_initial_state()
    state["enemies"] = [{"id": 1, "type": "skeleton", "pos": (2, 1), "hp": 2, "attack": 1}]
    state["player_attack"] = 1

    assert attack_enemy_at(state, (2, 1)) is True
    assert len(state["enemies"]) == 1
    assert state["enemies"][0]["hp"] == 1

    assert attack_enemy_at(state, (2, 1)) is True
    assert len(state["enemies"]) == 0

    assert attack_enemy_at(state, (2, 1)) is False


def test_move_enemies_prevents_stacking():
    """Verify turn queue stops a second enemy from stacking onto an occupied tile."""
    state = create_initial_state()
    state["walls"] = set()
    state["player_pos"] = (1, 1)
    state["enemies"] = [
        {"id": 1, "type": "skeleton", "pos": (3, 1), "hp": 2, "attack": 1},
        {"id": 2, "type": "skeleton", "pos": (4, 1), "hp": 2, "attack": 1},
    ]
    move_enemies(state)
    positions = [e["pos"] for e in state["enemies"]]
    assert positions == [(2, 1), (3, 1)]
    assert len(set(positions)) == 2


def test_move_enemies_adjacent_bump_attack():
    """Verify an enemy adjacent to the player attacks instead of overlapping player_pos."""
    state = create_initial_state()
    state["walls"] = set()
    state["player_pos"] = (5, 5)
    state["player_hp"] = 10
    state["enemies"] = [
        {"id": 1, "type": "skeleton", "pos": (6, 5), "hp": 2, "attack": 2},
    ]
    move_enemies(state)
    assert state["player_hp"] == 8
    assert state["enemies"][0]["pos"] == (6, 5)


def test_tick_traps_toggles_and_damages_player():
    """Verify traps alternate active state on interval ticks and damage player only when active."""
    state = create_initial_state()
    state["player_pos"] = (3, 3)
    state["player_hp"] = 10
    state["traps"] = [{"pos": (3, 3), "active": False, "interval": 2}]

    state["turn"] = 1
    tick_traps(state)
    assert state["traps"][0]["active"] is False
    assert state["player_hp"] == 10

    state["turn"] = 2
    tick_traps(state)
    assert state["traps"][0]["active"] is True
    assert state["player_hp"] == 9


def test_check_game_state_missing_relics():
    """Verify standing on exit stairs with 2/3 relics keeps status as PLAYING."""
    assert check_game_state((13, 13), (13, 13), 2, 3, 10) == "PLAYING"


def test_check_game_state_win_condition():
    """Verify reaching exit stairs with all 3 relics and positive HP returns WON."""
    assert check_game_state((13, 13), (13, 13), 3, 3, 1) == "WON"


def test_check_game_state_simultaneous_death_and_exit():
    """Verify HP <= 0 overrides reaching the exit with all relics, returning LOST."""
    assert check_game_state((13, 13), (13, 13), 3, 3, 0) == "LOST"
    assert check_game_state((13, 13), (13, 13), 3, 3, -2) == "LOST"


def test_step_turn_collects_relic_and_wins():
    """Verify stepping onto the final relic and then the exit advances turns and wins."""
    state = create_initial_state()
    state["enemies"] = []
    state["traps"] = []
    state["relics"] = {(12, 13)}
    state["relics_collected"] = 2
    state["player_pos"] = (11, 13)
    state["exit_pos"] = (13, 13)

    # Step onto final relic
    status = step_turn(state, (1, 0))
    assert status == "PLAYING"
    assert state["relics_collected"] == 3
    assert len(state["relics"]) == 0
    assert state["turn"] == 1

    # Step onto exit stairs
    status = step_turn(state, (1, 0))
    assert status == "WON"
    assert state["turn"] == 2

def test_create_initial_state_difficulty_presets():
    """Verify easy, normal, and hard presets configure distinct HP and hazard counts."""
    easy = create_initial_state(difficulty="easy")
    normal = create_initial_state(difficulty="normal")
    hard = create_initial_state(difficulty="hard")

    assert easy["player_hp"] > normal["player_hp"] > hard["player_hp"]
    assert len(easy["enemies"]) < len(normal["enemies"]) < len(hard["enemies"])
    assert len(easy["traps"]) < len(normal["traps"]) < len(hard["traps"])


def test_create_initial_state_invalid_difficulty():
    """Verify passing an unsupported difficulty name raises ValueError."""
    with pytest.raises(ValueError):
        create_initial_state(difficulty="nightmare")


def test_create_initial_state_randomized_spawns():
    """Verify randomized runs place items cleanly without overlaps and populate every chamber."""
    state = create_initial_state(difficulty="normal", randomize=True, seed=42)
    blocked = state["walls"] | {state["player_pos"], state["exit_pos"]}

    enemy_positions = [e["pos"] for e in state["enemies"]]
    trap_positions = [t["pos"] for t in state["traps"]]
    all_spawned = list(state["relics"]) + enemy_positions + trap_positions

    # Nothing spawns on walls, player, or exit, and no two spawns overlap
    assert all(pos not in blocked for pos in all_spawned)
    assert len(all_spawned) == len(set(all_spawned))

    # Every one of the 6 chambers has at least one spawned entity/item
    spawned_set = set(all_spawned)
    for chamber in CHAMBER_TILES:
        assert any(pos in spawned_set for pos in chamber)
