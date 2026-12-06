"""Headless tests for the browser edition (web/main.py).

Run with SDL_VIDEODRIVER=dummy, like: python tests/test_web_smooth.py
"""

import os
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

import pygame  # noqa: E402
from main import BAR, SmoothSnakeGame  # noqa: E402
from snake_game.settings import (  # noqa: E402
    CELL_SIZE,
    GRID_HEIGHT,
    GRID_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from snake_game.snake import LEFT, UP  # noqa: E402


class SmoothGameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def setUp(self):
        self.game = SmoothSnakeGame(headless=True)

    def test_centers_stay_on_board(self):
        for _ in range(600):  # long enough to cross wrap-around seams
            self.game.frame(1 / 60)
        for x, y in self.game._segment_centers():
            self.assertGreaterEqual(x, 0)
            self.assertLessEqual(x, SCREEN_WIDTH)
            self.assertGreaterEqual(y, BAR)
            self.assertLessEqual(y, SCREEN_HEIGHT)

    def test_step_matches_desktop_rules(self):
        game = self.game
        hx, hy = game.snake.head
        dx, dy = game.snake.direction
        game.food.position = ((hx + dx) % GRID_WIDTH, (hy + dy) % GRID_HEIGHT)
        before = list(game.snake.body)
        game.step()
        self.assertEqual(game.score, 1)
        self.assertEqual(len(game.snake.body), len(before) + 1)  # grew
        self.assertEqual(game.prev_body, before)  # snapshot for interpolation
        self.assertNotEqual(game.food.position, game.snake.head)  # respawned

    def test_direction_change_rejects_reversal(self):
        self.game.snake.set_direction(LEFT)  # moving RIGHT: must be ignored
        self.assertNotEqual(self.game.snake._pending_direction, LEFT)
        self.game.snake.set_direction(UP)
        self.assertEqual(self.game.snake._pending_direction, UP)

    def test_game_over_freezes_logic(self):
        self.game.game_over = True
        body = list(self.game.snake.body)
        for _ in range(120):
            self.game.frame(1 / 60)
        self.assertEqual(list(self.game.snake.body), body)

    def test_render_runs_every_frame(self):
        for _ in range(30):
            self.game.frame(1 / 60)
        pixel = self.game.screen.get_at((5, BAR + 5))
        self.assertEqual(pixel.a, 255)


if __name__ == "__main__":
    unittest.main()
