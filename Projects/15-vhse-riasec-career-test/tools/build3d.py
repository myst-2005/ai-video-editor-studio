"""Part A (lines 1-4): Three.js opening inside HyperFrames, timed to Nazil's voice.
usage: python -X utf8 -I tools/build3d.py -> build/intro/ (render it silent)
A crossroads of glowing paths and career signposts -> camera rises over the junction -> six RIASEC tiles land one
per spoken word and form a hexagon -> partner logos (Govt of Kerala, VHSE CGCC, Enskool, MYST edge) -> the tiles fold
into a phone showing the real app.
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "build/timing.json", encoding="utf-8"))
OUT = ROOT / "build/intro"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Inter.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
for f in ["kerala-white.png", "enskool-dark.png", "myst-logo.png"]:
    shutil.copy(ROOT / "dl" / f, OUT / "assets" / f)
shutil.copy(ROOT / "app/img/cgcc.jpg", OUT / "assets/cgcc.jpg")
shutil.copy(ROOT / "dl/screen0.jpg", OUT / "assets/screen.jpg")

S, V, D, A = T["start"], T["vo_at"], T["vo_dur"], T["anchors"]
DUR = T["splitB"]
P = {"b2": S[1], "b3": S[2], "b4": S[3], "end": DUR, "vo1": V[0], "vo2": V[1], "vo3": V[2], "vo4": V[3],
     **{k: A[k] for k in ["q", "real", "inv", "art", "soc", "ent", "con", "six", "gov", "studio", "ensk", "myst", "app"]}}

HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>CrossRoads intro 3D</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>
<style>
  @font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }
  @font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-style: italic; }
  @font-face { font-family: "CRSans"; src: url("assets/fonts/Inter.ttf") format("truetype"); font-weight: 100 900; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #0B0A24; }
  #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; color: #F2F0FF; font-family: "CRSans", sans-serif; }
  #gl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 1; }
  #ov { position: absolute; inset: 0; z-index: 5; }
  .abs { position: absolute; }
  .serif { font-family: "CRSerif", serif; font-weight: 400; letter-spacing: -0.015em; }
  .ttl { position: absolute; left: 70px; width: 940px; text-align: center; font-size: 140px; line-height: 0.98; text-shadow: 0 8px 40px rgba(0,0,0,0.6); }
  .ttl em { font-style: italic; color: #B9A4FF; }
  .w { display: inline-block; }
  .pill { position: absolute; left: 50%; transform: translateX(-50%); padding: 20px 46px; border-radius: 999px; white-space: nowrap;
          background: rgba(20,18,60,0.72); border: 2px solid rgba(185,164,255,0.4); backdrop-filter: blur(14px);
          font-size: 46px; font-weight: 600; color: #F2F0FF; }
  .pill b { color: #B9A4FF; font-weight: 700; }
  .kick { position: absolute; left: 0; width: 1080px; text-align: center; font-size: 40px; font-weight: 700; letter-spacing: 0.3em; color: #B9A4FF; }
  #logos { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
  #gov-row { position: absolute; left: 0; top: 300px; width: 1080px; display: flex; justify-content: center; align-items: center; gap: 56px; }
  #gov-row .em { height: 190px; }
  #gov-row .cg { width: 180px; height: 180px; border-radius: 50%; background: #fff; padding: 6px; box-shadow: 0 0 50px rgba(185,164,255,0.35); }
  #gov-t { position: absolute; left: 0; top: 520px; width: 1080px; text-align: center; font-size: 52px; font-weight: 700; color: #fff; }
  #gov-t span { color: #B9A4FF; }
  #studio { position: absolute; left: 0; top: 600px; width: 1080px; text-align: center; font-size: 96px; line-height: 1.05; }
  #studio em { font-style: italic; color: #B9A4FF; }
  #part-row { position: absolute; left: 0; top: 760px; width: 1080px; display: flex; justify-content: center; align-items: center; gap: 34px; }
  #part-row .ens { height: 108px; }
  #part-row .x { font-size: 70px; color: #8F86C9; font-weight: 300; }
  #part-row .edge { height: 112px; filter: drop-shadow(0 0 24px rgba(91,216,106,0.35)); }
  #app-t { top: 300px; font-size: 128px; }
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920" data-fps="30">
  <canvas id="gl" class="clip" data-start="0" data-duration="__DUR__" data-track-index="0" width="1080" height="1920" data-layout-allow-overflow></canvas>
  <div id="ov" class="clip" data-start="0" data-duration="__DUR__" data-track-index="2" data-layout-allow-overlap>
    <div class="abs" id="sh-top" style="left:0;top:0;width:1080px;height:1000px;background:linear-gradient(rgba(8,7,28,0.88),rgba(8,7,28,0))"></div>
    <div class="ttl serif" id="t-hook" style="top:300px"><span class="w">What</span> <span class="w">after</span><br><span class="w"><em>Plus Two?</em></span></div>
    <div class="pill" id="t-q" style="top:1180px">Every student's <b>question.</b></div>
    <div class="ttl serif" id="t-self" style="top:320px;font-size:124px"><span class="w">It</span> <span class="w">starts</span> <span class="w">with</span><br><span class="w"><em>knowing</em></span> <span class="w"><em>yourself.</em></span></div>
    <div class="kick" id="k-riasec" style="top:330px">THE RIASEC TEST</div>
    <div class="pill" id="t-six" style="top:1180px"><b>6</b> interest types</div>
    <div id="logos">
      <div id="gov-row"><img class="em" src="assets/kerala-white.png"><img class="cg" src="assets/cgcc.jpg"></div>
      <div id="gov-t">Government of Kerala <span>·</span> VHSE</div>
      <div id="studio" class="serif" style="top:600px">Career <em>Studio</em></div>
      <div id="part-row"><img class="ens" id="l-ens" src="assets/enskool-dark.png"><span class="x" id="l-x">×</span><img class="edge" id="l-edge" src="assets/myst-logo.png"></div>
    </div>
    <div class="ttl serif" id="app-t"><span class="w">The</span> <span class="w">test,</span><br><span class="w"><em>now</em></span> <span class="w"><em>an app.</em></span></div>
  </div>
</div>
<script>
const P = __P__;
const tl = gsap.timeline({ paused: true });
const inn = (sel, t, d = 0.6, extra = {}) => tl.fromTo(sel, { opacity: 0, y: 30, filter: "blur(12px)" }, Object.assign({ opacity: 1, y: 0, filter: "blur(0px)", duration: d, ease: "expo.out" }, extra), t);
const out = (sel, t, d = 0.25) => tl.to(sel, { opacity: 0, filter: "blur(10px)", duration: d, ease: "power2.in" }, t);
const hide = (sel) => tl.set(sel, { opacity: 0 }, 0);
hide("#t-q, #t-self, #k-riasec, #t-six, #gov-row, #gov-t, #studio, #part-row, #l-ens, #l-x, #l-edge, #app-t");
// line 1 - hook readable at frame 0, a snap zoom gives it motion
tl.fromTo("#t-hook", { scale: 1.18 }, { scale: 1, duration: 0.7, ease: "expo.out" }, 0);
tl.fromTo("#t-hook .w", { opacity: 0.999 }, { opacity: 1, duration: 0.01 }, 0);
tl.fromTo("#t-q", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)" }, P.q - 0.05);
out("#t-hook, #t-q", P.b2 - 0.2);
// line 2
tl.fromTo("#t-self .w", { opacity: 0, y: 24, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, stagger: 0.12, ease: "power2.out" }, P.vo2);
out("#t-self", P.b3 - 0.15);
// line 3
inn("#k-riasec", P.vo3 - 0.05, 0.6);
tl.fromTo("#t-six", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)" }, P.six);
out("#k-riasec, #t-six", P.b4 - 0.2);
// line 4 - partners on the words
tl.set("#gov-row, #part-row", { opacity: 1 }, P.gov - 0.1);
tl.fromTo("#gov-row img", { opacity: 0, y: 40, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, stagger: 0.12, ease: "back.out(1.5)" }, P.gov);
tl.fromTo("#gov-t", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, P.gov + 0.35);
tl.fromTo("#studio", { opacity: 0, scale: 1.15, filter: "blur(12px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, P.studio);
tl.fromTo("#l-ens", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }, P.ensk);
tl.fromTo("#l-x", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, P.myst - 0.15);
tl.fromTo("#l-edge", { opacity: 0, x: 60, scale: 0.85 }, { opacity: 1, x: 0, scale: 1, duration: 0.55, ease: "expo.out" }, P.myst);
tl.to("#logos", { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, P.app - 0.35);
tl.fromTo("#app-t .w", { opacity: 0, y: 24, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, stagger: 0.07, ease: "power2.out" }, P.app - 0.05);
tl.fromTo("#sh-top", { opacity: 1 }, { opacity: 1, duration: 0.01 }, 0);
tl.set({}, {}, P.end);
window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;

// ---------------------------------------------------------------- 3D world
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0B0A24); scene.fog = new THREE.Fog(0x0B0A24, 12, 46);
const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 120);
const amb = new THREE.AmbientLight(0xc9c0ff, 0.55); scene.add(amb);
const key = new THREE.DirectionalLight(0xffffff, 1.25); key.position.set(4, 8, 10); scene.add(key);
const rim = new THREE.DirectionalLight(0x8f7bff, 0.9); rim.position.set(-6, 2, -6); scene.add(rim);
const core = new THREE.PointLight(0xB9A4FF, 0, 14, 2); core.position.set(0, 0.6, 0); scene.add(core);

function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const R = rng(7);
const COL = { R: "#D4602A", I: "#2A67D4", A: "#B8398A", S: "#23946A", E: "#C48A0E", C: "#6A56CC" };
const NAME = { R: "Realistic", I: "Investigative", A: "Artistic", S: "Social", E: "Enterprising", C: "Conventional" };
const ORDER = ["R", "I", "A", "S", "E", "C"];
function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; return t; }
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
const dotTex = canvasTex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });

// ---- crossroads: glowing paths branching out from the junction at the origin
const paths = [];
const PC = ["#B9A4FF", ...Object.values(COL)];
function addPath(pts, col, w) {
  const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0.02, p[1])));
  const mat = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, w, 6, false), mat); scene.add(m);
  const halo = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, w * 4, 6, false), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false }));
  scene.add(halo); paths.push({ m, halo, mat, curve, end: pts[pts.length - 1] });
}
addPath([[0, 30], [0, 16], [0, 6], [0, 0]], "#B9A4FF", 0.05);                    // the road we fly in on
const SIGNS = ["Engineer", "Doctor", "Designer", "Teacher", "Entrepreneur", "Accountant", "Nurse", "Architect", "Lawyer", "Data Scientist", "Chef", "Film Maker"];
const ends = [];
for (let k = 0; k < 12; k++) {
  const a = Math.PI * (0.08 + 0.84 * k / 11) + Math.PI;                         // fan out ahead (towards -z)
  const r1 = 5 + R() * 3, r2 = 13 + R() * 9;
  const bend = (R() - 0.5) * 0.7;
  const p1 = [Math.cos(a) * r1 * 0.6, Math.sin(a) * r1 * 0.6], p2 = [Math.cos(a + bend * 0.5) * r1, Math.sin(a + bend * 0.5) * r1], p3 = [Math.cos(a + bend) * r2, Math.sin(a + bend) * r2];
  addPath([[0, 0], p1, p2, p3], PC[k % PC.length], 0.035);
  ends.push(p2);
}
// signposts: career names on glass boards beside the branches
const signs = [];
SIGNS.forEach((s, k) => {
  const tex = canvasTex(512, 150, (g, w, h) => { g.fillStyle = "rgba(24,20,70,0.85)"; rr(g, 4, 4, w - 8, h - 8, 36); g.fill();
    g.strokeStyle = PC[k % PC.length]; g.lineWidth = 6; rr(g, 4, 4, w - 8, h - 8, 36); g.stroke();
    g.fillStyle = "#F2F0FF"; g.font = "700 62px CRSans"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, w / 2, h / 2 + 3); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.05, 0.6), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
  const e = ends[k]; m.position.set(e[0], 1.3 + (k % 3) * 0.35, e[1]); scene.add(m);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, m.position.y, 6), new THREE.MeshBasicMaterial({ color: PC[k % PC.length], transparent: true, opacity: 0.6 }));
  pole.position.set(e[0], m.position.y / 2, e[1]); scene.add(pole);
  signs.push({ m, pole, base: m.position.clone() });
});
const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ color: new THREE.Color(0x0A0920).convertSRGBToLinear(), roughness: 1 }));
ground.rotation.x = -Math.PI / 2; scene.add(ground);
const grid = new THREE.PolarGridHelper(40, 24, 18, 64, 0x2A2570, 0x1D1A55); grid.position.y = 0.005; scene.add(grid);
const junction = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color: 0xB9A4FF, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
junction.position.set(0, 0.5, 0); scene.add(junction);
const ring = new THREE.Mesh(new THREE.TorusGeometry(1.4, 0.03, 8, 96), new THREE.MeshBasicMaterial({ color: 0xB9A4FF, transparent: true, opacity: 0, blending: THREE.AdditiveBlending }));
ring.rotation.x = -Math.PI / 2; ring.position.y = 0.05; scene.add(ring);

// ---- RIASEC hexagon tiles (vertical, centred at y = HY)
const HY = 3.2, HR = 1.55;
const hex = new THREE.Group(); hex.position.set(0, HY, 0); scene.add(hex);
const tiles = [];
function tileGeo() {
  const s = 0.94, r = 0.2, sh = new THREE.Shape(), h = s / 2;
  sh.moveTo(-h + r, -h); sh.lineTo(h - r, -h); sh.quadraticCurveTo(h, -h, h, -h + r); sh.lineTo(h, h - r); sh.quadraticCurveTo(h, h, h - r, h);
  sh.lineTo(-h + r, h); sh.quadraticCurveTo(-h, h, -h, h - r); sh.lineTo(-h, -h + r); sh.quadraticCurveTo(-h, -h, -h + r, -h);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.22, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 3, curveSegments: 10 });
  g.translate(0, 0, -0.11); return g;
}
function faceGeo() { const g = new THREE.PlaneGeometry(0.9, 0.9); g.translate(0, 0, 0.16); return g; }
function buildTiles() {
  const tg = tileGeo(), fg = faceGeo();
  ORDER.forEach((L, k) => {
    const lin = new THREE.Color(COL[L]).convertSRGBToLinear();
    const body = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ color: lin, roughness: 0.32, metalness: 0.1, emissive: lin, emissiveIntensity: 0.35 }));
    const face = new THREE.Mesh(fg, new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#fff"; g.font = "800 300px CRSans"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(L, w / 2, h * 0.44);
      g.fillStyle = "rgba(255,255,255,0.92)"; g.font = "700 58px CRSans"; g.fillText(NAME[L], w / 2, h * 0.86); }) }));
    const face2 = new THREE.Mesh(fg, face.material); face2.rotation.y = Math.PI;
    const grp = new THREE.Group(); grp.add(body); grp.add(face); grp.add(face2); hex.add(grp);
    const a = Math.PI / 2 - k * Math.PI / 3;                                     // R at the top, clockwise like the Holland hexagon
    tiles.push({ grp, home: new THREE.Vector3(Math.cos(a) * HR, Math.sin(a) * HR, 0), from: new THREE.Vector3((R() - 0.5) * 10, 6 + R() * 4, -18 - R() * 6), spin: (R() - 0.5) * 6 });
  });
}
const hexLines = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(ORDER.map((_, k) => { const a = Math.PI / 2 - k * Math.PI / 3; return new THREE.Vector3(Math.cos(a) * HR, Math.sin(a) * HR, -0.05); })),
  new THREE.LineBasicMaterial({ color: 0xB9A4FF, transparent: true, opacity: 0 }));
hex.add(hexLines);
const hexGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color: 0x8F7BFF, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
hexGlow.scale.setScalar(5.5); hexGlow.position.z = -0.4; hex.add(hexGlow);

// ---- the phone the tiles fold into
const phone = new THREE.Group(); phone.position.set(0, HY - 0.2, 0.6); scene.add(phone);
function phoneGeo(w, h, r, d) { const sh = new THREE.Shape(), x = -w / 2, y = -h / 2;
  sh.moveTo(x + r, y); sh.lineTo(x + w - r, y); sh.quadraticCurveTo(x + w, y, x + w, y + r); sh.lineTo(x + w, y + h - r); sh.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  sh.lineTo(x + r, y + h); sh.quadraticCurveTo(x, y + h, x, y + h - r); sh.lineTo(x, y + r); sh.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 4, curveSegments: 16 }); g.translate(0, 0, -d / 2); return g; }
const PW = 1.62, PH = 3.5;
phone.add(new THREE.Mesh(phoneGeo(PW, PH, 0.24, 0.16), new THREE.MeshStandardMaterial({ color: new THREE.Color(0x9EA2AE).convertSRGBToLinear(), metalness: 0.85, roughness: 0.28 })));
const scr = new THREE.Mesh(new THREE.PlaneGeometry(PW - 0.1, PH - 0.1), new THREE.MeshBasicMaterial({ color: 0xffffff }));
scr.position.z = 0.115; phone.add(scr);
const isl = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.11), new THREE.MeshBasicMaterial({ color: 0x000000 })); isl.position.set(0, PH / 2 - 0.16, 0.12); phone.add(isl);

// ---- dust
const DN = 420, dustPos = new Float32Array(DN * 3), dustBase = [];
for (let i = 0; i < DN; i++) dustBase.push([(R() - 0.5) * 22, R() * 12, -20 + R() * 34, R() * 6.28]);
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
scene.add(new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.07, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xB9A4FF, opacity: 0.6 })));

// ---------------------------------------------------------------- time
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sstep = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const eo = (x) => 1 - Math.pow(1 - clamp(x), 3);
const eio = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const span = (t, a, b) => clamp((t - a) / (b - a));
const back = (x) => { x = clamp(x); const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const KEYS = [   // [time, camera position, look-at]
  [0, [0, 1.1, 17], [0, 0.9, 0]],
  [P.b2 - 0.15, [0.9, 1.5, 6.2], [0, 0.8, -2]],
  [P.b3 - 0.3, [0, 15, 3.2], [0, 0, -1.2]],
  [P.real - 0.2, [0, 3.6, 12.8], [0, 3.1, 0]],
  [P.six, [0.4, 3.4, 11.6], [0, 3.15, 0]],
  [P.b4 + 0.2, [0, 6.4, 15.5], [0, 6.6, 0]],
  [P.app - 0.4, [-0.6, 6.0, 14.2], [0, 6.2, 0]],
  [P.app + 0.45, [0, 3.0, 9.0], [0, 2.95, 0]],
  [P.end, [0, 3.0, 8.2], [0, 2.95, 0]],
];
function camAt(t) { let k = 0; while (k < KEYS.length - 2 && t > KEYS[k + 1][0]) k++;
  const [t0, p0, l0] = KEYS[k], [t1, p1, l1] = KEYS[k + 1], u = eio(span(t, t0, t1)); const lerp = (a, b) => a.map((v, i) => v + (b[i] - v) * u); return [lerp(p0, p1), lerp(l0, l1)]; }
const LAND = ["real", "inv", "art", "soc", "ent", "con"].map(k => P[k]);

function renderAt(t) {
  const [p, l] = camAt(t), sway = 0.15 * Math.sin(t * 0.6);
  camera.position.set(p[0] + sway, p[1] + 0.08 * Math.sin(t * 0.5), p[2]); camera.lookAt(l[0], l[1], l[2]);
  // paths draw out from the junction on the hook, then glow
  const draw = eo(span(t, 0, 2.2));
  paths.forEach((ph, i) => { const n = ph.m.geometry.index ? ph.m.geometry.index.count : 0;
    const u = i === 0 ? 1 : draw; ph.m.geometry.setDrawRange(0, Math.floor(n * u)); ph.halo.geometry.setDrawRange(0, Math.floor((ph.halo.geometry.index.count) * u));
    ph.mat.opacity = 0.75 + 0.25 * Math.sin(t * 2 + i); });
  signs.forEach((s, k) => { const u = back(span(t, 0.3 + k * 0.12, 0.9 + k * 0.12)); s.m.scale.setScalar(Math.max(0.001, u)); s.m.lookAt(camera.position.x, s.m.position.y, camera.position.z);
    s.m.position.y = s.base.y + 0.06 * Math.sin(t * 1.3 + k);
    const fade = 1 - sstep(span(t, P.b3, P.b3 + 1.2)); s.m.material.opacity = fade; s.pole.material.opacity = 0.6 * fade; });
  // knowing yourself: the junction lights up and a ring pulses out
  const self = sstep(span(t, P.vo2, P.vo2 + 0.8));
  junction.material.opacity = 0.45 * self * (1 - 0.6 * sstep(span(t, P.b4, P.b4 + 1)));
  junction.scale.setScalar(1.2 + 1.6 * self + 0.2 * Math.sin(t * 4));
  core.intensity = 1.6 * self;
  const rp = ((t - P.vo2) % 1.2) / 1.2; ring.material.opacity = t > P.vo2 && t < P.b3 + 0.6 ? 0.8 * (1 - rp) : 0; ring.scale.setScalar(0.4 + rp * 2.6);
  // tiles land one per spoken word
  tiles.forEach((T, k) => { const u = eo(span(t, LAND[k] - 0.55, LAND[k] + 0.05));
    T.grp.visible = t > LAND[k] - 0.55;
    T.grp.position.lerpVectors(T.from, T.home, u); T.grp.rotation.set(T.spin * (1 - u) * 0.6, T.spin * (1 - u), 0);
    const pulse = Math.exp(-6 * Math.max(0, t - LAND[k] - 0.05)) * (t > LAND[k] ? 1 : 0); T.grp.scale.setScalar(1 + 0.18 * pulse); });
  hexLines.material.opacity = 0.7 * sstep(span(t, P.con, P.six));
  hexGlow.material.opacity = 0.55 * sstep(span(t, P.con, P.six + 0.3));
  // "six interest types": the whole hexagon spins once; then it drifts low under the partner logos
  const spin = eio(span(t, P.six, P.six + 1.3));
  const lowU = eio(span(t, P.b4 - 0.1, P.b4 + 1.4));
  hex.rotation.y = spin * Math.PI * 2;
  hex.rotation.z = 0.12 * Math.sin(t * 0.5) * lowU;
  hex.position.y = HY + lowU * 0.0;
  // fold into the phone on "app"
  const fold = eio(span(t, P.app - 0.55, P.app - 0.05));
  tiles.forEach((T) => { if (fold > 0) { T.grp.position.lerp(new THREE.Vector3(0, 0, 0.2), fold); T.grp.scale.multiplyScalar(1 - 0.85 * fold); } T.grp.visible = T.grp.visible && fold < 0.98; });
  hexLines.material.opacity *= 1 - fold; hexGlow.material.opacity *= 1 - fold * 0.5;
  const ph = back(span(t, P.app - 0.15, P.app + 0.45));
  phone.visible = t > P.app - 0.15; phone.scale.setScalar(Math.max(0.001, ph));
  phone.rotation.set(0.12 * (1 - ph), -0.9 * (1 - eo(span(t, P.app - 0.15, P.end))) + 0.12, 0.05 * (1 - ph));
  for (let i = 0; i < DN; i++) { const b = dustBase[i]; dustPos[i * 3] = b[0] + 0.3 * Math.sin(t * 0.3 + b[3]); dustPos[i * 3 + 1] = b[1] + 0.25 * Math.cos(t * 0.25 + b[3]); dustPos[i * 3 + 2] = b[2]; }
  dustGeo.attributes.position.needsUpdate = true;
  renderer.render(scene, camera);
}
const ready = (async () => {
  await Promise.all([document.fonts.load('700 40px "CRSans"'), document.fonts.load('800 40px "CRSans"'), document.fonts.load('40px "CRSerif"')]);
  await document.fonts.ready;
  const tex = await new Promise((res) => new THREE.TextureLoader().load("assets/screen.jpg", res));
  tex.encoding = THREE.sRGBEncoding; tex.anisotropy = 8; { const want = (PW - 0.1) / (PH - 0.1), have = tex.image.width / tex.image.height, f = want / have; if (f < 1) { tex.repeat.set(f, 1); tex.offset.set((1 - f) / 2, 0); } else { tex.repeat.set(1, 1 / f); tex.offset.set(0, 1 - 1 / f); } } scr.material.map = tex; scr.material.needsUpdate = true;
  buildTiles(); renderAt(0);
})();
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.intro3d = ready;
let built = false; ready.then(() => { built = true; });
window.addEventListener("hf-seek", (e) => { const t = e.detail.time; if (built) renderAt(t); else e.detail.waitUntil(ready.then(() => renderAt(t))); });
</script>
</body></html>
"""
html = HTML.replace("__DUR__", str(DUR)).replace("__P__", json.dumps(P))
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "crossroads-intro", "entry": "index.html", "width": 1080, "height": 1920, "fps": 30, "duration": DUR}), encoding="utf-8")
print("intro", DUR, "s", P)
