# Snake Game

A classic Snake game built in Python with **pygame**, designed with clean object-oriented code and a modern dark visual style.

![Screenshot](assets/screenshot.png)

## Features

- Smooth grid movement with wrap-around edges
- Score and speed bar: the game speeds up as you eat
- Game-over overlay with instant restart (Enter / Space)
- OOP design: `Snake`, `Food` and `Game` classes, no global state
- Headless unit tests covering movement, growth, collisions and food spawning

## Requirements

- Python 3.9+
- `pip install -r requirements.txt`

## Run

```bash
python main.py
```

## Controls

| Key | Action |
| --- | --- |
| Arrow keys or WASD | Turn |
| Enter / Space | Restart after game over |
| Esc | Quit |

## Project structure

```
snake-game/
├── main.py               # entry point
├── snake_game/
│   ├── settings.py       # board size, colors, speed
│   ├── snake.py          # Snake class (deque body, growth, self-collision)
│   ├── food.py           # Food class (spawns only on free cells)
│   └── game.py           # Game class (loop, score, rendering)
├── tests/
│   └── test_logic.py     # headless unit tests
└── assets/
    └── screenshot.png
```

## Tests

```bash
python tests/test_logic.py
```

All tests run headless (no window), so they work on any machine or CI.
