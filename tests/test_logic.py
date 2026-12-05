"""Headless tests for the game logic (no window needed)."""

import os
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.food import Food
from snake_game.game import Game
from snake_game.settings import GRID_HEIGHT, GRID_WIDTH
from snake_game.snake import DOWN, LEFT, RIGHT, Snake


class SnakeTests(unittest.TestCase):
    def test_initial_state(self):
        s = Snake()
        self.assertEqual(len(s.body), 3)
        self.assertEqual(s.direction, RIGHT)

    def test_move_advances_head(self):
        s = Snake()
        old = s.head
        s.move()
        self.assertEqual(s.head, (old[0] + 1, old[1]))
        self.assertEqual(len(s.body), 3)

    def test_no_180_turn(self):
        s = Snake()
        s.set_direction(LEFT)
        s.move()
        self.assertEqual(s.direction, RIGHT)

    def test_growth_on_grow(self):
        s = Snake()
        s.grow()
        s.move()
        self.assertEqual(len(s.body), 4)

    def test_wraps_around_edges(self):
        s = Snake()
        s.body.clear()
        s.body.append((GRID_WIDTH - 1, 5))
        s.body.append((GRID_WIDTH - 2, 5))
        s.move()
        self.assertEqual(s.head, (0, 5))

    def test_self_collision_detected(self):
        s = Snake()
        s.body.clear()
        for cell in [(5, 5), (5, 6), (4, 6), (4, 5)]:
            s.body.append(cell)
        s.set_direction(DOWN)  # was moving RIGHT, so DOWN is legal
        s.move()  # head lands on (5, 6), part of the body
        self.assertTrue(s.hits_self())


class FoodTests(unittest.TestCase):
    def test_respawn_avoids_snake(self):
        import random

        s = Snake()
        f = Food()
        rng = random.Random(42)
        for _ in range(50):
            f.respawn(s, rng)
            self.assertFalse(s.occupies(f.position))
            x, y = f.position
            self.assertTrue(0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT)


class GameTests(unittest.TestCase):
    def test_eating_scores_and_grows(self):
        game = Game(headless=True)
        s = game.snake
        # Put food directly ahead of the head.
        game.food.position = (s.head[0] + 1, s.head[1])
        length_before = len(s.body)
        game.update()
        self.assertEqual(game.score, 1)
        self.assertEqual(len(s.body), length_before + 1)
        self.assertFalse(game.game_over)

    def test_speed_increases_with_score(self):
        game = Game(headless=True)
        base = game.fps
        game.score = 10
        self.assertGreater(game.fps, base)


if __name__ == "__main__":
    unittest.main(verbosity=2)
