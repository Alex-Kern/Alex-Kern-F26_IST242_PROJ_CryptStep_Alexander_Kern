"""Main entry point and Pygame event loop for CryptStep."""

import sys

import pygame

from constants import FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from logic import create_initial_state, step_turn
from rendering import draw_game

KEY_TO_DIRECTION = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
}

DIFFICULTY_KEYS = {
    pygame.K_1: "easy",
    pygame.K_2: "normal",
    pygame.K_3: "hard",
}


def main():
    """Initialize Pygame-CE and run the primary game loop."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("CryptStep")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("consolas", 18, bold=True)
    small_font = pygame.font.SysFont("consolas", 13)
    banner_font = pygame.font.SysFont("consolas", 28, bold=True)

    current_difficulty = "normal"
    state = create_initial_state(difficulty=current_difficulty, randomize=True)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    state = create_initial_state(difficulty=current_difficulty, randomize=True)
                elif event.key in DIFFICULTY_KEYS:
                    current_difficulty = DIFFICULTY_KEYS[event.key]
                    state = create_initial_state(difficulty=current_difficulty, randomize=True)
                elif event.key in KEY_TO_DIRECTION:
                    step_turn(state, KEY_TO_DIRECTION[event.key])

        draw_game(screen, state, font, small_font, banner_font)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
