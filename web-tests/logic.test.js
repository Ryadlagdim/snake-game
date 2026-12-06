const test = require("node:test"), assert = require("node:assert");
const L = require("../docs/snake-logic.js");
const fixed = (v) => () => v;

test("starts with 3 cells moving right, food off the snake", () => {
  const g = L.createGame(fixed(0));
  assert.equal(g.snake.length, 3);
  assert.deepEqual(g.dir, L.RIGHT);
  assert.ok(!g.snake.some((c) => c[0] === g.food[0] && c[1] === g.food[1]));
});
test("moves one cell per step", () => {
  const g = L.createGame(fixed(0)); const h = g.snake[0].slice();
  L.step(g); assert.deepEqual(g.snake[0], [h[0] + 1, h[1]]); assert.equal(g.snake.length, 3);
});
test("cannot reverse into itself", () => {
  const g = L.createGame(fixed(0)); L.setDirection(g, L.LEFT); L.step(g);
  assert.deepEqual(g.dir, L.RIGHT); assert.equal(g.over, false);
});
test("two quick turns cannot reverse via the pending direction", () => {
  const g = L.createGame(fixed(0)); L.setDirection(g, L.UP); L.setDirection(g, L.LEFT); L.step(g);
  assert.equal(g.over, false);
});
test("eating grows, scores and respawns food", () => {
  const g = L.createGame(fixed(0)); const h = g.snake[0];
  g.food = [h[0] + 1, h[1]]; L.step(g);
  assert.equal(g.score, 1); assert.equal(g.snake.length, 4);
  assert.ok(!g.snake.some((c) => c[0] === g.food[0] && c[1] === g.food[1]));
});
test("walls wrap around", () => {
  const g = L.createGame(fixed(0)); g.snake = [[L.GRID_W - 1, 5], [L.GRID_W - 2, 5], [L.GRID_W - 3, 5]]; g.food = [0, 0];
  L.step(g); assert.deepEqual(g.snake[0], [0, 5]);
  g.dir = g.pending = L.UP; g.snake = [[3, 0], [3, 1], [3, 2]]; L.step(g); assert.deepEqual(g.snake[0], [3, L.GRID_H - 1]);
});
test("hitting itself ends the game", () => {
  const g = L.createGame(fixed(0));
  g.snake = [[5, 5], [6, 5], [6, 6], [5, 6], [4, 6], [4, 5]]; g.dir = g.pending = L.LEFT; g.food = [0, 0];
  // head moves left to (4,5) which is the tail cell; tail is popped first in pygame? check ours: body includes it
  L.setDirection(g, L.DOWN); L.step(g);
  assert.equal(g.over, true);
});
test("speed rises every 5 foods and caps at 20", () => {
  assert.equal(L.fps(0), 8); assert.equal(L.fps(5), 9); assert.equal(L.fps(10), 10); assert.equal(L.fps(999), 20);
});
test("filling the board is a win", () => {
  const g = L.createGame(fixed(0));
  const cells = []; for (let y = 0; y < L.GRID_H; y++) for (let x = 0; x < L.GRID_W; x++) cells.push([x, y]);
  const head = [10, 10]; const rest = cells.filter((c) => !(c[0] === 10 && c[1] === 10) && !(c[0] === 11 && c[1] === 10));
  g.snake = [head, ...rest]; g.food = [11, 10]; g.dir = g.pending = L.RIGHT; L.step(g);
  assert.equal(g.won, true); assert.equal(g.over, true);
});
test("food spawn only uses free cells (random sweep)", () => {
  for (let i = 0; i < 200; i++) {
    const g = L.createGame(Math.random);
    assert.ok(!g.snake.some((c) => c[0] === g.food[0] && c[1] === g.food[1]));
  }
});
