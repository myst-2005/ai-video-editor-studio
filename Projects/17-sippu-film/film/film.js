// Sippu film timeline. window.renderAt(t, samples) poses everything from t alone.
const CUT = 7.15, T0 = 7.0, T1 = 12.3;
const zr = t => { if (t < T0) return 230; if (t < T1) { const u = t - T0; return 230 - 26 * u - 2.07 * u * u; } return mix(34, 5.6, 1 - Math.pow(1 - span(t, T1, 13.2), 1.52)); };
// barriers: [time the runner reaches it, type, lane]
[[7.95, "net", 0], [7.95, "cart", -1], [8.6, "cart", 0], [8.6, "net", -1], [9.1, "banner", 1], [9.1, "cart", -1], [9.65, "cart", 1], [9.65, "cart", -1], [10.05, "net", 0], [10.05, "banner", 1], [10.6, "banner", 0], [10.6, "cart", -1], [11.1, "cart", 0], [11.1, "banner", 1], [11.4, "net", -1], [11.4, "cart", 1], [11.95, "banner", 0], [11.95, "net", 1]].forEach(([t, k, l]) => barrier(k, l, zr(t)));
const LANE = [[8.25, 1], [9.32, 0], [10.78, -1], [11.6, 0]], JUMP = [7.95, 10.05, 11.4], SLIDE = [9.1, 10.6, 11.95];
const lx = t => { let x = 0; for (const [a, l] of LANE) x = mix(x, l, SOFT(span(t, a, a + .24))); return x * LW; };
const TXT = [[-1, 4.15, 250, ["How do we bring", "this <b>crowd</b> to", "our <b>stall?</b>"], 118], [4.42, 5.95, 250, ["Make it <b>a game.</b>"]], [6.15, 6.95, 250, ["<b>Scan.</b>"], 150], [7.78, 8.85, 290, ["<b>Run!</b>"], 170], [9.05, 10.4, 300, ["Score <b>points.</b>"]], [10.6, 11.72, 300, ["Win <b>discounts.</b>"]],
  [12.95, 14.75, 250, ["Everyone’s coming", "to the <b>stall!</b>"], 102], [15.4, 17.05, 280, ["We built it for <b>Sippu.</b>"], 92], [17.25, 18.95, 260, ["More <b>footfall.</b>"]], [19.12, 20.4, 270, ["<b>Brand activation.</b>"], 112]];
const $ = i => document.getElementById(i), tEl = TXT.map(([a, b, y, L, s]) => { const d = document.createElement("div"); d.className = "t"; d.style.top = y + "px"; if (s) d.style.fontSize = s + "px"; d.innerHTML = L.map(x => `<span class="l"><span>${x}</span></span>`).join(""); $("ov").appendChild(d); return { d, l: [...d.querySelectorAll(".l>span")] }; });
function type(t) {
  TXT.forEach(([a, b], i) => { const e = tEl[i]; e.d.style.opacity = t < a || t > b + .2 ? 0 : 1; e.l.forEach((s, j) => { const u = a < 0 ? 1 : OUT(span(t, a + j * .08, a + j * .08 + .34)), o = IN(span(t, b, b + .2)); s.style.transform = `translateY(${(1 - u) * 125 - o * 125}%)`; }); });
  const p = Math.min(1000, Math.round(Math.pow(span(t, 7.95, 12.0), 1.35) * 100) * 10); $("hud").style.opacity = SOFT(span(t, 7.5, 7.75)) * (1 - span(t, 12.2, 12.4)); $("pts").textContent = `${p} / 1000`; $("off").textContent = `${Math.floor(p / 100) * 10}% off`; $("fill").style.width = p / 10 + "%"; $("tc").style.opacity = span(t, 10.6, 10.8) * (1 - span(t, 12.2, 12.4));
}
// ---------- LED wall
function drawLed(t) {
  const g = ledC.getContext("2d"), w = 1476, h = 1332; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  const bg = (a, b) => { const l = g.createLinearGradient(0, 0, w, h); l.addColorStop(0, a); l.addColorStop(1, b); g.fillStyle = l; g.fillRect(0, 0, w, h); };
  if (t < 15.25) { bg("#2A0D5E", "#5B1C8F"); g.lineWidth = 46; for (let i = -6; i < 14; i++) { g.strokeStyle = i % 2 ? "rgba(255,130,40,.13)" : "rgba(255,80,180,.11)"; const x = i * 190 + (t * 120) % 380; g.beginPath(); g.moveTo(x, h); g.lineTo(x + 520, 0); g.stroke(); } const a = span(t, 14.98, 15.08); if (a) { g.globalAlpha = a; lock(g, w / 2, h * .42, 330, "#fff"); } }
  else if (t < 20.6) { const i = clamp(Math.floor((t - 15.25) * 30 + .01), 0, 164), z = 1.0 + .03 * ((t * 1.1) % 1); g.drawImage(IMG["c" + i], (w - w * z) / 2, (h - h * z) / 2, w * z, h * z); }
  else {
    bg("#0A0722", "#1B0E4A"); g.textAlign = "center"; g.textBaseline = "alphabetic";
    const a = OUT(span(t, 20.72, 21.1)), b = IN(span(t, 22.75, 22.95)), m = OUT(span(t, 22.98, 23.4));
    if (b < 1) { g.globalAlpha = span(t, 20.72, 20.85) * (1 - b); g.font = "250px Bri"; g.fillStyle = "#fff"; g.fillText("Your brand", w / 2, 480 + 90 * (1 - a) - 60 * b); g.globalAlpha = span(t, 21.2, 21.35) * (1 - b); g.font = "330px Bri"; g.fillStyle = "#FFD21E"; g.fillText("next?", w / 2, 800 + 90 * (1 - OUT(span(t, 21.2, 21.6))) - 60 * b); }
    if (t > 22.98) {
      g.globalAlpha = span(t, 22.98, 23.12); const lw = 860 * mix(.8, 1, m), lh = lw * 496 / 1351; g.drawImage(IMG.myst, (w - lw) / 2, 290 - lh / 2, lw, lh);
      [["www.myst.international", 24.0, 600, "#FFD21E", "#1B0E4A"], ["+91 99956 22282", 24.35, 800, "#63E573", "#08240F"]].forEach(([s, a, y, c, f]) => { const u = POP(span(t, a, a + .4)); g.globalAlpha = span(t, a, a + .1); g.save(); g.translate(w / 2, y); g.scale(mix(.7, 1, u), mix(.7, 1, u)); g.fillStyle = c; rr(g, -600, -82, 1200, 164, 82); g.fill(); g.fillStyle = f; g.font = "104px Bri"; g.fillText(s, 0, 35, 1120); g.restore(); });
    }
  } ledT.needsUpdate = true;
}
// ---------- camera: [t, pos, look, aperture, focus, ease into this key]
const CK = [[0, [-1.3, 5, 15.8], [-.1, 2.85, 4], .06, 10.8], [3.9, [-.2, 3.8, 13.4], [-.1, 2.5, 4], .05, 8.6, SOFT], [4.85, [-.2, 2.9, 14.6], [-.2, 2.95, 5], .03, 9.5, IO], [6.25, [-.12, 2.85, 14], [-.15, 2.9, 5], .02, 8.9, LIN], [CUT, [.62, 2.45, 5.325 + SW / .46599], [.62, 2.45, 5], 0, 4, x => IN(x) * .5 + SOFT(x) * .5]];
const CE = [[12.9, [0, 3.6, 17.4], [0, 2.9, 4], .03, 11.8], [14.5, [.4, 3.9, 16.4], [0, 2.9, 4], .03, 10.8, SOFT], [15.7, [-.6, 13.2, 32.5], [0, 5.8, -16], 0, 40, IO], [20.45, [.8, 12.6, 30.2], [0, 6, -16], 0, 40, LIN], [21.6, [0, 11, 19.4], [0, 6.8, -16], 0, 30, IO], [27, [0, 11, 18.6], [0, 6.85, -16], 0, 30, LIN]];
const key = (K, t) => { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], u = (b[5] || SOFT)(span(t, a[0], b[0])); return [...[0, 1, 2].map(k => mix(a[1][k], b[1][k], u)), ...[0, 1, 2].map(k => mix(a[2][k], b[2][k], u)), mix(a[3], b[3], u), mix(a[4], b[4], u)]; };
const GO = [[6.5, 0, 4.0, 9.6], [7.6, 0, 3.4, 8.2], [8.4, .9, 2.9, 7.6], [9.3, .2, 3.1, 8.2], [10.1, .8, 2.3, 7], [11.2, -.9, 3.4, 8], [12.3, 0, 3.1, 7.8]]; // side, height, distance behind the runner
function gcam(t) { let i = 0; while (i < GO.length - 2 && t > GO[i + 1][0]) i++; const a = GO[i], b = GO[i + 1], u = SOFT(span(t, a[0], b[0])), o = [1, 2, 3].map(k => mix(a[k], b[k], u)), z = zr(t), x = lx(t - .07); return [x * .75 + o[0], o[1], z + o[2], x * .9, 2.85, z - 5, .012, o[2] + 1]; }
function camAt(t) {
  let c; if (t < CUT) c = key(CK, t); else if (t < T1) c = gcam(t); else { const g = gcam(T1), z = zr(t); g[2] = Math.max(z + 7.8, 17.4); g[5] = Math.max(z - 5, 4); const e = key(CE, t), u = SOFT(span(t, 12.5, 13.2)); c = g.map((v, i) => mix(v, e[i], u)); }
  const k = Math.exp(-Math.max(0, t - 4.98) * 9) * (t > 4.98 ? 1 : 0) + Math.exp(-Math.max(0, t - 12.32) * 7) * (t > 12.32 ? .8 : 0); c[1] += Math.sin(t * 70) * .13 * k; c[4] += Math.sin(t * 61) * .08 * k; return c;
}
// ---------- pose
const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eu = new THREE.Euler(), v1 = V(), v2 = V(), v3 = V(), cc = C("#000");
const put = (o, i, x, y, z, rx, ry, s) => { eu.set(rx, ry, 0, "YXZ"); q.setFromEuler(eu); o.setMatrixAt(i, m4.compose(v1.set(x, y, z), q, v2.set(s, s, s))); };
function mascot(t, portal) {
  let x = -1.15, y = 0, z = 5.2, ry = .12, sy = 1, sx = 1, rx = 0, run = 0, aL = [.35, 0], aR = [-.9, -.2], vis = true, look = 0;
  const game = portal || t >= CUT && t < 13.2;
  if (game) {
    z = zr(t); x = lx(t); ry = Math.PI; run = span(t, 7.1, 7.3) * (1 - span(t, 12.95, 13.2)); rx = .14 * run; aR = [0, -.25]; aL = [0, .25];
    for (const j of JUMP) { const u = (t - j) / .3; if (Math.abs(u) < 1) { y = 1.45 * (1 - u * u); sy = 1.06; sx = .96; run *= .25; } }
    for (const s of SLIDE) { const u = SOFT(span(t, s - .24, s - .12)) * (1 - SOFT(span(t, s + .1, s + .22))); sy = mix(sy, .68, u); sx = mix(sx, 1.14, u); rx = mix(rx, -.32, u); run *= 1 - u; }
    if (t < 7.1) { const u = span(t, 6.84, 7.08); vis = t > 6.84; y = 3 * (1 - u * u); }
    ry = Math.PI * (1 - IO(span(t, 12.7, 13.15))); x *= 1 - span(t, 12.3, 12.6);
  } else if (t < CUT) {
    x = mix(0, -1.2, IO(span(t, 4.3, 4.75))); y = .5 * Math.sin(Math.PI * span(t, 4.3, 4.75)) + .16 * Math.abs(Math.sin(t * 5.2)) * (t < 1.1 ? 1 : 0) + .75 * Math.sin(Math.PI * span(t, 5.0, 5.42)); ry = t < 4.3 ? mix(.1, .0, t / 4) + .35 * Math.sin(Math.max(0, t - .9) * 2.2) * (t < 2.3 ? 1 : 0) : mix(0, .75, SOFT(span(t, 4.8, 5.1)));
    const up = SOFT(span(t, .1, .35)) * (1 - SOFT(span(t, 2.1, 2.4))), q2 = SOFT(span(t, 2.4, 2.7)) * (1 - SOFT(span(t, 4.2, 4.4))), wow = SOFT(span(t, 5, 5.15)); aL = [-.2 - 2.3 * up - .5 * q2 - 2.2 * wow, .35 + .5 * q2 + .2 * up + .12 * Math.sin(t * 16) * (up + wow)]; aR = [-.95 - .4 * q2 - .3 * wow, -.25 - .55 * q2 - .2 * wow];
    const j = span(t, 6.62, 6.88); if (j > 0) { x = mix(-1.2, .62, SOFT(j)); z = mix(5.2, 5.0, j) + .9 * Math.sin(Math.PI * Math.min(1, j * 1.05)); y = 1.55 * j + 1.3 * Math.sin(Math.PI * j); sx = sy = mix(1, .42, IN(j)); ry = mix(.75, Math.PI * .9, SOFT(j)); rx = -.3 * j; vis = j < .97; }
    const c = Math.exp(-Math.max(0, t - 5.42) * 12) * (t > 5.42 ? 1 : 0); sy *= 1 - .18 * c; sx *= 1 + .1 * c;
  } else {
    const j = span(t, 14.85, 15.4); x = 0; z = mix(5.6, -1.1, j); sx = sy = mix(1, 1.25, j); y = mix(0, 5.1, j) + 2.2 * Math.sin(Math.PI * j) + (t < 14.8 ? .35 * Math.abs(Math.sin((t - 13.2) * 7)) * (1 - span(t, 14.55, 14.78)) : t > 15.5 ? .14 * Math.abs(Math.sin(t * 6.8)) * span(t, 15.5, 15.75) : 0); ry = t > 15.4 ? .2 * Math.sin(t * 1.7) : 0;
    const w = Math.sin(t * 13); aL = [-2.75, .3 + .28 * w]; aR = t < 15 ? [-2.6, -.35 - .25 * w] : [-1.15, -.35];
  }
  sip.visible = vis; sip.position.set(x, y, z); sip.rotation.set(0, ry, 0); sipB.rotation.x = rx; sipB.scale.set(sx, sy, sx);
  const ph = t * 21; sipB.position.y = .12 * Math.abs(Math.sin(ph)) * run; sipB.rotation.z = .07 * Math.sin(ph) * run; legs.forEach((l, i) => l.rotation.x = (i ? 1 : -1) * Math.sin(ph) * 1.05 * run); arms[0].rotation.set(aL[0] + Math.sin(ph) * 1.1 * run, 0, -aL[1]); arms[1].rotation.set(aR[0] - Math.sin(ph) * .7 * run, 0, -aR[1]);
  let a = 0; for (const m of MOUTH) { const f = (t - m.t) * 30, i = Math.floor(f); if (i >= 0 && i < m.e.length - 1) a = mix(m.e[i], m.e[i + 1], f - i); } if (t > 5 && t < 6.2) a = .7; if (t > 15 && a < .1) a = .45;
  const o = clamp(a * 1.5); mouth.visible = o > .12; tongue.visible = o > .45; smile.visible = !mouth.visible; mouth.scale.set(.9 + .2 * o, .25 + .95 * o, .75); tongue.position.y = -.2 - .085 * o;
  const bl = [1.9, 4.3, 6.1, 13.9, 17.2, 19.9, 22.4, 25.3].some(b => Math.abs(t - b) < .055) ? .12 : 1; eyes.forEach(e => e.scale.y = bl); brows.forEach(b => b.position.y = .4 + .07 * o); headG.rotation.z = .07 * Math.sin(t * 3.1) * (1 - run); headG.rotation.x = .05 * Math.sin(t * 5);
}
function pose(t, portal) {
  const c = portal ? gcam(t) : camAt(t), k = portal ? 1 : t < CUT ? 0 : 1 - SOFT(span(t, 12.0, 12.75)), big = !portal && t > 14.6; env(k, V(0, 0, big ? 4.01 : portal || t > CUT && t < 12.9 ? zr(t) - 4 : 5)); mascot(t, portal);
  foam.forEach((f, i) => { const z = c[2] + 12 - ((i * 7.3 + t * 5) % 190), w = 5 + 3 * Math.sin(i * 2.1 + t); f.position.set(-6.6 - (i % 4) * 4.4 - w / 2, -.25, z); f.scale.set(w, .28, 1); }); sea.position.z = 120;
  beams.forEach((b, i) => { b.rotation.z = .42 * Math.sin(t * .9 + i * 1.3) + (i - 2.5) * -.05; b.rotation.x = -.12; b.material.uniforms.a.value = (1 - k) * .75; b.visible = k < .97; });
  // phone
  const pd = span(t, 4.72, 5.0); phone.visible = !portal && t > 4.72 && t < CUT; phone.position.set(.62, 2.45 + 9 * (1 - pd * pd) + .18 * Math.exp(-(t - 5) * 8) * Math.abs(Math.sin((t - 5) * 18)) * (t > 5 ? 1 : 0), 5.2); phone.rotation.y = mix(-.28, 0, SOFT(span(t, 5.9, 6.6))) + (1 - pd) * 2; scrQ.material.opacity = 1 - span(t, 6.56, 6.66); scrQ.visible = t < 6.66; beam.visible = t > 6.1 && t < 6.56; beam.position.y = .05 + .8 * Math.cos((t - 6.1) * 13.6);
  // people: A walk past, D come to the stall
  const D = t > 11; let n = 0;
  people.forEach((p, i) => {
    let x, z, ry, wk = 1, s = p.s, y = 0, ph = 0, col = 0;
    if (!D) { const fr = p.z0 > 0; if (fr) { if (i % 10 > 6) s = .0001; x = p.dir * (p.v * t - mix(-7, p.v * 4.2 - 1.6, p.x0 / 34)); z = p.z0 + p.dir * .3; } else { x = p.dir * ((p.x0 + p.v * t) % 34 - 17); z = p.z0; } ry = p.dir * Math.PI / 2; }
    else { const mid = Math.abs(p.tx) < 1.7 && p.tz > 4, a = (mid ? 14.2 : 10.9) + p.r * (mid ? 1.4 : 2.2), u = span(t, a, a + (mid ? 2.2 : 1.9)), e = 1 - Math.pow(1 - u, 1.7); x = mix(p.sx, p.tx, e); z = mix(p.sz, p.tz, e); wk = 1 - span(u, .85, 1); const f = Math.atan2(-p.tx * .8, -p.tz); ry = mix(Math.atan2(p.tx - p.sx, p.tz - p.sz), f + (f < -2 ? 0 : 0), 0); ry = u < .9 ? ry : ry + (Math.atan2(Math.sin(f - ry), Math.cos(f - ry))) * SOFT(span(u, .9, 1)); ph = 1; col = 1; y = .16 * Math.max(0, Math.sin(t * 6.8 + p.r * 2)) * span(t, a + 2.1, a + 2.6); }
    const st = t * p.v * 4.6 + p.r * 9, sw = Math.sin(st) * .55 * wk; y += .05 + .04 * Math.abs(Math.cos(st)) * wk; const cx = Math.cos(ry) * .11 * s, sz = -Math.sin(ry) * .11 * s;
    put(pT, i, x, y, z, 0, ry, s); put(pH, i, x, y, z, 0, ry, s); put(pL[0], i, x - cx, y + .82 * s, z - sz, sw, ry, s); put(pL[1], i, x + cx, y + .82 * s, z + sz, -sw, ry, s); put(pP, i, x + Math.cos(ry) * .25 + Math.sin(ry) * .4, y + 1.2 * s, z - Math.sin(ry) * .25 + Math.cos(ry) * .4, -.5, ry, ph ? s : .0001); pT.setColorAt(i, cc.copy(col ? p.c : p.d));
  }); for (const o of [pT, pH, pP, ...pL]) o.instanceMatrix.needsUpdate = true; pT.instanceColor.needsUpdate = true;
  // confetti at the finish line, again for "footfall"
  const ca = t > 17 ? 17.3 : 12.26, u = t - ca; conf.visible = u > 0 && u < 3.4;
  if (conf.visible) { cfP.forEach((p, i) => { const b = t > 17, d = 1 - Math.exp(-u * 3); eu.set(u * 7 + p[3], u * 5 + p[3], 0); q.setFromEuler(eu); conf.setMatrixAt(i, m4.compose(v1.set(p[0] * (b ? 1.8 : .95) * (.3 + .7 * d) + .3 * Math.sin(u * 3 + p[3]), (b ? 1.5 : 2) + (p[1] + 5) * d * (b ? .5 : 1) - (b ? .8 : 1.9) * u * u * (.5 + p[4] * .5), (b ? 7 : 29) + p[2] * (b ? .7 : 1.8) - (b ? 0 : 16 * d)), q, v2.setScalar(v1.distanceTo(v3.set(c[0], c[1], c[2])) < 5 ? .0001 : b ? 1.7 : 1))); }); conf.instanceMatrix.needsUpdate = true; }
  return c;
}
// ---------- accumulate motion blur, lens blur and anti-aliasing, then grade
const RT = (ty, s) => new THREE.WebGLRenderTarget(W, H, { type: ty, samples: s, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), rtS = RT(THREE.HalfFloatType, 4), rtA = RT(THREE.FloatType, 0);
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad); const VS = "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}";
const addM = new THREE.ShaderMaterial({ uniforms: { a: { value: null }, w: { value: 1 } }, vertexShader: VS, fragmentShader: "varying vec2 v;uniform sampler2D a;uniform float w;void main(){gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(4.))*w,1.);}", transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false });
const outM = new THREE.ShaderMaterial({ uniforms: { a: { value: null }, s: { value: 0 } }, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 v;uniform sampler2D a;uniform float s;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec3 c=texture2D(a,v).rgb;float l=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(l),c,1.12),0.);c*=1.-.2*pow(length((v-.5)*vec2(.9,1.15))*1.25,3.);vec3 k=max(c-.8,0.);c=min(c,.8)+.2*(1.-exp(-k/.2));c=mix(c*12.92,1.055*pow(max(c,vec3(.0001)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+s)-.5)*.01;gl_FragColor=vec4(c,1.);}` });
window.renderAt = function (t, n = 24) {
  t += 1e-4; drawLed(t); type(t); renderer.setClearColor(0, 1); renderer.autoClear = true;
  if (t > 6.5 && t < CUT + .02) { const c = pose(t, true); pcam.position.set(c[0], c[1], c[2]); pcam.lookAt(c[3], c[4], c[5]); pcam.updateMatrixWorld(); sky.position.copy(pcam.position); renderer.setRenderTarget(RTp); renderer.render(scene, pcam); }
  renderer.setRenderTarget(rtA); renderer.clear();
  for (let i = 0; i < n; i++) {
    let st = clamp(t + ((i + .5) / n - .5) * .55 / 30, 0, DUR); if (Math.abs(t - CUT) < .02) st = t; const c = pose(st, false); cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], c[5]); cam.updateMatrixWorld();
    const j = (i * 7) % n, r = Math.sqrt((j + .5) / n) * c[6], th = j * 2.399963, e = cam.matrixWorld.elements, F = V(0, 0, -c[7]).applyMatrix4(cam.matrixWorld), dx = r * Math.cos(th), dy = r * Math.sin(th); if (n > 1) cam.position.add(V(e[0] * dx + e[4] * dy, e[1] * dx + e[5] * dy, e[2] * dx + e[6] * dy)); cam.lookAt(F); cam.updateMatrixWorld(); sky.position.copy(cam.position);
    renderer.autoClear = true; renderer.setRenderTarget(rtS); renderer.render(scene, cam); quad.material = addM; addM.uniforms.a.value = rtS.texture; addM.uniforms.w.value = 1 / n; renderer.autoClear = false; renderer.setRenderTarget(rtA); renderer.render(qs, qc);
  }
  quad.material = outM; outM.uniforms.a.value = rtA.texture; outM.uniforms.s.value = Math.round(t * 30) % 97; renderer.setRenderTarget(null); renderer.render(qs, qc); renderer.getContext().finish(); return true;
};
window.ready = (async () => {
  await Promise.all(["40px Bri", "40px Rnd", "600 40px Int"].map(f => document.fonts.load(f))); const F = { sippu: "sippu.png", myst: "myst-logo.png" }; for (let i = 0; i < 165; i++) F["c" + i] = `clip/c${String(i).padStart(3, "0")}.jpg`;
  await Promise.all(Object.entries(F).map(([k, f]) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[k] = i; ok(); }; i.onerror = () => no(new Error(f)); i.src = "assets/" + f; })));
  buildStall(); buildQR(); const g = renderer.getContext(), x = g.getExtension("WEBGL_debug_renderer_info"); return x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : "?";
})();
