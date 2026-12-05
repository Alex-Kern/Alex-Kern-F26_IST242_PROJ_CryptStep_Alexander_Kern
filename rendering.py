"""Pygame-CE rendering layer for CryptStep."""

"""Pygame-CE rendering layer for CryptStep."""

import pygame

from constants import (
    GRID_HEIGHT,
    GRID_WIDTH,
    HUD_HEIGHT,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TILE_SIZE,
)

# High-contrast color palette
COLOR_BG = (24, 24, 32)
COLOR_HUD = (16, 16, 22)
COLOR_GRID_LINE = (38, 40, 52)
COLOR_WALL = (92, 99, 112)
COLOR_WALL_BORDER = (130, 138, 152)
COLOR_PLAYER = (76, 201, 240)
COLOR_ENEMY = (247, 37, 133)
COLOR_RELIC = (255, 209, 102)
COLOR_EXIT = (6, 214, 160)
COLOR_TRAP_ACTIVE = (255, 107, 53)
COLOR_TRAP_INACTIVE = (85, 88, 102)
COLOR_TEXT = (240, 244, 248)
COLOR_SUBTEXT = (170, 178, 192)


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
    """Render the complete CryptStep frame from pure game state."""
    surface.fill(COLOR_BG)
    draw_hud(surface, state, font, small_font)

    # 1. Floor grid lines and walls
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            rect = _tile_rect(x, y)
            if (x, y) in state["walls"]:
                pygame.draw.rect(surface, COLOR_WALL, rect)
                pygame.draw.rect(surface, COLOR_WALL_BORDER, rect, 1)
            else:
                pygame.draw.rect(surface, COLOR_GRID_LINE, rect, 1)

    # 2. Exit stairs (stepped green bars)
    ex, ey = state["exit_pos"]
    exit_rect = _tile_rect(ex, ey).inflate(-8, -8)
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

    # 3. Traps (bright orange X when active, dim outline when inactive)
    for trap in state["traps"]:
        tx, ty = trap["pos"]
        trap_rect = _tile_rect(tx, ty).inflate(-14, -14)
        if trap["active"]:
            pygame.draw.line(surface, COLOR_TRAP_ACTIVE, trap_rect.topleft, trap_rect.bottomright, 3)
            pygame.draw.line(surface, COLOR_TRAP_ACTIVE, trap_rect.topright, trap_rect.bottomleft, 3)
        else:
            pygame.draw.rect(surface, COLOR_TRAP_INACTIVE, trap_rect, 1)

    # 4. Relics (gold diamonds)
    for rx, ry in state["relics"]:
        rect = _tile_rect(rx, ry)
        cx, cy = rect.center
        offset = TILE_SIZE // 3
        points = [(cx, cy - offset), (cx + offset, cy), (cx, cy + offset), (cx - offset, cy)]
        pygame.draw.polygon(surface, COLOR_RELIC, points)
        pygame.draw.polygon(surface, COLOR_TEXT, points, 1)

    # 5. Enemies (crimson triangles)
    for enemy in state["enemies"]:
        ex_pos, ey_pos = enemy["pos"]
        rect = _tile_rect(ex_pos, ey_pos)
        cx, cy = rect.center
        offset = TILE_SIZE // 3
        points = [(cx, cy - offset), (cx + offset, cy + offset), (cx - offset, cy + offset)]
        pygame.draw.polygon(surface, COLOR_ENEMY, points)

    # 6. Player (cyan circle)
    px, py = state["player_pos"]
    player_center = _tile_rect(px, py).center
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
