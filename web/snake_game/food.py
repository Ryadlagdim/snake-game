"""Food pellets that spawn on free cells."""

import random

from .settings import GRID_HEIGHT, GRID_WIDTH


class Food:
    """A single food pellet with a grid position."""

    def __init__(self):
        self.position = (0, 0)

    def respawn(self, snake, rng=None):
        """Place the food on a random cell the snake does not occupy."""
        rng = rng or random
        free = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if not snake.occupies((x, y))
        ]
        if not free:
            return False  # board full: player won
        self.position = rng.choice(free)
        return True
