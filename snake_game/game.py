"""Game orchestration: state, scoring, input, update and rendering."""

import pygame

from .food import Food
from .settings import (
    CELL_SIZE,
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_FOOD,
    COLOR_GRID,
    COLOR_SNAKE_BODY,
    COLOR_SNAKE_HEAD,
    COLOR_TEXT,
    FPS_STEP_EVERY,
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_FPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    START_FPS,
)
from .snake import DOWN, LEFT, RIGHT, UP, Snake


class Game:
    """Owns the game loop, the score and every entity."""

    KEY_MAP = {
        pygame.K_UP: UP,
        pygame.K_w: UP,
        pygame.K_DOWN: DOWN,
        pygame.K_s: DOWN,
        pygame.K_LEFT: LEFT,
        pygame.K_a: LEFT,
        pygame.K_RIGHT: RIGHT,
        pygame.K_d: RIGHT,
    }

    def __init__(self, headless=False):
        pygame.init()
        flags = pygame.HIDDEN if headless else 0
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        pygame.display.set_caption("Snake")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 22, bold=True)
        self.big_font = pygame.font.SysFont("consolas", 48, bold=True)
        self.reset()

    def reset(self):
        self.snake = Snake()
        self.food = Food()
        self.food.respawn(self.snake)
        self.score = 0
        self.game_over = False

    @property
    def fps(self):
        return min(START_FPS + self.score // FPS_STEP_EVERY, MAX_FPS)

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if self.game_over and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.reset()
                elif event.key in self.KEY_MAP:
                    self.snake.set_direction(self.KEY_MAP[event.key])
        return True

    def update(self):
        """Advance the simulation one tick. Returns False when the game ends."""
        if self.game_over:
            return False
        eating = self.snake.next_head() == self.food.position
        self.snake.move(grow=eating)
        if eating:
            self.score += 1
            if not self.food.respawn(self.snake):
                self.game_over = True  # board full: victory
        if self.snake.hits_self():
            self.game_over = True
        return not self.game_over

    # --- rendering -----------------------------------------------------
    def _cell_rect(self, cell):
        x, y = cell
        return pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + 60, CELL_SIZE, CELL_SIZE)

    def _draw_grid(self):
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 60), (x, SCREEN_HEIGHT))
        for y in range(60, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

    def _draw_score_bar(self):
        pygame.draw.rect(self.screen, (20, 23, 35), (0, 0, SCREEN_WIDTH, 60))
        score = self.font.render(f"Score: {self.score}", True, COLOR_TEXT)
        speed = self.font.render(f"Speed: {self.fps}", True, COLOR_ACCENT)
        self.screen.blit(score, (16, 18))
        self.screen.blit(speed, (SCREEN_WIDTH - 130, 18))

    def draw(self):
        self.screen.fill(COLOR_BG)
        self._draw_grid()
        fx, fy = self.food.position
        center = (
            fx * CELL_SIZE + CELL_SIZE // 2,
            fy * CELL_SIZE + 60 + CELL_SIZE // 2,
        )
        pygame.draw.circle(self.screen, COLOR_FOOD, center, CELL_SIZE // 2 - 3)
        for i, cell in enumerate(self.snake.body):
            color = COLOR_SNAKE_HEAD if i == 0 else COLOR_SNAKE_BODY
            rect = self._cell_rect(cell)
            pygame.draw.rect(self.screen, color, rect, border_radius=6)
        self._draw_score_bar()
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))
            text = self.big_font.render("Game Over", True, COLOR_TEXT)
            hint = self.font.render("Press Enter to play again", True, COLOR_ACCENT)
            self.screen.blit(text, text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30)))
            self.screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 24)))
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        pygame.quit()
