"""v1 -> v2: MYST Edge is the hero. Run once on the v1 files (backup in checkpoints/v1)."""
import pathlib
R = pathlib.Path('film')
def sub(f, pairs):
    s = (R / f).read_text(encoding='utf-8')
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    (R / f).write_text(s, encoding='utf-8')
w = (R / 'world.js').read_text(encoding='utf-8')
i = w.index('function buildLogos()'); j = w.index('// ---------- milestones')
w = w[:i] + r'''function edgeLockup(g, cx, cy, w, label) { edgeGlow(g, cx, cy, w * .62); drawFit(g, IMG.edge, cx, cy, w, w * .5); if (label) { g.fillStyle = "#fff"; g.textAlign = "center"; g.font = FONT(700, label); g.fillText("MYST Edge", cx, cy + w * .2 + label * 1.35); } }
function buildLogos() {
  const K = 280, mk = (pw, ph, bg, d) => tex(pw * K, ph * K, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); d(g, w, h); });
  // signpost: edge first and biggest, partners under it   [width, height, centre y, texture, side colour]
  const B = [[5.3, 3.05, 8.2, INDIGO, (g, w, h) => edgeLockup(g, w / 2, h * .42, 1180, 92), "#3A2FA8"],
    [4.4, 1.7, 5.7, "#fff", (g, w, h) => { drawFit(g, IMG.kerala, 225, h / 2, 350, 290); drawFit(g, IMG.cgcc, w - 222, h / 2, 385, 385); govText(g, 605, h / 2, .88, "#15172B"); }, "#D9DDE8"],
    [4.4, 1.4, 4.02, "#fff", (g, w, h) => drawFit(g, IMG.enskool, w / 2, h / 2, 880, 230), "#D9DDE8"]];
  const p = pole(10, .13); p.position.y = 5; post.add(p);
  B.forEach(([pw, ph, y, bg, d, side]) => { const b = board(pw, ph, mk(pw, ph, bg, d), side, .2); b.position.set(0, y, .22); post.add(b); planks.push(b); }); post.position.set(0, 0, -7); scene.add(post);
  // final highway sign
  const GW = 8.6, GH = 11.4, S = 170;
  const b = board(GW, GH, tex(GW * S, GH * S, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#1B1458"); q.addColorStop(1, INDIGO); g.fillStyle = q; g.fillRect(0, 0, w, h); g.strokeStyle = "#fff"; g.lineWidth = 12; rr(g, 30, 30, w - 60, h - 60, 46); g.stroke(); KEYS6.forEach((L, i) => { g.fillStyle = COL[L]; g.fillRect(110 + i * (w - 220) / 6, 1200, (w - 220) / 6 + 1, 12); }); }), "#D9DDE8", .3);
  b.position.y = 3.3 + GH / 2; gantry.add(b);
  for (const s of [-1, 1]) { const q = pole(14.2, .2); q.position.set(s * 3.1, 7.1, -.35); gantry.add(q); }
  const row = (cy, h, d) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(GW - .7, h), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: tex((GW - .7) * S, h * S, d) })); m.position.set(0, 3.3 + GH - cy, .09 + gRows.length * .004); m.renderOrder = 3 + gRows.length; gantry.add(m); gRows.push(m); };
  row(2.45, 4.3, (g, w, h) => { const q = g.createRadialGradient(w / 2, h * .44, 0, w / 2, h * .44, h * .43); q.addColorStop(0, "rgba(98,72,255,.6)"); q.addColorStop(1, "rgba(98,72,255,0)"); g.fillStyle = q; g.fillRect(0, 0, w, h); drawFit(g, IMG.edge, w / 2, h * .44, 1180, 560); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = FONT(700, 84); g.fillText("MYST Edge", w / 2, h * .94); });
  row(5.75, 2.1, (g, w, h) => { g.textAlign = "center"; g.letterSpacing = "-5px"; g.fillStyle = "#fff"; g.font = FONT(800, 142); g.fillText("We built the tech", w / 2, h * .42); g.fillStyle = "#FFD24A"; g.fillText("for education.", w / 2, h * .86); });
  row(8.45, 2.1, (g, w, h) => { drawFit(g, IMG.keralaW, w / 2 - 340, h / 2, 380, 270); seal(g, w / 2 + 365, h / 2, 162); govText(g, w / 2 + 14, h / 2, .82, "#fff"); });
  row(10.25, 1.3, (g, w, h) => { drawFit(g, IMG.enskoolW, w * .27, h / 2, 520, 150); drawFit(g, IMG.cross, w * .745, h / 2, 590, 190); });
  gantry.position.z = -64; scene.add(gantry);
}

''' + w[j:]
w = w.replace('DUR = 27.0', 'DUR = 28.2'); (R / 'world.js').write_text(w, encoding='utf-8')
sub('film.js', [
 ('[27, [0, 7.2, -43.9]', '[28.2, [0, 7.2, -43.9]'),
 ('[6.62, 8.5, 9.3].forEach', '[6.6, 7.62, 9.16].forEach'),
 ('[22.65, 23.25, 23.65, 24.05]', '[22.6, 23.8, 24.95, 25.25]'),
 ('window.renderAt = function (t, n = 24) {\n', '// film time -> scene time: the makers scene (7.0-10.2) is stretched by 1.5 s for the longer voice line\nconst warp = t => t < 7 ? t : t < 11.7 ? 7 + (t - 7) * 3.2 / 4.7 : t - 1.5;\nwindow.renderAt = function (ft, n = 24) {\n  const t = warp(ft);\n'),
 ('const st = clamp(t + ((i + .5) / n - .5) * .62 / 30, 0, DUR)', 'const st = clamp(warp(ft + ((i + .5) / n - .5) * .62 / 30), 0, DUR)'),
])
p = pathlib.Path('tools/render.mjs'); s = p.read_text(encoding='utf-8'); assert s.count('N = 810') == 1; p.write_text(s.replace('N = 810', 'N = 891'), encoding='utf-8')
p = pathlib.Path('tools/encode.sh'); s = p.read_text(); assert s.count('-t 27 ') == 1; p.write_text(s.replace('-t 27 ', '-t 29.7 '))
