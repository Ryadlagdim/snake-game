"""Game configuration: board geometry, colors and timing."""

# Board
CELL_SIZE = 24
GRID_WIDTH = 28
GRID_HEIGHT = 22
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT + 60  # extra bar for the score

# Timing
START_FPS = 8
MAX_FPS = 20
FPS_STEP_EVERY = 5  # speed up every N foods eaten

# Palette (dark modern theme)
COLOR_BG = (15, 17, 26)
COLOR_GRID = (24, 27, 40)
COLOR_SNAKE_HEAD = (102, 217, 168)
COLOR_SNAKE_BODY = (62, 180, 137)
COLOR_FOOD = (255, 107, 107)
COLOR_TEXT = (230, 233, 240)
COLOR_ACCENT = (255, 209, 102)
