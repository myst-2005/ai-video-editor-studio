// Spark 15 s film. window.renderAt(t) alone poses every element. Beats: 4.10 + n * 0.5357 s (112 bpm).
const $ = (s) => document.querySelector(s), P = 1600, LOCKY = 670, MARK = 12.135;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const bez = (x1, y1, x2, y2) => (x) => {
  if (x <= 0) return 0; if (x >= 1) return 1; let lo = 0, hi = 1, u = x;
  for (let i = 0; i < 26; i++) { u = (lo + hi) / 2; const v = 3 * u * (1 - u) ** 2 * x1 + 3 * u * u * (1 - u) * x2 + u ** 3; if (v < x) lo = u; else hi = u; }
  return 3 * u * (1 - u) ** 2 * y1 + 3 * u * u * (1 - u) * y2 + u ** 3;
};
const OUT = bez(.16, 1, .3, 1), SOFT = bez(.35, 0, .25, 1), CAM = bez(.6, 0, .15, 1), INOUT = bez(.7, 0, .2, 1), IN = bez(.7, 0, .9, .4), POP = bez(.2, 1.7, .4, 1), LIN = (x) => clamp(x);
const seg = (t, a, b, e = LIN) => e(clamp((t - a) / (b - a)));
const bump = (t, a, b) => Math.sin(Math.PI * seg(t, a, b));
const rnd = (i) => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const BEAT = (n) => 4.10 + n * .5357;
const el = (parent, cls, html = '', css = '') => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText = css; parent.appendChild(d); return d; };
const show = (d, on) => { d.style.display = on ? '' : 'none'; return on; };
const pose = (d, x, y, z = 0, s = 1, rot = '') => { d.style.transformOrigin = '0 0'; d.style.transform = `translate3d(${x}px,${y}px,${z}px) ${rot} scale(${s}) translate(-50%,-50%)`; };

const NAMES = 'Arjun,Meera,Adil,Sneha,Rahul,Fathima,Nikhil,Anjali,Hamdan,Diya,Vishnu,Aisha,Joel,Lakshmi,Amal,Riya,Sanjay,Nimisha,Faris,Devika,Kiran,Hiba,Rohan,Gopika,Basil,Maria,Aravind,Zara,Yadu,Sana,Neeraj,Tara'.split(',');
const COL = ['#9CC7BE', '#D9C08F', '#A9B6D8', '#D7A79B', '#B3CE9B', '#C9A9CC'];
const MIC = '<div class="mic"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M6 11a6 6 0 0 0 12 0M12 17v4M4 3l16 18"/></svg></div>';

// ---------- one camera
const CK = [
  [0, 2.95, { D: 1600 }, bez(.4, .28, .62, 1)],
  [4.28, 5.10, { yaw: 17, pitch: 4, D: 1520 }, CAM],
  [5.10, 5.60, { yaw: 11, D: 1440 }, SOFT],
  [5.56, 6.30, { yaw: 0, pitch: 50, roll: -11, D: 1800, oy: 150 }, CAM],   // the card lies down and becomes the floor
  [6.30, 7.25, { roll: 8, D: 1710 }, SOFT],
  [7.25, 7.95, { pitch: 0, roll: 0, yaw: -20, D: 1700, oy: 95 }, CAM],      // the floor stands up as the chart
  [7.95, 9.05, { yaw: -7, D: 1590 }, SOFT],
  [9.05, 9.46, { yaw: 0, D: 1600, oy: 0 }, INOUT],
  [9.46, 10.90, { yaw: 4, D: 1570 }, SOFT],
  [10.90, 11.40, { yaw: 0, D: 1600 }, SOFT]];
let C;
function camera(t) {
  const c = { yaw: 0, pitch: 0, roll: 0, D: 5300, oy: 0 };
  for (const [a, b, to, e] of CK) {
    if (t <= a) break; const k = seg(t, a, b, e);
    for (const p in to) c[p] = p === 'D' && a > 0 ? Math.exp(mix(Math.log(c.D), Math.log(to.D), k)) : mix(c[p], to[p], k);
  }
  const sway = 1 - seg(t, 2.0, 2.9, SOFT);
  c.yaw += Math.sin(t * 1.9) * 2.4 * sway; c.pitch += Math.sin(t * 1.4 + 1) * 1.6 * sway; c.roll += Math.sin(t * 1.1 + .4) * 2.5 * sway;
  return c;
}
const camCss = (c) => `translate3d(540px,${960 + c.oy}px,${P - c.D}px) rotateX(${c.pitch}deg) rotateZ(${c.roll}deg) rotateY(${c.yaw}deg) translate3d(-540px,-960px,0)`;
function proj(x, y, z = 0) { // same maths as camCss, so lines stay tied to live anchors
  const r = Math.PI / 180; let X = x - 540, Y = y - 960, Z = z, a = C.yaw * r;
  [X, Z] = [X * Math.cos(a) + Z * Math.sin(a), -X * Math.sin(a) + Z * Math.cos(a)];
  a = C.roll * r; [X, Y] = [X * Math.cos(a) - Y * Math.sin(a), X * Math.sin(a) + Y * Math.cos(a)];
  a = C.pitch * r; [Y, Z] = [Y * Math.cos(a) - Z * Math.sin(a), Y * Math.sin(a) + Z * Math.cos(a)];
  const s = P / (C.D - Z); return [540 + X * s, 960 + (Y + C.oy) * s, s];
}

// ---------- build: the silent field
const world = $('#world'), FR = [];
const addF = (cls, html, x, y, z, s, rot) => FR.push({ d: el(world, 'e ' + cls, html), x, y, z, s, rot, o: cls === 'stray' ? .34 : 1 });
NAMES.concat(NAMES.slice(0, 12)).forEach((n, i) => {
  const a = i * 2.39996 + .5, r = 400 + rnd(i) * 480, z = 1450 + (i * 37 % 44) / 44 * 3650;
  addF('call', `<div class="av" style="background:${COL[i % 6]}">${n[0]}</div><div class="nm">${n}</div>${MIC}`, 540 + Math.cos(a) * r, 960 + Math.sin(a) * r * 1.45, z, .9 + rnd(i + 9) * .35,
    `rotateY(${(rnd(i + 3) - .5) * 50}deg) rotateX(${(rnd(i + 5) - .5) * 30}deg) rotateZ(${(rnd(i + 7) - .5) * 26}deg)`);
});
['Hello?', 'Can you hear me?', "You're on mute", 'Did everyone understand?', 'Anyone?', "Yes ma'am", 'Camera on please', 'Any doubts?', "Network issue ma'am", 'Next topic then…'].forEach((s, i) => {
  const a = i * 2.2 + 1.1; addF('chat' + (i === 5 || i === 8 ? ' d' : ''), s, 540 + Math.cos(a) * 400, 960 + Math.sin(a) * 720, 1700 + i * 330, 1.05, `rotateY(${Math.cos(a) * -22}deg) rotateZ(${(rnd(i) - .5) * 14}deg)`);
});
['muted', 'hello?', 'silence', 'anyone?'].forEach((s, i) => addF('stray', s, 540 + (i % 2 ? 420 : -420), 960 + [-900, 820, 760, -760][i], 1500 + i * 800, 1.3, `rotateY(${i % 2 ? -24 : 24}deg)`));
const hook = el($('#over'), 'e serif', 'Any<br><i style="color:#A5EFD0">questions?</i>', 'font-size:250px;text-align:center;line-height:.86');
const hook2 = el(world, 'e serif', '<i>Silence.</i>', 'font-size:230px;color:#DDE9E4');

// ---------- build: the board (question card -> floor of 32 tiles -> chart -> "Learn" panel)
const board = el(world, 'w'), plate = el(board, 'e'); plate.id = 'plate';
const cc = el(board, 'e', `<div class="serif" style="left:54px;top:46px;font-size:54px">S.P.A.R.K.</div>
<div style="left:54px;top:170px;font-size:27px;letter-spacing:.09em;font-weight:700;color:#8FB0A7">QUESTION 1 OF 5</div>
<div style="left:54px;top:216px;width:752px;height:8px;border-radius:4px;background:#2C4546"></div><div style="left:54px;top:216px;width:150px;height:8px;border-radius:4px;background:#F5AE8E"></div>
<div class="serif" id="q" style="left:54px;top:268px;font-size:106px;line-height:.98;white-space:normal;width:780px">Which part of a plant absorbs light?</div>
${['Leaf', 'Root', 'Stem'].map((s, i) => `<div class="opt" id="o${i}" style="top:${560 + i * 146}px">${i ? '' : '<div class="fill" id="fill"></div>'}<span><b id="b${i}">${'ABC'[i]}</b></span><span id="s${i}">${s}</span>${i ? '' : '<span id="lock" style="margin-left:auto;font-size:34px">Locked in ✓</span>'}</div>`).join('')}`); cc.id = 'cc';
const PX = [-372, -232, -92, 92, 232, 372], PIN = '482913';
const pinL = el(board, 'e', 'PIN', 'font-size:27px;letter-spacing:.09em;font-weight:700;color:#8FB0A7');
const pin = [...PIN].map((c) => el(board, 'e pd', c));
const TILES = NAMES.map((n, i) => {
  const d = el(board, 'w'), f = el(d, 'face ff', `<div class="av" style="background:${COL[i % 6]}">${n[0]}</div><div class="nm">${n}</div>${MIC}`);
  const b = el(d, 'face bf', `<div class="pe"></div><div class="av" style="background:rgba(255,255,255,.6)">${n[0]}</div><svg class="ck" viewBox="0 0 24 24" fill="none" stroke="#102426" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 13l4.5 4.5L19 7.5"/></svg><div class="nm">${n}</div>`);
  const c = i % 4, r = i >> 2;
  return { d, f, b, pe: b.querySelector('.pe'), ck: b.querySelector('.ck'), gx: (c - 1.5) * 203, gy: (r - 3.5) * 120, flip: 5.98 + Math.hypot(c, r * .9) * .105 + rnd(i + 40) * .1, i };
});
[...TILES].sort((a, b) => rnd(a.i + 77) - rnd(b.i + 77)).forEach((T, k) => {
  const g = k < 19 ? 0 : k < 30 ? 1 : 2, n = k - [0, 19, 30][g];
  T.g = g; T.cx = (g - 1) * 278 + (n % 2 ? 61 : -61); T.cy = 372 - (n >> 1) * 71; T.go = 7.27 + (n >> 1) * .022 + g * .03;
});
const NUM = [19, 11, 2].map((n, g) => ({ d: el(board, 'e num'), l: el(board, 'e lab', ['A&nbsp; Leaf ✓', 'B&nbsp; Root', 'C&nbsp; Stem'][g]), n, x: (g - 1) * 278, y: 372 - Math.ceil(n / 2) * 71 - 20 }));

// ---------- build: page and components
const page = el($('#behind'), 'e'); page.id = 'page';
const pgT = el($('#over'), 'e', '<div class="serif" style="font-size:78px">Class 8 · Science</div><div style="font-size:31px;font-weight:500;color:#A5C4BB;margin-top:12px">Photosynthesis · 32 of 32 answered</div>');
const c1 = el(world, 'e comp', '<div class="cap" style="left:26px;top:22px">QUESTION 1 OF 5</div><div class="serif" style="left:26px;top:52px;font-size:46px;white-space:normal;width:385px">Which part of a plant absorbs light?</div><div style="left:26px;top:166px;width:378px;height:58px;border-radius:16px;background:#A5EFD0;color:#102426;font-size:26px;font-weight:700;padding:11px 20px">A&nbsp;&nbsp;Leaf</div>');
const c2 = el(world, 'e comp', '<div class="cap" style="left:26px;top:22px">LIVE ANSWERS</div><div class="num" id="c2n" style="left:26px;top:64px;font-size:120px"></div><div style="left:28px;top:186px;font-size:24px;font-weight:600;color:#A5C4BB">of 32 in</div>'
  + Array.from({ length: 32 }, (_, i) => `<div class="dot" style="left:${172 + (i % 6) * 39}px;top:${28 + (i / 6 | 0) * 34}px"></div>`).join(''));
const dots = [...c2.querySelectorAll('.dot')], chip = el($('#over'), 'e chip', 'A');
const PULSE = [9.78, 10.08, 10.55];
const WORDS = ['Ask', 'Answer', 'Learn'].map((s, i) => {
  const m = el($('#over'), 'mask', '', `left:62px;top:${[318, 618, 918][i]}px;height:236px;width:520px`);
  const d = el(m, 'serif', `${s}<span style="display:inline-block;color:#EE7F55;transform-origin:50% 82%">.</span>`, 'font-size:198px;color:#102426;line-height:226px;letter-spacing:-.035em');
  return { d, dot: d.querySelector('span'), at: BEAT(10 + i) - .06 };
});
const masked = (parent, html, top, h, css) => el(el(parent, 'mask', '', `left:0;width:1080px;text-align:center;top:${top}px;height:${h}px`), 'serif', html, css);
const cnt = masked($('#over'), '<span id="cn"></span><span style="font-size:130px;color:#8FB0A7"> / 32</span>', 270, 300, 'font-size:300px;line-height:300px');
const cnt2 = masked($('#over'), 'students answered', 560, 70, 'font-family:SS;letter-spacing:0;font-size:42px;font-weight:500;line-height:64px;color:#C9DDD6');
const lost = masked($('#over'), "See who's <i style='color:#F5AE8E'>lost.</i>", 268, 210, 'font-size:186px;line-height:196px');

// ---------- build: the mint world (PIN reels)
const mw = $('#mw'), REELS = PX.map((x) => Array.from({ length: 10 }, (_, n) => ({ d: el(mw, 'e dg', n), n, x })));
const one = masked($('#mt'), 'One <i>PIN.</i>', 470, 220, 'font-size:200px;line-height:206px;color:#102426');

// ---------- build: lockup
const end = $('#end'); end.style.background = 'radial-gradient(900px 900px at 50% 40%,#24564F 0%,#163638 42%,#102426 75%,#0B1A1C 100%)';
const lock = el(end, 'layer');
const wm = el(lock, 'e serif', 'S.P.A.R.K.', 'font-size:262px;line-height:270px;letter-spacing:-.01em;left:540px;top:670px;transform:translate(-50%,-50%);padding:0 10px');
const by = el(lock, 'e', '<span style="font-size:52px;color:#C9DDD6;vertical-align:middle;margin-right:20px">by</span><img src="edge-logo.png" style="height:104px;vertical-align:middle">', 'left:540px;top:868px');
const tg1 = masked(lock, 'Make every class', 990, 130, 'font-size:122px;line-height:126px'), tg2 = masked(lock, '<i>engaging.</i>', 1108, 170, 'font-size:146px;line-height:150px;color:#A5EFD0');
const url = el(lock, 'e', 'spark.myst.international', 'left:540px;top:1370px;background:#A5EFD0;color:#102426;font-size:44px;font-weight:700;padding:22px 48px;border-radius:60px');

// masked reveal: up into place, then out through the top
const rise = (d, t, a, b, o0, o1) => { const k = seg(t, a, b, OUT), q = o0 ? seg(t, o0, o1, IN) : 0; if (show(d.parentNode, t > a && q < 1)) d.style.transform = `translateY(${(1 - k) * 108 - q * 108}%)`; };

window.renderAt = (t) => {
  C = camera(t); world.style.transform = camCss(C);
  // --- backgrounds
  show($('#night'), t < 4.6); show($('#green'), t >= 4.05 && t < 9.6);
  const m2 = seg(t, 9.08, 9.44, INOUT), m2x = mix(-500, 1500, m2);
  if (show($('#mint2'), t > 9.08 && t < 12.6)) $('#mint2').style.clipPath = m2 >= 1 ? 'none' : `polygon(-10px 0,${m2x + 330}px 0,${m2x - 330}px 1920px,-10px 1920px)`;

  // --- field: blur by distance from the focus plane
  const fieldOn = t < 3.4;
  for (const f of FR) {
    const d = C.D - f.z; if (!show(f.d, fieldOn && d > 130)) continue;
    const bl = Math.max(0, Math.abs(d - 1350) - 450) / (d < 1350 ? 75 : 420);
    f.d.style.opacity = f.o * clamp((4300 - d) / 900) * clamp((d - 130) / 260);
    f.d.style.filter = `${bl > .4 ? `blur(${bl.toFixed(2)}px) ` : ''}brightness(${mix(1.12, .5, clamp((d - 900) / 2600)).toFixed(3)})`;
    pose(f.d, f.x, f.y, f.z, f.s, f.rot);
  }
  const hd = mix(mix(1960, 1700, seg(t, 0, 1.05)), 240, seg(t, 1.02, 1.42, bez(.6, 0, .8, .6))); if (show(hook, t < 1.42)) { pose(hook, 540, 920, 0, P / hd, `rotate(${C.roll}deg)`); hook.style.opacity = clamp((hd - 260) / 420); }
  const hk = seg(t, 1.45, 1.8, OUT) * (1 - seg(t, 2.3, 2.54, IN));
  if (show(hook2, fieldOn && hk > 0)) { const p = 1 + .1 * seg(t, 1.45, 2.66); pose(hook2, 540, 940, C.D - 1600 / p); hook2.style.opacity = hk; hook2.style.letterSpacing = mix(.12, -.025, seg(t, 1.45, 1.9, OUT)) + 'em'; hook2.style.filter = hk < 1 ? `blur(${(1 - hk) * 14}px)` : ''; }

  // --- gather / squash shared by the board, components and page
  const eb = seg(t, 9.05, 9.5, INOUT), ga = seg(t, 11.06, 11.4, INOUT), gx = seg(t, 10.94, 11.22, INOUT), gyk = seg(t, 11.08, 11.4, INOUT), sq = seg(t, 11.6, MARK, bez(.75, 0, .75, .6));
  const PC = 900, qx = mix(1, .016, sq), qy = mix(1, .3, sq), pcy = mix(PC, LOCKY, sq);
  const inPage = (x, y) => [540 + (x - 540) * qx, pcy + (y - PC) * qy];

  // --- board
  if (show(board, t >= 4.1 && t < MARK)) {
    const [bx, byy] = inPage(mix(mix(540, 803, eb), 780, ga), mix(mix(960, 1150, eb), 1010, ga)), bs = mix(mix(1, .5, eb), .52, ga);
    board.style.transform = `translate3d(${bx}px,${byy}px,0) scale3d(${bs * qx},${bs * qy},${bs})`;
    const un = seg(t, 4.34, 4.86, OUT), co = 1 - seg(t, 5.48, 5.6), tap = seg(t, 5.17, 5.36, OUT);
    plate.style.transform = 'translate(-50%,-50%)'; plate.style.clipPath = un < 1 ? `inset(${(1 - un) * 520}px ${(1 - un) * 60}px round 52px)` : 'none'; plate.style.opacity = un > 0 ? 1 : 0;
    if (show(cc, t < 5.8 && un > 0)) {
      cc.style.transform = 'translate3d(0,0,2px) translate(-50%,-50%)'; cc.style.opacity = co * seg(t, 4.6, 4.72);
      $('#q').style.transform = `translateY(${(1 - seg(t, 4.66, 5.02, OUT)) * 90}px)`; $('#q').style.opacity = seg(t, 4.66, 4.8);
      for (let i = 0; i < 3; i++) { const k = seg(t, 4.58 + i * .08, 4.98 + i * .08, OUT), o = $('#o' + i); o.style.transform = `translateX(${(1 - k) * 260}px) scale(${i ? 1 : 1 - .05 * bump(t, 5.10, 5.32)})`; o.style.opacity = k * (i ? mix(1, .45, tap) : 1); }
      $('#fill').style.clipPath = `circle(${tap * 820}px at 130px 62px)`; $('#s0').style.color = $('#lock').style.color = tap > .25 ? '#102426' : ''; $('#b0').style.color = tap > .05 ? '#102426' : ''; $('#lock').style.opacity = seg(t, 5.28, 5.42);
    }
    const pk = seg(t, 4.34, 4.84, INOUT);
    pin.forEach((d, i) => { if (show(d, t < 5.8)) { d.style.opacity = co; pose(d, mix(PX[i], 270 + PX[i] * .235, pk), mix(0, -446, pk), 4, mix(1, .235, pk)); } });
    if (show(pinL, t < 5.8)) { pinL.style.opacity = co * seg(t, 4.75, 4.95); pose(pinL, 126, -443, 4); }
    let n = 0;
    for (const T of TILES) {
      const up = seg(t, 5.58 + T.i * .006, 5.88 + T.i * .006, OUT), fl = seg(t, T.flip, T.flip + .3, SOFT); if (Math.floor(t * 30 + 1e-6) / 30 > T.flip + .13) n++;
      if (!show(T.d, up > 0)) continue;
      const k = seg(t, T.go, T.go + .56, INOUT), arc = Math.sin(Math.PI * k), hop = Math.sin(Math.PI * fl), pch = T.g ? seg(t, 8.3 + rnd(T.i) * .12, 8.48 + rnd(T.i) * .12) : 0, push = T.g ? 46 * seg(t, 8.34, 8.6, POP) * (1 - eb) : 0;
      T.d.style.transform = `translate3d(${mix(T.gx, T.cx, k)}px,${mix(T.gy, T.cy, k)}px,${mix(4, 12, up) + hop * 130 + arc * (120 + rnd(T.i + 20) * 260) + push}px) rotateX(${180 * fl}deg) rotateZ(${arc * (rnd(T.i + 4) - .5) * 70}deg) scale(${mix(1, .63, k) * mix(.6, 1, up)})`;
      T.f.style.opacity = up; T.pe.style.opacity = pch; T.ck.style.opacity = 1 - pch;
    }
    $('#cn').textContent = n;
    NUM.forEach((N, g) => {
      const a = seg(t, 7.72 + g * .06, 8.02 + g * .06, OUT);
      if (show(N.d, a > 0)) { N.d.textContent = Math.round(N.n * seg(t, 7.6, 8.1, OUT)); N.d.style.color = g && t > 8.36 ? '#F5AE8E' : '#F1F7F3'; N.d.style.opacity = a; pose(N.d, N.x, N.y + (1 - a) * 40, 14, 1 + (g ? .25 * bump(t, 8.36, 8.66) : 0)); }
      if (show(N.l, a > 0)) { N.l.style.opacity = a; pose(N.l, N.x, 452, 14); }
    });
  }
  rise(cnt, t, 5.86, 6.2, 7.2, 7.42); rise(cnt2, t, 5.98, 6.3, 7.16, 7.36);
  cnt.style.color = t > 7.0 ? '#A5EFD0' : '#F1F7F3';
  rise(lost, t, BEAT(7) - .08, BEAT(7) + .28, 8.98, 9.2);

  // --- Ask. Answer. Learn.
  WORDS.forEach((W, i) => { rise(W.d, t, W.at, W.at + .34, 10.8 + i * .03, 10.98 + i * .03); W.dot.style.transform = `scale(${1 + .9 * bump(t, PULSE[i], PULSE[i] + .3)})`; });
  [[c1, 9.40, 425, 865], [c2, 9.74, 725, 1155]].forEach(([d, a, y, gy]) => {
    const k = seg(t, a, a + .36, OUT); if (!show(d, k > 0 && t < MARK)) return;
    const [px, py] = inPage(mix(803 + (1 - k) * 420, 305, gx), mix(y, gy, gyk));
    d.style.transform = `translate3d(${px}px,${py}px,0) rotateY(${(1 - k) * -50}deg) scale(${qx},${qy}) translate(-50%,-50%)`;
  });
  $('#c2n').textContent = t < 10.08 ? 31 : 32; dots[31].style.background = t < 10.08 ? '#2C4546' : ''; dots[31].style.transform = `scale(${1 + .8 * bump(t, 10.08, 10.34)})`;
  // one answer travels card -> grid -> chart, along a curve projected through the live camera
  const A0 = [870, 495], A1 = [803 - 215 + 172 + 39 + 13, 600 + 28 + 170 + 14], A2 = [803 - 139, 1150 + (372 - 9 * 71) * .5 - 6], fp = $('#flow'); let on = false;
  for (const [a, b, p, q, bow] of [[9.80, 10.08, A0, A1, 70], [10.28, 10.56, A1, A2, -150]]) if (t > a - .1 && t < b + .16) {
    on = true; const pt = (k) => proj(mix(p[0], q[0], k) + Math.sin(Math.PI * k) * bow, mix(p[1], q[1], k), 60 * Math.sin(Math.PI * k));
    const k = seg(t, a, b, INOUT), h = clamp(k + .12), tl = seg(t, a + .1, b + .14, INOUT); let s = '';
    for (let i = 0; i <= 24; i++) { const [x, y] = pt(mix(tl, h, i / 24)); s += (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1); }
    fp.setAttribute('d', s); fp.style.opacity = t > a && tl < h ? 1 : 0;
    const [x, y] = pt(k), vis = seg(t, a - .1, a, OUT) * (1 - seg(t, b + .02, b + .14));
    if (show(chip, vis > 0)) { pose(chip, x, y, 0, mix(.4, 1, vis) * (1 + .25 * Math.sin(Math.PI * k))); chip.style.opacity = vis; } break;
  }
  if (!on) { show(chip, false); fp.style.opacity = 0; }

  // --- one page, squashed into the caret
  if (show(page, ga > 0 && t < MARK)) { const w = mix(mix(400, 980, ga), 14, sq), h = mix(mix(480, 900, ga), 270, sq); page.style.width = w + 'px'; page.style.height = h + 'px'; page.style.borderRadius = Math.min(56, w / 2) + 'px'; pose(page, mix(803, 540, ga), sq > 0 ? pcy : mix(1150, PC, ga)); }
  if (show(pgT, t > 11.3 && t < 11.95)) { pgT.style.opacity = seg(t, 11.3, 11.4) * (1 - seg(t, 11.8, 11.95)); pgT.style.transformOrigin = '0 0'; const [hx, hy] = inPage(96, 506); pgT.style.transform = `translate(${hx}px,${hy + (1 - seg(t, 11.3, 11.5, OUT)) * 30}px) scale(${qx},${qy})`; }

  // --- mint world: the PIN
  const fl = seg(t, 2.96, 3.33, bez(.3, .3, .3, 1)), wi = seg(t, 4.10, 4.46, bez(.45, .05, .5, 1)), wx = mix(1420, -440, wi), TH = Math.tan(20 * Math.PI / 180);
  if (show($('#m1'), t > 2.995 && wi < 1)) {
    $('#m1').style.clipPath = fl < 1 ? `circle(${fl * 1150}px at 540px 960px)` : t < 4.10 ? 'none' : `polygon(-10px 0,${wx + 960 * TH}px 0,${wx - 960 * TH}px 1920px,-10px 1920px)`;
    mw.style.transform = `translate3d(0,0,${-60 * (1 - seg(t, 3.0, 4.1, SOFT))}px)`;
    REELS.forEach((R, k) => {
      const land = 3.44 + k * .1, p = seg(t, 3.12 + k * .03, land, bez(.3, .4, .4, 1)), ang = (1 - p) * (540 + k * 130), a0 = seg(t, 3.08 + k * .03, 3.3 + k * .03);
      R.forEach((g) => {
        const th = ((g.n - +PIN[k]) * 36 + ang) % 360, c = Math.cos(th * Math.PI / 180), hit = g.n === +PIN[k];
        const o = a0 * Math.pow(Math.max(0, c), 2.2) * (hit ? 1 : 1 - seg(t, land, land + .16)); if (!show(g.d, o > .02)) return;
        g.d.style.opacity = o; g.d.style.filter = p < .97 ? `blur(${(1 - p) * 9}px)` : ''; g.d.style.transform = `translate3d(${540 + g.x}px,960px,-340px) rotateX(${th}deg) translateZ(340px) translate(-50%,-50%)`;
      });
    });
    rise(one, t, 3.2, 3.5);
  }

  // --- lockup
  const en = seg(t, MARK - .01, MARK + .36, bez(.3, .3, .3, 1)), o = seg(t, MARK, MARK + .42, OUT);
  if (show(end, t >= MARK)) {
    end.style.clipPath = en < 1 ? `circle(${en * 1500}px at 540px ${LOCKY}px)` : 'none';
    lock.style.transform = `scale(${1 + .012 * seg(t, 12.6, 15)})`; wm.style.clipPath = `inset(-40px ${(1 - o) * 50}% -40px ${(1 - o) * 50}%)`;
    const b = seg(t, 12.8, 13.1, OUT); by.style.opacity = b; by.style.transform = `translate(-50%,-50%) translateY(${(1 - b) * 40}px) scale(${mix(.85, 1, b)})`;
    rise(tg1, t, 13.14, 13.46); rise(tg2, t, 13.26, 13.6);
    const u = seg(t, 13.6, 13.9, POP); url.style.opacity = seg(t, 13.6, 13.7); url.style.transform = `translate(-50%,-50%) scale(${mix(.7, 1, u)})`;
  }

  // --- the caret: cursor -> PIN typist -> wipe -> logo
  const ca = $('#caret'), ha = $('#halo'); let cx = 540, cy = 960, s = 1, h = 240, w = 14, r = 0, col = '#A5EFD0', op = 1, ho = 0;
  if (t < 3.0) { [cx, cy, s] = proj(540, 960, 0); ho = seg(t, 1.9, 2.8, SOFT); op = seg(t, 2.5, 2.62) * (t > 2.74 && t < 2.87 ? .12 : 1); }
  else if (t < 4.5) {
    cx = mix(mix(540, 78, seg(t, 3.06, 3.34, INOUT)), 1004, seg(t, 3.36, 3.94, bez(.3, .1, .6, 1)));
    const a = seg(t, 3.95, 4.10, SOFT); cx = t >= 4.10 ? wx : mix(cx, 1420, a); r = 20 * a; h = mix(240, 2900, a); w = mix(14, 64, a); col = a > .5 ? '#F1FFF9' : '#102426'; s = 1 + .25 * bump(t, 3.0, 3.14);
  } else if (t >= MARK) { cy = LOCKY; h = 270; cx = 540 + o * (wm.offsetWidth / 2 + 14); op = 1 - seg(t, MARK + .44, MARK + .7); } else op = 0;
  if (show(ca, op > 0)) ca.style.cssText = `width:${w}px;height:${h}px;background:${col};opacity:${op};transform:translate(${cx}px,${cy}px) rotate(${r}deg) scale(${s}) translate(-50%,-50%);border-radius:${w / 2}px`;
  if (show(ha, ho > 0)) { ha.style.opacity = ho; ha.style.transform = `translate(${cx}px,${cy}px) scale(${s}) translate(-50%,-50%)`; }
};
window.ready = Promise.all([document.fonts.load('250px IS'), document.fonts.load('italic 250px IS'), document.fonts.load('600 30px SS'), $('img').decode()]).then(() => { renderAt(+(location.hash.slice(1) || 0)); return true; });
