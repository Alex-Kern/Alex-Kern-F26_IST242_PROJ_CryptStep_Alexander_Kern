"""Pygame-CE rendering layer for CryptStep with pixel art sprite support."""

import os
import pygame

from constants import (
    GRID_HEIGHT,
    GRID_WIDTH,
    HUD_HEIGHT,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TILE_SIZE,
)

# High-contrast fallback color palette
COLOR_BG = (24, 24, 32)
COLOR_HUD = (16, 16, 22)
COLOR_GRID_LINE = (38, 40, 52)
COLOR_GRID_LINE_DIM = (26, 28, 36)
COLOR_WALL = (92, 99, 112)
COLOR_WALL_BORDER = (130, 138, 152)
COLOR_WALL_DIM = (46, 50, 58)
COLOR_FOG_UNEXPLORED = (12, 12, 18)
COLOR_PLAYER = (76, 201, 240)
COLOR_ENEMY = (247, 37, 133)
COLOR_RELIC = (255, 209, 102)
COLOR_EXIT = (6, 214, 160)
COLOR_TRAP_ACTIVE = (255, 107, 53)
COLOR_TRAP_INACTIVE = (85, 88, 102)
COLOR_TEXT = (240, 244, 248)
COLOR_SUBTEXT = (170, 178, 192)

SPRITE_FILES = {
    "floor": "floor.png",
    "wall": "wall.png",
    "player": "player.png",
    "enemy": "enemy.png",
    "relic": "relic.png",
    "exit": "exit.png",
    "trap_active": "trap_active.png",
    "trap_inactive": "trap_inactive.png",
}

_SPRITE_CACHE = None


def _dim_surface(surface, factor=115):
    """Return a darkened copy of a sprite surface for explored fog-of-war memory tiles."""
    dimmed = surface.copy()
    shade = pygame.Surface(dimmed.get_size(), pygame.SRCALPHA)
    shade.fill((factor, factor, factor, 255))
    dimmed.blit(shade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return dimmed


def load_sprites(assets_dir="assets"):
    """Load and scale PNG sprites from assets_dir once, caching missing files as None."""
    global _SPRITE_CACHE
    if _SPRITE_CACHE is not None:
        return _SPRITE_CACHE

    cache = {}
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), assets_dir)

    for key, filename in SPRITE_FILES.items():
        path = os.path.join(base_dir, filename)
        if os.path.exists(path):
            raw = pygame.image.load(path).convert_alpha()
            scaled = pygame.transform.scale(raw, (TILE_SIZE, TILE_SIZE))
            cache[key] = scaled
            cache[f"{key}_dim"] = _dim_surface(scaled)
        else:
            cache[key] = None
            cache[f"{key}_dim"] = None

    _SPRITE_CACHE = cache
    return cache


def _tile_rect(x, y):
    """Convert grid (x, y) coordinates into a pixel pygame.Rect below the HUD."""
    return pygame.Rect(x * TILE_SIZE, HUD_HEIGHT + y * TILE_SIZE, TILE_SIZE, TILE_SIZE)


def draw_hud(surface, state, font, small_font):
    """Render top status bar with HP, relics, turn count, and difficulty controls."""
    hud_rect = pygame.Rect(0, 0, SCREEN_WIDTH, HUD_HEIGHT)
    pygame.draw.rect(surface, COLOR_HUD, hud_rect)
    pygame.draw.line(surface, COLOR_WALL, (0, HUD_HEIGHT - 1), (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)

    stats_text = (
        f"HP: {state['player_hp']}/{state['max_hp']}   "
        f"Relics: {state['relics_collected']}/{state['total_relics']}   "
        f"Turn: {state['turn']}   "
        f"Mode: {state['difficulty'].upper()}"
    )
    stats_surf = font.render(stats_text, True, COLOR_TEXT)
    surface.blit(stats_surf, (14, 8))

    controls_surf = small_font.render(
        "Move: WASD/Arrows | Difficulty: [1] Easy [2] Normal [3] Hard | [R] New Run",
        True,
        COLOR_SUBTEXT,
    )
    surface.blit(controls_surf, (14, 34))


def draw_game(surface, state, font, small_font, banner_font):
    """Render the complete CryptStep frame from pure game state with pixel art & fog of war."""
    surface.fill(COLOR_BG)
    draw_hud(surface, state, font, small_font)
    sprites = load_sprites()

    all_tiles = {(x, y) for y in range(GRID_HEIGHT) for x in range(GRID_WIDTH)}
    visible_tiles = state.get("visible_tiles", all_tiles)
    explored_tiles = state.get("explored_tiles", all_tiles)

    # 1. Floor tiles, walls, and unexplored fog tiles
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            pos = (x, y)
            rect = _tile_rect(x, y)
            if pos not in explored_tiles:
                pygame.draw.rect(surface, COLOR_FOG_UNEXPLORED, rect)
            elif pos in visible_tiles:
                if pos in state["walls"]:
                    if sprites["wall"]:
                        surface.blit(sprites["wall"], rect)
                    else:
                        pygame.draw.rect(surface, COLOR_WALL, rect)
                        pygame.draw.rect(surface, COLOR_WALL_BORDER, rect, 1)
                else:
                    if sprites["floor"]:
                        surface.blit(sprites["floor"], rect)
                    else:
                        pygame.draw.rect(surface, COLOR_GRID_LINE, rect, 1)
            else:
                # Explored memory (out of current sight range)
                if pos in state["walls"]:
                    if sprites["wall_dim"]:
                        surface.blit(sprites["wall_dim"], rect)
                    else:
                        pygame.draw.rect(surface, COLOR_WALL_DIM, rect)
                else:
                    if sprites["floor_dim"]:
                        surface.blit(sprites["floor_dim"], rect)
                    else:
                        pygame.draw.rect(surface, COLOR_GRID_LINE_DIM, rect, 1)

    # 2. Exit stairs (rendered once discovered)
    ex, ey = state["exit_pos"]
    if (ex, ey) in explored_tiles:
        rect = _tile_rect(ex, ey)
        exit_sprite = sprites["exit"] if (ex, ey) in visible_tiles else sprites["exit_dim"]
        if exit_sprite:
            surface.blit(exit_sprite, rect)
        else:
            exit_rect = rect.inflate(-8, -8)
            pygame.draw.rect(surface, COLOR_EXIT, exit_rect, 2)
            for step in range(3):
                bar_y = exit_rect.top + 6 + step * 8
                pygame.draw.line(
                    surface,
                    COLOR_EXIT,
                    (exit_rect.left + 4, bar_y),
                    (exit_rect.right - 4, bar_y),
                    3,
                )

    # 3. Traps (only rendered when actively visible)
    for trap in state["traps"]:
        tx, ty = trap["pos"]
        if (tx, ty) not in visible_tiles:
            continue
        rect = _tile_rect(tx, ty)
        trap_key = "trap_active" if trap["active"] else "trap_inactive"
        if sprites[trap_key]:
            surface.blit(sprites[trap_key], rect)
        else:
            trap_rect = rect.inflate(-14, -14)
            if trap["active"]:
                pygame.draw.line(surface, COLOR_TRAP_ACTIVE, trap_rect.topleft, trap_rect.bottomright, 3)
                pygame.draw.line(surface, COLOR_TRAP_ACTIVE, trap_rect.topright, trap_rect.bottomleft, 3)
            else:
                pygame.draw.rect(surface, COLOR_TRAP_INACTIVE, trap_rect, 1)

    # 4. Relics (rendered once discovered)
    for rx, ry in state["relics"]:
        if (rx, ry) not in explored_tiles:
            continue
        rect = _tile_rect(rx, ry)
        relic_sprite = sprites["relic"] if (rx, ry) in visible_tiles else sprites["relic_dim"]
        if relic_sprite:
            surface.blit(relic_sprite, rect)
        else:
            cx, cy = rect.center
            offset = TILE_SIZE // 3
            points = [(cx, cy - offset), (cx + offset, cy), (cx, cy + offset), (cx - offset, cy)]
            pygame.draw.polygon(surface, COLOR_RELIC, points)
            pygame.draw.polygon(surface, COLOR_TEXT, points, 1)

    # 5. Enemies (only rendered when actively visible)
    for enemy in state["enemies"]:
        ex_pos, ey_pos = enemy["pos"]
        if (ex_pos, ey_pos) not in visible_tiles:
            continue
        rect = _tile_rect(ex_pos, ey_pos)
        if sprites["enemy"]:
            surface.blit(sprites["enemy"], rect)
        else:
            cx, cy = rect.center
            offset = TILE_SIZE // 3
            points = [(cx, cy - offset), (cx + offset, cy + offset), (cx - offset, cy + offset)]
            pygame.draw.polygon(surface, COLOR_ENEMY, points)

    # 6. Player
    px, py = state["player_pos"]
    player_rect = _tile_rect(px, py)
    if sprites["player"]:
        surface.blit(sprites["player"], player_rect)
    else:
        player_center = player_rect.center
        pygame.draw.circle(surface, COLOR_PLAYER, player_center, TILE_SIZE // 3)
        pygame.draw.circle(surface, COLOR_TEXT, player_center, TILE_SIZE // 3, 2)

    # 7. Win / Loss Overlay
    if state["status"] in ("WON", "LOST"):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 16, 185))
        surface.blit(overlay, (0, 0))

        title = "VICTORY! ALL RELICS ESCAPED" if state["status"] == "WON" else "GAME OVER"
        title_color = COLOR_EXIT if state["status"] == "WON" else COLOR_ENEMY
        banner_surf = banner_font.render(title, True, title_color)
        banner_rect = banner_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        surface.blit(banner_surf, banner_rect)

        prompt_surf = font.render("Press [R] for a New Run or [1/2/3] to Change Difficulty", True, COLOR_TEXT)
        prompt_rect = prompt_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24))
        surface.blit(prompt_surf, prompt_rect)
