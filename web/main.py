"""Browser edition of Snake: the real Python game running through pygbag.

The rules are exactly the desktop version's: the same Snake and Food
classes, the same board, the same speed curve. This file only adds a
renderer with smooth interpolated movement, a rounded tapered body,
shading, eyes and a pulsing food glow, plus swipe controls on touch
devices. Run with pygbag: ``pygbag web/`` or build with
``pygbag --build web/``.
"""

import asyncio
import math

import pygame

from snake_game.food import Food
from snake_game.settings import (
    CELL_SIZE,
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_FOOD,
    COLOR_TEXT,
    FPS_STEP_EVERY,
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_FPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    START_FPS,
)
from snake_game.snake import DOWN, LEFT, RIGHT, UP, Snake

BAR = 60  # score bar height, same as the desktop version

HEAD_COLOR = (102, 217, 168)
TAIL_COLOR = (38, 110, 88)
GLOSS = (170, 240, 205)
EYE_WHITE = (245, 248, 250)
EYE_PUPIL = (20, 22, 30)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


class SmoothSnakeGame:
    """Same rules as snake_game.game.Game, rendered with smooth motion.

    Logic advances in fixed ticks (one grid step per tick, tick rate rises
    with the score, exactly like the desktop game). Rendering runs every
    frame and interpolates each segment between its previous and current
    cell, so the snake glides instead of jumping cell to cell.
    """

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
        pygame.display.set_caption("Snake - Python in the browser")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.big_font = pygame.font.Font(None, 68)
        self._background = self._render_background()
        self._touch_start = None
        self.reset()

    def reset(self):
        self.snake = Snake()
        self.food = Food()
        self.food.respawn(self.snake)
        self.score = 0
        self.game_over = False
        self.prev_body = list(self.snake.body)
        self.step_acc = 0.0
        self.time = 0.0

    @property
    def fps(self):
        return min(START_FPS + self.score // FPS_STEP_EVERY, MAX_FPS)

    @property
    def step_time(self):
        return 1.0 / self.fps

    # --- input ---------------------------------------------------------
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
            if event.type == pygame.MOUSEBUTTONDOWN:
                self._touch_start = event.pos
            if event.type == pygame.MOUSEBUTTONUP and self._touch_start:
                dx = event.pos[0] - self._touch_start[0]
                dy = event.pos[1] - self._touch_start[1]
                self._touch_start = None
                if max(abs(dx), abs(dy)) > 24:
                    if abs(dx) > abs(dy):
                        self.snake.set_direction(RIGHT if dx > 0 else LEFT)
                    else:
                        self.snake.set_direction(DOWN if dy > 0 else UP)
                elif self.game_over:
                    self.reset()
        return True

    # --- logic ---------------------------------------------------------
    def step(self):
        """One logic tick. Identical rules to the desktop Game.update."""
        if self.game_over:
            return
        self.prev_body = list(self.snake.body)
        eating = self.snake.next_head() == self.food.position
        self.snake.move(grow=eating)
        if eating:
            self.score += 1
            if not self.food.respawn(self.snake):
                self.game_over = True  # board full: victory
        if self.snake.hits_self():
            self.game_over = True

    def frame(self, dt):
        """Advance the simulation by dt seconds and render one frame."""
        self.time += dt
        if not self.game_over:
            self.step_acc += dt
            while self.step_acc >= self.step_time:
                self.step()
                self.step_acc -= self.step_time
                if self.game_over:
                    self.step_acc = 0.0
                    break
        self.draw()

    # --- rendering -----------------------------------------------------
    def _render_background(self):
        """Checkerboard board plus score bar, rendered once and reused."""
        bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        bg.fill(COLOR_BG)
        cell_a = (17, 20, 31)
        cell_b = (19, 22, 34)
        for gx in range(GRID_WIDTH):
            for gy in range(GRID_HEIGHT):
                color = cell_a if (gx + gy) % 2 == 0 else cell_b
                pygame.draw.rect(
                    bg,
                    color,
                    (gx * CELL_SIZE, gy * CELL_SIZE + BAR, CELL_SIZE, CELL_SIZE),
                )
        pygame.draw.rect(bg, (20, 23, 35), (0, 0, SCREEN_WIDTH, BAR))
        pygame.draw.line(bg, (32, 36, 52), (0, BAR), (SCREEN_WIDTH, BAR))
        return bg

    def _segment_centers(self):
        """Interpolated pixel center of every body segment."""
        if self.game_over:
            alpha = 1.0
        else:
            alpha = min(self.step_acc / self.step_time, 1.0)
        current = list(self.snake.body)
        previous = self.prev_body
        centers = []
        for i, cell in enumerate(current):
            prev = previous[i] if i < len(previous) else previous[-1]
            # wrap-around jump: snap instead of sweeping across the board
            if abs(cell[0] - prev[0]) > 1 or abs(cell[1] - prev[1]) > 1:
                prev = cell
            x = lerp(prev[0], cell[0], alpha)
            y = lerp(prev[1], cell[1], alpha)
            centers.append(
                (
                    x * CELL_SIZE + CELL_SIZE / 2,
                    y * CELL_SIZE + BAR + CELL_SIZE / 2,
                )
            )
        return centers

    def _draw_food(self):
        fx, fy = self.food.position
        cx = fx * CELL_SIZE + CELL_SIZE / 2
        cy = fy * CELL_SIZE + BAR + CELL_SIZE / 2
        pulse = (math.sin(self.time * 4) + 1) / 2
        glow_r = int(CELL_SIZE * (0.75 + pulse * 0.18))
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            glow, (*COLOR_FOOD, 46 + int(30 * pulse)), (glow_r, glow_r), glow_r
        )
        self.screen.blit(glow, (cx - glow_r, cy - glow_r))
        radius = CELL_SIZE * 0.38
        pygame.draw.circle(self.screen, COLOR_FOOD, (cx, cy), radius)
        highlight = lerp_color(COLOR_FOOD, (255, 220, 220), 0.55)
        pygame.draw.circle(
            self.screen,
            highlight,
            (cx - radius * 0.3, cy - radius * 0.35),
            radius * 0.4,
        )
        # stem and leaf
        pygame.draw.line(
            self.screen,
            (121, 85, 61),
            (cx, cy - radius * 0.8),
            (cx + 2, cy - radius * 1.25),
            3,
        )
        pygame.draw.ellipse(
            self.screen,
            (105, 190, 120),
            (cx + 2, cy - radius * 1.45, CELL_SIZE * 0.3, CELL_SIZE * 0.16),
        )

    def _draw_snake(self):
        centers = self._segment_centers()
        n = len(centers)
        # body, drawn tail to head so the head sits on top
        for i in range(n - 1, -1, -1):
            t = i / max(n - 1, 1)  # 0 at the head, 1 at the tail tip
            width = lerp(CELL_SIZE * 0.95, CELL_SIZE * 0.42, t)
            color = lerp_color(HEAD_COLOR, TAIL_COLOR, t)
            if i < n - 1:
                # skip the connector across a wrap-around seam: the two
                # segments sit on opposite edges of the board there
                gap = math.dist(centers[i], centers[i + 1])
                if gap <= CELL_SIZE * 1.5:
                    pygame.draw.line(
                        self.screen, color, centers[i], centers[i + 1], int(width)
                    )
            pygame.draw.circle(self.screen, color, centers[i], width / 2)
            # gloss: a small light circle offset toward the top-left
            gloss_r = width * 0.26
            pygame.draw.circle(
                self.screen,
                lerp_color(color, GLOSS, 0.5),
                (centers[i][0] - width * 0.14, centers[i][1] - width * 0.18),
                gloss_r,
            )
        # head details: eyes that look where the snake goes
        hx, hy = centers[0]
        dx, dy = self.snake.direction
        px, py = -dy, dx  # perpendicular to the direction of travel
        forward = CELL_SIZE * 0.16
        side = CELL_SIZE * 0.24
        eye_r = CELL_SIZE * 0.15
        for s in (1, -1):
            ex = hx + dx * forward + px * side * s
            ey = hy + dy * forward + py * side * s
            pygame.draw.circle(self.screen, EYE_WHITE, (ex, ey), eye_r)
            pygame.draw.circle(
                self.screen,
                EYE_PUPIL,
                (ex + dx * eye_r * 0.4, ey + dy * eye_r * 0.4),
                eye_r * 0.5,
            )

    def _draw_score_bar(self):
        score = self.font.render(f"Score: {self.score}", True, COLOR_TEXT)
        speed = self.font.render(f"Speed: {self.fps}", True, COLOR_ACCENT)
        label = self.font.render("Snake", True, HEAD_COLOR)
        self.screen.blit(score, (16, 18))
        self.screen.blit(label, (SCREEN_WIDTH / 2 - label.get_width() / 2, 18))
        self.screen.blit(speed, (SCREEN_WIDTH - speed.get_width() - 16, 18))

    def draw(self):
        self.screen.blit(self._background, (0, 0))
        self._draw_food()
        self._draw_snake()
        self._draw_score_bar()
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))
            text = self.big_font.render("Game Over", True, COLOR_TEXT)
            hint = self.font.render("Press Enter or tap to play again", True, COLOR_ACCENT)
            self.screen.blit(
                text, text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30))
            )
            self.screen.blit(
                hint, hint.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 24))
            )
        pygame.display.flip()


async def main():
    game = SmoothSnakeGame()
    running = True
    while running:
        dt = min(game.clock.tick(60) / 1000.0, 0.1)
        running = game.handle_input()
        game.frame(dt)
        await asyncio.sleep(0)  # hand control back to the browser
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
