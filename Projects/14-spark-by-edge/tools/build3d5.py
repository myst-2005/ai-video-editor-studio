"""v5 Part A (lines 1-7): Three.js 3D opening inside HyperFrames, timed to the v5 Namitha voice.
usage: python -X utf8 -I tools/build3d5.py   -> v5/ml/intro/ (render it silent)
A wall of 32 lit call tiles flies in ("Teach online classes?", "...engages your students?"), the camera pulls back
on "Did everyone understand?", two tiles answer "Yes ma'am", the other 30 flip dark and go mute (2 / 32),
the dark tiles drift while "Understood? / Confused? / Too shy to ask?" cycle, "Next topic ->" pushes the wall
out of frame, a mint spark bursts on "Spark" and the wall returns lit mint under S.P.A.R.K. by edge.
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = "ml"
T = json.load(open(ROOT / "v5" / LANG / "timing.json", encoding="utf-8"))
OUT = ROOT / "v5" / LANG / "intro"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "SourceSans3.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
shutil.copy(ROOT / "dl/edge-logo.png", OUT / "assets/edge-logo.png")

S, L, V, D, A = T["start"], T["len"], T["vo_at"], T["vo_dur"], T["anchors"]
DUR = T["split"]
P = {  # every time the 3D world and the overlays use, absolute seconds
    "b2": S[1], "b3": S[2], "b4": S[3], "b5": S[4], "b6": S[5], "b7": S[6], "end": DUR,
    "vo1": V[0], "vo2": V[1], "vo3": V[2], "vo4": V[3], "vo7end": round(V[6] + D[6], 3),
    **{k: A[k] for k in ["engage", "everyone", "yes", "rest", "mute", "q1", "q2", "q3", "next", "spark", "by", "edge"]},
}

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Spark intro 3D</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>
<style>
  @font-face { font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }
  @font-face { font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-style: italic; }
  @font-face { font-family: "SparkSans"; src: url("assets/fonts/SourceSans3.ttf") format("truetype"); font-weight: 200 900; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #0A1517; }
  #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; color: #EBF0EC; font-family: "SparkSans", sans-serif; }
  #gl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 1; }
  #ov { position: absolute; inset: 0; z-index: 5; }
  .abs { position: absolute; }
  .serif { font-family: "SparkSerif", serif; font-weight: 400; letter-spacing: -0.015em; }
  .shade { position: absolute; left: 0; width: 1080px; pointer-events: none; }
  .ttl { position: absolute; left: 110px; width: 860px; text-align: center; font-size: 132px; line-height: 0.98; text-shadow: 0 8px 40px rgba(0,0,0,0.55); }
  .ttl em { font-style: italic; color: #A1E6CD; }
  .w { display: inline-block; }
  .pill { position: absolute; left: 50%; transform: translateX(-50%); padding: 20px 44px; border-radius: 999px; white-space: nowrap;
          background: rgba(16,36,38,0.72); border: 2px solid rgba(161,230,205,0.35); backdrop-filter: blur(14px);
          font-size: 46px; font-weight: 600; color: #EBF0EC; }
  .pill b { color: #F0B58D; font-weight: 700; }
  #k-word { position: absolute; left: 0; width: 1080px; text-align: center; font-size: 236px; line-height: 1; letter-spacing: 0.01em;
            text-shadow: 0 0 60px rgba(161,230,205,0.45), 0 10px 40px rgba(0,0,0,0.6); }
  #k-word .l { display: inline-block; }
  #k-pre { position: absolute; left: 0; width: 1080px; text-align: center; font-size: 54px; color: #A9BDB7; letter-spacing: 0.04em; line-height: 110px; }
  #k-pre img { height: 104px; vertical-align: middle; margin: -14px 16px 0 0; filter: drop-shadow(0 0 26px rgba(120,110,255,0.5)); }
  #k-pre b { color: #EBF0EC; font-weight: 700; }
  #k-acr { position: absolute; left: 110px; width: 860px; text-align: center; font-size: 58px; line-height: 1.3; color: #8FA7A0; }
  #k-acr b { color: #A1E6CD; font-weight: 700; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920" data-fps="30">
  <canvas id="gl" class="clip" data-start="0" data-duration="__DUR__" data-track-index="0" width="1080" height="1920" data-layout-allow-overflow></canvas>
  <div id="ov" class="clip" data-start="0" data-duration="__DUR__" data-track-index="2" data-layout-allow-overlap>
    <div class="shade" id="sh-top" style="top:0;height:900px;background:linear-gradient(rgba(6,14,16,0.85),rgba(6,14,16,0))"></div>
    <div class="ttl serif" id="t-hook" style="top:320px"><span class="w">Teach</span> <span class="w">online</span><br><span class="w"><em>classes?</em></span></div>
    <div class="ttl serif" id="t-need" style="top:290px;font-size:112px"><span class="w">Need</span> <span class="w">something</span><br><span class="w">that</span> <span class="w">actually</span><br><span class="w"><em>engages</em></span> <span class="w">your</span> <span class="w">students?</span></div>
    <div class="ttl serif" id="t-und" style="top:320px;font-size:140px">Did everyone<br><em>understand?</em></div>
    <div class="pill" id="t-yes" style="top:330px;font-size:64px;padding:26px 60px">Yes ma'am · <b>2</b> / 32</div>
    <div class="ttl serif" id="q1" style="top:360px;font-size:160px">Understood?</div>
    <div class="ttl serif" id="q2" style="top:360px;font-size:160px">Confused?</div>
    <div class="ttl serif" id="q3" style="top:300px;font-size:160px">Too shy<br><em>to ask?</em></div>
    <div class="pill" id="t-next" style="top:1250px;font-size:56px;padding:24px 56px">Next topic &rarr;</div>
    <div id="k-word" class="serif" style="top:430px"><span class="l">S.</span><span class="l">P.</span><span class="l">A.</span><span class="l">R.</span><span class="l">K.</span></div>
    <div id="k-pre" style="top:690px"><span id="k-by">by</span> <img src="assets/edge-logo.png" alt="edge" id="k-logo"></div>
    <div id="k-acr" style="top:850px"><span class="w" id="a0"><b>S</b>tudent</span> <span class="w" id="a1"><b>P</b>articipation</span><br><span class="w" id="a2"><b>A</b>nd</span> <span class="w" id="a3"><b>R</b>eal-time</span> <span class="w" id="a4"><b>K</b>nowledge</span></div>
  </div>
</div>
<script>
const P = __P__;
// ---------------------------------------------------------------- overlays (GSAP, paused, seeked by HyperFrames)
const tl = gsap.timeline({ paused: true });
const inn = (sel, t, d = 0.7, extra = {}) => tl.fromTo(sel, { opacity: 0, y: 30, filter: "blur(12px)" }, Object.assign({ opacity: 1, y: 0, filter: "blur(0px)", duration: d, ease: "expo.out" }, extra), t);
const out = (sel, t, d = 0.25) => tl.to(sel, { opacity: 0, filter: "blur(10px)", duration: d, ease: "power2.in" }, t);
const words = (sel, t, st = 0.12) => tl.fromTo(sel, { opacity: 0, y: 24, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, stagger: st, ease: "expo.out" }, t);
const pop = (sel, t) => tl.fromTo(sel, { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.7)" }, t);
words("#t-hook .w", P.vo1 - 0.05, 0.16);
out("#t-hook", P.b2 - 0.2);
words("#t-need .w", P.vo2 + 0.1, 0.17);
tl.to("#t-need em", { color: "#F4FFFA", textShadow: "0 0 40px rgba(161,230,205,0.9)", duration: 0.3, yoyo: true, repeat: 1 }, P.engage);
out("#t-need", P.b3 - 0.2);
inn("#t-und", P.vo3, 0.8);
out("#t-und", P.b4 - 0.2);
pop("#t-yes", P.yes);
tl.to("#t-yes b", { color: "#E5484D", duration: 0.2 }, P.mute);
out("#t-yes", P.b5 - 0.15);
inn("#q1", P.q1 - 0.08, 0.5); out("#q1", P.q2 - 0.2, 0.18);
inn("#q2", P.q2 - 0.05, 0.5); out("#q2", P.q3 - 0.2, 0.18);
inn("#q3", P.q3 - 0.05, 0.5); out("#q3", P.b6 - 0.15);
tl.fromTo("#t-next", { opacity: 0, x: 420 }, { opacity: 1, x: 0, duration: 0.55, ease: "expo.out" }, P.next - 0.1);
tl.to("#t-next", { x: -900, opacity: 0, duration: 0.6, ease: "power3.in" }, P.b7 - 0.35);
tl.fromTo("#k-word .l", { opacity: 0, scale: 1.25, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, stagger: 0.07, ease: "expo.out" }, P.spark - 0.05);
tl.fromTo("#k-by", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, P.by - 0.04);
tl.fromTo("#k-logo", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)" }, P.edge - 0.06);
[0, 1, 2, 3, 4].forEach((i) => tl.fromTo("#a" + i, { opacity: 0, y: 14, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "power2.out" }, P.vo7end + 0.05 + i * 0.16));
tl.to("#a1", { color: "#EBF0EC", duration: 0.4, ease: "power2.out" }, P.vo7end + 0.9);
tl.fromTo("#sh-top", { opacity: 1 }, { opacity: 1, duration: 0.01 }, 0);
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;

// ---------------------------------------------------------------- 3D world
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
renderer.outputEncoding = THREE.sRGBEncoding;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
const scene = new THREE.Scene();
const BG = new THREE.Color(0x0A1517);
scene.background = BG; scene.fog = new THREE.Fog(0x0A1517, 14, 40);
const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 100);
const amb = new THREE.AmbientLight(0xbfe9dc, 0.5); scene.add(amb);
const key = new THREE.DirectionalLight(0xffffff, 1.2); key.position.set(4, 6, 10); scene.add(key);
const rim = new THREE.DirectionalLight(0x7fd8bd, 0.8); rim.position.set(-6, -2, -6); scene.add(rim);
const spot = new THREE.PointLight(0xA1E6CD, 0, 30, 2); spot.position.set(0, 0, 3.5); scene.add(spot);

function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const R = rng(11);
const NAMES = ["Aisha","Rahul","Fathima","Arjun","Sneha","Nikhil","Diya","Kiran","Meera","Adil","Anu","Vivek","Riya","Sanju","Nihal","Gopika",
               "Akash","Hiba","Rohan","Lakshmi","Farhan","Devika","Joel","Nandana","Irfan","Sruthi","Amal","Neha","Basil","Anjali","Varun","Zara"];
const HUES = ["#6FB7A6","#D9A07A","#8AA6D6","#C99AC9","#E0C27A","#7FC3D6","#B5C98A","#D68A8A"];

function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; return t;
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function micOff(g, cx, cy, s, col) {
  g.save(); g.translate(cx, cy); g.scale(s, s); g.strokeStyle = col; g.lineWidth = 2.4; g.lineCap = "round";
  rr(g, -3, -9, 6, 11, 3); g.stroke(); g.beginPath(); g.arc(0, -1, 7, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
  g.beginPath(); g.moveTo(0, 6); g.lineTo(0, 10); g.stroke(); g.beginPath(); g.moveTo(-10, -11); g.lineTo(10, 11); g.stroke(); g.restore();
}
const TW = 1.22, TH = 0.86, GX = 0.12, GY = 0.12, COLS = 4, ROWS = 8;
const tiles = [], ORD = [];
let litMats = [], darkMats = [], onMats = [], yesMats = {};
const YES = [9, 22];                                                  // the two who say "Yes ma'am"
function makeTextures() {
  for (let i = 0; i < 32; i++) {
    const hue = HUES[i % HUES.length], nm = NAMES[i];
    litMats.push(new THREE.MeshStandardMaterial({ map: canvasTex(512, 360, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#22383B"); gr.addColorStop(1, "#142124"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = hue; g.beginPath(); g.arc(w / 2, h * 0.43, 74, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#102426"; g.font = "600 64px SparkSans"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(nm[0], w / 2, h * 0.43 + 2);
      g.fillStyle = "rgba(235,240,236,0.85)"; g.font = "600 30px SparkSans"; g.textAlign = "left"; g.fillText(nm, 22, h - 30);
    }), roughness: 0.55, metalness: 0.05, emissive: new THREE.Color(0xffffff), emissiveIntensity: 0.04 }));
    darkMats.push(new THREE.MeshStandardMaterial({ map: canvasTex(512, 360, (g, w, h) => {
      g.fillStyle = "#0E1314"; g.fillRect(0, 0, w, h);
      g.fillStyle = "rgba(169,189,183,0.55)"; g.font = "600 30px SparkSans"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(nm, 22, h - 30);
    }), roughness: 0.8 }));
    onMats.push(new THREE.MeshStandardMaterial({ map: canvasTex(512, 360, (g, w, h) => {
      g.fillStyle = "#0F2A27"; g.fillRect(0, 0, w, h);
      g.strokeStyle = "#A1E6CD"; g.lineWidth = 10; rr(g, 6, 6, w - 12, h - 12, 26); g.stroke();
      g.strokeStyle = "#A1E6CD"; g.lineWidth = 16; g.lineCap = "round"; g.lineJoin = "round";
      g.beginPath(); g.moveTo(w / 2 - 58, h * 0.45); g.lineTo(w / 2 - 14, h * 0.45 + 42); g.lineTo(w / 2 + 66, h * 0.45 - 46); g.stroke();
      g.fillStyle = "rgba(235,240,236,0.9)"; g.font = "600 30px SparkSans"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(nm, 22, h - 30);
    }), roughness: 0.6, emissive: new THREE.Color(0xA1E6CD), emissiveIntensity: 0.06 }));
  }
  YES.forEach((i) => {
    const hue = HUES[i % HUES.length], nm = NAMES[i];
    yesMats[i] = new THREE.MeshStandardMaterial({ map: canvasTex(512, 360, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#22383B"); gr.addColorStop(1, "#142124"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = hue; g.beginPath(); g.arc(w / 2, h * 0.47, 66, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#102426"; g.font = "600 58px SparkSans"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(nm[0], w / 2, h * 0.47 + 2);
      g.strokeStyle = "#A1E6CD"; g.lineWidth = 12; rr(g, 6, 6, w - 12, h - 12, 26); g.stroke();
      g.fillStyle = "#A1E6CD"; rr(g, w / 2 - 150, 22, 300, 70, 35); g.fill();
      g.fillStyle = "#102426"; g.font = "700 38px SparkSans"; g.fillText("Yes ma'am", w / 2, 58);
      g.fillStyle = "rgba(235,240,236,0.9)"; g.font = "600 30px SparkSans"; g.textAlign = "left"; g.fillText(nm, 22, h - 30);
    }), roughness: 0.55, emissive: new THREE.Color(0xA1E6CD), emissiveIntensity: 0.12 });
  });
}
const edgeMat = new THREE.MeshStandardMaterial({ color: 0x223033, roughness: 0.6, metalness: 0.3 });
const micTex = canvasTex(128, 128, (g, w, h) => { g.fillStyle = "#E5484D"; g.beginPath(); g.arc(64, 64, 58, 0, Math.PI * 2); g.fill(); micOff(g, 64, 66, 3.2, "#fff"); });
const micMat = new THREE.MeshBasicMaterial({ map: micTex, transparent: true });
for (let i = 0; i < 32; i++) ORD.push(i);
for (let i = 31; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [ORD[i], ORD[j]] = [ORD[j], ORD[i]]; }
const RANK = []; ORD.forEach((v, k) => RANK[v] = k);
const DRIFT = [...Array(32)].map(() => ({ z: -1.5 - R() * 5, x: (R() - 0.5) * 2.2, y: (R() - 0.5) * 1.6, rx: (R() - 0.5) * 0.9, ry: (R() - 0.5) * 1.4, rz: (R() - 0.5) * 0.5 }));

function buildTiles() {
  const geo = new THREE.BoxGeometry(TW, TH, 0.05);
  for (let i = 0; i < 32; i++) {
    const c = i % COLS, r = Math.floor(i / COLS);
    const x = (c - (COLS - 1) / 2) * (TW + GX), y = ((ROWS - 1) / 2 - r) * (TH + GY);
    const ang = x * 0.07;                                              // gentle curve of the wall
    const mats = [edgeMat, edgeMat, edgeMat, edgeMat, litMats[i], darkMats[i]];
    const m = new THREE.Mesh(geo, mats);
    const g = new THREE.Group(); g.position.set(x, y, -Math.abs(x) * 0.18); g.rotation.y = -ang; g.add(m); scene.add(g);
    const mic = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.22), micMat); mic.position.set(TW / 2 - 0.2, TH / 2 - 0.2, -0.03); mic.rotation.y = Math.PI; m.add(mic);
    tiles.push({ g, m, mic, base: g.position.clone(), baseRy: g.rotation.y });
  }
}
// dust + spark
const dotTex = canvasTex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
const DN = 360, dustPos = new Float32Array(DN * 3), dustBase = [];
for (let i = 0; i < DN; i++) dustBase.push([(R() - 0.5) * 12, (R() - 0.5) * 18, -6 + R() * 16, R() * 6.28]);
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.06, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0x9fe3cc, opacity: 0.55 }));
scene.add(dust);
const BN = 520, burstPos = new Float32Array(BN * 3), burstDir = [];
for (let i = 0; i < BN; i++) { const th = R() * Math.PI * 2, ph = Math.acos(2 * R() - 1), sp = 2 + R() * 9; burstDir.push([Math.sin(ph) * Math.cos(th) * sp, Math.sin(ph) * Math.sin(th) * sp, Math.cos(ph) * sp * 0.6]); }
const burstGeo = new THREE.BufferGeometry(); burstGeo.setAttribute("position", new THREE.BufferAttribute(burstPos, 3));
const burstMat = new THREE.PointsMaterial({ size: 0.12, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xA1E6CD, opacity: 0 });
const burst = new THREE.Points(burstGeo, burstMat); scene.add(burst);
const glowMat = new THREE.SpriteMaterial({ map: dotTex, color: 0xA1E6CD, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 });
const glow = new THREE.Sprite(glowMat); glow.position.set(0, 0, 2.5); scene.add(glow);
const core = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 16), new THREE.MeshBasicMaterial({ color: 0xF4FFFA, transparent: true, opacity: 0 }));
core.position.copy(glow.position); scene.add(core);

// ---------------------------------------------------------------- time helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sstep = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const eo = (x) => 1 - Math.pow(1 - clamp(x), 3);                 // ease-out cubic
const eio = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const span = (t, a, b) => clamp((t - a) / (b - a));
const back = (x) => { x = clamp(x); const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const KEYS = [
  [0, [1.0, 1.6, 24], [0, 0.3, 0]],
  [P.b2 - 0.1, [0.5, 0.4, 14.2], [0, 0.1, 0]],
  [P.b3, [-0.3, 0.7, 12.2], [0, 0.3, 0]],
  [P.everyone + 0.6, [-0.9, -0.4, 16.8], [0, 0, 0]],
  [P.b4 + 0.2, [0, -0.2, 15.8], [0, 0, 0]],
  [P.mute + 0.4, [0.4, 0.2, 14.6], [0, 0, 0]],
  [P.b5 + 2.2, [0.25, 0.45, 8.0], [0.25, 0.4, 0]],
  [P.b6, [0.6, 0.0, 11.0], [0, 0.1, -1]],
  [P.next + 1.0, [1.8, -0.6, 12.5], [0, 0.2, -2]],
  [P.spark - 0.2, [0, -0.2, 9.5], [0, 0, 0]],
  [P.spark + 1.3, [0, 5.9, 23.5], [0, 4.9, 0]],
  [P.end, [0.3, 6.2, 24.8], [0, 5.15, 0]],
];
function camAt(t) {
  let k = 0; while (k < KEYS.length - 2 && t > KEYS[k + 1][0]) k++;
  const [t0, p0, l0] = KEYS[k], [t1, p1, l1] = KEYS[k + 1], u = eio(span(t, t0, t1));
  const lerp = (a, b) => a.map((v, i) => v + (b[i] - v) * u);
  return [lerp(p0, p1), lerp(l0, l1)];
}

function renderAt(t) {
  const [p, l] = camAt(t);
  const sway = 0.18 * Math.sin(t * 0.7);
  camera.position.set(p[0] + sway, p[1] + 0.1 * Math.sin(t * 0.5), p[2]); camera.lookAt(l[0], l[1], l[2]);
  const dark = sstep(span(t, P.next - 0.1, P.next + 0.8)) * (1 - sstep(span(t, P.spark, P.spark + 0.6)));
  const sparkU = span(t, P.spark, P.spark + 1.6);
  amb.intensity = 0.5 * (1 - 0.85 * dark) * (1 - 0.35 * sstep(span(t, P.rest, P.rest + 1)) * (1 - sstep(span(t, P.next, P.spark))));
  key.intensity = 1.2 * (1 - 0.9 * dark);
  for (let i = 0; i < 32; i++) {
    const T0 = tiles[i], rank = RANK[i], isYes = YES.includes(i);
    // "ബാക്കി മുപ്പതും": the other 30 flip to the dark back (camera off)
    const f1 = isYes ? 0 : eo(span(t, P.rest + rank * 0.025, P.rest + rank * 0.025 + 0.55));
    // spark: flip again onto the mint "answered" face, from the centre outwards
    const c = i % COLS, r = Math.floor(i / COLS);
    const dist = Math.hypot(c - 1.5, (r - 3.5) * 0.7);
    const f2 = eo(span(t, P.spark + 0.25 + dist * 0.09, P.spark + 0.85 + dist * 0.09));
    const mats = T0.m.material;
    if (isYes) {
      mats[4] = f2 > 0.5 ? onMats[i] : (t >= P.yes ? yesMats[i] : litMats[i]);
      T0.m.rotation.y = 2 * Math.PI * f2;
      const yp = t >= P.yes ? Math.exp(-5 * (t - P.yes)) * Math.sin(Math.min(Math.PI, (t - P.yes) * 9)) : 0;
      T0.m.scale.setScalar(1 + 0.22 * yp);
      T0.m.position.z = 0.35 * sstep(span(t, P.yes, P.yes + 0.3)) * (1 - sstep(span(t, P.b5, P.b5 + 1)));
    } else {
      mats[4] = f2 > 0.5 ? onMats[i] : litMats[i];
      T0.m.rotation.y = Math.PI * f1 + Math.PI * f2;
    }
    T0.m.rotation.x = 0.25 * Math.sin(Math.PI * f1) * (i % 2 ? 1 : -1) + 0.25 * Math.sin(Math.PI * f2);
    T0.mic.scale.setScalar(isYes ? 0.001 : Math.max(0.001, back(span(t, P.mute + rank * 0.012, P.mute + rank * 0.012 + 0.35))));
    // the silence: drift apart, then snap back on the spark
    const dU = eio(span(t, P.b5 - 0.2, P.b5 + 2.6)) * (1 - eo(span(t, P.spark - 0.1, P.spark + 0.7)));
    const d = DRIFT[i];
    // "Next topic ->": the wall is pushed out of frame to the left, and swings back in on the spark
    const away = eio(span(t, P.next - 0.1 + rank * 0.01, P.next + 0.9 + rank * 0.01)) * (1 - eo(span(t, P.spark - 0.05 + rank * 0.008, P.spark + 0.75 + rank * 0.008)));
    T0.g.position.set(T0.base.x + d.x * dU - 16 * away, T0.base.y + d.y * dU, T0.base.z + d.z * dU - 2 * away);
    T0.g.rotation.set(d.rx * dU, T0.baseRy + d.ry * dU + 0.6 * away, d.rz * dU);
    // fly-in: tiles stream in from depth during the hook
    const inU = eo(span(t, -1.1 + rank * 0.025, 0.75 + rank * 0.025));
    T0.g.position.z += (1 - inU) * -9; T0.g.position.y += (1 - inU) * (r - 3.5) * 0.6;
  }
  spot.intensity = 10 * Math.exp(-3.5 * Math.max(0, t - P.spark)) * (t > P.spark ? 1 : 0) + 0.8 * sstep(span(t, P.spark + 0.3, P.spark + 1.2));
  // spark core: appears in the dark, swells, bursts on the word
  const pre = sstep(span(t, P.next + 0.6, P.spark));
  const pop = t > P.spark ? Math.exp(-4 * (t - P.spark)) : 0;
  glowMat.opacity = Math.min(1, pre * 0.9 + pop) * (1 - 0.85 * sstep(span(t, P.spark + 0.4, P.spark + 1.4)));
  glow.scale.setScalar(0.6 + pre * 1.4 + pop * 6);
  core.material.opacity = pre * (1 - sstep(span(t, P.spark, P.spark + 0.25)));
  core.scale.setScalar(0.6 + pre * 0.9 + 0.12 * Math.sin(t * 18) * pre);
  burstMat.opacity = t > P.spark ? 0.95 * (1 - sstep(sparkU)) : 0;
  const bu = eo(sparkU);
  for (let i = 0; i < BN; i++) { const b = burstDir[i]; burstPos[i * 3] = b[0] * bu; burstPos[i * 3 + 1] = b[1] * bu; burstPos[i * 3 + 2] = 2.5 + b[2] * bu; }
  burstGeo.attributes.position.needsUpdate = true;
  for (let i = 0; i < DN; i++) { const b = dustBase[i]; dustPos[i * 3] = b[0] + 0.25 * Math.sin(t * 0.3 + b[3]); dustPos[i * 3 + 1] = b[1] + 0.2 * t * 0.15 + 0.2 * Math.cos(t * 0.25 + b[3]); dustPos[i * 3 + 2] = b[2]; }
  dustGeo.attributes.position.needsUpdate = true;
  renderer.render(scene, camera);
}

const ready = (async () => {
  await Promise.all([document.fonts.load('600 40px "SparkSans"'), document.fonts.load('40px "SparkSerif"')]);
  await document.fonts.ready;
  makeTextures(); buildTiles(); renderAt(0);
})();
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.spark3d = ready;
let built = false; ready.then(() => { built = true; });
window.addEventListener("hf-seek", (e) => { const t = e.detail.time; if (built) renderAt(t); else e.detail.waitUntil(ready.then(() => renderAt(t))); });
</script>
</body>
</html>
"""
html = HTML.replace("__DUR__", str(DUR)).replace("__P__", json.dumps(P))
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": f"spark-intro-{LANG}", "entry": "index.html", "width": 1080, "height": 1920, "fps": 30, "duration": DUR}), encoding="utf-8")
print(LANG, "intro", DUR, "s", P)
