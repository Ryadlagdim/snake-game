(function () {
  const L = window.SnakeLogic, CELL = 24;
  const canvas = document.getElementById("board"), ctx = canvas.getContext("2d");
  const overlay = document.getElementById("overlay"), title = document.getElementById("title"), msg = document.getElementById("msg");
  const startBtn = document.getElementById("start");
  const scoreEl = document.getElementById("score"), bestEl = document.getElementById("best"), speedEl = document.getElementById("speed");
  let game = L.createGame(), running = false, paused = false, last = 0, acc = 0, best = 0;
  try { best = parseInt(localStorage.getItem("snake-best") || "0", 10) || 0; } catch (e) {}
  window.__snake = { get game() { return game; }, get running() { return running; } };

  function draw() {
    ctx.fillStyle = "#0f111a"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#181b28";
    for (let x = 0; x < L.GRID_W; x++) for (let y = 0; y < L.GRID_H; y++) ctx.fillRect(x * CELL + 11, y * CELL + 11, 2, 2);
    if (game.food) { ctx.fillStyle = "#ff6b6b"; ctx.beginPath(); ctx.arc(game.food[0] * CELL + 12, game.food[1] * CELL + 12, 9, 0, 7); ctx.fill(); }
    game.snake.forEach((c, i) => { ctx.fillStyle = i === 0 ? "#66d9a8" : "#3eb489"; ctx.fillRect(c[0] * CELL + 1, c[1] * CELL + 1, CELL - 2, CELL - 2); });
    scoreEl.textContent = game.score; bestEl.textContent = best; speedEl.textContent = L.fps(game.score);
  }
  function show(t, m, b) { title.textContent = t; msg.textContent = m; startBtn.textContent = b; overlay.classList.remove("hidden"); }
  function begin() { L.reset(game); running = true; paused = false; acc = 0; last = performance.now(); overlay.classList.add("hidden"); draw(); }
  function end() {
    running = false;
    if (game.score > best) { best = game.score; try { localStorage.setItem("snake-best", String(best)); } catch (e) {} }
    draw(); show(game.won ? "YOU WIN" : "GAME OVER", "Score " + game.score + " · Best " + best, "Play again");
  }
  function togglePause() {
    if (!running) return;
    paused = !paused;
    if (paused) show("PAUSED", "Space or P to resume", "Resume"); else { overlay.classList.add("hidden"); last = performance.now(); }
  }
  function loop(now) {
    if (running && !paused) {
      acc += now - last; last = now;
      const dt = 1000 / L.fps(game.score);
      while (acc >= dt && running) { acc -= dt; if (!L.step(game)) { end(); break; } }
      if (running) draw();
    } else last = now;
    requestAnimationFrame(loop);
  }
  const KEYS = { ArrowUp: "UP", w: "UP", W: "UP", ArrowDown: "DOWN", s: "DOWN", S: "DOWN", ArrowLeft: "LEFT", a: "LEFT", A: "LEFT", ArrowRight: "RIGHT", d: "RIGHT", D: "RIGHT" };
  function turn(name) { if (running && !paused) L.setDirection(game, L[name]); }
  addEventListener("keydown", (e) => {
    if (KEYS[e.key]) { e.preventDefault(); if (!running && !overlay.classList.contains("hidden")) begin(); turn(KEYS[e.key]); return; }
    if (e.key === " " || e.key === "p" || e.key === "P") { e.preventDefault(); if (running) togglePause(); else begin(); }
    else if (e.key === "Enter") { e.preventDefault(); begin(); }
  });
  startBtn.addEventListener("click", () => { if (paused) togglePause(); else begin(); });
  document.querySelectorAll("#pad button").forEach((b) => b.addEventListener("pointerdown", (e) => { e.preventDefault(); turn(b.dataset.d); }));
  let sx = 0, sy = 0;
  addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  addEventListener("touchend", (e) => {
    const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 24) return;
    turn(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "RIGHT" : "LEFT") : (dy > 0 ? "DOWN" : "UP"));
  }, { passive: true });
  document.addEventListener("visibilitychange", () => { if (document.hidden && running && !paused) togglePause(); });
  draw(); requestAnimationFrame(loop);
})();
