# Snake Game

A classic Snake game built in Python with **pygame**, designed with clean object-oriented code and a modern dark visual style.

![Screenshot](assets/screenshot.png)

**Play the real Python in the browser: https://ryadlagdim.github.io/snake-game/python/**

The pygame game itself runs in the browser, compiled to WebAssembly with [pygbag](https://pygame-web.github.io/). It is the same OOP code (`Snake`, `Food`, same rules and speed curve), with a smooth renderer on top: interpolated movement, a rounded tapered body, shading, eyes that look where the snake goes and a pulsing food glow. Source in `web/`, built bundle in `docs/python/`. Swipe works on touch devices. First load downloads the Python runtime (a few MB), so it takes a moment.

![Python in the browser](assets/python-web.png)

A lighter JavaScript port of the same game also lives in `docs/` (HTML5 canvas, no dependencies) as a fast-loading fallback: https://ryadlagdim.github.io/snake-game/ . Same rules: wrap-around walls, speed rises every 5 foods. Extras: pause, best score saved in the browser, swipe and on-screen buttons on touch devices.

![Web version](assets/web-desktop.png)

Run the web tests (Node 18+): `node --test web-tests/logic.test.js`. The pygame version below is unchanged.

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
├── web/
│   ├── main.py           # browser edition: smooth renderer + async loop (pygbag)
│   └── snake_game/       # copy of the game classes for the pygbag build
├── docs/
│   ├── index.html        # JavaScript fallback port
│   └── python/           # pygbag build output (real Python in the browser)
└── assets/
    └── screenshot.png
```

Build the browser edition with `pygbag --build web/` and copy `web/build/web/` into `docs/python/`.

## Tests

```bash
python tests/test_logic.py
```

All tests run headless (no window), so they work on any machine or CI.
