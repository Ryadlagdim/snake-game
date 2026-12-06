/* Pure game logic, a port of the pygame version (snake_game/). No DOM access. */
(function (root) {
  const GRID_W = 28, GRID_H = 22, START_FPS = 8, MAX_FPS = 20, STEP_EVERY = 5;
  const UP = [0, -1], DOWN = [0, 1], LEFT = [-1, 0], RIGHT = [1, 0];

  function createGame(rng) {
    rng = rng || Math.random;
    const g = { rng, snake: [], dir: RIGHT, pending: RIGHT, food: null, score: 0, over: false, won: false };
    reset(g);
    return g;
  }
  function reset(g) {
    const cx = Math.floor(GRID_W / 2), cy = Math.floor(GRID_H / 2);
    g.snake = [[cx, cy], [cx - 1, cy], [cx - 2, cy]];
    g.dir = RIGHT; g.pending = RIGHT; g.score = 0; g.over = false; g.won = false;
    g.food = spawnFood(g);
  }
  function spawnFood(g) {
    const taken = new Set(g.snake.map((c) => c[0] + "," + c[1]));
    const free = [];
    for (let x = 0; x < GRID_W; x++) for (let y = 0; y < GRID_H; y++) if (!taken.has(x + "," + y)) free.push([x, y]);
    if (!free.length) return null;
    return free[Math.floor(g.rng() * free.length)];
  }
  function setDirection(g, d) {
    // cannot reverse onto yourself (compared with the direction last moved)
    if (d[0] === -g.dir[0] && d[1] === -g.dir[1]) return;
    g.pending = d;
  }
  function nextHead(g) {
    const h = g.snake[0];
    return [(h[0] + g.pending[0] + GRID_W) % GRID_W, (h[1] + g.pending[1] + GRID_H) % GRID_H];
  }
  function step(g) {
    if (g.over) return false;
    g.dir = g.pending;
    const head = nextHead(g);
    const eating = g.food && head[0] === g.food[0] && head[1] === g.food[1];
    g.snake.unshift(head);
    if (!eating) g.snake.pop();
    if (eating) {
      g.score += 1;
      g.food = spawnFood(g);
      if (!g.food) { g.over = true; g.won = true; }
    }
    const body = g.snake.slice(1);
    if (body.some((c) => c[0] === head[0] && c[1] === head[1])) g.over = true;
    return !g.over;
  }
  function fps(score) { return Math.min(START_FPS + Math.floor(score / STEP_EVERY), MAX_FPS); }

  const api = { GRID_W, GRID_H, UP, DOWN, LEFT, RIGHT, createGame, reset, setDirection, step, fps, nextHead };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.SnakeLogic = api;
})(typeof window !== "undefined" ? window : globalThis);
