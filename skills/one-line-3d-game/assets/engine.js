/* G3 — one-file 3D game engine layer on three.js r128.
   Do not edit per game. A game is a single Game({...}) call in game.js; see references/api.md. */
(function () {
'use strict';
var T = window.THREE;
var HEADLESS = !!window.__G3_HEADLESS__;
var AUTOTEST = !HEADLESS && /autotest/.test(String(location.hash));
var report = window.__g3 = { ready: false, frames: 0, errors: [], warnings: [], done: false, stats: {} };
var DEF = null;
window.Game = function (d) { DEF = d; };

/* ---------- small utils ---------- */
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function lerp(a, b, t) { return a + (b - a) * t; }
function damp(a, b, k, dt) { return lerp(a, b, 1 - Math.exp(-k * dt)); }
function smooth(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
function mulberry(seed) { var a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hashStr(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function col(c) { return (c && c.isColor) ? c : new T.Color(c).convertSRGBToLinear(); }
function v3(a) { return Array.isArray(a) ? new T.Vector3(a[0], a[1], a[2]) : (a && a.isVector3 ? a.clone() : new T.Vector3()); }
function fail(e) { var m = (e && e.stack) ? String(e.stack) : String(e); if (report.errors.length < 20) report.errors.push(m); if (!HEADLESS) { var el = document.getElementById('g3-err'); if (el) { el.style.display = 'block'; el.textContent = 'Game error: ' + (e && e.message ? e.message : m); } if (window.console) console.error(e); } }
function warn(m) { if (report.warnings.indexOf(m) < 0 && report.warnings.length < 30) report.warnings.push(m); }

/* ---------- moods: light, fog, sky, post, tuned as a set ---------- */
/* sky:[top,horizon,bottom] fog:[color,density] hemi:[sky,ground,intensity] sun:[color,intensity,[dir]] bloom:[strength,threshold] */
var MOODS = {
  'neon-night': { sky: ['#04050d', '#1b1036', '#0a0814'], fog: ['#140c26', 0.014], hemi: ['#4a5aa8', '#1c1028', 0.6], sun: ['#8fa0ff', 0.22, [-0.3, 1, 0.2]], exposure: 1.2, bloom: [0.9, 0.95], grade: { tint: [0.98, 0.97, 1.08], sat: 1.22, contrast: 1.1 }, grain: 0.055, vignette: 0.5, aberration: 0.0016, stars: 0.15, shadows: false, accent: '#3df5ff' },
  'moonlit': { sky: ['#030712', '#12213d', '#070b14'], fog: ['#0c1626', 0.011], hemi: ['#5f7fb8', '#10141c', 0.5], sun: ['#b9cdfa', 0.75, [0.4, 0.8, 0.3]], exposure: 1.15, bloom: [0.6, 1.0], grade: { tint: [0.92, 0.98, 1.1], sat: 0.95, contrast: 1.08 }, grain: 0.05, vignette: 0.5, aberration: 0.001, stars: 1, sunDisc: 1, shadows: true, accent: '#bcd4ff' },
  'golden-hour': { sky: ['#2b4f8f', '#ffb469', '#6b4a3a'], fog: ['#e9a56b', 0.006], hemi: ['#ffd7a8', '#4a3526', 0.7], sun: ['#ffbf7a', 2.4, [-0.75, 0.28, 0.35]], exposure: 1.0, bloom: [0.55, 1.1], grade: { tint: [1.06, 1.0, 0.92], sat: 1.12, contrast: 1.06 }, grain: 0.035, vignette: 0.35, aberration: 0.0008, stars: 0, sunDisc: 1, shadows: true, accent: '#ffc46b' },
  'noon': { sky: ['#2f6fd0', '#a9d2f5', '#8fa5b5'], fog: ['#b5d2ea', 0.0035], hemi: ['#cfe6ff', '#6d6a55', 0.85], sun: ['#fff4de', 2.6, [0.35, 1, 0.25]], exposure: 0.95, bloom: [0.3, 1.2], grade: { tint: [1.0, 1.0, 1.0], sat: 1.1, contrast: 1.04 }, grain: 0.02, vignette: 0.22, aberration: 0.0005, stars: 0, sunDisc: 1, shadows: true, accent: '#ffffff' },
  'overcast': { sky: ['#6e7c8a', '#aab4bd', '#7b858e'], fog: ['#9aa6b0', 0.012], hemi: ['#c3ccd6', '#565a5e', 1.0], sun: ['#dfe6ee', 0.7, [0.2, 1, 0.1]], exposure: 0.95, bloom: [0.3, 1.1], grade: { tint: [0.97, 1.0, 1.03], sat: 0.85, contrast: 1.02 }, grain: 0.04, vignette: 0.35, aberration: 0.0006, stars: 0, shadows: true, accent: '#e7eef5' },
  'dawn-fog': { sky: ['#6c7fa8', '#f1c9b8', '#b9a9a8'], fog: ['#d9c2bd', 0.028], hemi: ['#f3d9d2', '#5f5a63', 0.85], sun: ['#ffd2b0', 1.2, [0.8, 0.2, -0.3]], exposure: 1.0, bloom: [0.6, 1.0], grade: { tint: [1.04, 0.99, 0.98], sat: 0.9, contrast: 0.98 }, grain: 0.04, vignette: 0.35, aberration: 0.0008, stars: 0, sunDisc: 1, shadows: true, accent: '#ffe1d0' },
  'storm': { sky: ['#0d1117', '#2b3440', '#161a20'], fog: ['#222a33', 0.02], hemi: ['#6f8196', '#1d2126', 0.6], sun: ['#aebfd6', 0.5, [0.2, 1, 0.4]], exposure: 1.05, bloom: [0.6, 0.95], grade: { tint: [0.93, 0.99, 1.06], sat: 0.8, contrast: 1.12 }, grain: 0.07, vignette: 0.55, aberration: 0.0012, stars: 0, shadows: false, accent: '#cfe3ff' },
  'snow-day': { sky: ['#9fb4cc', '#e6edf5', '#cfd8e2'], fog: ['#dfe7f0', 0.014], hemi: ['#eef4fb', '#8c97a6', 1.0], sun: ['#fff1e0', 1.1, [0.5, 0.6, 0.2]], exposure: 0.95, bloom: [0.45, 1.05], grade: { tint: [0.97, 1.0, 1.05], sat: 0.9, contrast: 1.0 }, grain: 0.03, vignette: 0.3, aberration: 0.0006, stars: 0, sunDisc: 1, shadows: true, accent: '#ffffff' },
  'desert-heat': { sky: ['#3d7fd1', '#f2d9a6', '#c79a62'], fog: ['#e8c890', 0.0045], hemi: ['#ffe9c0', '#8a6238', 0.8], sun: ['#fff0cc', 2.8, [0.3, 0.9, -0.3]], exposure: 0.95, bloom: [0.4, 1.15], grade: { tint: [1.05, 1.0, 0.92], sat: 1.08, contrast: 1.08 }, grain: 0.03, vignette: 0.3, aberration: 0.0006, stars: 0, sunDisc: 1, shadows: true, accent: '#ffd98a' },
  'deep-space': { sky: ['#010103', '#04061a', '#010103'], fog: ['#02030a', 0.0015], hemi: ['#3a4a7a', '#0a0a14', 0.35], sun: ['#ffffff', 1.8, [0.7, 0.4, 0.5]], exposure: 1.1, bloom: [1.0, 0.9], grade: { tint: [0.96, 0.98, 1.08], sat: 1.15, contrast: 1.15 }, grain: 0.05, vignette: 0.55, aberration: 0.0018, stars: 1.6, sunDisc: 1, shadows: false, accent: '#7fd4ff' },
  'underwater': { sky: ['#0a4a6e', '#0c6a86', '#03202e'], fog: ['#0b5673', 0.035], hemi: ['#6fd2e6', '#062230', 0.9], sun: ['#bff3ff', 0.9, [0.1, 1, 0.1]], exposure: 1.05, bloom: [0.7, 0.9], grade: { tint: [0.85, 1.02, 1.1], sat: 1.05, contrast: 1.0 }, grain: 0.04, vignette: 0.5, aberration: 0.002, stars: 0, shadows: false, accent: '#8ff0ff' },
  'toxic': { sky: ['#0b1206', '#3c5a14', '#141a08'], fog: ['#2d4212', 0.02], hemi: ['#a8d94a', '#1a1f0c', 0.55], sun: ['#d8ff8a', 0.5, [0.3, 0.8, 0.2]], exposure: 1.1, bloom: [0.85, 0.9], grade: { tint: [0.98, 1.06, 0.88], sat: 1.1, contrast: 1.12 }, grain: 0.07, vignette: 0.55, aberration: 0.0018, stars: 0, shadows: false, accent: '#c8ff4d' },
  'dream': { sky: ['#8c7be0', '#ffc4e1', '#ffe9c9'], fog: ['#f3c6e3', 0.012], hemi: ['#ffe6f5', '#a58fd0', 1.0], sun: ['#fff0d6', 1.3, [-0.4, 0.6, 0.5]], exposure: 1.0, bloom: [0.8, 0.95], grade: { tint: [1.03, 0.99, 1.04], sat: 1.15, contrast: 0.96 }, grain: 0.025, vignette: 0.28, aberration: 0.001, stars: 0.3, sunDisc: 1, shadows: true, accent: '#ffffff' },
  'horror': { sky: ['#020203', '#0d0a0c', '#040303'], fog: ['#0b090a', 0.045], hemi: ['#4a4650', '#0a0808', 0.35], sun: ['#8a93a8', 0.25, [0.2, 1, 0.3]], exposure: 1.05, bloom: [0.7, 0.9], grade: { tint: [1.02, 0.97, 0.95], sat: 0.6, contrast: 1.2 }, grain: 0.1, vignette: 0.7, aberration: 0.0022, stars: 0.1, shadows: false, accent: '#ff4a3d' }
};

var E = { THREE: T, state: {}, time: 0, dt: 0, clamp: clamp, lerp: lerp, damp: damp, smooth: smooth };
var scene, camera, renderer, mood, sky, hemi, sun, rng;
var colliders = [], updaters = [], zones = [], timers = [], pois = [], lightCount = 0, wetGround = null;
var bounds = null, terrainFn = null, groundY = 0;
var P = { pos: new T.Vector3(), vel: new T.Vector3(), yaw: 0, pitch: 0, onGround: true, mode: 'walk', view: 'first', speedNow: 0, freeze: false, radius: 0.38, height: 1.7, eye: 1.62 };
var phase = 'boot', paused = false, ended = false, cine = null, shakeAmt = 0, fade = 1, fadeTarget = 1;

/* ---------- DOM ---------- */
var CSS = '*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;background:#000;color:#fff;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,"Hiragino Sans","Noto Sans CJK JP","Noto Sans",sans-serif;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;touch-action:none}' +
'#g3-c{position:fixed;inset:0;width:100%;height:100%;display:block}#g3-ui{position:fixed;inset:0;pointer-events:none;--a:#3df5ff}' +
'#g3-ui>div{position:absolute}.g3-bar{position:absolute;left:0;right:0;height:11vh;background:#000;transition:transform .9s cubic-bezier(.2,.7,.2,1)}.g3-bar.t{top:0;transform:translateY(-101%)}.g3-bar.b{bottom:0;transform:translateY(101%)}.g3-cine .g3-bar{transform:none}' +
'#g3-hud{inset:0;transition:opacity .5s;text-shadow:0 1px 4px rgba(0,0,0,.75)}.g3-cine #g3-hud,.g3-cine #g3-touch{opacity:0}' +
'#g3-obj{position:absolute;left:max(18px,env(safe-area-inset-left));top:max(16px,env(safe-area-inset-top));max-width:60vw;font-size:15px;font-weight:600;letter-spacing:.04em;padding-left:11px;border-left:2px solid var(--a)}#g3-obj small{display:block;font-weight:500;font-size:10px;letter-spacing:.22em;text-transform:uppercase;opacity:.65;margin-bottom:3px}' +
'#g3-stats{position:absolute;right:max(18px,env(safe-area-inset-right));top:max(16px,env(safe-area-inset-top));text-align:right;font-variant-numeric:tabular-nums}.g3-stat{margin-bottom:8px}.g3-stat small{display:block;font-size:10px;letter-spacing:.22em;text-transform:uppercase;opacity:.65}.g3-stat b{font-size:20px;font-weight:700}.g3-stat i{display:block;width:120px;height:4px;background:rgba(255,255,255,.2);margin:5px 0 0 auto}.g3-stat i u{display:block;height:100%;background:var(--a)}' +
'#g3-cross{left:50%;top:50%;width:5px;height:5px;margin:-2.5px;border-radius:50%;background:rgba(255,255,255,.75);box-shadow:0 0 0 1px rgba(0,0,0,.35)}' +
'#g3-prompt{left:50%;bottom:22vh;transform:translateX(-50%);padding:8px 14px;font-size:14px;font-weight:600;letter-spacing:.05em;background:rgba(0,0,0,.5);border:1px solid rgba(255,255,255,.25);border-radius:6px;opacity:0;transition:opacity .2s;white-space:nowrap}#g3-prompt kbd{font:inherit;color:#000;background:var(--a);border-radius:3px;padding:1px 6px;margin-right:8px}' +
'#g3-toast{left:50%;top:17vh;transform:translateX(-50%);font-size:17px;font-weight:600;letter-spacing:.06em;text-align:center;opacity:0;transition:opacity .35s;max-width:80vw}' +
'#g3-title{left:6vw;bottom:15vh;opacity:0;transition:opacity 1.2s;text-shadow:0 2px 18px rgba(0,0,0,.8)}#g3-title h1{margin:0;font-size:clamp(26px,5vw,62px);font-weight:800;letter-spacing:.08em;text-transform:uppercase;line-height:1}#g3-title p{margin:10px 0 0;font-size:clamp(11px,1.3vw,15px);letter-spacing:.3em;text-transform:uppercase;opacity:.8}' +
'.g3-panel{inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;background:radial-gradient(ellipse at center,rgba(0,0,0,.35),rgba(0,0,0,.78));pointer-events:auto;transition:opacity .6s}.g3-panel h1{margin:0;font-size:clamp(30px,6.5vw,84px);font-weight:800;letter-spacing:.08em;text-transform:uppercase;line-height:1;text-shadow:0 2px 24px rgba(0,0,0,.8)}.g3-panel p{margin:14px 0 0;font-size:clamp(11px,1.4vw,15px);letter-spacing:.3em;text-transform:uppercase;opacity:.85}' +
'.g3-btn{margin-top:30px;padding:13px 30px;font:inherit;font-size:14px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:#000;background:var(--a);border:0;border-radius:4px;cursor:pointer}.g3-keys{margin-top:26px;display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:center;max-width:860px;font-size:12px;letter-spacing:.06em;opacity:.85}.g3-keys kbd{font:inherit;font-weight:700;border:1px solid rgba(255,255,255,.4);border-radius:3px;padding:1px 6px;margin-right:6px}' +
'#g3-end,#g3-pause{display:none}#g3-touch{inset:0;display:none;transition:opacity .4s}#g3-stick{position:absolute;width:120px;height:120px;margin:-60px;border-radius:50%;border:2px solid rgba(255,255,255,.3);background:rgba(255,255,255,.06);display:none}#g3-stick i{position:absolute;left:50%;top:50%;width:52px;height:52px;margin:-26px;border-radius:50%;background:rgba(255,255,255,.4)}' +
'#g3-btns{position:absolute;right:max(20px,env(safe-area-inset-right));bottom:max(26px,env(safe-area-inset-bottom));display:flex;flex-direction:column-reverse;gap:14px;pointer-events:auto}.g3-tb{width:66px;height:66px;border-radius:50%;border:2px solid rgba(255,255,255,.45);background:rgba(0,0,0,.3);color:#fff;font:inherit;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}.g3-tb.on{background:var(--a);color:#000}' +
'#g3-flash{inset:0;opacity:0;background:#fff}#g3-err{display:none;left:12px;right:12px;bottom:12px;padding:10px 12px;font:12px ui-monospace,Menlo,monospace;background:rgba(120,0,0,.85);border-radius:6px;white-space:pre-wrap;pointer-events:auto;-webkit-user-select:text;user-select:text}';
var ui = {};
function $(id) { return document.getElementById(id); }
function buildDom() {
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  var c = document.createElement('canvas'); c.id = 'g3-c'; document.body.appendChild(c);
  var u = document.createElement('div'); u.id = 'g3-ui';
  u.innerHTML = '<div class="g3-bar t"></div><div class="g3-bar b"></div><div id="g3-hud"><div id="g3-obj" style="display:none"></div><div id="g3-stats"></div><div id="g3-cross"></div><div id="g3-prompt"></div><div id="g3-toast"></div></div><div id="g3-title"><h1></h1><p></p></div><div id="g3-touch"><div id="g3-stick"><i></i></div><div id="g3-btns"></div></div><div id="g3-flash"></div><div id="g3-start" class="g3-panel"><h1></h1><p></p><div class="g3-keys"></div><button class="g3-btn"></button></div><div id="g3-pause" class="g3-panel"><p>Paused</p><button class="g3-btn">Resume</button></div><div id="g3-end" class="g3-panel"><h1></h1><p></p><button class="g3-btn">Play again</button></div><div id="g3-err"></div>';
  document.body.appendChild(u);
  ui.root = u; ui.canvas = c;
  ['hud', 'obj', 'stats', 'cross', 'prompt', 'toast', 'title', 'touch', 'stick', 'btns', 'flash', 'start', 'pause', 'end'].forEach(function (k) { ui[k] = $('g3-' + k); });
  return c;
}
function esc(s) { return String(s).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }

/* ---------- HUD ---------- */
var statEls = {}, toastT = 0;
E.hud = {
  objective: function (text, label) { if (HEADLESS) return; ui.obj.style.display = text ? 'block' : 'none'; ui.obj.innerHTML = '<small>' + esc(label || 'Objective') + '</small>' + esc(text || ''); },
  stat: function (id, label, value, frac) { if (HEADLESS) return; var el = statEls[id]; if (!el) { el = statEls[id] = document.createElement('div'); el.className = 'g3-stat'; ui.stats.appendChild(el); } el.innerHTML = '<small>' + esc(label) + '</small><b>' + esc(value == null ? '' : value) + '</b>' + (frac == null ? '' : '<i><u style="width:' + (clamp(frac, 0, 1) * 100).toFixed(1) + '%"></u></i>'); },
  removeStat: function (id) { if (statEls[id]) { statEls[id].remove(); delete statEls[id]; } },
  toast: function (text, secs) { if (HEADLESS) return; ui.toast.textContent = text; ui.toast.style.opacity = 1; toastT = E.time + (secs || 2.6); },
  prompt: function (text, key) { if (HEADLESS) return; if (!text) { ui.prompt.style.opacity = 0; return; } ui.prompt.innerHTML = (touchMode ? '' : '<kbd>' + esc(key || 'E') + '</kbd>') + esc(text); ui.prompt.style.opacity = 1; },
  crosshair: function (on) { if (!HEADLESS) ui.cross.style.display = on ? 'block' : 'none'; }
};
E.flash = function (color, strength) { if (HEADLESS) return; ui.flash.style.transition = 'none'; ui.flash.style.background = color || '#fff'; ui.flash.style.opacity = strength == null ? 0.6 : strength; void ui.flash.offsetWidth; ui.flash.style.transition = 'opacity .6s'; ui.flash.style.opacity = 0; };
E.shake = function (a) { shakeAmt = Math.max(shakeAmt, a == null ? 0.3 : a); };
function endGame(won, text, sub) {
  if (ended) return; ended = true; report.stats.ended = won ? 'win' : 'lose'; P.freeze = true;
  if (HEADLESS) return;
  A.sfx(won ? 'win' : 'lose');
  ui.end.querySelector('h1').textContent = text || (won ? 'You made it' : 'Game over');
  ui.end.querySelector('p').textContent = sub || '';
  setTimeout(function () { ui.end.style.display = 'flex'; if (document.exitPointerLock) document.exitPointerLock(); }, 900);
}
E.win = function (text, sub) { endGame(true, text, sub); };
E.lose = function (text, sub) { endGame(false, text, sub); };

/* ---------- input ---------- */
var keys = {}, prevDown = {}, nowDown = {}, touchMode = false, locked = false, dragging = false;
var I = E.input = { move: { x: 0, y: 0 }, look: { x: 0, y: 0 }, jump: false, sprint: false, action: false, fire: false, turn: 0,
  key: function (code) { return !!keys[code]; },
  pressed: function (name) { return !!nowDown[name] && !prevDown[name]; } };
var lookAcc = { x: 0, y: 0 }, stick = { id: null, ox: 0, oy: 0, x: 0, y: 0 }, lookTouch = { id: null, x: 0, y: 0 }, tbtn = {}, mouseFire = false;
var BOT = AUTOTEST || HEADLESS;
function pollInput() {
  var k = keys, mx = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0), my = ((k.KeyW || k.ArrowUp) ? 1 : 0) - ((k.KeyS || k.ArrowDown) ? 1 : 0);
  if (stick.id !== null) { mx = stick.x; my = -stick.y; }
  var l = Math.hypot(mx, my); if (l > 1) { mx /= l; my /= l; }
  I.move.x = mx; I.move.y = my;
  I.turn = (k.ArrowRight ? 1 : 0) - (k.ArrowLeft ? 1 : 0);
  I.look.x = lookAcc.x; I.look.y = lookAcc.y; lookAcc.x = lookAcc.y = 0;
  prevDown = nowDown;
  nowDown = { jump: !!(k.Space || tbtn.jump), sprint: !!(k.ShiftLeft || k.ShiftRight || tbtn.sprint || (stick.id !== null && Math.hypot(stick.x, stick.y) > 0.92)), action: !!(k.KeyE || k.KeyF || k.Enter || tbtn.action), fire: !!(mouseFire || tbtn.fire) };
  if (BOT) { var t = E.time; I.move.x = Math.sin(t * 0.7) * 0.3; I.move.y = 1; I.look.x = Math.sin(t * 0.9) * 6; nowDown.jump = (t % 2.5) < 0.1; nowDown.action = (t % 1.3) < 0.1; nowDown.fire = (t % 0.9) < 0.1; nowDown.sprint = (t % 6) > 4; }
  I.jump = nowDown.jump; I.sprint = nowDown.sprint; I.action = nowDown.action; I.fire = nowDown.fire;
}
function setTouchButtons() {
  var list = DEF.touchButtons || ({ walk: ['jump', 'action'], drive: ['action'], fly: ['jump', 'sprint', 'action'] }[P.mode]);
  var labels = Object.assign({ jump: 'Jump', action: 'Use', fire: 'Fire', sprint: 'Boost' }, DEF.touchLabels || {});
  ui.btns.innerHTML = '';
  list.forEach(function (id) {
    var b = document.createElement('button'); b.className = 'g3-tb'; b.textContent = labels[id] || id;
    b.addEventListener('touchstart', function (e) { e.preventDefault(); e.stopPropagation(); tbtn[id] = true; b.classList.add('on'); }, { passive: false });
    b.addEventListener('touchend', function (e) { e.preventDefault(); e.stopPropagation(); tbtn[id] = false; b.classList.remove('on'); }, { passive: false });
    b.addEventListener('touchcancel', function () { tbtn[id] = false; b.classList.remove('on'); });
    ui.btns.appendChild(b);
  });
}
function enableTouch() { if (touchMode) return; touchMode = true; ui.touch.style.display = 'block'; ui.cross.style.display = 'none'; setTouchButtons(); }
function bindInput(canvas) {
  window.addEventListener('keydown', function (e) {
    if (e.code === 'Tab') e.preventDefault();
    if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].indexOf(e.code) >= 0) e.preventDefault();
    if (e.repeat) return; keys[e.code] = true;
    if (phase === 'intro' && introT > 0.6) introSkip = true;
    if (e.code === 'KeyC' && (phase === 'play' || phase === 'cine')) toggleCine();
    if (e.code === 'KeyM') A.mute(!A.muted);
    if (e.code === 'KeyR' && ended) location.reload();
    if (e.code === 'Escape' && phase === 'cine') toggleCine();
    if (e.code === 'KeyP' && phase === 'play' && !ended) setPaused(!paused);
  });
  window.addEventListener('keyup', function (e) { keys[e.code] = false; });
  window.addEventListener('blur', function () { keys = {}; mouseFire = false; });
  canvas.addEventListener('mousedown', function (e) {
    if (phase === 'intro' && introT > 0.6) introSkip = true;
    if (phase !== 'play' || ended) return;
    if (!locked && !touchMode && canvas.requestPointerLock) { try { var p = canvas.requestPointerLock(); if (p && p.catch) p.catch(function () { }); } catch (err) { } }
    dragging = true; if (e.button === 0) mouseFire = true;
  });
  window.addEventListener('mouseup', function () { dragging = false; mouseFire = false; });
  window.addEventListener('mousemove', function (e) { if (locked || dragging) { lookAcc.x += e.movementX || 0; lookAcc.y += e.movementY || 0; } });
  document.addEventListener('pointerlockchange', function () { var was = locked; locked = document.pointerLockElement === canvas; if (was && !locked && phase === 'play' && !ended) setPaused(true); });
  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  var el = document.body;
  el.addEventListener('touchstart', function (e) {
    enableTouch();
    if (phase === 'intro' && introT > 0.6) introSkip = true;
    if (phase !== 'play') return;
    for (var i = 0; i < e.changedTouches.length; i++) {
      var t = e.changedTouches[i];
      if (t.clientX < window.innerWidth * 0.45 && stick.id === null) { stick.id = t.identifier; stick.ox = t.clientX; stick.oy = t.clientY; stick.x = stick.y = 0; ui.stick.style.display = 'block'; ui.stick.style.left = t.clientX + 'px'; ui.stick.style.top = t.clientY + 'px'; ui.stick.firstChild.style.transform = ''; }
      else if (lookTouch.id === null) { lookTouch.id = t.identifier; lookTouch.x = t.clientX; lookTouch.y = t.clientY; }
    }
    e.preventDefault();
  }, { passive: false });
  el.addEventListener('touchmove', function (e) {
    for (var i = 0; i < e.changedTouches.length; i++) {
      var t = e.changedTouches[i];
      if (t.identifier === stick.id) { var dx = (t.clientX - stick.ox) / 50, dy = (t.clientY - stick.oy) / 50, l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } stick.x = dx; stick.y = dy; ui.stick.firstChild.style.transform = 'translate(' + dx * 34 + 'px,' + dy * 34 + 'px)'; }
      else if (t.identifier === lookTouch.id) { lookAcc.x += (t.clientX - lookTouch.x) * 2.2; lookAcc.y += (t.clientY - lookTouch.y) * 2.2; lookTouch.x = t.clientX; lookTouch.y = t.clientY; }
    }
    e.preventDefault();
  }, { passive: false });
  function tend(e) { for (var i = 0; i < e.changedTouches.length; i++) { var t = e.changedTouches[i]; if (t.identifier === stick.id) { stick.id = null; stick.x = stick.y = 0; ui.stick.style.display = 'none'; } if (t.identifier === lookTouch.id) lookTouch.id = null; } }
  el.addEventListener('touchend', tend); el.addEventListener('touchcancel', tend);
}
function setPaused(p) { paused = p; ui.pause.style.display = p ? 'flex' : 'none'; if (A.ctx) { if (p) A.ctx.suspend(); else A.ctx.resume(); } }

/* ---------- audio: everything synthesised, no files ---------- */
var A = E.audio = { ctx: null, muted: false, pending: [], intensity: 1, loops: [] };
function audioInit() {
  var C = window.AudioContext || window.webkitAudioContext; if (A.ctx || !C || HEADLESS) return;
  var c; try { c = A.ctx = new C(); } catch (e) { return; }
  A.master = c.createGain(); A.master.gain.value = A.muted ? 0 : 0.9;
  var comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 5; A.master.connect(comp); comp.connect(c.destination);
  var len = Math.floor(c.sampleRate * 2.8), ir = c.createBuffer(2, len, c.sampleRate);
  for (var ch = 0; ch < 2; ch++) { var d = ir.getChannelData(ch); for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.8); }
  A.rev = c.createConvolver(); A.rev.buffer = ir; var rg = c.createGain(); rg.gain.value = 0.55; A.rev.connect(rg); rg.connect(A.master);
  function bus(v, send) { var g = c.createGain(); g.gain.value = v; g.connect(A.master); if (send) { var s = c.createGain(); s.gain.value = send; g.connect(s); s.connect(A.rev); } return g; }
  A.musicBus = bus(0.42, 0.4); A.ambBus = bus(0.55, 0.1); A.sfxBus = bus(0.8, 0.18);
  var wl = c.sampleRate * 2; A.white = c.createBuffer(1, wl, c.sampleRate); var w = A.white.getChannelData(0); for (i = 0; i < wl; i++) w[i] = Math.random() * 2 - 1;
  var bl = c.sampleRate * 4; A.brown = c.createBuffer(1, bl, c.sampleRate); var b = A.brown.getChannelData(0), last = 0; for (i = 0; i < bl; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; b[i] = last * 3.5; }
  var q = A.pending; A.pending = []; q.forEach(function (f) { try { f(); } catch (e) { fail(e); } });
}
function whenAudio(f) { if (HEADLESS) return; if (A.ctx) f(); else A.pending.push(f); }
A.mute = function (m) { A.muted = m; if (A.master) A.master.gain.value = m ? 0 : 0.9; };
/* tone({freq,to,type,dur,vol,attack,filter,rev,when,bus}) */
A.tone = function (o) { if (!A.ctx) return; var c = A.ctx, t = o.when || c.currentTime, dur = o.dur || 0.2, osc = c.createOscillator(); osc.type = o.type || 'sine'; osc.frequency.setValueAtTime(Math.max(1, o.freq || 440), t); if (o.to) osc.frequency.exponentialRampToValueAtTime(Math.max(1, o.to), t + dur); if (o.detune) osc.detune.value = o.detune;
  var g = c.createGain(), v = o.vol == null ? 0.25 : o.vol; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + (o.attack || 0.005)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  var n = osc; if (o.filter) { var f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.filter; osc.connect(f); n = f; } n.connect(g); g.connect(o.bus || A.sfxBus);
  if (o.rev) { var s = c.createGain(); s.gain.value = o.rev; g.connect(s); s.connect(A.rev); } osc.start(t); osc.stop(t + dur + 0.05); };
/* noise({dur,vol,type,freq,to,q,brown,attack,when,bus}) */
A.noise = function (o) { if (!A.ctx) return; var c = A.ctx, t = o.when || c.currentTime, dur = o.dur || 0.2, src = c.createBufferSource(); src.buffer = o.brown ? A.brown : A.white; src.loop = true;
  var f = c.createBiquadFilter(); f.type = o.type || 'lowpass'; f.frequency.setValueAtTime(o.freq || 1200, t); if (o.to) f.frequency.exponentialRampToValueAtTime(Math.max(20, o.to), t + dur); f.Q.value = o.q || 0.8;
  var g = c.createGain(), v = o.vol == null ? 0.25 : o.vol; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + (o.attack || 0.004)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  src.connect(f); f.connect(g); g.connect(o.bus || A.sfxBus); src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.05); };
var SFX = {
  pickup: function (v, p) { A.tone({ freq: 880 * p, dur: 0.12, vol: 0.2 * v, type: 'triangle' }); A.tone({ freq: 1320 * p, dur: 0.3, vol: 0.2 * v, type: 'triangle', when: A.ctx.currentTime + 0.08, rev: 0.4 }); },
  jump: function (v, p) { A.tone({ freq: 220 * p, to: 520 * p, dur: 0.16, vol: 0.14 * v, type: 'sine' }); },
  land: function (v) { A.noise({ dur: 0.12, vol: 0.2 * v, freq: 300, to: 80 }); },
  step: function (v, p) { A.noise({ dur: 0.07, vol: 0.09 * v, freq: 500 * p, to: 150, brown: true }); A.noise({ dur: 0.03, vol: 0.03 * v, type: 'highpass', freq: 2500 }); },
  hit: function (v, p) { A.noise({ dur: 0.18, vol: 0.4 * v, freq: 900 * p, to: 120 }); A.tone({ freq: 140 * p, to: 50, dur: 0.2, vol: 0.35 * v }); },
  explosion: function (v) { A.noise({ dur: 1.3, vol: 0.7 * v, freq: 1800, to: 60, brown: true }); A.noise({ dur: 0.4, vol: 0.4 * v, freq: 4000, to: 300 }); A.tone({ freq: 90, to: 28, dur: 0.9, vol: 0.6 * v }); },
  laser: function (v, p) { A.tone({ freq: 1500 * p, to: 180 * p, dur: 0.2, vol: 0.16 * v, type: 'sawtooth', filter: 5000 }); },
  whoosh: function (v) { A.noise({ dur: 0.5, vol: 0.22 * v, type: 'bandpass', freq: 300, to: 2400, q: 1.5, attack: 0.2 }); },
  ui: function (v, p) { A.tone({ freq: 660 * p, dur: 0.07, vol: 0.14 * v, type: 'square', filter: 3000 }); },
  alarm: function (v) { for (var i = 0; i < 3; i++) A.tone({ freq: 740, to: 560, dur: 0.22, vol: 0.14 * v, type: 'square', filter: 2500, when: A.ctx.currentTime + i * 0.28 }); },
  door: function (v) { A.noise({ dur: 0.5, vol: 0.2 * v, type: 'bandpass', freq: 220, to: 420, q: 3 }); A.tone({ freq: 70, dur: 0.3, vol: 0.2 * v, when: A.ctx.currentTime + 0.45 }); },
  splash: function (v) { A.noise({ dur: 0.5, vol: 0.3 * v, type: 'bandpass', freq: 1800, to: 500, q: 0.7 }); },
  coin: function (v, p) { A.tone({ freq: 1568 * p, dur: 0.08, vol: 0.14 * v, type: 'square', filter: 6000 }); A.tone({ freq: 2093 * p, dur: 0.35, vol: 0.14 * v, type: 'square', filter: 6000, when: A.ctx.currentTime + 0.07 }); },
  power: function (v) { A.tone({ freq: 220, to: 1760, dur: 0.6, vol: 0.18 * v, type: 'sawtooth', filter: 2600, rev: 0.4 }); },
  hurt: function (v) { A.tone({ freq: 300, to: 90, dur: 0.3, vol: 0.3 * v, type: 'sawtooth', filter: 1200 }); },
  win: function (v) { [523, 659, 784, 1047].forEach(function (f, i) { A.tone({ freq: f, dur: 0.5, vol: 0.2 * v, type: 'triangle', when: A.ctx.currentTime + i * 0.13, rev: 0.5 }); }); },
  lose: function (v) { [392, 330, 262, 196].forEach(function (f, i) { A.tone({ freq: f, dur: 0.6, vol: 0.2 * v, type: 'sawtooth', filter: 1200, when: A.ctx.currentTime + i * 0.2, rev: 0.5 }); }); }
};
A.sfx = function (name, o) { if (!A.ctx || A.ctx.state !== 'running') return; o = o || {}; var f = SFX[name]; if (f) f(o.vol == null ? 1 : o.vol, o.pitch || 1); };
function loopNoise(o) { var c = A.ctx, src = c.createBufferSource(); src.buffer = o.brown ? A.brown : A.white; src.loop = true; var f = c.createBiquadFilter(); f.type = o.type || 'lowpass'; f.frequency.value = o.freq; f.Q.value = o.q || 0.7; var g = c.createGain(); g.gain.value = 0; g.gain.linearRampToValueAtTime(o.vol, c.currentTime + 2.5); src.connect(f); f.connect(g); g.connect(A.ambBus); src.start(0, Math.random() * 1.5);
  if (o.lfo) { var l = c.createOscillator(), lg = c.createGain(); l.frequency.value = o.lfo; lg.gain.value = o.lfoDepth == null ? o.vol * 0.6 : o.lfoDepth; l.connect(lg); lg.connect(o.lfoFreq ? f.frequency : g.gain); l.start(); }
  return { g: g, f: f }; }
function loopEvents(minS, maxS, fn) { var alive = true; (function next() { setTimeout(function () { if (!alive) return; if (A.ctx.state === 'running' && !paused) { try { fn(); } catch (e) { } } next(); }, (minS + Math.random() * (maxS - minS)) * 1000); })(); return function () { alive = false; }; }
var AMB = {
  rain: function (v) { loopNoise({ type: 'highpass', freq: 1400, vol: 0.16 * v }); loopNoise({ freq: 500, vol: 0.22 * v, brown: true }); loopEvents(0.08, 0.5, function () { A.tone({ freq: 1400 + Math.random() * 2600, to: 700, dur: 0.05, vol: 0.02 * v, bus: A.ambBus }); }); },
  wind: function (v) { loopNoise({ type: 'bandpass', freq: 420, q: 0.9, vol: 0.5 * v, brown: true, lfo: 0.09, lfoDepth: 0.3 * v }); loopNoise({ type: 'bandpass', freq: 900, q: 2, vol: 0.05 * v, lfo: 0.13, lfoFreq: 1, lfoDepth: 400 }); },
  city: function (v) { loopNoise({ freq: 170, vol: 0.75 * v, brown: true, lfo: 0.05, lfoDepth: 0.2 * v }); loopEvents(5, 14, function () { var f = 300 + Math.random() * 160; A.tone({ freq: f, dur: 0.6, vol: 0.025 * v, type: 'sawtooth', filter: 900, bus: A.ambBus, rev: 0.8 }); A.tone({ freq: f * 1.26, dur: 0.6, vol: 0.02 * v, type: 'sawtooth', filter: 900, bus: A.ambBus, rev: 0.8 }); }); },
  forest: function (v) { loopNoise({ type: 'bandpass', freq: 700, q: 0.6, vol: 0.12 * v, brown: true, lfo: 0.07, lfoDepth: 0.06 * v }); loopEvents(0.8, 4, function () { var f = 2200 + Math.random() * 2200, n = 2 + Math.floor(Math.random() * 4); for (var i = 0; i < n; i++) A.tone({ freq: f, to: f * (0.8 + Math.random() * 0.5), dur: 0.09, vol: 0.03 * v, bus: A.ambBus, rev: 0.5, when: A.ctx.currentTime + i * 0.13 }); }); },
  ocean: function (v) { loopNoise({ freq: 600, vol: 0.4 * v, lfo: 0.11, lfoDepth: 0.28 * v }); loopNoise({ freq: 200, vol: 0.5 * v, brown: true }); },
  space: function (v) { [55, 55.4, 82.6].forEach(function (f) { var c = A.ctx, o = c.createOscillator(), g = c.createGain(); o.frequency.value = f; g.gain.value = 0.07 * v; o.connect(g); g.connect(A.ambBus); o.start(); }); loopNoise({ type: 'bandpass', freq: 300, q: 3, vol: 0.2 * v, brown: true, lfo: 0.04, lfoFreq: 1, lfoDepth: 200 }); },
  cave: function (v) { loopNoise({ freq: 140, vol: 0.5 * v, brown: true }); loopEvents(0.6, 3.5, function () { A.tone({ freq: 900 + Math.random() * 900, to: 500, dur: 0.09, vol: 0.05 * v, bus: A.ambBus, rev: 1.2 }); }); },
  crowd: function (v) { loopNoise({ type: 'bandpass', freq: 520, q: 0.8, vol: 0.5 * v, brown: true, lfo: 0.3, lfoDepth: 0.12 * v }); loopNoise({ type: 'bandpass', freq: 1300, q: 1.2, vol: 0.03 * v, lfo: 0.21, lfoDepth: 0.02 * v }); },
  fire: function (v) { loopNoise({ freq: 380, vol: 0.4 * v, brown: true, lfo: 0.6, lfoDepth: 0.12 * v }); loopEvents(0.04, 0.3, function () { A.noise({ dur: 0.02, vol: 0.06 * v, type: 'highpass', freq: 2500, bus: A.ambBus }); }); },
  night: function (v) { loopNoise({ freq: 240, vol: 0.15 * v, brown: true }); loopEvents(0.5, 1.6, function () { for (var i = 0; i < 5; i++) A.tone({ freq: 4300, dur: 0.03, vol: 0.012 * v, bus: A.ambBus, when: A.ctx.currentTime + i * 0.055 }); }); },
  machine: function (v) { var c = A.ctx, o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); o.type = 'sawtooth'; o.frequency.value = 50; f.type = 'lowpass'; f.frequency.value = 220; g.gain.value = 0.08 * v; o.connect(f); f.connect(g); g.connect(A.ambBus); o.start(); loopNoise({ type: 'bandpass', freq: 2200, q: 4, vol: 0.012 * v }); },
  underwater: function (v) { loopNoise({ freq: 260, vol: 0.6 * v, brown: true, lfo: 0.15, lfoFreq: 1, lfoDepth: 120 }); loopEvents(0.4, 2.5, function () { A.tone({ freq: 300 + Math.random() * 500, to: 900 + Math.random() * 600, dur: 0.12, vol: 0.03 * v, bus: A.ambBus, rev: 0.6 }); }); }
};
A.ambience = function (kind, vol) { whenAudio(function () { var f = AMB[kind]; if (f) f(vol == null ? 1 : vol); }); };
var SCALES = { minor: [0, 2, 3, 5, 7, 8, 10], major: [0, 2, 4, 5, 7, 9, 11], dorian: [0, 2, 3, 5, 7, 9, 10], phrygian: [0, 1, 3, 5, 7, 8, 10], lydian: [0, 2, 4, 6, 7, 9, 11], penta: [0, 3, 5, 7, 10], japanese: [0, 1, 5, 7, 8], arabic: [0, 1, 4, 5, 7, 8, 11], whole: [0, 2, 4, 6, 8, 10] };
var MUSIC = {
  synthwave: { bpm: 100, root: 45, scale: 'minor', prog: [0, 5, 2, 6], pad: 0.05, padType: 'sawtooth', padCut: 900, bass: 'x.x.x.x.x.x.x.x.', bassType: 'sawtooth', arp: 'x.xx.xx.x.xx.xx.', arpType: 'square', kick: 'x...x...x...x...', snare: '....x.......x...', hat: '..x...x...x...x.', lead: 0.12 },
  ambient: { bpm: 60, root: 50, scale: 'dorian', prog: [0, 3, 4, 3], pad: 0.07, padType: 'sine', padCut: 1400, lead: 0.3, leadType: 'sine' },
  tense: { bpm: 122, root: 40, scale: 'phrygian', prog: [0, 0, 1, 0], pad: 0.04, padType: 'sawtooth', padCut: 500, bass: 'xxxxxxxxxxxxxxxx', bassType: 'sawtooth', kick: 'x.......x..x....', hat: 'x.x.x.x.x.x.x.x.', lead: 0.05 },
  playful: { bpm: 126, root: 48, scale: 'major', prog: [0, 3, 4, 0], pad: 0.03, padType: 'triangle', padCut: 1800, bass: 'x..x..x.x..x..x.', bassType: 'triangle', arp: 'x.x.x.x.x.x.x.x.', arpType: 'triangle', kick: 'x...x...x...x...', snare: '....x.......x...', hat: 'x.x.x.x.x.x.x.x.', lead: 0.18, leadType: 'triangle' },
  epic: { bpm: 90, root: 38, scale: 'minor', prog: [0, 5, 3, 4], pad: 0.07, padType: 'sawtooth', padCut: 1200, bass: 'x.......x.......', bassType: 'sawtooth', kick: 'x.....x.x.....xx', snare: '....x.......x...', lead: 0.2, leadType: 'sawtooth' },
  lofi: { bpm: 78, root: 41, scale: 'major', prog: [0, 5, 1, 4], pad: 0.06, padType: 'triangle', padCut: 1100, bass: 'x.....x...x.....', bassType: 'sine', kick: 'x.....x...x.....', snare: '....x.......x...', hat: 'x.xxx.xxx.xxx.xx', swing: 0.14, lead: 0.12, leadType: 'sine' },
  eastern: { bpm: 84, root: 50, scale: 'japanese', prog: [0, 0, 3, 0], pad: 0.035, padType: 'sine', padCut: 900, bass: 'x...............', bassType: 'sine', lead: 0.42, leadType: 'pluck' },
  chiptune: { bpm: 140, root: 48, scale: 'major', prog: [0, 4, 5, 3], bass: 'x.x.x.x.x.x.x.x.', bassType: 'square', arp: 'xxxxxxxxxxxxxxxx', arpType: 'square', kick: 'x...x...x...x...', hat: '..x...x...x...x.', lead: 0.25, leadType: 'square' },
  drone: { bpm: 50, root: 36, scale: 'phrygian', prog: [0, 0, 1, 0], pad: 0.09, padType: 'sawtooth', padCut: 320, lead: 0.08, leadType: 'sine' },
  desert: { bpm: 96, root: 45, scale: 'arabic', prog: [0, 0, 1, 0], pad: 0.035, padType: 'sawtooth', padCut: 700, bass: 'x..x..x.x..x..x.', bassType: 'triangle', kick: 'x..x..x.x..x..x.', hat: '..x..x....x..x..', lead: 0.3, leadType: 'pluck' }
};
A.music = function (style, opts) { whenAudio(function () {
  if (A.musicTimer) { clearInterval(A.musicTimer); A.musicTimer = null; } if (!style || style === 'none') return;
  var S = Object.assign({}, typeof style === 'string' ? (MUSIC[style] || MUSIC.ambient) : style, opts || {}), c = A.ctx, sc = SCALES[S.scale] || SCALES.minor, L = sc.length;
  var step = 60 / S.bpm / 4, n = 0, next = c.currentTime + 0.15, r = mulberry(7), lastLead = 0, arpSeq = [0, 2, 4, 7, 4, 2, 4, 7];
  function hz(deg, oct) { var m = S.root + 12 * oct + sc[((deg % L) + L) % L] + 12 * Math.floor(deg / L); return 440 * Math.pow(2, (m - 69) / 12); }
  function on(p, s) { return p && p.charAt(s % p.length) === 'x'; }
  function sched(s, bar, t) {
    var ch = S.prog[bar % S.prog.length], k = A.intensity, b = A.musicBus;
    if (S.pad && s === 0) [0, 2, 4].forEach(function (d, i) { A.tone({ freq: hz(ch + d, 1), dur: step * 16.5, vol: S.pad, type: S.padType, filter: S.padCut, attack: step * 3, when: t, bus: b, detune: (i - 1) * 7 }); });
    if (on(S.bass, s)) A.tone({ freq: hz(ch, -1), dur: step * 1.7, vol: 0.2, type: S.bassType || 'sawtooth', filter: 420, when: t, bus: b });
    if (on(S.arp, s)) A.tone({ freq: hz(ch + arpSeq[s % 8], 2), dur: step * 1.4, vol: 0.045 * k, type: S.arpType || 'square', filter: 2600, when: t, bus: b });
    if (on(S.kick, s)) A.tone({ freq: 130, to: 38, dur: 0.24, vol: 0.5 * k, when: t, bus: b });
    if (on(S.snare, s)) { A.noise({ dur: 0.16, vol: 0.2 * k, type: 'bandpass', freq: 1900, when: t, bus: b }); A.tone({ freq: 190, to: 120, dur: 0.1, vol: 0.12 * k, when: t, bus: b }); }
    if (on(S.hat, s)) A.noise({ dur: 0.035, vol: 0.05 * k, type: 'highpass', freq: 7500, when: t, bus: b });
    if (S.lead && s % 2 === 0 && r() < S.lead) { lastLead = clamp(lastLead + Math.floor(r() * 5) - 2, -2, 7); var f = hz(ch + lastLead, 2);
      if (S.leadType === 'pluck') { A.tone({ freq: f, dur: 0.9, vol: 0.11, type: 'triangle', filter: 2400, when: t, bus: b, rev: 0.5 }); A.noise({ dur: 0.02, vol: 0.05, type: 'highpass', freq: 3000, when: t, bus: b }); }
      else A.tone({ freq: f, dur: step * (2 + Math.floor(r() * 5)), vol: 0.07, type: S.leadType || 'triangle', filter: 2200, attack: 0.03, when: t, bus: b, rev: 0.6 }); }
  }
  A.musicTimer = setInterval(function () { if (c.state !== 'running') return; if (next < c.currentTime - 0.5) next = c.currentTime + 0.1; while (next < c.currentTime + 0.3) { var s = n % 16; sched(s, Math.floor(n / 16), next); n++; next += step * (S.swing ? (n % 2 ? 1 + S.swing : 1 - S.swing) : 1); } }, 70);
}); };
A.engine = function (frac, vol) { if (!A.ctx) return; if (!A.eng) { var c = A.ctx, o = c.createOscillator(), o2 = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); o.type = 'sawtooth'; o2.type = 'square'; f.type = 'lowpass'; g.gain.value = 0; o.connect(f); o2.connect(f); f.connect(g); g.connect(A.sfxBus); o.start(); o2.start(); A.eng = { o: o, o2: o2, f: f, g: g }; }
  var e = A.eng, t = A.ctx.currentTime; frac = clamp(frac, 0, 1.5); e.o.frequency.setTargetAtTime(45 + frac * 120, t, 0.08); e.o2.frequency.setTargetAtTime(22.5 + frac * 60, t, 0.08); e.f.frequency.setTargetAtTime(250 + frac * 1400, t, 0.1); e.g.gain.setTargetAtTime((vol == null ? 0.1 : vol) * (0.5 + frac * 0.6), t, 0.1); };

/* ---------- materials, geometry, world helpers ---------- */
var matCache = {}, geoCache = {}, texCache = {};
E.color = col;
E.mat = function (o) { if (typeof o === 'string' || typeof o === 'number') o = { color: o }; var k = JSON.stringify(o); if (matCache[k]) return matCache[k];
  var m = new T.MeshStandardMaterial({ color: col(o.color == null ? '#888' : o.color), roughness: o.rough == null ? 0.8 : o.rough, metalness: o.metal || 0 });
  if (o.emissive) { m.emissive = col(o.emissive); m.emissiveIntensity = o.glow == null ? 1 : o.glow; }
  if (o.opacity != null && o.opacity < 1) { m.transparent = true; m.opacity = o.opacity; m.depthWrite = false; } if (o.flat) m.flatShading = true; if (o.double) m.side = T.DoubleSide;
  return matCache[k] = m; };
E.glowMat = function (color, intensity) { var k = 'g' + color + '|' + intensity; if (matCache[k]) return matCache[k]; var c = col(color).clone().multiplyScalar(intensity == null ? 2.5 : intensity); return matCache[k] = new T.MeshBasicMaterial({ color: c }); };
function geo(k, f) { return geoCache[k] || (geoCache[k] = f()); }
function place(m, x, y, z, o) { o = o || {}; m.position.set(x || 0, y || 0, z || 0); if (o.rx) m.rotation.x = o.rx; if (o.ry) m.rotation.y = o.ry; if (o.rz) m.rotation.z = o.rz; if (o.name) m.name = o.name;
  if (mood && mood.shadows && m.isMesh && m.material && m.material.isMeshStandardMaterial) { m.castShadow = o.cast !== false; m.receiveShadow = true; }
  (o.parent || scene).add(m); if (o.solid) E.solid(m); return m; }
/* box/cyl/cone are anchored at their BASE centre: y is where the bottom sits. */
E.box = function (w, h, d, mat, x, y, z, o) { var m = new T.Mesh(geo('b' + w + ',' + h + ',' + d, function () { var g = new T.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); return g; }), mat); return place(m, x, y, z, o); };
E.cyl = function (rTop, rBot, h, mat, x, y, z, o) { var s = (o && o.seg) || 16; var m = new T.Mesh(geo('c' + rTop + ',' + rBot + ',' + h + ',' + s, function () { var g = new T.CylinderGeometry(rTop, rBot, h, s); g.translate(0, h / 2, 0); return g; }), mat); return place(m, x, y, z, o); };
E.cone = function (r, h, mat, x, y, z, o) { return E.cyl(0, r, h, mat, x, y, z, o); };
E.sphere = function (r, mat, x, y, z, o) { var s = (o && o.seg) || 20; var m = new T.Mesh(geo('s' + r + ',' + s, function () { return new T.SphereGeometry(r, s, Math.max(8, s >> 1)); }), mat); return place(m, x, y, z, o); };
E.plane = function (w, h, mat, x, y, z, o) { var m = new T.Mesh(geo('p' + w + ',' + h, function () { return new T.PlaneGeometry(w, h); }), mat); return place(m, x, y, z, o); };
E.mesh = function (geometry, mat, x, y, z, o) { return place(new T.Mesh(geometry, mat), x, y, z, o); };
E.group = function (x, y, z, o) { return place(new T.Group(), x, y, z, o); };
E.add = function (obj, o) { return place(obj, obj.position.x, obj.position.y, obj.position.z, o); };
/* instances(geometry, material, [{x,y,z,ry,sx,sy,sz,s,color}], {solid}) — one draw call for many copies */
E.instances = function (geometry, mat, list, o) { o = o || {}; var im = new T.InstancedMesh(geometry, mat, list.length), d = new T.Object3D(), bb;
  if (o.solid) { geometry.computeBoundingBox(); bb = geometry.boundingBox; }
  for (var i = 0; i < list.length; i++) { var t = list[i], s = t.s == null ? 1 : t.s; d.position.set(t.x || 0, t.y || 0, t.z || 0); d.rotation.set(t.rx || 0, t.ry || 0, t.rz || 0); d.scale.set((t.sx == null ? 1 : t.sx) * s, (t.sy == null ? 1 : t.sy) * s, (t.sz == null ? 1 : t.sz) * s); d.updateMatrix(); im.setMatrixAt(i, d.matrix); if (t.color != null) im.setColorAt(i, col(t.color));
    if (bb) { var b = bb.clone().applyMatrix4(d.matrix); addCollider(b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z); } }
  im.instanceMatrix.needsUpdate = true; im.frustumCulled = false; return place(im, 0, 0, 0, { parent: o.parent, cast: o.cast }); };
/* bake(group): merge all static meshes inside by material -> few draw calls. Call once after building. */
E.bake = function (root) { root.updateWorldMatrix(true, true); var by = new Map(), kill = [];
  root.traverse(function (m) { if (m.isMesh && !m.isInstancedMesh && !m.userData.keep && m.geometry && m.geometry.attributes.position && !Array.isArray(m.material)) { var a = by.get(m.material); if (!a) by.set(m.material, a = []); a.push(m); kill.push(m); } });
  var inv = new T.Matrix4().copy(root.matrixWorld).invert(), nm = new T.Matrix3(), mm = new T.Matrix4(), v = new T.Vector3();
  by.forEach(function (list, mat) { var np = 0, ni = 0; list.forEach(function (m) { var g = m.geometry; np += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; });
    var pos = new Float32Array(np * 3), nor = new Float32Array(np * 3), uv = new Float32Array(np * 2), idx = np > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), po = 0, io = 0;
    list.forEach(function (m) { var g = m.geometry, p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; mm.multiplyMatrices(inv, m.matrixWorld); nm.getNormalMatrix(mm);
      for (var i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mm); pos[(po + i) * 3] = v.x; pos[(po + i) * 3 + 1] = v.y; pos[(po + i) * 3 + 2] = v.z; if (n) { v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); nor[(po + i) * 3] = v.x; nor[(po + i) * 3 + 1] = v.y; nor[(po + i) * 3 + 2] = v.z; } if (u) { uv[(po + i) * 2] = u.getX(i); uv[(po + i) * 2 + 1] = u.getY(i); } }
      if (g.index) for (i = 0; i < g.index.count; i++) idx[io + i] = g.index.getX(i) + po; else for (i = 0; i < p.count; i++) idx[io + i] = po + i;
      po += p.count; io += g.index ? g.index.count : p.count; });
    var bg = new T.BufferGeometry(); bg.setAttribute('position', new T.BufferAttribute(pos, 3)); bg.setAttribute('normal', new T.BufferAttribute(nor, 3)); bg.setAttribute('uv', new T.BufferAttribute(uv, 2)); bg.setIndex(new T.BufferAttribute(idx, 1));
    var out = new T.Mesh(bg, mat); out.userData.keep = true; if (mood && mood.shadows && mat.isMeshStandardMaterial) { out.castShadow = true; out.receiveShadow = true; } root.add(out); });
  kill.forEach(function (m) { if (m.parent) m.parent.remove(m); }); return root; };

/* colliders: axis-aligned boxes. solid(obj) registers the object's world bounding box. */
function addCollider(x0, x1, y0, y1, z0, z1) { var c = { minX: x0, maxX: x1, minY: y0, maxY: y1, minZ: z0, maxZ: z1, on: true }; colliders.push(c); return c; }
E.solid = function (obj) { obj.updateWorldMatrix(true, true); var b = new T.Box3().setFromObject(obj); if (b.isEmpty()) return obj; obj.userData.collider = addCollider(b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z); return obj; };
E.collider = function (x, y, z, w, h, d) { return addCollider(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2); };
E.unsolid = function (obj) { var c = obj.userData ? obj.userData.collider : obj; if (c) c.on = false; };
E.setBounds = function (minX, maxX, minZ, maxZ) { bounds = { minX: minX, maxX: maxX, minZ: minZ, maxZ: maxZ }; };
E.heightAt = function (x, z, feetY) { var h = terrainFn ? terrainFn(x, z) : groundY; if (feetY == null) return h; for (var i = 0; i < colliders.length; i++) { var c = colliders[i]; if (c.on && x > c.minX && x < c.maxX && z > c.minZ && z < c.maxZ && c.maxY <= feetY + 0.5 && c.maxY > h) h = c.maxY; } return h; };
function resolveXZ(p, r, feetY, height) { var hit = false; for (var i = 0; i < colliders.length; i++) { var c = colliders[i]; if (!c.on || feetY + 0.5 >= c.maxY || feetY + height <= c.minY) continue;
    var cx = clamp(p.x, c.minX, c.maxX), cz = clamp(p.z, c.minZ, c.maxZ), dx = p.x - cx, dz = p.z - cz, d2 = dx * dx + dz * dz; if (d2 >= r * r) continue; hit = true;
    if (d2 > 1e-9) { var d = Math.sqrt(d2), k = (r - d) / d; p.x += dx * k; p.z += dz * k; }
    else { var a = p.x - c.minX, b = c.maxX - p.x, e = p.z - c.minZ, f = c.maxZ - p.z, m = Math.min(a, b, e, f); if (m === a) p.x = c.minX - r; else if (m === b) p.x = c.maxX + r; else if (m === e) p.z = c.minZ - r; else p.z = c.maxZ + r; } }
  if (bounds) { p.x = clamp(p.x, bounds.minX, bounds.maxX); p.z = clamp(p.z, bounds.minZ, bounds.maxZ); } return hit; }
E.blocked = function (x, z, r, y) { var p = { x: x, z: z }; return resolveXZ(p, r || 0.4, y || 0, 1.7); };
E.dist = function (a, b) { var pa = a.position || a, pb = b.position || b; return Math.hypot(pa.x - pb.x, pa.z - pb.z); };
/* moveToward(obj, target, speed, dt, radius): walk an object along the ground, sliding around colliders; returns distance left */
E.moveToward = function (obj, target, speed, dt, radius) { var tp = target.position || target, p = obj.position, dx = tp.x - p.x, dz = tp.z - p.z, d = Math.hypot(dx, dz); if (d > 0.05) { var s = Math.min(d, speed * dt); p.x += dx / d * s; p.z += dz / d * s; resolveXZ(p, radius || 0.4, p.y, 1.6); obj.rotation.y = Math.atan2(-dx, -dz); } return d; };

/* canvas textures, signs, facades */
E.canvasTex = function (w, h, draw, o) { var c = document.createElement('canvas'); c.width = w; c.height = h; var g = c.getContext('2d'); draw(g, w, h); var t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 4; if (o && o.repeat) { t.wrapS = t.wrapT = T.RepeatWrapping; } return t; };
var FONT = '"Helvetica Neue","Segoe UI",Arial,"Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic","Noto Sans CJK JP","Noto Sans JP","PingFang SC","Microsoft YaHei","Noto Sans",sans-serif';
/* sign(text,{x,y,z,ry,h,color,bg,border,vertical,glow,font,weight,double}) -> glowing text panel; width follows the text */
E.sign = function (text, o) { o = o || {}; var chars = Array.from(String(text)), vert = !!o.vertical, fs = 96, pad = 28, fnt = (o.weight || 800) + ' ' + fs + 'px ' + (o.font || FONT);
  var meas = document.createElement('canvas').getContext('2d'); meas.font = fnt; var tw = vert ? fs : Math.max(fs * 0.6, +meas.measureText(text).width || chars.length * fs * 0.6);
  var cw = Math.ceil(vert ? fs + pad * 2 : tw + pad * 2), chh = Math.ceil(vert ? chars.length * fs * 1.05 + pad * 2 : fs * 1.25 + pad * 2);
  var tex = E.canvasTex(cw, chh, function (g) { g.fillStyle = o.bg || '#07070c'; g.fillRect(0, 0, cw, chh); if (o.border !== false) { g.strokeStyle = o.color || '#fff'; g.lineWidth = 8; g.strokeRect(10, 10, cw - 20, chh - 20); }
    g.font = fnt; g.fillStyle = o.color || '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = o.color || '#fff'; g.shadowBlur = 18;
    if (vert) chars.forEach(function (ch, i) { g.fillText(ch, cw / 2, pad + fs * 1.05 * (i + 0.5)); }); else g.fillText(text, cw / 2, chh / 2 + fs * 0.04); });
  var h = o.h || (vert ? chars.length * 0.9 : 1), w = h * cw / chh, k = o.glow == null ? 2.2 : o.glow;
  var m = new T.MeshBasicMaterial({ map: tex, color: new T.Color(k, k, k), side: o.double ? T.DoubleSide : T.FrontSide });
  var mesh = E.plane(1, 1, m, o.x || 0, o.y || 0, o.z || 0, { ry: o.ry, parent: o.parent }); mesh.scale.set(w, h, 1); mesh.userData.keep = true; return mesh; };
function facadeTex(seed, lit, colors, style) { var k = 'f' + seed + '|' + lit + '|' + colors.join() + style; if (texCache[k]) return texCache[k]; var r = mulberry(seed), cols = 8, rows = 16, cw = 32, ch = 32, W = cols * cw, H = rows * ch, cells = [];
  for (var i = 0; i < cols * rows; i++) cells.push(r() < lit ? colors[Math.floor(r() * colors.length)] : null);
  function each(g, f) { for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) f(cells[y * cols + x], x * cw + (style === 'bands' ? 0 : 5), y * ch + 6, style === 'bands' ? cw : cw - 10, ch - 13); }
  var map = E.canvasTex(W, H, function (g) { g.fillStyle = '#d9d9d9'; g.fillRect(0, 0, W, H); for (var n = 0; n < 500; n++) { g.fillStyle = 'rgba(0,0,0,' + r() * 0.08 + ')'; g.fillRect(r() * W, r() * H, 6 + r() * 30, 1 + r() * 3); } each(g, function (c, x, y, w, h) { g.fillStyle = c ? '#8a8a8a' : '#15181f'; g.fillRect(x, y, w, h); g.fillStyle = '#b5b5b5'; g.fillRect(x + w / 2 - 1, y, 2, h); g.fillRect(x - 2, y + h, w + 4, 2); }); }, { repeat: 1 });
  var em = E.canvasTex(W, H, function (g) { g.fillStyle = '#000'; g.fillRect(0, 0, W, H); each(g, function (c, x, y, w, h) { if (!c) return; var a = 0.35 + r() * 0.65, bl = r() < 0.5 ? h * r() * 0.6 : 0; g.fillStyle = c; g.globalAlpha = a; g.fillRect(x, y + bl, w, h - bl); if (bl) { g.globalAlpha = a * 0.35; g.fillRect(x, y, w, bl); } g.globalAlpha = 1; g.fillStyle = '#000'; g.fillRect(x + w / 2 - 1, y, 2, h); }); }, { repeat: 1 });
  return texCache[k] = { map: map, em: em }; }
/* building({x,z,w,d,h,y,color,lit,winColors,glow,style,seed,solid,rough,metal}) — a box with lit windows */
E.building = function (o) { var w = o.w || 12, d = o.d || 12, h = o.h || 30, cellW = o.cellW || 1.9, cellH = o.cellH || 3.1, seed = o.seed == null ? Math.floor(rng() * 6) : o.seed;
  var ft = facadeTex(seed, o.lit == null ? 0.4 : o.lit, o.winColors || ['#ffd9a0', '#ffe9c4', '#9fd8ff'], o.style || 'cells');
  var mk = 'bm' + seed + '|' + (o.color || '#3a3d48') + '|' + (o.glow == null ? 1.15 : o.glow) + '|' + (o.lit == null ? 0.4 : o.lit) + (o.winColors || '') + (o.style || '') + (o.rough == null ? 0.7 : o.rough);
  var m = matCache[mk] || (matCache[mk] = new T.MeshStandardMaterial({ color: col(o.color || '#3a3d48'), map: ft.map, emissiveMap: ft.em, emissive: new T.Color(1, 1, 1), emissiveIntensity: o.glow == null ? 1.15 : o.glow, roughness: o.rough == null ? 0.7 : o.rough, metalness: o.metal || 0.1 }));
  var g = new T.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); var uv = g.attributes.uv, nr = g.attributes.normal, ou = rng(), ov = rng();
  for (var i = 0; i < uv.count; i++) { var ny = nr.getY(i), nx = nr.getX(i); if (Math.abs(ny) > 0.5) { uv.setXY(i, 0.002, 0.002); continue; } var fw = Math.abs(nx) > 0.5 ? d : w; uv.setXY(i, ou + uv.getX(i) * fw / (cellW * 8), ov + uv.getY(i) * h / (cellH * 16)); }
  return place(new T.Mesh(g, m), o.x || 0, o.y || 0, o.z || 0, { ry: o.ry, solid: o.solid !== false, parent: o.parent }); };
var haloTex = null;
/* halo(x,y,z,color,size,strength): cheap additive glow sprite — use instead of real lights for most lamps */
E.halo = function (x, y, z, color, size, strength, parent) { if (!haloTex) haloTex = E.canvasTex(128, 128, function (g) { var gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
  var s = new T.Sprite(new T.SpriteMaterial({ map: haloTex, color: col(color).clone().multiplyScalar(strength == null ? 1 : strength), blending: T.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.set(size || 3, size || 3, 1); s.userData.keep = true; return place(s, x, y, z, { parent: parent }); };
/* light(color,intensity,x,y,z,distance): a REAL point light. Expensive: keep the total at 10 or fewer. */
E.light = function (color, intensity, x, y, z, dist, parent) { lightCount++; var l = new T.PointLight(col(color), intensity == null ? 1.5 : intensity, dist || 16, 2); return place(l, x, y, z, { parent: parent }); };
E.poi = function (x, y, z, radius) { pois.push({ p: new T.Vector3(x, y, z), r: radius || 10 }); };

/* ground({size,color,wet,rough,y,tex,grid}) — wet>0 turns on real-time reflections with puddles */
E.ground = function (o) { o = o || {}; var size = o.size || 400; groundY = o.y || 0;
  var m = new T.MeshStandardMaterial({ color: col(o.color || '#3a3a3a'), roughness: o.rough == null ? 0.9 : o.rough, metalness: o.metal || 0 });
  if (o.tex) { m.map = o.tex; o.tex.wrapS = o.tex.wrapT = T.RepeatWrapping; o.tex.repeat.set(size / (o.texSize || 8), size / (o.texSize || 8)); }
  var mesh = new T.Mesh(new T.PlaneGeometry(size, size), m); mesh.rotation.x = -Math.PI / 2; mesh.position.y = groundY; mesh.receiveShadow = true; mesh.userData.keep = true; scene.add(mesh);
  if (o.wet > 0 && !HEADLESS) { var u = { tRefl: { value: null }, uReflM: { value: new T.Matrix4() }, uWet: { value: o.wet }, uTime: { value: 0 }, uPud: { value: o.puddles == null ? 0.5 : o.puddles } };
    m.onBeforeCompile = function (sh) { Object.assign(sh.uniforms, u);
      sh.vertexShader = 'varying vec3 vWPos;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvWPos=(modelMatrix*vec4(transformed,1.0)).xyz;');
      sh.fragmentShader = 'uniform sampler2D tRefl;uniform mat4 uReflM;uniform float uWet,uTime,uPud;varying vec3 vWPos;\nfloat g3h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\nfloat g3n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(g3h(i),g3h(i+vec2(1,0)),f.x),mix(g3h(i+vec2(0,1)),g3h(i+vec2(1,1)),f.x),f.y);}\n' +
        sh.fragmentShader.replace('#include <tonemapping_fragment>', '{float pn=g3n(vWPos.xz*0.16)+0.5*g3n(vWPos.xz*0.5+3.7);float pud=smoothstep(1.05-uPud,1.3-uPud,pn);float wet=clamp(uWet*(0.4+0.6*pud),0.,1.);vec3 V=normalize(cameraPosition-vWPos);float fr=mix(0.14,1.0,pow(1.-max(V.y,0.),4.));vec2 rip=(vec2(g3n(vWPos.xz*3.4+uTime*0.7),g3n(vWPos.xz*3.4+9.1-uTime*0.6))-0.5)*mix(0.03,0.006,pud);vec4 rc=uReflM*vec4(vWPos,1.);vec2 ruv=rc.xy/rc.w+rip;float bl=mix(0.022,0.003,pud);vec3 r=vec3(0.);for(int i=0;i<5;i++){r+=texture2D(tRefl,ruv+vec2(0.,(float(i)-2.)*bl)).rgb;}r*=0.2;gl_FragColor.rgb=gl_FragColor.rgb*(1.-0.5*wet)+r*wet*fr;}\n#include <tonemapping_fragment>'); };
    wetGround = { mesh: mesh, u: u, y: groundY }; }
  return mesh; };
/* terrain({size,seg,height:(x,z)=>y,color,colorFn,rough}) — the player walks on it */
E.terrain = function (o) { var size = o.size || 400, seg = o.seg || 128; terrainFn = o.height; var g = new T.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); var p = g.attributes.position, cols = o.colorFn ? new Float32Array(p.count * 3) : null, c;
  for (var i = 0; i < p.count; i++) { var y = o.height(p.getX(i), p.getZ(i)); p.setY(i, y); if (cols) { c = col(o.colorFn(p.getX(i), y, p.getZ(i))); cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b; } }
  if (cols) g.setAttribute('color', new T.BufferAttribute(cols, 3)); g.computeVertexNormals();
  var m = new T.MeshStandardMaterial({ color: col(cols ? '#fff' : (o.color || '#4a6b3a')), roughness: o.rough == null ? 0.95 : o.rough, vertexColors: !!cols, flatShading: !!o.flat }); var mesh = new T.Mesh(g, m); mesh.receiveShadow = true; mesh.userData.keep = true; scene.add(mesh); return mesh; };
/* water({y,size,color,opacity}) — a simple glossy sheet */
E.water = function (o) { o = o || {}; var m = new T.MeshStandardMaterial({ color: col(o.color || '#1b4a66'), roughness: 0.08, metalness: 0.6, transparent: true, opacity: o.opacity == null ? 0.82 : o.opacity }); var mesh = new T.Mesh(new T.PlaneGeometry(o.size || 600, o.size || 600), m); mesh.rotation.x = -Math.PI / 2; mesh.position.y = o.y || 0; mesh.userData.keep = true; scene.add(mesh); return mesh; };

/* weather(kind,{count,area,height,speed,color,size}) kinds: rain snow dust embers fireflies bubbles */
E.weather = function (kind, o) { o = o || {}; var W = { rain: { count: 5000, area: 46, height: 26, speed: 26, color: '#a9c4ff', size: 0.5, op: 0.3 }, snow: { count: 3500, area: 50, height: 24, speed: 1.6, color: '#ffffff', size: 0.09, op: 0.85 }, dust: { count: 900, area: 36, height: 12, speed: 0.12, color: '#ffe6c0', size: 0.045, op: 0.5 }, embers: { count: 500, area: 30, height: 14, speed: -1.4, color: '#ff8a3a', size: 0.07, op: 1, glow: 3 }, fireflies: { count: 220, area: 44, height: 5, speed: 0, color: '#d8ff7a', size: 0.11, op: 1, glow: 3 }, bubbles: { count: 500, area: 34, height: 16, speed: -0.9, color: '#bfefff', size: 0.07, op: 0.5 } }[kind];
  if (!W) return null; W = Object.assign({}, W, o); var n = W.count, r = mulberry(99), isRain = kind === 'rain', vn = isRain ? n * 2 : n, pos = new Float32Array(vn * 3), end = new Float32Array(vn);
  for (var i = 0; i < n; i++) { var x = r() * W.area, y = r() * W.height, z = r() * W.area; if (isRain) { pos.set([x, y, z, x, y, z], i * 6); end[i * 2 + 1] = 1; } else pos.set([x, y, z], i * 3); }
  var g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('aEnd', new T.BufferAttribute(end, 1));
  var c = col(W.color).clone().multiplyScalar(W.glow || 1), u = { uTime: { value: 0 }, uCam: { value: new T.Vector3() }, uS: { value: W.area }, uH: { value: W.height }, uSpeed: { value: W.speed }, uSize: { value: W.size }, uColor: { value: c }, uOp: { value: W.op }, uGround: { value: groundY }, uKind: { value: kind === 'fireflies' ? 2 : (kind === 'snow' || kind === 'dust' ? 1 : 0) }, uPx: { value: 600 } };
  var vs = 'uniform float uTime,uS,uH,uSpeed,uSize,uGround,uKind,uPx;uniform vec3 uCam;attribute float aEnd;varying float vA;void main(){vec3 p=position;float h=fract(p.x*7.13+p.z*3.71);p.y=mod(p.y-uTime*uSpeed*(0.75+0.5*h),uH);if(uKind>0.5){p.x+=sin(uTime*(0.4+h)+p.z)*0.6;p.z+=cos(uTime*(0.3+h)+p.x)*0.6;}if(uKind>1.5){p.y+=sin(uTime*0.7+h*40.)*0.8;}p.xz=mod(p.xz-uCam.xz,uS)-uS*0.5+uCam.xz;p.y+=' + (kind === 'fireflies' || kind === 'dust' ? 'uGround+0.3' : 'uCam.y-uH*0.4') + ';p.y+=aEnd*uSize*(0.7+0.6*h);vec4 mv=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mv;float d=-mv.z;vA=smoothstep(uS*0.5,uS*0.3,d)*smoothstep(0.3,1.5,d)*step(uGround,p.y);if(uKind>1.5)vA*=0.5+0.5*sin(uTime*(2.+3.*h)+h*60.);gl_PointSize=uSize*uPx/max(d,0.1);}';
  var fs = 'uniform vec3 uColor;uniform float uOp;varying float vA;void main(){float a=vA*uOp;' + (isRain ? '' : 'vec2 q=gl_PointCoord-0.5;a*=smoothstep(0.5,0.1,length(q));') + 'if(a<0.003)discard;gl_FragColor=vec4(uColor,a);}';
  var m = new T.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, blending: (isRain || W.glow) ? T.AdditiveBlending : T.NormalBlending });
  var obj = isRain ? new T.LineSegments(g, m) : new T.Points(g, m); obj.frustumCulled = false; obj.userData.keep = true; obj.userData.weather = u; scene.add(obj);
  updaters.push(function (dt, t) { u.uTime.value = t; u.uCam.value.copy(camera.position); if (renderer) u.uPx.value = renderer.domElement.height * 0.9; }); return obj; };

/* prefabs — quick, readable shapes. Origin at the feet / base, facing -Z. */
E.prefab = {
  lamp: function (x, z, o) { o = o || {}; var h = o.h || 6, c = o.color || '#ffd9a0', g = E.group(x, o.y || 0, z, { ry: o.ry, parent: o.parent }), dm = E.mat({ color: '#22252b', rough: 0.5, metal: 0.6 });
    E.cyl(0.07, 0.11, h, dm, 0, 0, 0, { parent: g, seg: 8 }); E.box(0.12, 0.1, 1.3, dm, 0, h, -0.55, { parent: g }); E.box(0.3, 0.08, 0.6, E.glowMat(c, 4), 0, h - 0.08, -0.95, { parent: g }); E.halo(0, h - 0.2, -0.95, c, o.halo || 4.5, 0.8, g);
    if (o.light) E.light(c, o.light === true ? 1.6 : o.light, 0, h - 0.5, -0.95, 16, g); if (o.solid !== false) E.collider(x, 0, z, 0.3, h, 0.3); return g; },
  tree: function (x, z, o) { o = o || {}; var s = o.s || 1, g = E.group(x, o.y == null ? E.heightAt(x, z) : o.y, z, { parent: o.parent }), lm = E.mat({ color: o.color || '#2f6b3a', rough: 0.9, flat: true });
    E.cyl(0.16 * s, 0.26 * s, 2.4 * s, E.mat({ color: '#4a3526', rough: 1 }), 0, 0, 0, { parent: g, seg: 7 });
    if (o.pine) { for (var i = 0; i < 3; i++) E.cone((1.7 - i * 0.45) * s, 2.2 * s, lm, 0, (1.4 + i * 1.3) * s, 0, { parent: g, seg: 8 }); }
    else { E.sphere(1.5 * s, lm, 0, 3.3 * s, 0, { parent: g, seg: 8 }); E.sphere(1.1 * s, lm, 0.9 * s, 2.7 * s, 0.3 * s, { parent: g, seg: 8 }); E.sphere(1.0 * s, lm, -0.8 * s, 2.9 * s, -0.4 * s, { parent: g, seg: 8 }); }
    if (o.solid !== false) E.collider(x, g.position.y, z, 0.6 * s, 3 * s, 0.6 * s); return g; },
  rock: function (x, z, o) { o = o || {}; var s = o.s || 1, m = E.sphere(1, E.mat({ color: o.color || '#6b6b6e', rough: 1, flat: true }), x, (o.y == null ? E.heightAt(x, z) : o.y) + 0.3 * s, z, { seg: 6, ry: rng() * 6, parent: o.parent }); m.scale.set(s * (0.8 + rng() * 0.6), s * (0.5 + rng() * 0.4), s * (0.8 + rng() * 0.6)); if (o.solid !== false) E.solid(m); return m; },
  crate: function (x, z, o) { o = o || {}; var s = o.s || 1; return E.box(s, s, s, E.mat({ color: o.color || '#7a5a3a', rough: 0.9 }), x, o.y || 0, z, { ry: o.ry, solid: o.solid !== false, parent: o.parent }); },
  barrel: function (x, z, o) { o = o || {}; return E.cyl(0.4, 0.4, 1.1, E.mat({ color: o.color || '#8a3a2a', rough: 0.6, metal: 0.4 }), x, o.y || 0, z, { solid: o.solid !== false, seg: 12, parent: o.parent }); },
  person: function (x, z, o) { o = o || {}; var g = E.group(x, o.y || 0, z, { ry: o.ry, parent: o.parent }), body = E.mat({ color: o.color || '#3b4252', rough: 0.9 }), skin = E.mat({ color: o.skin || '#d9a884', rough: 0.8 });
    E.box(0.2, 0.85, 0.24, E.mat({ color: o.legs || '#1d1f26', rough: 0.9 }), -0.13, 0, 0, { parent: g }); E.box(0.2, 0.85, 0.24, E.mat({ color: o.legs || '#1d1f26', rough: 0.9 }), 0.13, 0, 0, { parent: g }); E.box(0.56, 0.66, 0.3, body, 0, 0.85, 0, { parent: g }); E.box(0.14, 0.6, 0.18, body, -0.36, 0.88, 0, { parent: g }); E.box(0.14, 0.6, 0.18, body, 0.36, 0.88, 0, { parent: g }); E.sphere(0.17, skin, 0, 1.69, 0, { parent: g, seg: 10 });
    if (o.umbrella) { E.cyl(0.015, 0.015, 1.0, E.mat('#111'), 0.3, 1.2, -0.1, { parent: g, seg: 5 }); E.cone(0.75, 0.28, E.mat({ color: o.umbrella === true ? '#16171c' : o.umbrella, rough: 0.5, double: true }), 0.3, 2.15, -0.1, { parent: g, seg: 10 }); } return g; },
  ship: function (x, z, o) { o = o || {}; var g = E.group(x, o.y || 0, z, { ry: o.ry, parent: o.parent }), hull = E.mat({ color: o.color || '#c9ced6', rough: 0.35, metal: 0.7 }), dark = E.mat({ color: '#15171c', rough: 0.3, metal: 0.8 });
    var nose = E.cone(0.55, 2.6, hull, 0, 0, -0.4, { parent: g, seg: 10 }); nose.rotation.x = -Math.PI / 2; E.box(0.9, 0.5, 2.2, hull, 0, -0.25, 0.7, { parent: g }); E.box(4.4, 0.08, 1.1, hull, 0, -0.05, 1.1, { parent: g }); E.box(0.08, 0.9, 0.9, hull, 0, 0.1, 1.5, { parent: g }); E.box(0.5, 0.28, 0.9, dark, 0, 0.2, -0.1, { parent: g });
    E.box(0.5, 0.3, 0.06, E.glowMat(o.glow || '#5fd0ff', 4), 0, -0.15, 1.83, { parent: g }); E.halo(0, 0, 2.1, o.glow || '#5fd0ff', 2.4, 0.7, g); return g; },
  car: function (x, z, o) { o = o || {}; var g = E.group(x, o.y || 0, z, { ry: o.ry, parent: o.parent }), paint = E.mat({ color: o.color || '#b3202a', rough: 0.3, metal: 0.7 }), dark = E.mat({ color: '#0c0d10', rough: 0.25, metal: 0.8 }), tyre = E.mat({ color: '#111', rough: 0.95 });
    E.box(1.85, 0.55, 4.3, paint, 0, 0.32, 0, { parent: g }); E.box(1.6, 0.5, 2.1, dark, 0, 0.87, 0.2, { parent: g });
    [[-0.92, 1.4], [0.92, 1.4], [-0.92, -1.4], [0.92, -1.4]].forEach(function (p) { E.cyl(0.34, 0.34, 0.24, tyre, p[0] - 0.12, 0.34, p[1], { parent: g, rz: -Math.PI / 2, seg: 12 }); });
    E.box(0.4, 0.12, 0.05, E.glowMat(o.head || '#fff4d6', 5), -0.6, 0.6, -2.16, { parent: g }); E.box(0.4, 0.12, 0.05, E.glowMat(o.head || '#fff4d6', 5), 0.6, 0.6, -2.16, { parent: g }); E.box(0.5, 0.1, 0.05, E.glowMat('#ff1a1a', 3.5), -0.6, 0.62, 2.14, { parent: g }); E.box(0.5, 0.1, 0.05, E.glowMat('#ff1a1a', 3.5), 0.6, 0.62, 2.14, { parent: g });
    if (o.solid) E.solid(g); return g; }
};

/* gameplay helpers */
E.after = function (s, fn) { var t = { at: E.time + s, fn: fn, every: 0, dead: false }; timers.push(t); return { cancel: function () { t.dead = true; } }; };
E.every = function (s, fn) { var t = { at: E.time + s, fn: fn, every: s, dead: false }; timers.push(t); return { cancel: function () { t.dead = true; } }; };
E.onUpdate = function (fn) { updaters.push(fn); };
/* pickup({x,y,z,mesh,radius,onCollect,sfx,spin}) — vanishes when the player touches it */
E.pickup = function (o) { var m = o.mesh || E.sphere(0.35, E.glowMat(o.color || '#ffd84a', 3), 0, 0, 0, { seg: 12 }); if (!m.parent) scene.add(m); m.userData.keep = true; m.position.set(o.x || 0, (o.y == null ? E.heightAt(o.x || 0, o.z || 0) + 1 : o.y), o.z || 0); var by = m.position.y;
  var z = { obj: m, r: o.radius || 1.3, pickup: true, done: false, fn: o.onCollect, sfx: o.sfx || 'pickup', spin: o.spin !== false, by: by, halo: o.halo === false ? null : E.halo(m.position.x, by, m.position.z, o.color || '#ffd84a', 2.6, 0.5) }; zones.push(z); return z; };
/* zone({x,y,z,radius,prompt,key,onEnter,onLeave,onAction,once}) — proximity trigger, optional "press E" action */
E.zone = function (o) { var z = { p: new T.Vector3(o.x || 0, o.y || 0, o.z || 0), obj: o.follow || null, r: o.radius || 2.5, prompt: o.prompt, onEnter: o.onEnter, onLeave: o.onLeave, onAction: o.onAction, once: o.once, inside: false, done: false, key: o.key }; zones.push(z); return z; };
E.removeZone = function (z) { if (!z) return; z.done = true; if (z.pickup) { if (z.obj.parent) z.obj.parent.remove(z.obj); if (z.halo && z.halo.parent) z.halo.parent.remove(z.halo); } };
var promptOwner = null;
function updateZones(dt, t) { var pp = P.pos, shown = null;
  for (var i = 0; i < zones.length; i++) { var z = zones[i]; if (z.done) continue; var zp = z.obj ? z.obj.position : z.p, d = Math.hypot(zp.x - pp.x, zp.z - pp.z), dy = Math.abs((zp.y || 0) - (pp.y + 1)), inside = d < z.r && dy < Math.max(3, z.r);
    if (z.pickup) { if (z.spin) { z.obj.rotation.y += dt * 2; z.obj.position.y = z.by + Math.sin(t * 2.2 + i) * 0.15; } if (inside) { E.removeZone(z); A.sfx(z.sfx); if (z.fn) z.fn(z); } continue; }
    if (inside && !z.inside) { z.inside = true; if (z.onEnter) z.onEnter(z); if (z.once && !z.onAction) z.done = true; } else if (!inside && z.inside) { z.inside = false; if (z.onLeave) z.onLeave(z); }
    if (inside && z.onAction && !z.done) { shown = z; if (I.pressed('action')) { z.onAction(z); if (z.once) z.done = true; } } }
  if (shown !== promptOwner) { promptOwner = shown; E.hud.prompt(shown ? (shown.prompt || 'Interact') : null, shown && shown.key); } }
E.setAvatar = function (obj) { customAvatar = obj; return obj; };
E.player = P; E.rand = function (a, b) { var r = rng(); return a == null ? r : (b == null ? r * a : a + r * (b - a)); }; E.pick = function (arr) { return arr[Math.floor(rng() * arr.length)]; };

/* ---------- sky ---------- */
function buildSky() { var dir = v3(mood.sun[2]).normalize();
  var m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: { uTop: { value: col(mood.sky[0]) }, uHor: { value: col(mood.sky[1]) }, uBot: { value: col(mood.sky[2]) }, uSun: { value: dir }, uSunC: { value: col(mood.sun[0]) }, uDisc: { value: mood.sunDisc || 0 }, uStars: { value: mood.stars || 0 } },
    vertexShader: 'varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 uTop,uHor,uBot,uSun,uSunC;uniform float uDisc,uStars;varying vec3 vD;float h(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}void main(){vec3 d=normalize(vD);vec3 c=d.y>0.?mix(uHor,uTop,pow(d.y,0.55)):mix(uHor,uBot,smoothstep(0.,-0.25,d.y));float s=max(dot(d,uSun),0.);c+=uSunC*uDisc*(pow(s,900.)*14.+pow(s,24.)*0.35+pow(s,4.)*0.08);if(uStars>0.&&d.y>-0.05){vec3 g=floor(d*220.);float r=h(g);c+=vec3(step(0.9975,r))*uStars*(0.6+2.4*h(g+1.))*smoothstep(-0.05,0.25,d.y);}gl_FragColor=vec4(c,1.);}' });
  sky = new T.Mesh(new T.SphereGeometry(900, 32, 16), m); sky.frustumCulled = false; sky.renderOrder = -10; sky.userData.keep = true; scene.add(sky); }
function applyMood() {
  scene.fog = new T.FogExp2(col(mood.fog[0]), mood.fog[1]);
  hemi = new T.HemisphereLight(col(mood.hemi[0]), col(mood.hemi[1]), mood.hemi[2]); scene.add(hemi);
  sun = new T.DirectionalLight(col(mood.sun[0]), mood.sun[1]); sun.position.copy(v3(mood.sun[2]).normalize().multiplyScalar(80)); scene.add(sun); scene.add(sun.target);
  if (mood.shadows && !HEADLESS) { sun.castShadow = true; var s = sun.shadow; s.mapSize.set(2048, 2048); s.camera.left = -55; s.camera.right = 55; s.camera.top = 55; s.camera.bottom = -55; s.camera.near = 1; s.camera.far = 260; s.bias = -0.0004; s.normalBias = 0.04; }
  buildSky(); }

/* ---------- post-processing ---------- */
var post = null, fsScene, fsCam, fsMesh, mirrorCam, rScale = 1, pxRatio = 1;
var VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
function sm(fs, u) { return new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }); }
function buildPost() {
  var gl2 = renderer.capabilities.isWebGL2, hdr = gl2 && !!renderer.extensions.get('EXT_color_buffer_float'), type = hdr ? T.HalfFloatType : T.UnsignedByteType;
  fsScene = new T.Scene(); fsCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); fsMesh = new T.Mesh(new T.PlaneGeometry(2, 2), null); fsMesh.frustumCulled = false; fsScene.add(fsMesh);
  var opt = { minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, type: type };
  post = { hdr: hdr, type: type, opt: opt, msaa: gl2 && !isMobile && !!T.WebGLMultisampleRenderTarget, mips: [], ups: [] };
  post.scene = post.msaa ? new T.WebGLMultisampleRenderTarget(4, 4, opt) : new T.WebGLRenderTarget(4, 4, opt);
  post.refl = new T.WebGLRenderTarget(4, 4, opt);
  for (var i = 0; i < 5; i++) { post.mips.push(new T.WebGLRenderTarget(4, 4, Object.assign({ depthBuffer: false }, opt))); post.ups.push(new T.WebGLRenderTarget(4, 4, Object.assign({ depthBuffer: false }, opt))); }
  post.bright = sm('uniform sampler2D t;uniform float uTh;varying vec2 vUv;void main(){vec3 c=texture2D(t,vUv).rgb;float b=max(c.r,max(c.g,c.b));float k=smoothstep(uTh*0.75,uTh*1.5,b);gl_FragColor=vec4(min(c*k,vec3(24.)),1.);}', { t: { value: null }, uTh: { value: hdr ? mood.bloom[1] : Math.min(0.78, mood.bloom[1] * 0.8) } });
  post.down = sm('uniform sampler2D t;uniform vec2 uT;varying vec2 vUv;void main(){gl_FragColor=(texture2D(t,vUv+uT*vec2(-1,-1))+texture2D(t,vUv+uT*vec2(1,-1))+texture2D(t,vUv+uT*vec2(-1,1))+texture2D(t,vUv+uT*vec2(1,1)))*0.25;}', { t: { value: null }, uT: { value: new T.Vector2() } });
  post.up = sm('uniform sampler2D t,tH;uniform vec2 uT;varying vec2 vUv;void main(){vec4 lo=(texture2D(t,vUv+uT*vec2(-1,-1))+texture2D(t,vUv+uT*vec2(1,-1))+texture2D(t,vUv+uT*vec2(-1,1))+texture2D(t,vUv+uT*vec2(1,1)))*0.25;gl_FragColor=lo*0.85+texture2D(tH,vUv);}', { t: { value: null }, tH: { value: null }, uT: { value: new T.Vector2() } });
  var g = mood.grade || {};
  post.comp = sm('uniform sampler2D tScene,tBloom;uniform float uBloom,uExp,uSat,uCon,uVig,uGrain,uAb,uTime,uFade;uniform vec3 uTint;uniform vec2 uRes;varying vec2 vUv;' +
    'vec3 aces(vec3 x){return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.,1.);}float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}' +
    'void main(){vec2 d=vUv-0.5;vec3 c;c.r=texture2D(tScene,vUv+d*uAb).r;c.g=texture2D(tScene,vUv).g;c.b=texture2D(tScene,vUv-d*uAb).b;c+=texture2D(tBloom,vUv).rgb*uBloom;c=aces(c*uExp);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.299,.587,.114));c=mix(vec3(l),c,uSat);c=(c-0.5)*uCon+0.5;c*=uTint;c*=1.-uVig*smoothstep(0.3,0.95,length(d*vec2(1.,0.8))*1.3);c+=(h(vUv*uRes+fract(uTime)*91.7)-0.5)*uGrain;gl_FragColor=vec4(clamp(c,0.,1.)*uFade,1.);}',
    { tScene: { value: null }, tBloom: { value: null }, uBloom: { value: mood.bloom[0] * 0.16 }, uExp: { value: mood.exposure }, uSat: { value: g.sat == null ? 1 : g.sat }, uCon: { value: g.contrast == null ? 1 : g.contrast }, uTint: { value: new T.Vector3().fromArray(g.tint || [1, 1, 1]) }, uVig: { value: mood.vignette || 0 }, uGrain: { value: mood.grain || 0 }, uAb: { value: mood.aberration || 0 }, uTime: { value: 0 }, uFade: { value: 1 }, uRes: { value: new T.Vector2() } });
  mirrorCam = new T.PerspectiveCamera();
}
function resize() { if (!renderer) return; var w = window.innerWidth, h = window.innerHeight; pxRatio = Math.min(window.devicePixelRatio || 1, isMobile ? 1.5 : 2) * rScale; renderer.setPixelRatio(pxRatio); renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix(); var W = Math.max(2, Math.floor(w * pxRatio)), H = Math.max(2, Math.floor(h * pxRatio)); post.W = W; post.H = H;
  post.scene.setSize(W, H); post.refl.setSize(W >> 1, H >> 1); var mw = W >> 1, mh = H >> 1; for (var i = 0; i < 5; i++) { post.mips[i].setSize(Math.max(2, mw), Math.max(2, mh)); post.ups[i].setSize(Math.max(2, mw), Math.max(2, mh)); mw >>= 1; mh >>= 1; }
  post.comp.uniforms.uRes.value.set(W, H); }
function pass(mat, target) { fsMesh.material = mat; renderer.setRenderTarget(target); renderer.render(fsScene, fsCam); }
var _n = new T.Vector3(0, 1, 0), _a = new T.Vector3(), _b = new T.Vector3(), _rot = new T.Matrix4(), _bias = new T.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
function renderFrame() {
  report.stats.calls = renderer.info.render.calls; report.stats.tris = renderer.info.render.triangles; renderer.info.reset();
  if (sky) sky.position.copy(camera.position);
  if (sun && mood.shadows) { var d = v3(mood.sun[2]).normalize(); sun.target.position.set(Math.round(P.pos.x / 4) * 4, 0, Math.round(P.pos.z / 4) * 4); sun.position.copy(sun.target.position).addScaledVector(d, 120); }
  if (wetGround) { var y = wetGround.y; camera.updateMatrixWorld(); _a.setFromMatrixPosition(camera.matrixWorld); if (_a.y > y) {
      _rot.extractRotation(camera.matrixWorld); _b.set(0, 0, -1).applyMatrix4(_rot).add(_a); mirrorCam.position.set(_a.x, 2 * y - _a.y, _a.z); mirrorCam.up.set(0, 1, 0).applyMatrix4(_rot); mirrorCam.up.y *= -1; mirrorCam.lookAt(_b.x, 2 * y - _b.y, _b.z);
      mirrorCam.near = camera.near; mirrorCam.far = camera.far; mirrorCam.updateMatrixWorld(); mirrorCam.projectionMatrix.copy(camera.projectionMatrix); mirrorCam.matrixWorldInverse.copy(mirrorCam.matrixWorld).invert();
      wetGround.u.uReflM.value.copy(_bias).multiply(mirrorCam.projectionMatrix).multiply(mirrorCam.matrixWorldInverse); wetGround.u.uTime.value = E.time;
      wetGround.mesh.visible = false; if (sky) sky.position.copy(mirrorCam.position); var sh = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
      renderer.setRenderTarget(post.refl); renderer.render(scene, mirrorCam); renderer.shadowMap.autoUpdate = sh; wetGround.mesh.visible = true; if (sky) sky.position.copy(camera.position); wetGround.u.tRefl.value = post.refl.texture; } }
  renderer.setRenderTarget(post.scene); renderer.render(scene, camera);
  post.bright.uniforms.t.value = post.scene.texture; pass(post.bright, post.mips[0]);
  for (var i = 1; i < 5; i++) { post.down.uniforms.t.value = post.mips[i - 1].texture; post.down.uniforms.uT.value.set(1 / post.mips[i - 1].width, 1 / post.mips[i - 1].height); pass(post.down, post.mips[i]); }
  var low = post.mips[4];
  for (i = 3; i >= 0; i--) { post.up.uniforms.t.value = low.texture; post.up.uniforms.tH.value = post.mips[i].texture; post.up.uniforms.uT.value.set(1 / low.width, 1 / low.height); pass(post.up, post.ups[i]); low = post.ups[i]; }
  var cu = post.comp.uniforms; cu.tScene.value = post.scene.texture; cu.tBloom.value = low.texture; cu.uTime.value = E.time; cu.uFade.value = fade; pass(post.comp, null);
}
/* live look controls: E.look({exposure,bloom,sat,contrast,vignette,grain,aberration,tint:[r,g,b],fog,fogColor}) */
E.look = function (o) { if (o.fog != null && scene.fog) scene.fog.density = o.fog; if (o.fogColor && scene.fog) scene.fog.color.copy(col(o.fogColor)); if (!post) return; var u = post.comp.uniforms; if (o.exposure != null) u.uExp.value = o.exposure; if (o.bloom != null) u.uBloom.value = o.bloom * 0.16; if (o.sat != null) u.uSat.value = o.sat; if (o.contrast != null) u.uCon.value = o.contrast; if (o.vignette != null) u.uVig.value = o.vignette; if (o.grain != null) u.uGrain.value = o.grain; if (o.aberration != null) u.uAb.value = o.aberration; if (o.tint) u.uTint.value.fromArray(o.tint); };

/* ---------- camera paths: intro and cinematic mode ---------- */
function makePath(keys) { var ps = [], ls = [], ts = [0], tot = 0; keys.forEach(function (k, i) { ps.push(v3(k.pos)); ls.push(v3(k.look)); if (i > 0) { tot += (k.dur == null ? 3 : k.dur); ts.push(tot); } }); if (ps.length < 2) { ps.push(ps[0].clone()); ls.push(ls[0].clone()); ts.push(tot = 3); }
  return { pc: new T.CatmullRomCurve3(ps, false, 'centripetal'), lc: new T.CatmullRomCurve3(ls, false, 'centripetal'), ts: ts, total: tot, n: ps.length }; }
var _pp = new T.Vector3(), _pl = new T.Vector3();
function samplePath(path, t, outP, outL) { t = clamp(t, 0, path.total); var i = 0; while (i < path.n - 2 && t > path.ts[i + 1]) i++; var f = smooth((t - path.ts[i]) / Math.max(1e-4, path.ts[i + 1] - path.ts[i])), u = (i + f) / (path.n - 1); path.pc.getPoint(u, outP); path.lc.getPoint(u, outL); }
var introPath = null, introT = 0, introSkip = false, introDur = 0;
function fwd(yaw, pitch, out) { var cp = Math.cos(pitch || 0); return (out || new T.Vector3()).set(-Math.sin(yaw) * cp, Math.sin(pitch || 0), -Math.cos(yaw) * cp); }
function defaultIntro() { var s = P.pos, f = fwd(P.yaw), eye = s.clone().add(new T.Vector3(0, P.eye, 0)), ahead = s.clone().addScaledVector(f, 14).add(new T.Vector3(0, 2, 0));
  return [{ pos: s.clone().addScaledVector(f, -26).add(new T.Vector3(8, 16, 0)), look: ahead }, { pos: s.clone().addScaledVector(f, -12).add(new T.Vector3(-3, 6, 0)), look: ahead, dur: 3.2 }, { pos: eye.clone().addScaledVector(f, -2.5).add(new T.Vector3(0, 0.6, 0)), look: eye.clone().addScaledVector(f, 10), dur: 2.6 }]; }
function startIntro() { phase = 'intro'; introT = 0; introSkip = false; introPath = makePath(DEF.intro && DEF.intro.length ? DEF.intro : defaultIntro()); introDur = introPath.total; ui.root.classList.add('g3-cine'); ui.title.style.opacity = 1; setTimeout(function () { ui.title.style.opacity = 0; }, Math.max(1500, introDur * 1000 - 1400)); A.sfx('whoosh'); }
function endIntro() { phase = 'play'; ui.root.classList.remove('g3-cine'); ui.title.style.opacity = 0; if (DEF.start) { try { DEF.start(E); } catch (e) { fail(e); } } if (AUTOTEST) return; if (!touchMode && ui.canvas.requestPointerLock && DEF.pointerLock !== false) { try { var p = ui.canvas.requestPointerLock(); if (p && p.catch) p.catch(function () { }); } catch (e) { } } }
var blend = 0, playCamP = new T.Vector3(), playCamQ = new T.Quaternion(), _q = new T.Quaternion(), _m = new T.Matrix4();
function lookQuat(p, l, out) { _m.lookAt(p, l, _n.set(0, 1, 0)); return out.setFromRotationMatrix(_m); }
function toggleCine() { if (phase === 'cine') { phase = 'play'; cine = null; ui.root.classList.remove('g3-cine'); fadeTarget = 1; return; } phase = 'cine'; ui.root.classList.add('g3-cine'); E.hud.prompt(null); cine = { i: -1, t: 0, path: null, shots: buildCineShots() }; nextShot(); }
function buildCineShots() { if (DEF.cinematic && DEF.cinematic.length) return DEF.cinematic.map(makePath); var list = pois.length ? pois.slice() : [{ p: P.pos.clone().add(new T.Vector3(0, 1.5, 0)), r: 10 }], shots = [], r = mulberry(5);
  if (pois.length) list.push({ p: P.pos.clone().add(new T.Vector3(0, 1.5, 0)), r: 8 });
  function inside(x, y, z, skip) { for (var q = 0; q < colliders.length; q++) { var c = colliders[q]; if (c.on && c !== skip && x > c.minX - 0.8 && x < c.maxX + 0.8 && z > c.minZ - 0.8 && z < c.maxZ + 0.8 && y > c.minY - 0.5 && y < c.maxY + 0.8) return c; } return null; }
  function clear(x, y, z, c) { if (inside(x, y, z)) return false; var own = inside(c.p.x, c.p.y, c.p.z); for (var q = 1; q < 10; q++) { var f = q / 10, hit = inside(lerp(x, c.p.x, f), lerp(y, c.p.y, f), lerp(z, c.p.z, f), own); if (hit) return false; } return true; }
  list.forEach(function (c, i) { var keys = null;
    for (var tries = 0; tries < 40 && !keys; tries++) { var a0 = r() * 6.28, sw = (0.35 + r() * 0.5) * (r() < 0.5 ? -1 : 1), rad = c.r * (0.45 + r() * 0.75) * (tries > 25 ? 0.5 : 1), h0 = Math.max(0.7, c.r * r() * 0.5), h1 = Math.max(0.7, c.r * r() * 0.6), ks = [], ok = true;
      for (var k = 0; k < 3 && ok; k++) { var a = a0 + sw * k / 2, x = c.p.x + Math.cos(a) * rad * (1 - k * 0.1), z = c.p.z + Math.sin(a) * rad * (1 - k * 0.1), y = E.heightAt(x, z) + lerp(h0, h1, k / 2); ok = clear(x, y, z, c); ks.push({ pos: [x, y, z], look: [c.p.x, c.p.y, c.p.z], dur: 4 }); }
      if (ok) keys = ks; }
    if (!keys) keys = [{ pos: [c.p.x + 1, c.p.y + c.r * 1.1, c.p.z + c.r * 0.5], look: [c.p.x, c.p.y, c.p.z] }, { pos: [c.p.x - 1, c.p.y + c.r * 0.8, c.p.z + c.r * 0.35], look: [c.p.x, c.p.y, c.p.z], dur: 7 }];
    shots.push(makePath(keys)); });
  return shots; }
function nextShot() { cine.i = (cine.i + 1) % cine.shots.length; cine.path = cine.shots[cine.i]; cine.t = 0; fade = 0; fadeTarget = 1; }

/* ---------- player controllers ---------- */
var avatar = null, customAvatar = null, stride = 0, camYawOff = 0, chase = new T.Vector3(), chaseInit = false, bob = 0, wasGround = true, _f = new T.Vector3(), _r = new T.Vector3(), _t = new T.Vector3();
function setupPlayer() { var d = DEF.player || {}; P.mode = d.mode || 'walk'; P.view = d.view || (P.mode === 'walk' ? 'first' : 'third'); P.pos.copy(v3(d.start || [0, 0, 0])); P.yaw = d.yaw || 0; P.pitch = 0; P.speed = d.speed || ({ walk: 5.2, drive: 30, fly: 34 }[P.mode]); P.sprint = d.sprint || 1.7; P.jump = d.jump == null ? 7.2 : d.jump; P.gravity = d.gravity == null ? 22 : d.gravity; P.eye = d.eye || 1.62; P.height = d.height || 1.75; P.radius = d.radius || ({ walk: 0.38, drive: 1.25, fly: 1.2 }[P.mode]); P.camDist = d.camDist || ({ walk: 4.2, drive: 7.5, fly: 9 }[P.mode]); P.minSpeed = d.minSpeed || 0; P.steps = d.steps !== false;
  if (P.mode !== 'fly') P.pos.y = Math.max(P.pos.y, E.heightAt(P.pos.x, P.pos.z, P.pos.y + 0.6)); else P.pos.y = Math.max(P.pos.y, E.heightAt(P.pos.x, P.pos.z) + 3);
  if (customAvatar) avatar = customAvatar; else if (P.mode === 'drive') avatar = E.prefab.car(0, 0, { color: d.color || '#d8202a' }); else if (P.mode === 'walk' && P.view === 'third') avatar = E.prefab.person(0, 0, { color: d.color || '#c2412d' }); else if (P.mode === 'fly' && P.view === 'third') avatar = E.prefab.ship(0, 0, { color: d.color });
  if (avatar) { avatar.traverse(function (m) { m.userData.keep = true; }); if (!avatar.parent) scene.add(avatar); } P.avatar = avatar;
  if (!HEADLESS && E.blocked(P.pos.x, P.pos.z, P.radius, P.pos.y)) warn('player.start is inside a solid object'); }
function updatePlayer(dt) {
  var sens = (touchMode ? 0.0035 : 0.0022) * (DEF.sensitivity || 1), frozen = P.freeze || ended, mx = frozen ? 0 : I.move.x, my = frozen ? 0 : I.move.y;
  if (!frozen) { if (P.mode === 'drive' && P.view === 'third') { camYawOff = clamp(camYawOff - I.look.x * sens, -1.2, 1.2); } else { P.yaw -= I.look.x * sens; } P.pitch = clamp(P.pitch - I.look.y * sens, -1.45, 1.45); }
  if (P.mode === 'walk') {
    if (!frozen) P.yaw -= I.turn * 2.2 * dt;
    fwd(P.yaw, 0, _f); _r.set(Math.cos(P.yaw), 0, -Math.sin(P.yaw)); var sp = P.speed * (I.sprint && !frozen ? P.sprint : 1), tx = (_f.x * my + _r.x * mx) * sp, tz = (_f.z * my + _r.z * mx) * sp, k = P.onGround ? 12 : 3;
    P.vel.x = damp(P.vel.x, tx, k, dt); P.vel.z = damp(P.vel.z, tz, k, dt); P.vel.y -= P.gravity * dt;
    if (P.onGround && !frozen && I.pressed('jump') && P.jump > 0) { P.vel.y = P.jump; P.onGround = false; A.sfx('jump'); }
    P.pos.x += P.vel.x * dt; P.pos.z += P.vel.z * dt; P.pos.y += P.vel.y * dt; resolveXZ(P.pos, P.radius, P.pos.y, P.height);
    var g = E.heightAt(P.pos.x, P.pos.z, P.pos.y); if (P.pos.y <= g) { P.pos.y = g; if (P.vel.y < -9 && !wasGround) { A.sfx('land'); shakeAmt = Math.max(shakeAmt, 0.12); } P.vel.y = 0; P.onGround = true; } else if (P.pos.y > g + 0.05) P.onGround = false; wasGround = P.onGround;
    P.speedNow = Math.hypot(P.vel.x, P.vel.z);
    if (P.onGround && P.speedNow > 0.8) { stride += P.speedNow * dt; bob += P.speedNow * dt * 1.9; if (stride > 2.1) { stride = 0; if (P.steps) A.sfx('step', { pitch: 0.85 + Math.random() * 0.3 }); } }
    if (avatar) { avatar.position.copy(P.pos); if (P.speedNow > 0.5) avatar.rotation.y = Math.atan2(-P.vel.x, -P.vel.z); }
    if (P.view === 'first') { playCamP.set(P.pos.x, P.pos.y + P.eye + Math.sin(bob * 2) * 0.035 * clamp(P.speedNow / 5, 0, 1.4), P.pos.z); camera.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); playCamQ.copy(camera.quaternion); }
    else { _t.set(P.pos.x, P.pos.y + 1.5, P.pos.z); fwd(P.yaw, clamp(P.pitch, -1.2, 0.5), _f); playCamP.copy(_t).addScaledVector(_f, -P.camDist); playCamP.y = Math.max(playCamP.y, E.heightAt(playCamP.x, playCamP.z) + 0.3); lookQuat(playCamP, _t, playCamQ); }
  } else if (P.mode === 'drive') {
    var v = P.speedNow, acc = my > 0 ? 16 : 24; if (!frozen && my !== 0) v += my * acc * dt * (I.sprint ? 1.4 : 1); else v = damp(v, 0, 0.7, dt); v -= v * 0.25 * dt; v = clamp(v, -P.speed * 0.3, P.speed * (I.sprint ? 1.25 : 1));
    var steer = mx + I.turn; P.yaw -= steer * 1.9 * dt * clamp(v / 9, -1, 1) * (1 - 0.35 * clamp(Math.abs(v) / P.speed, 0, 1));
    fwd(P.yaw, 0, _f); var ox = P.pos.x, oz = P.pos.z; P.pos.x += _f.x * v * dt; P.pos.z += _f.z * v * dt; var hit = resolveXZ(P.pos, P.radius, P.pos.y, 1.4);
    if (hit) { var moved = Math.hypot(P.pos.x - ox, P.pos.z - oz) / Math.max(1e-4, Math.abs(v) * dt); if (moved < 0.75) { if (Math.abs(v) > 7) { A.sfx('hit', { vol: clamp(Math.abs(v) / 25, 0.2, 1) }); shakeAmt = Math.max(shakeAmt, clamp(Math.abs(v) / 40, 0.1, 0.6)); if (DEF.onCrash) DEF.onCrash(E, Math.abs(v)); } v *= 0.35; } }
    P.pos.y = E.heightAt(P.pos.x, P.pos.z); P.speedNow = v; P.vel.set(_f.x * v, 0, _f.z * v); A.engine(Math.abs(v) / P.speed);
    if (avatar) { avatar.position.copy(P.pos); avatar.rotation.y = P.yaw; avatar.rotation.z = damp(avatar.rotation.z, steer * clamp(v / P.speed, -1, 1) * 0.06, 6, dt); }
    camYawOff = damp(camYawOff, 0, dragging || locked || lookTouch.id !== null ? 0.4 : 1.5, dt);
    if (P.view === 'first') { playCamP.set(P.pos.x, P.pos.y + 1.15, P.pos.z).addScaledVector(_f, 0.2); camera.rotation.set(0, P.yaw + camYawOff, 0, 'YXZ'); playCamQ.copy(camera.quaternion); }
    else { fwd(P.yaw + camYawOff, 0, _r); _t.copy(P.pos).addScaledVector(_r, -P.camDist * (1 + Math.abs(v) / P.speed * 0.25)); _t.y += P.camDist * 0.42; if (!chaseInit) { chase.copy(_t); chaseInit = true; } chase.x = damp(chase.x, _t.x, 7, dt); chase.y = damp(chase.y, _t.y, 5, dt); chase.z = damp(chase.z, _t.z, 7, dt); playCamP.copy(chase); _t.copy(P.pos).addScaledVector(_f, 3.5); _t.y += 1.2; lookQuat(playCamP, _t, playCamQ); }
  } else { /* fly */
    if (!frozen) P.yaw -= (mx + I.turn) * 1.3 * dt; var thr = clamp(P.speedNow + my * 22 * dt, P.minSpeed, P.speed * (I.sprint ? 1.6 : 1)); if (my === 0) thr = damp(thr, Math.max(P.minSpeed, P.speed * 0.45), 0.6, dt); if (frozen) thr = damp(thr, 0, 2, dt); P.speedNow = thr;
    fwd(P.yaw, P.pitch, _f); P.pos.addScaledVector(_f, thr * dt); if (!frozen && I.jump) P.pos.y += 9 * dt;
    if (resolveXZ(P.pos, P.radius, P.pos.y - 0.6, 1.2)) { P.speedNow *= 0.5; if (DEF.onCrash) DEF.onCrash(E, thr); }
    var fl = E.heightAt(P.pos.x, P.pos.z) + 1.2; if (P.pos.y < fl) { P.pos.y = fl; if (DEF.onCrash && thr > 12 && P.pitch < -0.25) DEF.onCrash(E, thr); P.pitch = Math.max(P.pitch, 0); } P.vel.copy(_f).multiplyScalar(thr); A.engine(0.35 + thr / P.speed * 0.7, 0.06);
    if (avatar) { avatar.position.copy(P.pos); avatar.rotation.set(P.pitch, P.yaw, damp(avatar.rotation.z, -(mx + I.turn) * 0.5, 4, dt), 'YXZ'); }
    if (P.view === 'first' || !avatar) { playCamP.copy(P.pos); camera.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); playCamQ.copy(camera.quaternion); }
    else { _t.copy(P.pos).addScaledVector(_f, -P.camDist); _t.y += P.camDist * 0.28; if (!chaseInit) { chase.copy(_t); chaseInit = true; } chase.lerp(_t, 1 - Math.exp(-8 * dt)); playCamP.copy(chase); _t.copy(P.pos).addScaledVector(_f, 6); lookQuat(playCamP, _t, playCamQ); }
  }
}

/* ---------- main loop ---------- */
var lastT = 0, slow = 0, fpsAcc = 0, fpsN = 0, isMobile = false, attractA = 0;
function step(dt) {
  E.dt = dt; E.time += dt; pollInput();
  for (var i = timers.length - 1; i >= 0; i--) { var tm = timers[i]; if (tm.dead) { timers.splice(i, 1); continue; } if (E.time >= tm.at) { try { tm.fn(); } catch (e) { fail(e); } if (tm.every) tm.at += tm.every; else timers.splice(i, 1); } }
  if (phase === 'play' || phase === 'cine' || phase === 'intro' || phase === 'wait') { for (i = 0; i < updaters.length; i++) updaters[i](dt, E.time); }
  if (phase === 'play' || phase === 'cine') { var savedFreeze = P.freeze; if (phase === 'cine') P.freeze = true; updatePlayer(dt); P.freeze = savedFreeze; updateZones(dt, E.time); if (DEF.update && !ended) { try { DEF.update(E, dt, E.time); } catch (e) { fail(e); DEF.update = null; } } }
  if (HEADLESS) return;
  if (phase === 'wait') { attractA += dt * 0.05; samplePath(introPath, 0, _pp, _pl); camera.position.copy(_pp); camera.position.x += Math.sin(attractA * 3) * 0.8; camera.position.y += Math.sin(attractA * 2) * 0.3; camera.lookAt(_pl); }
  else if (phase === 'intro') { introT += dt * (introSkip ? 8 : 1); samplePath(introPath, introT, _pp, _pl); camera.position.copy(_pp); lookQuat(_pp, _pl, camera.quaternion);
    var left = introDur - introT; if (left < 1.3) { updatePlayerCamOnly(); var b = smooth(1 - left / 1.3); camera.position.lerp(playCamP, b); camera.quaternion.slerp(playCamQ, b); } if (introT >= introDur) endIntro(); }
  else if (phase === 'cine') { cine.t += dt; samplePath(cine.path, cine.t, _pp, _pl); camera.position.copy(_pp); camera.lookAt(_pl); if (cine.t > cine.path.total - 0.5) fadeTarget = 0; if (cine.t >= cine.path.total) nextShot(); }
  else if (phase === 'play') { camera.position.copy(playCamP); camera.quaternion.copy(playCamQ); if (shakeAmt > 0.001) { camera.position.x += (Math.random() - 0.5) * shakeAmt; camera.position.y += (Math.random() - 0.5) * shakeAmt; camera.rotation.z += (Math.random() - 0.5) * shakeAmt * 0.06; shakeAmt = damp(shakeAmt, 0, 6, dt); } }
  fade = damp(fade, fadeTarget, 7, dt); if (toastT && E.time > toastT) { ui.toast.style.opacity = 0; toastT = 0; }
}
function updatePlayerCamOnly() { var f = P.freeze; P.freeze = true; var l = I.look.x, m = I.look.y; I.look.x = I.look.y = 0; var sv = P.speedNow; updatePlayer(0.0001); P.speedNow = sv; I.look.x = l; I.look.y = m; P.freeze = f; }
function frame(now) {
  requestAnimationFrame(frame); var dt = Math.min(0.05, (now - lastT) / 1000 || 0.016); lastT = now; if (paused) return;
  try { step(dt); renderFrame(); } catch (e) { fail(e); }
  report.frames++; fpsAcc += dt; fpsN++;
  if (fpsN >= 90) { var avg = fpsAcc / fpsN; report.stats.fps = Math.round(1 / avg); fpsAcc = fpsN = 0; if (!AUTOTEST) { if (avg > 0.027 && rScale > 0.5) { slow++; if (slow >= 2) { rScale = Math.max(0.5, rScale - 0.15); resize(); slow = 0; } } else slow = 0; } }
  if (AUTOTEST && report.frames > 320 && !report.done) { report.done = true; report.stats.phase = phase; document.title = 'G3TEST ' + (report.errors.length ? 'FAIL' : 'OK'); }
}
function sceneStats() { var meshes = 0, tris = 0; scene.traverse(function (m) { if ((m.isMesh || m.isPoints || m.isLine) && m.geometry) { meshes++; var g = m.geometry, n = (g.index ? g.index.count : (g.attributes.position ? g.attributes.position.count : 0)) / 3; tris += n * (m.isInstancedMesh ? m.count : 1); } });
  report.stats.drawCalls = meshes; report.stats.triangles = Math.round(tris); report.stats.lights = lightCount; report.stats.colliders = colliders.length; report.stats.zones = zones.length;
  if (meshes > 900) warn('about ' + meshes + ' draw calls: wrap static scenery in E.group() and E.bake() it, or use E.instances()');
  if (tris > 900000) warn('about ' + Math.round(tris / 1000) + 'k triangles: lower segment counts or instance counts');
  if (lightCount > 10) warn(lightCount + ' real point lights: keep 10 or fewer, use E.halo() and glow materials for the rest'); }
function boot() {
  try {
    if (!DEF) throw new Error('game.js did not call Game({...})');
    mood = Object.assign({}, MOODS[DEF.mood] || MOODS['golden-hour'], DEF.moodOverrides || {}); if (DEF.mood && !MOODS[DEF.mood]) warn('unknown mood "' + DEF.mood + '", used golden-hour');
    rng = mulberry(DEF.seed == null ? hashStr(DEF.title || 'g3') : DEF.seed); E.mood = mood;
    scene = E.scene = new T.Scene(); camera = E.camera = new T.PerspectiveCamera(DEF.fov || 68, 1, 0.1, 1200); camera.rotation.order = 'YXZ'; scene.add(camera);
    if (!HEADLESS) { var canvas = buildDom(); isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && window.matchMedia('(pointer:coarse)').matches);
      renderer = E.renderer = new T.WebGLRenderer({ canvas: canvas, antialias: false, powerPreference: 'high-performance' }); renderer.shadowMap.enabled = !!mood.shadows; renderer.shadowMap.type = T.PCFSoftShadowMap; renderer.toneMapping = T.NoToneMapping; renderer.info.autoReset = false;
      ui.root.style.setProperty('--a', DEF.accent || mood.accent || '#fff'); }
    applyMood(); if (!HEADLESS) buildPost();
    if (DEF.build) DEF.build(E);
    setupPlayer(); sceneStats();
    var a = DEF.audio || {}; [].concat(a.ambience || []).forEach(function (k) { if (typeof k === 'string') A.ambience(k); else A.ambience(k[0], k[1]); }); if (a.music) A.music(a.music, a.musicOpts);
    report.ready = true;
    if (HEADLESS) { phase = 'play'; if (DEF.start) DEF.start(E); return; }
    bindInput(ui.canvas); window.addEventListener('resize', resize); resize();
    document.title = DEF.title || 'Game'; ui.title.querySelector('h1').textContent = DEF.title || ''; ui.title.querySelector('p').textContent = DEF.subtitle || '';
    ui.start.querySelector('h1').textContent = DEF.title || ''; ui.start.querySelector('p').textContent = DEF.subtitle || '';
    var coarse = isMobile, hints = coarse ? [['Left thumb', 'Move'], ['Right thumb', 'Look']] : ({ walk: [['WASD', 'Move'], ['Mouse', 'Look'], ['Shift', 'Run'], ['Space', 'Jump']], drive: [['W / S', 'Gas / brake'], ['A / D', 'Steer'], ['Shift', 'Boost'], ['Mouse', 'Look around']], fly: [['Mouse', 'Steer'], ['W / S', 'Throttle'], ['A / D', 'Turn'], ['Space', 'Climb'], ['Shift', 'Boost']] }[P.mode]).slice();
    if (!coarse) { (DEF.controls || []).forEach(function (c) { hints.push(c); }); hints.push(['C', 'Cinematic camera'], ['M', 'Mute']); }
    ui.start.querySelector('.g3-keys').innerHTML = hints.map(function (h) { return '<span><kbd>' + esc(h[0]) + '</kbd>' + esc(h[1]) + '</span>'; }).join('');
    ui.start.querySelector('button').textContent = coarse ? 'Tap to play' : 'Click to play';
    introPath = makePath(DEF.intro && DEF.intro.length ? DEF.intro : defaultIntro()); phase = 'wait'; ui.hud.style.opacity = 0;
    function go() { if (phase !== 'wait') return; audioInit(); if (A.ctx && A.ctx.state === 'suspended') A.ctx.resume(); ui.start.style.opacity = 0; setTimeout(function () { ui.start.style.display = 'none'; }, 600); ui.hud.style.opacity = ''; if (isMobile) enableTouch(); startIntro(); }
    ui.start.addEventListener('click', go); ui.start.addEventListener('touchend', function (e) { e.preventDefault(); enableTouch(); go(); });
    ui.pause.addEventListener('click', function () { setPaused(false); if (!touchMode && ui.canvas.requestPointerLock) { try { var p = ui.canvas.requestPointerLock(); if (p && p.catch) p.catch(function () { }); } catch (e) { } } });
    ui.end.querySelector('button').addEventListener('click', function () { location.reload(); });
    window.addEventListener('error', function (e) { fail(e.error || e.message); });
    if (AUTOTEST) { ui.start.style.display = 'none'; ui.hud.style.opacity = ''; startIntro(); introSkip = true; }
    requestAnimationFrame(frame);
  } catch (e) { fail(e); }
}
report.step = function (dt) { step(dt); report.frames++; };
report.boot = boot; report.pos = function () { return [P.pos.x, P.pos.y, P.pos.z]; };
if (!HEADLESS) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot(); }
})();
