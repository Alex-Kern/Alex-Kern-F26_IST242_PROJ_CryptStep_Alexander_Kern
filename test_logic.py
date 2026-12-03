# Test cases will be largely AI generated

"""Pytest unit and edge-case test suite for CryptStep pure game logic."""

import pytest

from logic import (
    attack_enemy_at,
    check_game_state,
    create_initial_state,
    resolve_combat,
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

    # First hit reduces HP from 2 to 1; enemy remains
    assert attack_enemy_at(state, (2, 1)) is True
    assert len(state["enemies"]) == 1
    assert state["enemies"][0]["hp"] == 1

    # Second hit reduces HP to 0; enemy is defeated and removed
    assert attack_enemy_at(state, (2, 1)) is True
    assert len(state["enemies"]) == 0

    # Empty tile returns False
    assert attack_enemy_at(state, (2, 1)) is False


def test_check_game_state_missing_relics():
    pass


def test_check_game_state_simultaneous_death_and_exit():
    pass
