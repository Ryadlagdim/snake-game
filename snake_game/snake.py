"""The snake itself: a deque of grid cells that knows how to move and grow."""

from collections import deque

from .settings import GRID_HEIGHT, GRID_WIDTH

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    """The player-controlled snake.

    The body is a deque of (x, y) grid cells, head first. Moving pops the
    tail unless the snake is growing, which gives the classic motion.
    """

    def __init__(self):
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self.body = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = RIGHT
        self._pending_direction = RIGHT
        self._growth = 0

    @property
    def head(self):
        return self.body[0]

    def set_direction(self, new_direction):
        """Queue a direction change, rejecting 180-degree turns."""
        opposite = (-self.direction[0], -self.direction[1])
        if new_direction != opposite:
            self._pending_direction = new_direction

    def grow(self, amount=1):
        self._growth += amount

    def next_head(self):
        """The cell the head will occupy after the next move."""
        hx, hy = self.head
        dx, dy = self._pending_direction
        return ((hx + dx) % GRID_WIDTH, (hy + dy) % GRID_HEIGHT)

    def move(self, grow=False):
        """Advance one cell. Returns the new head position."""
        self.direction = self._pending_direction
        self.body.appendleft(self.next_head())
        if grow or self._growth > 0:
            self._growth = max(0, self._growth - 1)
        else:
            self.body.pop()
        return self.head

    def hits_self(self):
        return self.head in list(self.body)[1:]

    def occupies(self, cell):
        return cell in self.body
