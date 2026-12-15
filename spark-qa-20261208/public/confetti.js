// Lightweight confetti in edge colours. Confetti.burst({ x, y, count }) / Confetti.rain(ms)
window.Confetti = (() => {
  const COLORS = ["#A1E6CD", "#F0B58D", "#A5C6F1"];
  let canvas, c2d, parts = [], raf = null;
  function setup() {
    if (canvas) return;
    canvas = document.createElement("canvas"); canvas.id = "confetti"; document.body.append(canvas);
    c2d = canvas.getContext("2d");
    const size = () => { canvas.width = innerWidth * devicePixelRatio; canvas.height = innerHeight * devicePixelRatio; };
    size(); addEventListener("resize", size);
  }
  function add(x, y, vx, vy) {
    parts.push({ x, y, vx, vy, r: Math.random() * Math.PI, vr: (Math.random() - 0.5) * 0.3, w: 6 + Math.random() * 7, h: 4 + Math.random() * 6,
      color: COLORS[(Math.random() * COLORS.length) | 0], life: 0, shape: Math.random() < 0.3 ? "circle" : "rect" });
  }
  function loop() {
    const d = devicePixelRatio;
    c2d.clearRect(0, 0, canvas.width, canvas.height);
    parts = parts.filter((p) => p.y < innerHeight + 40 && p.life < 600);
    for (const p of parts) {
      p.life++; p.vy += 0.18; p.vx *= 0.99; p.vy *= 0.99; p.x += p.vx; p.y += p.vy; p.r += p.vr;
      c2d.save(); c2d.translate(p.x * d, p.y * d); c2d.rotate(p.r); c2d.fillStyle = p.color;
      if (p.shape === "circle") { c2d.beginPath(); c2d.arc(0, 0, p.w * 0.4 * d, 0, 7); c2d.fill(); }
      else c2d.fillRect((-p.w / 2) * d, (-p.h / 2) * d * Math.cos(p.life / 6), p.w * d, p.h * d * Math.cos(p.life / 6));
      c2d.restore();
    }
    raf = parts.length ? requestAnimationFrame(loop) : (c2d.clearRect(0, 0, canvas.width, canvas.height), null);
  }
  const start = () => { if (!raf) raf = requestAnimationFrame(loop); };
  return {
    burst({ x = innerWidth / 2, y = innerHeight / 2, count = 120, power = 14 } = {}) {
      if (document.documentElement.dataset.calm === "true" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      setup();
      for (let i = 0; i < count; i++) { const a = Math.random() * Math.PI * 2, s = Math.random() * power; add(x, y, Math.cos(a) * s, Math.sin(a) * s - power * 0.5); }
      start();
    },
    rain(ms = 3000) {
      if (document.documentElement.dataset.calm === "true" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      setup();
      const end = Date.now() + ms;
      const drop = () => { for (let i = 0; i < 6; i++) add(Math.random() * innerWidth, -20, (Math.random() - 0.5) * 3, Math.random() * 3 + 2); start(); if (Date.now() < end) setTimeout(drop, 60); };
      drop();
    },
  };
})();
