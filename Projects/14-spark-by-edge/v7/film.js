// Spark on YouTube Live, 31 s, in Spark's current look. window.renderAt(t) alone poses every element. PH[k] = start of spoken phrase k (tools/timing7.py).
// One object all the way: the board is the live player, the join card, the floor, the word cloud, the quiz, the chart, the speed round, the AI draft, then the logo caret.
const $ = (s) => document.querySelector(s), P = 1600, LOCKY = 640;
const INK = '#201c31', CREAM = '#fff8e8', BLUE = '#234fc9', YEL = '#ffd64d', CORAL = '#ff8884', C4 = ['#86abff', '#67dcaa', '#ffd64d', '#ff8884'], C4B = ['#2144ac', '#196449', '#765305', '#a42239'];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const bez = (x1, y1, x2, y2) => (x) => {
  if (x <= 0) return 0; if (x >= 1) return 1; let lo = 0, hi = 1, u = x;
  for (let i = 0; i < 24; i++) { u = (lo + hi) / 2; const v = 3 * u * (1 - u) ** 2 * x1 + 3 * u * u * (1 - u) * x2 + u ** 3; if (v < x) lo = u; else hi = u; }
  return 3 * u * (1 - u) ** 2 * y1 + 3 * u * u * (1 - u) * y2 + u ** 3;
};
const OUT = bez(.16, 1, .3, 1), SOFT = bez(.35, 0, .25, 1), CAM = bez(.6, 0, .15, 1), INOUT = bez(.7, 0, .2, 1), IN = bez(.7, 0, .9, .4), POP = bez(.2, 1.7, .4, 1), FLOOD = bez(.3, .3, .3, 1), LIN = (x) => clamp(x);
const seg = (t, a, b, e = LIN) => e(clamp((t - a) / (b - a)));
const bump = (t, a, b) => Math.sin(Math.PI * seg(t, a, b));
const rnd = (i) => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const fr = (t) => Math.floor(t * 30 + 1e-6) / 30; // text changes only on whole frames, so motion blur never double-prints numbers
const el = (parent, cls, html = '', css = '') => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText = css; parent.appendChild(d); return d; };
const show = (d, on) => { d.style.display = on ? '' : 'none'; return on; };
const pose = (d, x, y, z = 0, s = 1, rot = '') => { d.style.transformOrigin = '0 0'; d.style.transform = `translate3d(${x}px,${y}px,${z}px) ${rot} scale(${s}) translate(-50%,-50%)`; };
const WM = [...'SPARK'].map((c) => c + '<b>.</b>').join('');

// ---------- cue sheet
const Q = {
  arrive: PH[1] - .25, two: PH[2] - .06, flood: PH[3] - .12, wipe: PH[4] - .5,
  tap: PH[4] + .62, floor: PH[4] + .86, flip: PH[4] + 1.2, acct: PH[5] - .05,
  cloud: PH[6] - .32, quiz: PH[7] - .3, pick: PH[7] + .72, chart: PH[8] - .06, miss: PH[8] + 1.05,
  speed: PH[9] - .34, win: PH[10] + .62, notes: PH[11] - .3, scan: PH[12] + .1, review: PH[13] - .02, host: PH[13] + .95, grow: PB[0] - .34, squash: PH[14] - .56, mark: PH[14] - .05 };

const NAMES = 'Arjun,Meera,Adil,Sneha,Rahul,Fathima,Nikhil,Anjali,Hamdan,Diya,Vishnu,Aisha,Joel,Lakshmi,Amal,Riya,Sanjay,Nimisha,Faris,Devika,Kiran,Hiba,Rohan,Gopika,Basil,Maria,Aravind,Zara,Yadu,Sana,Neeraj,Tara'.split(',');
const CK = '<svg class="ck" viewBox="0 0 24 24" fill="none" stroke="#201c31" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 13l4.5 4.5L19 7.5"/></svg>';

// ---------- one camera
const KEYS = [
  [0, Q.arrive + .35, { D: 1680, oy: 100 }, bez(.3, .25, .55, 1)],
  [Q.arrive + .35, Q.flood, { yaw: -9, D: 1560 }, SOFT],
  [Q.flood + .5, Q.flood + .6, { yaw: 0, D: 1600, oy: 0 }, LIN],                                   // reset behind the yellow world
  [Q.wipe + .2, Q.wipe + .95, { yaw: 13, pitch: 4, D: 1580, oy: 40 }, CAM],
  [Q.floor, Q.floor + .75, { yaw: 0, pitch: 48, roll: -8, D: 1930, oy: 130 }, CAM],
  [Q.floor + .75, Q.cloud, { roll: 6, D: 1840 }, SOFT],
  [Q.cloud, Q.cloud + .65, { pitch: 0, roll: 0, yaw: 14, D: 1700, oy: 100 }, CAM],
  [Q.cloud + .65, Q.quiz, { yaw: 5, D: 1610 }, SOFT],
  [Q.quiz, Q.quiz + .6, { yaw: -14, D: 1680 }, CAM],
  [Q.quiz + .6, Q.chart, { yaw: -6, D: 1600 }, SOFT],
  [Q.chart, Q.chart + .7, { yaw: -18, D: 1720 }, CAM],
  [Q.chart + .7, Q.speed, { yaw: -5, D: 1600 }, SOFT],
  [Q.speed, Q.speed + .6, { yaw: 12, pitch: 3, D: 1690 }, CAM],
  [Q.speed + .6, Q.win, { yaw: 4, D: 1620 }, SOFT],
  [Q.win, Q.win + .35, { D: 1540 }, OUT],
  [Q.win + .35, Q.notes, { yaw: -5, pitch: 0, D: 1620 }, SOFT],
  [Q.notes, Q.notes + .6, { yaw: 13, D: 1700 }, CAM],
  [Q.notes + .6, Q.review, { yaw: -10, D: 1620 }, SOFT],
  [Q.review, Q.grow, { yaw: 0, D: 1600, oy: 70 }, SOFT],
  [Q.grow, Q.grow + .6, { yaw: -13, D: 1700, oy: 100 }, CAM],
  [Q.grow + .6, Q.squash, { yaw: 7, D: 1600, oy: 80 }, SOFT],
  [Q.squash, Q.squash + .3, { yaw: 0 }, SOFT],
  [Q.squash, Q.mark, { oy: 0 }, SOFT]];
let C;
function camera(t) {
  const c = { yaw: 0, pitch: 0, roll: 0, D: 5300, oy: 0 };
  for (const [a, b, to, e] of KEYS) { if (t <= a) break; const k = seg(t, a, b, e); for (const p in to) c[p] = p === 'D' && a > 0 ? Math.exp(mix(Math.log(c.D), Math.log(to.D), k)) : mix(c[p], to[p], k); }
  const sway = 1 - seg(t, 1.2, Q.arrive + .4, SOFT);
  c.yaw += Math.sin(t * 1.9) * 2.4 * sway; c.pitch += Math.sin(t * 1.4 + 1) * 1.6 * sway; c.roll += Math.sin(t * 1.1 + .4) * 2.5 * sway;
  for (const b of PB) c.D -= 70 * bump(t, b - .02, b + .3) * (1 - seg(t, b, b + .3) * .5);
  return c;
}

// ---------- build: one flat brand colour per scene, with big drifting answer keys
const BG = [['#234fc9', '#2c5ad8', 0], ['#fff8e8', '#f8ebcd', Q.flood + .4], ['#67dcaa', '#7be7b9', Q.cloud, 330], ['#86abff', '#9abaff', Q.quiz, -330], ['#ffd64d', '#ffe07a', Q.speed, 330], ['#ff8884', '#ff9c98', Q.notes, -330], ['#234fc9', '#2c5ad8', Q.grow, 330]].map(([c, d, at, tilt], i) => {
  const l = el($('#bgs'), 'layer', '', `background:${c}`);
  return { l, at, tilt, k: [0, 1, 2, 3].map((j) => ({ d: el(l, 'deco', '', `background:${d};width:${[460, 340, 560, 280][j]}px;height:${[460, 340, 560, 280][j]}px`), x: [-190, 850, 660, 60][j], y: [120 + i * 40, 420, 1390, 1500 - i * 50][j], r: rnd(i * 4 + j) * 60 - 30 })) };
});

// ---------- build: the audience field (some of it stays behind the player: hundreds are watching)
const world = $('#world'), FR = [];
const addF = (cls, html, x, y, z, s, rot) => FR.push({ d: el(world, 'e ' + cls, html), x, y, z, s, rot, chat: cls === 'chat' });
const card = (n, i) => `<div class="av" style="background:${C4[i % 4]}">${n[0]}</div><div class="nm">${n}</div><div class="st">watching</div>`;
const turn = (i) => `rotateY(${(rnd(i + 3) - .5) * 50}deg) rotateX(${(rnd(i + 5) - .5) * 30}deg) rotateZ(${(rnd(i + 7) - .5) * 26}deg)`;
NAMES.concat(NAMES.slice(0, 18)).forEach((n, i) => { const a = i * 2.39996 + .5, r = 430 + rnd(i) * 480; addF('call', card(n, i), 540 + Math.cos(a) * r, 960 + Math.sin(a) * r * 1.45, 1000 + (i * 37 % 50) / 50 * 4000, .9 + rnd(i + 9) * .35, turn(i)); });
NAMES.forEach((n, i) => { const a = i * 2.39996 + 1.9, r = 620 + rnd(i + 60) * 620; addF('call', card(n, i + 1), 540 + Math.cos(a) * r, 960 + Math.sin(a) * r * 1.5, -300 - rnd(i + 61) * 900, .95, turn(i + 50)); });
['Good morning sir', 'Audio clear', 'First!', 'Present sir', 'Hi from Kochi', 'Notes please', 'Attendance', 'Live from Delhi'].forEach((s, i) => {
  const a = i * 2.2 + 1.1; addF('chat', s, 540 + Math.cos(a) * 440, 960 + Math.sin(a) * 760, 1900 + i * 330, 1.05, `rotateY(${Math.cos(a) * -22}deg) rotateZ(${(rnd(i) - .5) * 14}deg)`);
});
const hook = el($('#over'), 'e serif', `Teach live on<br><i style="color:${YEL}">YouTube?</i>`, `font-size:214px;text-align:center;line-height:.9;color:${CREAM}`);

// ---------- build: the board and its skins
const board = el(world, 'w'), shade = el(board, 'e'), plate = el(board, 'e', '<div id="plN"></div><div id="plS"></div><div id="plB"></div><div id="plI"></div>'); plate.id = 'plate'; shade.id = 'shade';
const skin = (html, cls = '') => el(board, 'e skin ' + cls, html);
const LEAF = '<svg viewBox="0 0 120 120" width="200" height="200"><path d="M18 102C10 46 46 14 106 14c2 62-30 94-76 80" fill="#16845a"/><path d="M16 108C34 74 58 52 88 34" stroke="#c7f3dd" stroke-width="6" fill="none" stroke-linecap="round"/></svg>';
const sLive = skin(`<div style="left:34px;top:34px;width:792px;height:446px;border-radius:28px;background:#c7f3dd;overflow:hidden">
 <div class="serif abs" style="left:40px;top:98px;font-size:100px">Photo-<br>synthesis</div><div class="abs" style="left:396px;top:84px">${LEAF}</div>
 <svg class="abs" style="right:14px;bottom:0" width="220" height="262" viewBox="0 0 210 250"><path d="M8 250c0-72 40-104 97-104s97 32 97 104z" fill="#234fc9"/><circle cx="105" cy="86" r="54" fill="#b87a58"/><path d="M50 84c-4-50 26-70 56-70 34 0 60 22 54 70-10-22-30-34-56-34s-46 12-54 34z" fill="#201c31"/></svg>
 <div class="abs" style="left:28px;top:26px;background:#e02f2f;color:#fff;border-radius:10px;padding:5px 18px;font-size:29px;font-weight:800;letter-spacing:.05em">LIVE</div>
 <div class="abs" style="left:0;bottom:0;height:9px;width:100%;background:#e02f2f"></div></div>
 <div style="left:48px;top:504px;font-size:46px;font-weight:700">Class 8 Science · Live</div><div id="wt" style="left:48px;top:562px;font-size:33px;font-weight:600;color:#565064"></div>
 <div style="left:34px;top:628px;width:792px;height:378px;border-radius:28px;background:#f6edd9"></div><div class="lbl" style="left:64px;top:652px">Live chat</div>
 ${[['Meera', 'Yes sir', 1], ['Adil', 'Ok sir', 2]].map(([n, m, i]) => `<div id="cm${i}" style="left:64px;top:${624 + i * 100}px;display:flex;gap:22px;align-items:center;font-size:42px"><span style="width:70px;height:70px;border-radius:18px;background:${C4[i + 1]};display:grid;place-items:center;font-weight:800;font-size:36px">${n[0]}</span><span style="color:#565064;font-weight:600">${n}</span><span style="font-weight:700">${m}</span></div>`).join('')}`);
const sJoin = skin(`<div class="wm" style="left:54px;top:66px;font-size:62px">${WM}</div><div class="serif" style="left:54px;top:176px;font-size:130px">Join your class</div>
 <div class="lbl" style="left:54px;top:346px">Game PIN</div><div class="field" style="top:394px"></div><div class="lbl" style="left:54px;top:562px">Name or nickname</div><div class="field" style="top:610px;font-size:56px;font-weight:700;line-height:122px;text-align:center"><span id="jn"></span></div>
 <div class="btn" id="jb" style="left:54px;top:808px;width:752px;height:140px;font-size:54px">Join game &nbsp;→</div>`);
const PX = [-372, -232, -92, 92, 232, 372], PIN = '482913', pin = [...PIN].map((c) => el(board, 'e dg', c));
const sCloud = skin('<div class="lbl" style="left:54px;top:62px">Class word cloud</div><div class="serif" style="left:54px;top:108px;font-size:90px">What does a plant need?</div>');
const CLOUD = [['sunlight', 0, -196, 136, 96, 0, 0], ['water', -186, -14, 106, 64, .1, 1], ['CO₂', 206, -14, 92, 41, .2, 2], ['chlorophyll', -134, 138, 76, 30, .3, 3], ['soil', 262, 138, 70, 22, .38, 0], ['air', -312, 266, 58, 14, .46, 2], ['leaves', -74, 266, 58, 11, .52, 1], ['minerals', 218, 266, 58, 5, .58, 0], ['warmth', 0, 384, 54, 3, .64, 3]]
  .map(([w, x, y, s, n, a, c]) => ({ d: el(board, 'e word', `${w}<small>${n}</small>`, `font-size:${s}px;background:${C4[c]}`), x, y, a }));
const sQuiz = skin(`<div class="pill" style="left:48px;top:58px">Question 1 of 5</div>
 <div style="right:214px;top:44px;text-align:right"><div id="an" style="font-size:62px;font-weight:800;line-height:.95"></div><div style="font-size:28px;font-weight:600;color:#ccd4ef">of 286 answered</div></div>
 <svg style="right:48px;top:34px" width="136" height="136" viewBox="0 0 132 132"><circle cx="66" cy="66" r="56" fill="#232943" stroke="#2a3352" stroke-width="13"/><circle id="ring" cx="66" cy="66" r="56" fill="none" stroke="#86abff" stroke-width="13" transform="rotate(-90 66 66)" stroke-dasharray="352"/></svg><div id="sec" style="right:48px;top:66px;width:136px;text-align:center;font-size:58px;font-weight:800;line-height:70px"></div>
 <div class="q" style="left:48px;top:208px">Which part of a plant<br>absorbs light?</div>
 ${['Leaf', 'Root', 'Stem'].map((s, i) => `<div class="opt" id="o${i}" style="top:${410 + i * 150}px;background:${C4[i]};border-color:${C4B[i]}"><span class="key">${'ABC'[i]}</span>${s}</div>`).join('')}
 <div style="left:48px;top:900px;display:flex;gap:16px"><div class="ctl">Pause timer</div><div class="ctl">Add 15 seconds</div><div class="ctl">Reveal answer now</div></div>`, 'dark');
const sChart = skin('<div class="pill" style="left:48px;top:42px;font-size:28px;padding:9px 24px">Which part of a plant absorbs light?</div>', 'dark');
const TILES = NAMES.map((n, i) => {
  const d = el(board, 'w'), f = el(d, 'face ff', `<div class="av" style="background:${C4[i % 4]};opacity:.75">${n[0]}</div><div class="nm">${n}</div><div class="st">watching</div>`);
  const b = el(d, 'face bf', `<div class="pe"></div><div class="av" style="background:#fff8e8">${n[0]}</div>${CK}<div class="nm">${n}</div>`), c = i % 4, r = i >> 2;
  return { d, f, b, pe: b.querySelector('.pe'), ck: b.querySelector('.ck'), col: C4[(c + r) % 4], gx: (c - 1.5) * 203, gy: (r - 3.5) * 120, flip: Q.flip + Math.hypot(c, r * .9) * .15 + rnd(i + 40) * .12, i };
});
[...TILES].sort((a, b) => rnd(a.i + 77) - rnd(b.i + 77)).forEach((T, k) => {
  const g = k < 19 ? 0 : k < 30 ? 1 : 2, n = k - [0, 19, 30][g];
  T.g = g; T.n = n; T.cx = (g - 1) * 278 + (n % 2 ? 61 : -61); T.cy = 372 - (n >> 1) * 71; T.go = Q.chart + (n >> 1) * .04 + (n % 2) * .02 + g * .05; T.w = CLOUD[k % CLOUD.length];
});
const NUM = [170, 98, 18].map((n, g) => ({ d: el(board, 'e num'), l: el(board, 'e lab', ['A · Leaf ✓', 'B · Root', 'C · Stem'][g]), n, x: (g - 1) * 278, y: 372 - Math.ceil([19, 11, 2][g] / 2) * 71 - 16 }));
// speed round
const sSpeed = skin('<div class="pill" style="left:48px;top:58px">Speed quiz</div><div class="pill" style="right:48px;top:58px;background:#ffd64d;border-color:#ffd64d;color:#201c31">No timer</div><div class="q" style="left:48px;top:176px">Which gas do plants<br>give out?</div>', 'dark');
const ROWS = [['Adil', 'Nitrogen', 0], ['Sneha', 'Carbon dioxide', 0], ['Fathima', 'Oxygen', 1]].map(([n, a, ok], i) => {
  const d = el(board, 'e row', `${ok ? '<div class="fill" id="wf"></div>' : ''}<span style="left:26px;top:28px;width:78px;height:78px;border-radius:18px;background:${C4[[0, 2, 3][i]]};color:${INK};display:grid;place-items:center;font-size:42px;font-weight:800">${n[0]}</span><span class="rn" style="left:132px;top:14px">${n}</span><span class="ra" style="left:132px;top:74px;font-size:33px;font-weight:600;color:#ccd4ef">${a}</span><span class="rr" style="right:32px;top:${ok ? 40 : 38}px;font-size:${ok ? 40 : 34}px;color:${INK};${ok ? '' : `background:${CORAL};border-radius:30px;padding:4px 24px`}">${ok ? 'First correct!' : 'Try again'}</span>`);
  return { d, ok, at: Q.speed + .42 + [0, .42, 0][i], y: [-62, 92, 246][i], n: d.querySelector('.rn'), a: d.querySelector('.ra'), r: d.querySelector('.rr') };
}); ROWS[2].at = Q.win;
const big = el(board, 'e', '+1,000', `font-size:250px;font-weight:900;letter-spacing:-.05em;line-height:.9;color:${YEL}`);
const closed = el(board, 'e', 'points. Round closed.', 'font-size:44px;font-weight:700;color:#fbf8ed'), tip = el(board, 'e', 'Wrong? Try again.<br>First correct answer closes the round.', 'font-size:38px;font-weight:600;line-height:1.3;text-align:center;color:#ccd4ef'), csv = el(board, 'e ctl', 'Download results (CSV)', 'font-size:34px');
// AI draft
const sAi = skin(`<div class="abs" style="left:54px;top:62px;width:104px;height:104px;border-radius:50%;background:conic-gradient(#86abff 0 25%,#67dcaa 25% 50%,#ffd64d 50% 75%,#ff8884 75%)" id="orb"></div><div class="serif" style="left:186px;top:58px;font-size:80px">Create a quiz with AI</div><div id="af" style="left:188px;top:134px;font-size:33px;font-weight:600;color:#565064"></div>
 <div id="nt" style="left:54px;top:206px;width:752px;height:780px;border-radius:24px;background:#f6edd9;overflow:hidden"><div class="serif abs" style="left:40px;top:40px;font-size:92px">Photosynthesis</div>${Array.from({ length: 13 }, (_, i) => `<div class="abs" style="left:42px;top:${168 + i * 44}px;height:17px;border-radius:8px;width:${i % 5 === 4 ? 330 : 570 + rnd(i) * 90}px;background:#d7c9ad"></div>`).join('')}</div>
 <div id="beam" style="left:30px;top:206px;width:800px;height:14px;border-radius:8px;background:var(--spec)"></div>`);
const CARDS = ['Where does photosynthesis happen?', 'Which gas do plants take in?', 'What gives leaves their colour?'].map((q, i) => {
  const d = el(board, 'e qc', `<div style="left:30px;top:26px;font-size:29px;font-weight:700;color:#565064">Question ${i + 1}</div><div class="tag t1" style="background:#fffdf6">AI draft</div><div class="tag t2" style="background:${INK};color:#fff">Checked ✓</div><div style="left:30px;top:90px;font-size:43px;font-weight:700;letter-spacing:-.02em">${q}</div>`, `background:${['#dae7ff', '#c7f3dd', '#ffe1aa'][i]}`);
  return { d, y: -216 + i * 206, at: Q.scan + .34 + i * .3, ck: Q.review + .12 + i * .2, a: d.querySelector('.t1'), b: d.querySelector('.t2') };
});
const hostB = el(board, 'e btn', 'Create game room &nbsp;→', 'width:752px;height:136px;font-size:52px');

// what changes: the board becomes the four brand stripes, one per spoken benefit
const sGrow = skin('', 'grow'), DOT = (i) => `<i class="dt" style="left:${8 + i % 3 * 58}px;top:${8 + (i / 3 | 0) * 58}px">✓</i>`;
const SLAB = [['More<br>engagement', Array.from({ length: 9 }, (_, i) => DOT(i)).join('')],
  ['Better<br>interaction', '<div class="bb" style="left:0;top:8px;background:#fffdf6;border-radius:26px 26px 26px 4px">?</div><div class="bb" style="left:62px;top:96px;background:#201c31;color:#fff;border-radius:26px 26px 4px 26px">✓</div>'],
  ['Students<br>learn more', [44, 82, 124, 172].map((h, i) => `<div class="br" style="left:${4 + i * 46}px;height:${h}px"></div>`).join('')],
  ['Your channel<br>grows', '<div class="pl"><svg width="66" height="66" viewBox="0 0 24 24"><path d="M6 3.5v17l15-8.500z" fill="#fff"/></svg></div><svg class="up" width="76" height="92" viewBox="0 0 38 46" fill="none" stroke="#201c31" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 41V7M6 19L19 6l13 13"/></svg>']].map(([h, ic], i) => {
  const d = el(sGrow, 'slab', `<div class="serif tx">${h}</div>`, `top:${i * 260}px;background:${C4[i]}`), k = el(board, 'e ic', ic); return { d, tx: d.firstChild, k, at: PB[i], y: -390 + i * 260 };
});

// ---------- headlines (masked in, masked out)
const HEAD = [];
const head = (html, a, o, size = 170, color = INK, top = 268) => { const m = el($('#over'), 'mask', '', `top:${top}px;height:${size * 1.16}px`); HEAD.push({ d: el(m, 'serif', html, `font-size:${size}px;line-height:${size * 1.08}px;color:${color}`), a, o }); return HEAD[HEAD.length - 1].d; };
const IT = (s, c) => `<i style="color:${c}">${s}</i>`;
head(`<span id="hn"></span> ${IT('watching.', YEL)}`, PH[1] - .05, Q.two - .04, 190, CREAM); head(`2 ${IT('replies.', YEL)}`, Q.two + .04, Q.flood + .3, 210, CREAM);
head(`<span id="jc"></span> ${IT('joined.', BLUE)}`, Q.flip - .1, Q.cloud + .14, 210); head('No account needed', Q.acct, Q.cloud + .1, 60, INK, 510).style.cssText += ';font-family:SS;letter-spacing:0;font-weight:700';
head('Word <i>cloud.</i>', Q.cloud + .22, Q.quiz + .12, 200); head('Timed <i>quiz.</i>', Q.quiz + .2, Q.chart + .06, 200); head('See what they <i>missed.</i>', Q.chart + .14, Q.speed + .1, 136);
head('Speed <i>round.</i>', Q.speed + .18, Q.win + .02, 200); head('First correct <i>wins.</i>', Q.win + .08, Q.notes + .1, 156);
head('No time to <i>prepare?</i>', Q.notes + .18, PH[12] - .02, 142); head('AI <i>drafts</i> it.', PH[12] + .06, Q.review - .02, 200); head('You check. You <i>host.</i>', Q.review + .06, Q.grow + .1, 142); head(`What ${IT('changes?', YEL)}`, Q.grow + .2, Q.squash + .16, 186, CREAM);

// ---------- build: the yellow world (the lobby PIN)
const mw = $('#mw'), REELS = PX.map((x) => Array.from({ length: 10 }, (_, n) => ({ d: el(mw, 'e dg', n), n, x })));
const one = el(el($('#mt'), 'mask', '', 'top:400px;height:260px'), 'serif', 'One <i>PIN.</i>', `font-size:230px;line-height:240px;color:${INK}`);
const chip = el($('#mt'), 'e', 'Pinned in the live chat', `left:540px;top:1166px;font-size:46px;font-weight:700;color:#fff;background:${BLUE};border-radius:20px;padding:20px 44px`);
const chip2 = el($('#mt'), 'e', `<div style="width:214px;height:214px">${QR}</div><div style="font-size:44px;font-weight:700;line-height:1.15">or share the link,<br>or scan the code</div>`, `left:540px;top:1402px;display:flex;gap:40px;align-items:center;background:#fffdf6;border-radius:32px;padding:30px 48px 30px 30px;box-shadow:12px 12px 0 ${INK}`);

// ---------- build: lockup
const RINGS = [CORAL, C4[1], C4[0]].map((c) => el($('#rings'), 'ring', '', `background:${c}`));
const end = $('#end'); end.style.background = CREAM;
const lock = el(end, 'layer'), wm = el(lock, 'e wm', WM, `font-size:228px;line-height:270px;left:540px;top:${LOCKY}px;transform:translate(-50%,-50%);padding:0 10px`);
const by = el(lock, 'e', '<span style="font-size:60px;font-weight:600;color:#565064;margin-right:26px">by</span><span style="background:#0d0c2b;border-radius:26px;padding:20px 34px;display:inline-flex"><img src="edge-wordmark.png" style="height:104px"></span>', 'left:540px;top:852px;display:flex;align-items:center');
const endM = (html, top, h, css) => el(el(lock, 'mask', '', `top:${top}px;height:${h}px`), 'serif', html, css);
const tg1 = endM('Make every live class', 1004, 150, 'font-size:134px;line-height:142px'), tg2 = endM(`<i style="color:${BLUE}">engaging.</i>`, 1138, 210, 'font-size:186px;line-height:192px');
const url = el(lock, 'e btn', 'spark.myst.international', 'left:540px;top:1432px;font-size:50px;padding:26px 54px');
const bars = [0, 1].map((s) => C4.map((c, i) => el(lock, 'abs', '', `left:${i * 270}px;${s ? 'bottom' : 'top'}:0;width:271px;height:${s ? 230 : 150}px;background:${c};transform-origin:50% ${s ? 100 : 0}%`)));

const rise = (d, t, a, o) => { const k = seg(t, a, a + .34, OUT), q = o ? seg(t, o - .16, o, IN) : 0; if (show(d.parentNode, t > a && q < 1)) d.style.transform = `translateY(${(1 - k) * 110 - q * 110}%)`; };
const SPIN = [[Q.quiz, 1], [Q.speed, -1], [Q.notes, 1], [Q.grow, -1]];
const mid = (a) => { let lo = a, hi = a + .56; for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (seg(m, a, a + .56, INOUT) < .5) lo = m; else hi = m; } return hi; }; // the instant a spin is edge-on
const tq = mid(Q.quiz), ts = mid(Q.speed), tn = mid(Q.notes), tg = mid(Q.grow), F = Q.flood, M = Q.mark;

// tiles step back wherever a headline needs clean colour behind it
const hush = (f, d, t) => { const s = P / d, x = Math.abs((f.x - 540) * s) - 150 * s * f.s + 60, y = 960 + C.oy + (f.y - 960) * s, box = (cy, hw, hh) => clamp(Math.max((x - hw) / 110, (Math.abs(y - cy) - 60 * s * f.s - hh + 40) / 90)); return mix(box(920, 430, 230), box(370, 470, 150), seg(t, 1.5, 1.95)); };

window.renderAt = (t) => {
  C = camera(t); world.style.transform = `translate3d(540px,${960 + C.oy}px,${P - C.D}px) rotateX(${C.pitch}deg) rotateZ(${C.roll}deg) rotateY(${C.yaw}deg) translate3d(-540px,-960px,0)`;
  // --- backgrounds: each new colour is wiped in behind a four-colour blade
  let bl = null;
  BG.forEach((b, i) => {
    const k = b.tilt ? seg(fr(t), b.at - .06, b.at + .46, bez(.5, .1, .4, 1)) : +(t >= b.at), nx = BG[i + 1];
    if (!show(b.l, k > 0 && !(nx && t > nx.at + .5))) return;
    const x = mix(-900, 1500, k); b.l.style.clipPath = k >= 1 ? 'none' : `polygon(-10px 0,${x + b.tilt}px 0,${x - b.tilt}px 1920px,-10px 1920px)`; if (k < 1) bl = [x, b.tilt];
    b.k.forEach((q, j) => { q.d.style.transform = `translate(${q.x + (j % 2 ? -1 : 1) * 16 * (t - b.at)}px,${q.y - 26 * (t - b.at)}px) rotate(${q.r + 7 * (t - b.at)}deg)`; });
  });
  if (show($('#blade'), !!bl)) { $('#blade').style.transformOrigin = '0 50%'; $('#blade').style.transform = `translate(${bl[0] - 2}px,-490px) rotate(${Math.atan(bl[1] / 960)}rad)`; }

  // --- audience field
  for (const f of FR) {
    const d = C.D - f.z; if (!show(f.d, t < F + .5 && d > 130)) continue;
    const b = Math.max(0, Math.abs(d - 1500) - 900) / (d < 1500 ? 60 : 900);
    f.d.style.opacity = clamp((4600 - d) / 900) * clamp((d - 130) / 260) * (f.chat ? clamp((2000 - d) / 300) : 1) * (f.z < 0 ? .8 : 1) * hush(f, d, t);
    f.d.style.filter = b > .4 ? `blur(${b.toFixed(2)}px)` : ''; pose(f.d, f.x, f.y, f.z, f.s, f.rot);
  }
  const he = Q.arrive + .02, hd = mix(mix(1960, 1640, seg(t, 0, he - .3)), 240, seg(t, he - .3, he, bez(.6, 0, .8, .6)));
  if (show(hook, t < he)) { pose(hook, 540, 920, 0, P / hd, `rotate(${C.roll}deg)`); hook.style.opacity = clamp((hd - 420) / 800); }

  // --- board
  const sq = seg(t, Q.squash, M, bez(.75, 0, .75, .6)), qx = mix(1, 14 / 860, sq), qy = mix(1, 270 / 1040, sq), ar = seg(t, he - .06, he + .42, bez(.25, .6, .3, 1));
  let ry = 0, spin = 0; for (const [a, s] of SPIN) { const k = seg(t, a, a + .56, INOUT); if (k > 0 && k < 1) { ry = k < .5 ? k * 180 * s : (k - 1) * 180 * s; spin = Math.sin(Math.PI * k); } }
  if (show(board, ar > 0 && t < M && !(t > F + .5 && t < Q.wipe))) {
    board.style.transform = `translate3d(540px,${mix(960, LOCKY, sq) + (1 - ar) * 620}px,${-spin * 260}px) rotateX(${(1 - ar) * -50}deg) rotateY(${ry}deg) scale3d(${qx},${qy},1)`;
    const un = t < Q.wipe ? 1 : seg(t, Q.wipe + .28, Q.wipe + .74, OUT), clip = un < 1 ? `inset(${(1 - un) * 520}px ${(1 - un) * 60}px round 44px)` : 'none';
    plate.style.transform = 'translate(-50%,-50%)'; plate.style.opacity = un > 0 ? 1 : 0; plate.style.clipPath = clip;
    if (show(shade, un > 0 && sq < .5)) { shade.style.transform = `translate3d(${22 * (1 - sq * 2)}px,${22 * (1 - sq * 2)}px,-14px) translate(-50%,-50%)`; shade.style.clipPath = clip; }
    $('#plN').style.clipPath = `circle(${t < Q.cloud + .5 ? 900 * seg(t, Q.floor, Q.floor + .22, SOFT) * (1 - seg(t, Q.cloud + .06, Q.cloud + .34, SOFT)) : (t >= tq && t < tn) || t >= tg ? 1500 : 0}px at 430px ${t < Q.cloud ? 878 : 520}px)`;
    $('#plS').style.opacity = t < Q.wipe || t >= tg ? 0 : 1; $('#plI').style.opacity = seg(sq, .5, .9);
    const sk = (d, a, b, fadeIn = 0, fadeOut = 0) => { if (!show(d, t >= a && t < b)) return false; d.style.transform = 'translate3d(0,0,2px) translate(-50%,-50%)'; d.style.opacity = (fadeIn ? seg(t, a, a + fadeIn) : 1) * (fadeOut ? 1 - seg(t, b - fadeOut, b) : 1); return true; };
    // live player
    if (sk(sLive, 1.1, F + .6)) {
      $('#wt').textContent = `${Math.round(412 * seg(fr(t), PH[1] - .1, PH[1] + .75, OUT))} watching now`;
      [1, 2].forEach((i) => { const k = seg(t, Q.two + .05 + (i - 1) * .3, Q.two + .35 + (i - 1) * .3, OUT); $('#cm' + i).style.opacity = k; $('#cm' + i).style.transform = `translateY(${(1 - k) * 40}px)`; });
    }
    // join card
    if (sk(sJoin, Q.wipe + .5, Q.floor + .12, .14, .12)) {
      const n = Math.round(7 * seg(fr(t), Q.tap - .46, Q.tap - .12)); $('#jn').textContent = 'Fathima'.slice(0, n); $('#jb').style.transform = `scale(${1 - .06 * bump(t, Q.tap - .06, Q.tap + .16)})`; $('#jb').style.filter = `brightness(${1 + .4 * bump(t, Q.tap, Q.tap + .24)})`;
    }
    const pk = seg(t, Q.wipe + .06, Q.wipe + .6, INOUT);
    pin.forEach((d, i) => { if (show(d, t >= Q.wipe && t < Q.floor + .12)) { d.style.opacity = 1 - seg(t, Q.floor, Q.floor + .12); pose(d, PX[i] * mix(1, .52, pk), mix(0, -62, pk), 4, mix(1, .42, pk)); } });
    // 32 student tiles: floor -> cloud, then quiz -> chart
    let joined = 0;
    for (const T of TILES) {
      const up = seg(t, Q.floor + .1 + T.i * .006, Q.floor + .4 + T.i * .006, OUT), fl = seg(t, T.flip, T.flip + .3, SOFT); if (fr(t) > T.flip + .13) joined++;
      const inC = seg(t, Q.cloud + .04 + rnd(T.i) * .12, Q.cloud + .42 + rnd(T.i) * .14, INOUT), k = seg(t, T.go, T.go + .5, SOFT), second = t > Q.chart - .1;
      if (!show(T.d, second ? k > 0 && t < ts : up > 0 && inC < .9)) continue;
      const arc = Math.sin(Math.PI * (second ? k : inC)), pch = T.g ? seg(t, Q.miss + rnd(T.i) * .12, Q.miss + .18 + rnd(T.i) * .12) : 0, push = T.g ? 46 * seg(t, Q.miss + .04, Q.miss + .3, POP) : 0;
      if (second) T.d.style.transform = `translate3d(${mix((rnd(T.i + 31) - .5) * 640, T.cx, k)}px,${mix(-45 + T.g * 150, T.cy, k)}px,${12 + T.n * .4 + arc * (90 + T.n * 22) + push}px) rotateX(180deg) rotateZ(${arc * (rnd(T.i + 4) - .5) * 60}deg) scale(${mix(.34, .63, k)})`;
      else T.d.style.transform = `translate3d(${mix(T.gx, T.w.x, inC)}px,${mix(T.gy, T.w.y, inC)}px,${mix(4, 12, up) + Math.sin(Math.PI * fl) * 130 + arc * (140 + rnd(T.i + 20) * 260)}px) rotateX(${180 * fl}deg) rotateZ(${arc * (rnd(T.i + 4) - .5) * 90}deg) scale(${mix(mix(.6, 1, up), .02, inC)})`;
      T.f.style.opacity = up; T.b.style.opacity = second ? clamp(k * 12) : 1; T.b.style.background = second ? C4[T.g] : T.col; T.pe.style.opacity = second ? pch : 0; T.ck.style.opacity = second && T.g ? 0 : 1;
    }
    $('#jc').textContent = Math.round(joined / 32 * 286);
    // word cloud
    sk(sCloud, Q.cloud + .16, tq, .16);
    for (const w of CLOUD) { const a = Q.cloud + .3 + w.a * 1.05, k = seg(t, a, a + .34, POP); if (show(w.d, t > a && t < tq)) { const grow = w.a < .25 ? .08 * seg(t, a + .3, tq, SOFT) : 0; pose(w.d, w.x, w.y, 8 + 34 * (1 - w.a), mix(.2, .94 + grow, k)); w.d.style.opacity = seg(t, a, a + .06); } }
    // timed quiz
    if (sk(sQuiz, tq, Q.chart + .34, 0, .2)) {
      const T = fr(t), left = (x) => clamp(20 - (x - tq) * 5.2, 11, 20), tap = seg(t, Q.pick, Q.pick + .2, OUT); $('#ring').style.strokeDashoffset = 352 * (1 - left(t) / 20); $('#sec').textContent = Math.ceil(left(T)); $('#an').textContent = Math.round(286 * seg(T, tq + .25, Q.chart - .12, bez(.3, 0, .5, 1)));
      for (let i = 0; i < 3; i++) { const o = $('#o' + i), a = seg(t, tq + .06 + i * .07, tq + .36 + i * .07, POP); o.style.transform = `translateX(${(1 - a) * 160}px) scale(${i ? 1 : 1 - .05 * bump(t, Q.pick - .07, Q.pick + .15)})`; o.style.opacity = clamp(a * 3) * (i ? mix(1, .5, tap) : 1); o.style.boxShadow = i ? '' : `0 0 0 ${8 * tap}px ${CREAM}`; }
    }
    sk(sChart, Q.chart + .3, ts, .16);
    NUM.forEach((N, g) => {
      const a = seg(t, Q.chart + .46 + g * .06, Q.chart + .76 + g * .06, OUT), on = a > 0 && t < ts;
      if (show(N.d, on)) { N.d.textContent = Math.round(N.n * seg(fr(t), Q.chart + .34, Q.chart + .9, OUT)); N.d.style.color = g && t > Q.miss + .06 ? CORAL : '#fbf8ed'; N.d.style.opacity = a; pose(N.d, N.x, N.y + (1 - a) * 40, 14, 1 + (g ? .34 * bump(t, Q.miss + .06, Q.miss + .4) : 0)); }
      if (show(N.l, on)) { N.l.style.opacity = a; pose(N.l, N.x, 456, 14); }
    });
    // speed round: wrong answers can retry; the first correct one takes the top row and closes the round
    sk(sSpeed, ts, tn); const mv = seg(t, Q.win + .22, Q.win + .52, INOUT), out = seg(t, Q.win + .16, Q.win + .42, IN);
    ROWS.forEach((R) => {
      const k = seg(t, R.at, R.at + .28, OUT); if (!show(R.d, k > 0 && t >= ts && t < tn && (R.ok || out < 1))) return; const bad = R.ok ? 0 : seg(t, R.at + .26, R.at + .34);
      const shake = R.ok ? 0 : Math.sin((t - R.at - .26) * 70) * 14 * bad * (1 - seg(t, R.at + .3, R.at + .56));
      pose(R.d, (1 - k) * 320 + shake - (R.ok ? 0 : out * 260), R.y - (R.ok ? mv * 308 : 0), 8 + (R.ok ? 60 * bump(t, Q.win, Q.win + .5) + 24 : 0)); R.d.style.opacity = k * (R.ok ? 1 : 1 - out); R.r.style.opacity = R.ok ? seg(t, Q.win + .12, Q.win + .2) : bad;
      if (R.ok) { const f = seg(t, Q.win + .04, Q.win + .26, OUT); $('#wf').style.clipPath = `circle(${f * 800}px at 62px 66px)`; R.n.style.color = R.a.style.color = f > .3 ? INK : ''; }
    });
    if (show(tip, t >= ts && out < 1 && t < tn)) { tip.style.opacity = 1 - out; pose(tip, 0, 414, 6); }
    const bk = seg(t, Q.win + .42, Q.win + .68, OUT);
    if (show(big, bk > 0 && t < tn)) { pose(big, 0, 128, 20 + (1 - bk) * 420, 1 + .05 * bump(t, Q.win + .66, Q.win + .9), `rotate(${(1 - bk) * -12}deg)`); big.style.opacity = seg(t, Q.win + .42, Q.win + .5); }
    [[closed, 300, .74], [csv, 420, .9]].forEach(([d, y, a]) => { const k = seg(t, Q.win + a, Q.win + a + .26, OUT); if (show(d, k > 0 && t < tn)) { d.style.opacity = k; pose(d, 0, y + (1 - k) * 40, 8); } });
    // notes -> AI draft -> checked -> host. The notes are eaten by the beam, question cards land where it has passed
    if (sk(sAi, tn, tg)) {
      const y = 806 * seg(t, Q.scan - .05, Q.scan + 1.0, SOFT); $('#nt').style.clipPath = `inset(${y}px 0 0 0)`; show($('#nt'), y < 780); $('#beam').style.transform = `translateY(${y - 7}px)`; $('#beam').style.opacity = seg(t, Q.scan - .1, Q.scan) * (1 - seg(y, 740, 800));
      $('#orb').style.transform = `rotate(${(t - tn) * 260}deg)`; $('#af').textContent = fr(t) < Q.scan + 1 ? 'From lesson-notes.pdf' : fr(t) < Q.review ? '3 questions drafted' : 'Review, edit, then host';
    }
    CARDS.forEach((c, i) => { const k = seg(t, c.at, c.at + .36, OUT), ck = seg(t, c.ck, c.ck + .1); if (!show(c.d, k > 0 && t < tg)) return; pose(c.d, 0, c.y + (1 - k) * 60, mix(10, 24, k) * (1 - sq), mix(.8, 1, k) * (1 + .05 * bump(t, c.ck, c.ck + .22)), `rotateX(${(1 - k) * -60}deg)`); c.d.style.opacity = seg(t, c.at, c.at + .1) * (1 - seg(sq, .5, .9)); c.a.style.opacity = 1 - ck; c.b.style.opacity = ck; });
    const hk = seg(t, Q.review + .45, Q.review + .75, POP); if (show(hostB, hk > 0 && t < tg)) { hostB.style.opacity = seg(t, Q.review + .45, Q.review + .53) * (1 - seg(sq, .5, .9)); hostB.style.filter = `brightness(${1 + .4 * bump(t, Q.host, Q.host + .24)})`; pose(hostB, 0, 398, 26 * (1 - sq), mix(.7, 1, hk) * (1 - .07 * bump(t, Q.host - .05, Q.host + .16))); }
  }
  // --- benefits
  if (board.style.display !== 'none') {
    const gone = 1 - seg(sq, .6, .95);
    if (show(sGrow, t >= tg && t < M)) { sGrow.style.transform = 'translate3d(0,0,2px) translate(-50%,-50%)'; sGrow.style.opacity = gone; }
    SLAB.forEach((s, i) => {
      const a = seg(t, s.at - .1, s.at + .22, OUT), p = seg(t, s.at, s.at + .34, POP), b = (d, j, st, e = POP) => seg(t, s.at + .12 + j * st, s.at + .4 + j * st, e);
      s.d.style.clipPath = `inset(0 ${(1 - a) * 100}% 0 0)`; s.tx.style.transform = `translateX(${(1 - a) * -120}px)`;
      if (!show(s.k, t >= tg && t < M && p > 0)) return; pose(s.k, 292, s.y, 4 + 44 * (1 - sq) * p, mix(.5, 1, p)); s.k.style.opacity = seg(t, s.at, s.at + .06) * gone;
      [...s.k.children].forEach((c, j) => {
        if (i === 0) { const on = fr(t) > s.at + .1 + j * .06; c.style.background = on ? INK : "#fffdf6"; c.style.color = on ? "#fff" : "transparent"; }
        if (i === 1) c.style.transform = `scale(${b(c, j, .24)})`;
        if (i === 2) c.style.transform = `scaleY(${b(c, j, .09)})`;
        if (i === 3) c.style.transform = j ? `translateY(${(1 - b(c, 1, .12)) * 70 - 10 * Math.abs(Math.sin((t - s.at) * 5)) * seg(t, s.at + .5, s.at + .7)}px)` : '';
        if (i === 3 && j) c.style.opacity = seg(t, s.at + .24, s.at + .32);
      });
    });
  }
  $('#hn').textContent = Math.round(412 * seg(fr(t), PH[1] - .1, PH[1] + .75, OUT));
  for (const h of HEAD) rise(h.d, t, h.a, h.o);

  // --- brand-colour rings lead both floods
  const r0 = t < 12 ? F - .04 : M; RINGS.forEach((d, i) => { const k = seg(t, r0 + i * .04, r0 + i * .04 + .37, FLOOD); if (show(d, k > 0 && t < r0 + .56)) { if (!i) d.style.background = t < 12 ? CORAL : YEL; d.style.top = (t < 12 ? 860 : LOCKY - 100) + 'px'; d.style.transform = `scale(${k * 15})`; } });

  // --- yellow world: the PIN
  const fl = seg(t, F + .08, F + .45, FLOOD), wi = seg(fr(t), Q.wipe, Q.wipe + .4, bez(.45, .05, .5, 1)), wx = mix(1620, -640, wi), TH = Math.tan(20 * Math.PI / 180);
  if (show($('#m1'), fl > 0 && wi < 1)) {
    $('#m1').style.clipPath = fl < 1 ? `circle(${fl * 1250}px at 540px 960px)` : t < Q.wipe ? 'none' : `polygon(-10px 0,${wx + 960 * TH}px 0,${wx - 960 * TH}px 1920px,-10px 1920px)`;
    mw.style.transform = `translate3d(0,0,${-60 * (1 - seg(t, F, Q.wipe, SOFT))}px)`;
    REELS.forEach((R, k) => {
      const land = F + .5 + k * .09, p = seg(t, F + .12 + k * .03, land, bez(.3, .4, .4, 1)), ang = (1 - p) * (540 + k * 130), a0 = seg(t, F + .1 + k * .03, F + .3 + k * .03);
      R.forEach((g) => { const th = ((g.n - +PIN[k]) * 36 + ang) % 360, c = Math.cos(th * Math.PI / 180), o = a0 * Math.pow(Math.max(0, c), 2.2) * (g.n === +PIN[k] ? 1 : 1 - seg(t, land - .06, land + .06)); if (!show(g.d, o > .02)) return;
        g.d.style.opacity = o; g.d.style.filter = p < .97 ? `blur(${(1 - p) * 9}px)` : ''; g.d.style.transform = `translate3d(${540 + g.x}px,900px,-340px) rotateX(${th}deg) translateZ(340px) translate(-50%,-50%)`; });
    });
    rise(one, t, F + .2); [[chip, F + .74], [chip2, F + .9]].forEach(([d, a]) => { const k = seg(t, a, a + .3, POP); d.style.opacity = seg(t, a, a + .08); d.style.transform = `translate(-50%,-50%) scale(${mix(.7, 1, k)})`; });
  }
  // --- lockup
  const en = seg(t, M + .12, M + .49, FLOOD), o = seg(t, M + .06, M + .5, OUT);
  if (show(end, en > 0)) {
    end.style.clipPath = en < 1 ? `circle(${en * 1500}px at 540px ${LOCKY}px)` : 'none'; wm.style.clipPath = `inset(-40px ${(1 - o) * 50}% -40px ${(1 - o) * 50}%)`;
    const b = seg(t, M + .6, M + .9, OUT); by.style.opacity = b; by.style.transform = `translate(-50%,-50%) translateY(${(1 - b) * 40}px) scale(${mix(.85, 1, b)})`;
    rise(tg1, t, PH[15] - .05); rise(tg2, t, PH[15] + .2); const u = seg(t, PH[15] + .62, PH[15] + .92, POP); url.style.opacity = seg(t, PH[15] + .62, PH[15] + .72); url.style.transform = `translate(-50%,-50%) scale(${mix(.7, 1, u)})`;
    bars.forEach((r) => r.forEach((d, i) => { d.style.transform = `scaleY(${seg(t, M + .5 + i * .07, M + .86 + i * .07, OUT)})`; }));
  }
  // --- the caret: PIN typist -> four-colour blade -> logo
  const ca = $('#caret'); let cx = 540, cy = 900, h = 220, w = 14, r = 0, col = INK, op = 0;
  if (t >= F && t < Q.wipe + .44) {
    op = 1; cx = mix(mix(540, 78, seg(t, F + .06, F + .34, INOUT)), 1004, seg(t, F + .4, F + .98, bez(.3, .1, .6, 1)));
    const a = seg(fr(t), Q.wipe - .15, Q.wipe, SOFT); cx = fr(t) >= Q.wipe ? wx : mix(cx, 1620, a); if (a > 0) cy = 960; r = 20 * a; h = mix(220, 2900, a); w = mix(14, 360, a); if (a > .3) col = 'var(--spec)';
  } else if (t >= M) { cy = LOCKY; h = 270; cx = 540 + o * (wm.offsetWidth / 2 + 14); op = 1 - seg(t, M + .48, M + .7); }
  if (show(ca, op > 0)) ca.style.cssText = `width:${w}px;height:${h}px;background:${col};opacity:${op};transform:translate(${cx}px,${cy}px) rotate(${r}deg) translate(-50%,-50%);border-radius:${w > 60 ? 0 : w / 2}px`;
};
window.Q = Q;
window.ready = Promise.all([document.fonts.load('250px IS'), document.fonts.load('italic 250px IS'), document.fonts.load('600 30px SS'), document.fonts.load('900 30px SS'), $('img').decode()]).then(() => { renderAt(+(location.hash.slice(1) || 0)); return { Q, PH, TOTAL }; });
