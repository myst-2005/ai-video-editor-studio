/* ================= helpers ================= */
const C = K.C, FILM = K.FILM;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, p) => a + (b - a) * p;
const sm = (p) => { p = clamp(p); return p * p * (3 - 2 * p); };
const eOutC = (p) => 1 - Math.pow(1 - clamp(p), 3);
const eInC = (p) => Math.pow(clamp(p), 3);
const eOutBack = (p, s = 1.6) => { p = clamp(p) - 1; return 1 + (s + 1) * p * p * p + s * p * p; };
const prog = (t, a, d) => clamp((t - a) / d);
const $ = (s) => document.querySelector(s);
const $$ = (s) => Array.from(document.querySelectorAll(s));

/* ================= presenter poses ================= */
// all points in frame pixels
const POSES = {
  neutral: { hx: 612, hy: 936, hr: 0, nx: 610, ny: 1012, slx: 520, sly: 1042, srx: 702, sry: 1044, hlx: 548, hly: 1338, hrx: 660, hry: 1344,
    elx: 492, ely: 1206, wlx: 498, wly: 1338, erx: 716, ery: 1212, wrx: 578, wry: 1352, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 0 },
  temple: { hx: 606, hy: 944, hr: -10, nx: 608, ny: 1014, slx: 520, sly: 1040, srx: 704, sry: 1036, hlx: 548, hly: 1338, hrx: 660, hry: 1344,
    elx: 492, ely: 1206, wlx: 498, wly: 1338, erx: 770, ery: 1070, wrx: 662, wry: 930, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 0 },
  phone: { hx: 598, hy: 958, hr: 15, nx: 604, ny: 1018, slx: 518, sly: 1048, srx: 700, sry: 1050, hlx: 548, hly: 1338, hrx: 660, hry: 1344,
    elx: 498, ely: 1196, wlx: 560, wly: 1262, erx: 712, ery: 1196, wrx: 612, wry: 1266, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 1 },
  slump: { hx: 604, hy: 962, hr: 9, nx: 606, ny: 1026, slx: 522, sly: 1058, srx: 700, sry: 1060, hlx: 548, hly: 1340, hrx: 660, hry: 1346,
    elx: 496, ely: 1218, wlx: 506, wly: 1346, erx: 712, ery: 1222, wrx: 580, wry: 1360, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 0 },
  watch: { hx: 604, hy: 934, hr: -9, nx: 608, ny: 1010, slx: 520, sly: 1040, srx: 702, sry: 1042, hlx: 548, hly: 1338, hrx: 660, hry: 1344,
    elx: 492, ely: 1206, wlx: 498, wly: 1338, erx: 716, ery: 1212, wrx: 578, wry: 1352, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 0 },
  relaxed: { hx: 640, hy: 926, hr: -5, nx: 632, ny: 1004, slx: 542, sly: 1036, srx: 724, sry: 1040, hlx: 550, hly: 1338, hrx: 662, hry: 1344,
    elx: 504, ely: 1214, wlx: 430, wly: 1382, erx: 706, ery: 1226, wrx: 534, wry: 1396, klx: 418, kly: 1392, alx: 402, aly: 1652, krx: 520, kry: 1404, arx: 506, ary: 1662, ph: 0 },
};
// [time the blend starts, blend length, pose]
const PKEYS = [[0, 0, "neutral"], [C.s12 - 0.25, 0.45, "temple"], [C.s14 - 0.15, 0.4, "phone"], [C.s15 + 0.25, 1.0, "slump"],
  [24.45, 0.45, "watch"], [C.s21 - 0.3, 0.3, "watch"], [36.1, 0.7, "relaxed"]];
function poseAt(t) {
  let cur = POSES[PKEYS[0][2]], out = Object.assign({}, cur);
  for (let i = 1; i < PKEYS.length; i++) {
    const [t0, d, name] = PKEYS[i];
    if (t < t0) break;
    const p = d > 0 ? sm((t - t0) / d) : 1, nxt = POSES[name], o = {};
    for (const k in out) o[k] = lerp(out[k], nxt[k], p);
    out = o;
  }
  return out;
}
const S = (id) => document.getElementById(id);
const pt = (x, y) => `${x.toFixed(1)} ${y.toFixed(1)}`;
function drawFig(p, t) {
  // breathing + exhale
  const br = Math.sin(t * 2 * Math.PI / 3.6) * 2.4;
  const ex = 9 * Math.exp(-Math.pow((t - (C.s15 + 0.7)) / 0.5, 2));
  const up = (y) => y + br * 0.6 + ex;
  const sl = [p.slx, up(p.sly)], sr = [p.srx, up(p.sry)], n = [p.nx, up(p.ny)];
  const hl = [p.hlx, p.hly], hr = [p.hrx, p.hry];
  // stool
  const sx = (hl[0] + hr[0]) / 2 + 6, sy = 1362;
  S("sseat").setAttribute("cx", sx); S("sseat").setAttribute("cy", sy);
  S("sring").setAttribute("cx", sx); S("sring").setAttribute("cy", 1580);
  const L = (id, x1, y1, x2, y2) => { const e = S(id); e.setAttribute("x1", x1); e.setAttribute("y1", y1); e.setAttribute("x2", x2); e.setAttribute("y2", y2); };
  L("sl1", sx - 92, sy + 6, sx - 120, 1724); L("sl2", sx + 92, sy + 6, sx + 120, 1724); L("sl3", sx + 4, sy + 10, sx + 8, 1700);
  // legs
  S("legR").setAttribute("d", `M${pt(hr[0], hr[1])} L${pt(p.krx, p.kry)}`);
  S("shinR").setAttribute("d", `M${pt(p.krx, p.kry)} L${pt(p.arx, p.ary)}`);
  S("legL").setAttribute("d", `M${pt(hl[0], hl[1])} L${pt(p.klx, p.kly)}`);
  S("shinL").setAttribute("d", `M${pt(p.klx, p.kly)} L${pt(p.alx, p.aly)}`);
  S("foldL").setAttribute("d", `M${pt(p.klx + 8, p.kly + 40)} Q${pt(p.klx - 4, p.kly + 120)} ${pt(p.alx + 6, p.aly - 70)}`);
  const shoe = (id, sid, ax, ay) => { const e = S(id), s = S(sid);
    e.setAttribute("cx", ax - 26); e.setAttribute("cy", ay + 26); e.setAttribute("rx", 60); e.setAttribute("ry", 27); e.setAttribute("transform", `rotate(-6 ${ax - 26} ${ay + 26})`);
    s.setAttribute("cx", ax - 26); s.setAttribute("cy", ay + 44); s.setAttribute("rx", 62); s.setAttribute("ry", 10); };
  shoe("shoeR", "soleR", p.arx, p.ary); shoe("shoeL", "soleL", p.alx, p.aly);
  // torso
  const tor = `M${pt(sl[0] - 8, sl[1] + 34)} C${pt(sl[0] - 10, sl[1] - 6)} ${pt(sl[0] + 12, sl[1] - 18)} ${pt(n[0] - 42, n[1] + 4)} L${pt(n[0] + 42, n[1] + 4)} C${pt(sr[0] - 12, sr[1] - 18)} ${pt(sr[0] + 10, sr[1] - 6)} ${pt(sr[0] + 8, sr[1] + 34)} L${pt(hr[0] + 22, hr[1] - 6)} Q${pt((hl[0] + hr[0]) / 2, hr[1] + 26)} ${pt(hl[0] - 22, hl[1] - 6)} Z`;
  S("torso").setAttribute("d", tor);
  S("hem").setAttribute("d", `M${pt(hl[0] - 14, hl[1] - 14)} Q${pt((hl[0] + hr[0]) / 2, hr[1] + 14)} ${pt(hr[0] + 14, hr[1] - 14)}`);
  S("neck").setAttribute("x", n[0] - 22); S("neck").setAttribute("y", n[1] - 52);
  S("collar").setAttribute("d", `M${pt(n[0] - 36, n[1] + 2)} Q${pt(n[0], n[1] + 28)} ${pt(n[0] + 36, n[1] + 2)}`);
  // head
  const hx = p.hx, hy = up(p.hy);
  S("head").setAttribute("cx", hx); S("head").setAttribute("cy", hy);
  S("earL").setAttribute("cx", hx - 47); S("earL").setAttribute("cy", hy + 6);
  S("earR").setAttribute("cx", hx + 47); S("earR").setAttribute("cy", hy + 6);
  S("hair").setAttribute("d", `M${pt(hx - 52, hy - 6)} C${pt(hx - 56, hy - 66)} ${pt(hx - 12, hy - 76)} ${pt(hx + 6, hy - 70)} C${pt(hx + 40, hy - 72)} ${pt(hx + 58, hy - 44)} ${pt(hx + 52, hy - 4)} C${pt(hx + 44, hy - 34)} ${pt(hx + 20, hy - 46)} ${pt(hx - 4, hy - 44)} C${pt(hx - 28, hy - 44)} ${pt(hx - 44, hy - 30)} ${pt(hx - 52, hy - 6)} Z`);
  S("beard").setAttribute("d", `M${pt(hx - 44, hy + 10)} C${pt(hx - 40, hy + 52)} ${pt(hx - 18, hy + 64)} ${pt(hx, hy + 64)} C${pt(hx + 18, hy + 64)} ${pt(hx + 40, hy + 52)} ${pt(hx + 44, hy + 10)} C${pt(hx + 30, hy + 30)} ${pt(hx - 30, hy + 30)} ${pt(hx - 44, hy + 10)} Z`);
  S("headg").setAttribute("transform", `rotate(${p.hr.toFixed(2)} ${n[0]} ${n[1] - 20})`);
  // arms
  const sR = [sr[0] - 16, sr[1] + 22], sL = [sl[0] + 16, sl[1] + 22];
  S("uarmR").setAttribute("d", `M${pt(sR[0], sR[1])} L${pt(p.erx, up(p.ery))}`);
  S("farmR").setAttribute("d", `M${pt(p.erx, up(p.ery))} L${pt(p.wrx, p.wry)}`);
  S("uarmL").setAttribute("d", `M${pt(sL[0], sL[1])} L${pt(p.elx, up(p.ely))}`);
  S("farmL").setAttribute("d", `M${pt(p.elx, up(p.ely))} L${pt(p.wlx, p.wly)}`);
  S("handR").setAttribute("cx", p.wrx); S("handR").setAttribute("cy", p.wry);
  S("handL").setAttribute("cx", p.wlx); S("handL").setAttribute("cy", p.wly);
  // small phone in hands
  const mx = (p.wlx + p.wrx) / 2, my = (p.wly + p.wry) / 2 - 30;
  S("mph").setAttribute("x", mx - 20); S("mph").setAttribute("y", my - 35);
  S("mphs").setAttribute("x", mx - 16); S("mphs").setAttribute("y", my - 29);
  S("mphone").setAttribute("opacity", clamp(p.ph * 1.4 - 0.2).toFixed(3));
}

/* ================= studio bubbles ================= */
const chipEls = [0, 1, 2, 3].map((i) => S("chip" + i));
const mcEls = Array.from({ length: 10 }, (_, i) => S("mc" + i));
let sizes = null;
function measure() { sizes = { chip: chipEls.map((e) => [e.offsetWidth, e.offsetHeight]), mc: mcEls.map((e) => [e.offsetWidth, e.offsetHeight]) }; }
const CHIP_TARGET = [[236, 806], [796, 760], [226, 1086], [812, 1046]];
const PH_IN = [520, 672];
function placeEl(el, wh, x, y, sc, op, rot = 0, z = 5, blur = 0) {
  el.style.transform = `translate(${(x - wh[0] / 2).toFixed(1)}px, ${(y - wh[1] / 2).toFixed(1)}px) scale(${sc.toFixed(3)}) rotate(${rot.toFixed(2)}deg)`;
  el.style.opacity = op.toFixed(3); el.style.zIndex = z;
  el.style.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : "none";
}
function swarmAngle(t) {
  const a = C.s12, b = C.s14, c = C.s15;
  if (t < a) return 0;
  if (t < b) return 1.55 * (t - a);
  const A1 = 1.55 * (b - a);
  if (t < c) return A1 + 0.45 * (t - b);
  const A2 = A1 + 0.45 * (c - b);
  return A2 + 0.45 * 0.3 * (1 - Math.exp(-(t - c) / 0.3)); // eases to a stop: the freeze
}
const VOFF = [-360, -210, -70, 70, 210, -290, -140, 0, 140, 300];
function renderBubbles(t) {
  if (!sizes) measure();
  chipEls.forEach((el, i) => {
    const tA = K.CHIP_T[i];
    if (t < tA - 0.02 || t > C.s5 + 0.1) { el.style.opacity = 0; return; }
    const p = prog(t, tA, 0.5), q = eOutBack(p, 1.4);
    const [tx, ty] = CHIP_TARGET[i];
    const x = lerp(PH_IN[0], tx, q) + Math.sin(t * 1.3 + i * 1.9) * 8;
    const y = lerp(PH_IN[1], ty, q) + Math.sin(t * 1.6 + i * 2.3) * 10;
    placeEl(el, sizes.chip[i], x, y, lerp(0.35, 1, eOutC(p)), clamp((t - tA) / 0.1), Math.sin(t * 1.1 + i) * 2.2, 6);
  });
  mcEls.forEach((el, i) => {
    const tA = C.s12 + i * 0.055;
    if (t < tA - 0.02 || t > C.s15 + 1.4) { el.style.opacity = 0; return; }
    const th = i * (2 * Math.PI / 10) + swarmAngle(t);
    const depth = Math.sin(th);
    const ox = 540 + 300 * Math.cos(th), oy = 1110 + VOFF[i] + 110 * depth;
    const p = eOutC(prog(t, tA, 0.42));
    const x = lerp(600, ox, p), y = lerp(700, oy, p);
    let op = clamp((t - tA) / 0.08) * (depth > 0 ? 1 : 0.78);
    if (t > C.s14) op *= lerp(1, 0.6, prog(t, C.s14, 0.4));
    const fade = prog(t, C.s15 + 0.3, 1.0);
    op *= 1 - fade;
    placeEl(el, sizes.mc[i], x, y, (0.8 + 0.22 * (depth + 1) / 2) * lerp(0.4, 1, p), op, Math.cos(th) * 4, depth > 0 ? 7 : 2, fade * 10);
  });
}

/* ================= rim light + focus ================= */
function renderStudio(t) {
  const g = sm(prog(t, 24.55, 0.7));
  const r = Math.round(lerp(150, 120, g)), gg = Math.round(lerp(190, 255, g)), b = Math.round(lerp(255, 140, g));
  S("figwrap").style.filter = `drop-shadow(0 -2px 2px rgba(${r},${gg},${b},0.9)) drop-shadow(0 0 22px rgba(${r},${gg},${b},0.32))`;
  drawFig(poseAt(t), t);
}

/* ================= THREE.js objects ================= */
let R3 = null;
function build3D() {
  const canvas = S("gl");
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
  renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1080 / 1920, 0.1, 100);
  camera.position.set(0, 0.5, 10); camera.lookAt(0, -0.15, 0);
  // studio environment for reflections
  const env = new THREE.Scene();
  const panel = (w, h, x, y, z, ry, rx, I) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(I, I, I), side: THREE.DoubleSide })); m.position.set(x, y, z); m.rotation.y = ry; m.rotation.x = rx; env.add(m); };
  env.background = new THREE.Color(0x15161a);
  panel(8, 3, 0, 6, 0, 0, Math.PI / 2, 3.2); panel(2, 8, -6, 1, 1, Math.PI / 2, 0, 2.2); panel(2, 8, 6, 1, -1, -Math.PI / 2, 0, 1.4);
  panel(10, 2, 0, -1, -7, 0, 0, 0.8); panel(3, 3, 3, 2, 7, Math.PI, 0, 1.8);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(env, 0.03).texture;
  const key = new THREE.DirectionalLight(0xfff1e0, 1.6); key.position.set(-3, 5, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xdfe9ff, 1.2); rim.position.set(4, 3, -5); scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 0.55));
  const Y = -0.15;
  const chrome = new THREE.MeshStandardMaterial({ color: 0xe6e8ee, metalness: 1, roughness: 0.2, envMapIntensity: 1.3 });

  // --- plate + cutlery
  const plate = new THREE.Group();
  const prof = [[0, 0], [0.86, 0], [0.92, 0.03], [0.98, 0.1], [1.14, 0.17], [1.2, 0.19], [1.19, 0.215], [1.12, 0.2], [0.97, 0.15], [0.88, 0.075], [0, 0.065]].map(([x, y]) => new THREE.Vector2(x, y));
  const porcelain = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.1 });
  plate.add(new THREE.Mesh(new THREE.LatheGeometry(prof, 120), porcelain));
  const rimLine = new THREE.Mesh(new THREE.TorusGeometry(1.06, 0.012, 8, 120), new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: 0.25 }));
  rimLine.rotation.x = Math.PI / 2; rimLine.position.y = 0.165; plate.add(rimLine);
  const fork = new THREE.Group();
  fork.add(new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.035, 1.25), chrome));
  const fneck = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.03, 0.22), chrome); fneck.position.z = -0.72; fork.add(fneck);
  for (let k = 0; k < 4; k++) { const tine = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.42), chrome); tine.position.set(-0.075 + k * 0.05, 0, -1.03); fork.add(tine); }
  fork.position.set(-1.48, 0.02, 0.1); plate.add(fork);
  const knife = new THREE.Group();
  const kh = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.05, 0.8), chrome); kh.position.z = 0.35; knife.add(kh);
  const bs = new THREE.Shape(); bs.moveTo(-0.08, 0); bs.lineTo(0.08, 0); bs.lineTo(0.08, 0.86); bs.quadraticCurveTo(0.06, 1.02, -0.08, 1.02); bs.lineTo(-0.08, 0);
  const blade = new THREE.Mesh(new THREE.ExtrudeGeometry(bs, { depth: 0.02, bevelEnabled: false }), chrome); blade.rotation.x = Math.PI / 2; blade.position.set(0, 0.0, -0.05); blade.rotation.z = Math.PI; knife.add(blade);
  knife.position.set(1.48, 0.02, 0.1); plate.add(knife);
  const plateRoot = new THREE.Group(); plateRoot.add(plate); plateRoot.position.y = Y; scene.add(plateRoot);

  // --- glass house
  const house = new THREE.Group();
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xeafffb, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.3, clearcoat: 1, envMapIntensity: 2.2, side: THREE.DoubleSide, depthWrite: false });
  const edgeMat = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.95 });
  const addGlass = (geo, x, y, z) => { const m = new THREE.Mesh(geo, glass); m.position.set(x, y, z); house.add(m); const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo), edgeMat); e.position.set(x, y, z); house.add(e); return m; };
  addGlass(new THREE.BoxGeometry(1.6, 1.05, 1.15), 0, 0, 0);
  const rs = new THREE.Shape(); rs.moveTo(-0.92, 0); rs.lineTo(0.92, 0); rs.lineTo(0, 0.72); rs.lineTo(-0.92, 0);
  const roofGeo = new THREE.ExtrudeGeometry(rs, { depth: 1.27, bevelEnabled: false }); roofGeo.translate(0, 0, -0.635);
  addGlass(roofGeo, 0, 0.525, 0);
  addGlass(new THREE.BoxGeometry(0.2, 0.42, 0.2), 0.45, 1.0, -0.1);
  const warm = new THREE.MeshBasicMaterial({ color: 0xffd38a, transparent: true, opacity: 0.9 });
  const glow = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.55, 0.6), new THREE.MeshBasicMaterial({ color: 0xfff0c8, transparent: true, opacity: 0.35 })); glow.position.y = -0.1; house.add(glow);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.5), warm); door.position.set(0.0, -0.27, 0.58); house.add(door);
  const w1 = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.24), warm); w1.position.set(-0.48, 0.08, 0.58); house.add(w1);
  const w2 = w1.clone(); w2.position.x = 0.48; house.add(w2);
  const houseRoot = new THREE.Group(); houseRoot.add(house); houseRoot.position.y = Y - 0.1; scene.add(houseRoot);

  // --- folded shirt
  const shirt = new THREE.Group();
  const fabric = new THREE.MeshPhysicalMaterial({ color: 0xfbf7f2, roughness: 0.62, sheen: 1, sheenColor: new THREE.Color(0xffd6e2), sheenRoughness: 0.5, clearcoat: 0.15 });
  const rr = (w, h, r) => { const s = new THREE.Shape(); s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2); return s; };
  shirt.add(new THREE.Mesh(new THREE.ExtrudeGeometry(rr(1.55, 1.75, 0.16), { depth: 0.2, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 6, curveSegments: 12 }), fabric));
  const collarMat = new THREE.MeshPhysicalMaterial({ color: 0xf2ece6, roughness: 0.55, sheen: 1, sheenColor: new THREE.Color(0xffc2d4) });
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.07, 16, 48, Math.PI), collarMat); band.rotation.z = Math.PI; band.position.set(0, 0.84, 0.3); band.scale.set(1, 0.55, 1); shirt.add(band);
  const flap = new THREE.Shape(); flap.moveTo(0, 0); flap.lineTo(0.36, 0.06); flap.lineTo(0.06, -0.36); flap.lineTo(0, 0);
  const fl = new THREE.Mesh(new THREE.ExtrudeGeometry(flap, { depth: 0.04, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02 }), collarMat); fl.position.set(0.02, 0.78, 0.3); shirt.add(fl);
  const fr = fl.clone(); fr.scale.x = -1; fr.position.x = -0.02; shirt.add(fr);
  const plk = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.2, 0.03), collarMat); plk.position.set(0, 0.0, 0.29); shirt.add(plk);
  const btnMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.2, clearcoat: 1 });
  for (let k = 0; k < 4; k++) { const bt = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.02, 20), btnMat); bt.rotation.x = Math.PI / 2; bt.position.set(0, 0.45 - k * 0.3, 0.315); shirt.add(bt); }
  const pocket = new THREE.Mesh(new THREE.ExtrudeGeometry(rr(0.34, 0.36, 0.05), { depth: 0.015, bevelEnabled: false }), collarMat); pocket.position.set(-0.42, 0.28, 0.29); shirt.add(pocket);
  const fold = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.02, 0.02), new THREE.MeshStandardMaterial({ color: 0xe3d9d2, roughness: 0.8 })); fold.position.set(0, -0.48, 0.29); shirt.add(fold);
  const shirtRoot = new THREE.Group(); shirtRoot.add(shirt); shirtRoot.position.y = Y; scene.add(shirtRoot);

  // --- chrome truck
  const truck = new THREE.Group();
  const cargo = new THREE.Mesh(new THREE.BoxGeometry(1.9, 1.05, 0.95), chrome); cargo.position.set(-0.45, 0.62, 0); truck.add(cargo);
  const cp = new THREE.Shape(); cp.moveTo(0, 0); cp.lineTo(0.82, 0); cp.lineTo(0.82, 0.5); cp.lineTo(0.56, 0.9); cp.lineTo(0, 0.9); cp.lineTo(0, 0);
  const cabGeo = new THREE.ExtrudeGeometry(cp, { depth: 0.9, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.04, bevelSegments: 3 }); cabGeo.translate(0, 0, -0.45);
  const cab = new THREE.Mesh(cabGeo, chrome); cab.position.set(0.55, 0.1, 0); truck.add(cab);
  const dark = new THREE.MeshPhysicalMaterial({ color: 0x0d1220, roughness: 0.05, metalness: 0.2, clearcoat: 1, envMapIntensity: 1.6 });
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.3), dark); win.position.set(1.0, 0.82, 0.497); truck.add(win);
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.8), dark); ws.position.set(1.25, 0.8, 0); ws.rotation.y = Math.PI / 2; ws.rotation.x = 0; ws.rotation.z = 0; ws.rotateOnAxis(new THREE.Vector3(1, 0, 0), 0); ws.position.x = 1.25; truck.add(ws);
  ws.rotation.set(0, Math.PI / 2, 0); ws.rotateX(-0.57);
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(2.95, 0.14, 0.8), new THREE.MeshStandardMaterial({ color: 0x1a1c22, roughness: 0.5, metalness: 0.4 })); chassis.position.set(-0.05, 0.08, 0); truck.add(chassis);
  const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.1, 0.18), new THREE.MeshBasicMaterial({ color: 0xfff6d0 })); lamp.position.set(1.4, 0.38, 0.3); truck.add(lamp);
  const lamp2 = lamp.clone(); lamp2.position.z = -0.3; truck.add(lamp2);
  const tyre = new THREE.MeshStandardMaterial({ color: 0x141417, roughness: 0.75 });
  const wheels = [];
  [[-1.15, 0.48], [-0.55, 0.48], [0.95, 0.48], [-1.15, -0.48], [-0.55, -0.48], [0.95, -0.48]].forEach(([x, z]) => {
    const wg = new THREE.Group();
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.17, 32), tyre); tr.rotation.x = Math.PI / 2; wg.add(tr);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.18, 6), chrome); hub.rotation.x = Math.PI / 2; wg.add(hub);
    wg.position.set(x, 0.02, z); truck.add(wg); wheels.push(wg);
  });
  const truckRoot = new THREE.Group(); truckRoot.add(truck); truck.position.set(0.1, -0.55, 0); truckRoot.position.y = Y; scene.add(truckRoot);

  // --- cracked gear
  const gear = new THREE.Group();
  const stone = new THREE.MeshStandardMaterial({ color: 0x8d8d92, roughness: 0.82, metalness: 0.05 });
  const rOf = (th) => { const ph = ((th * 10 / (2 * Math.PI)) % 1 + 1) % 1; if (ph < 0.05) return 0.8; if (ph < 0.15) return lerp(0.8, 1.0, (ph - 0.05) / 0.1); if (ph < 0.4) return 1.0; if (ph < 0.5) return lerp(1.0, 0.8, (ph - 0.4) / 0.1); return 0.8; };
  const half = (a0, a1, jag) => {
    const s = new THREE.Shape(); const N = 160;
    for (let k = 0; k <= N; k++) { const th = lerp(a0, a1, k / N), r = rOf(th); k ? s.lineTo(r * Math.cos(th), r * Math.sin(th)) : s.moveTo(r * Math.cos(th), r * Math.sin(th)); }
    for (let k = 1; k <= 5; k++) { const r = lerp(0.8, 0.34, k / 5), th = a1 + (k % 2 ? jag : -jag); s.lineTo(r * Math.cos(th), r * Math.sin(th)); }
    for (let k = 0; k <= 40; k++) { const th = lerp(a1, a0, k / 40); s.lineTo(0.34 * Math.cos(th), 0.34 * Math.sin(th)); }
    for (let k = 1; k <= 5; k++) { const r = lerp(0.34, 0.8, k / 5), th = a0 + (k % 2 ? -jag : jag); s.lineTo(r * Math.cos(th), r * Math.sin(th)); }
    return new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.34, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2, curveSegments: 4 }), stone);
  };
  const gA = half(0.35, 3.55, 0.05), gB = half(3.55, 0.35 + 2 * Math.PI, 0.05);
  gA.position.set(-0.05, 0.05, 0); gA.rotation.z = 0.05; gB.position.set(0.06, -0.05, 0); gB.rotation.z = -0.06;
  gear.add(gA, gB);
  const debris = [];
  for (let k = 0; k < 5; k++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.07, 0.08), stone); d.position.set(Math.cos(k * 1.7 + 0.3) * 1.25, Math.sin(k * 2.3) * 0.9, 0.3); gear.add(d); debris.push(d); }
  const gearRoot = new THREE.Group(); gearRoot.add(gear); gearRoot.position.y = Y + 0.05; scene.add(gearRoot);

  // ---------- region objects ----------
  const gloss = (c, extra = {}) => new THREE.MeshPhysicalMaterial(Object.assign({ color: c, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 1.2 }, extra));
  const add = (g, m, x = 0, y = 0, z = 0) => { m.position.set(x, y, z); g.add(m); return m; };
  const mkRoot = (inner, y = Y) => { const r = new THREE.Group(); r.add(inner); r.position.y = y; r.visible = false; scene.add(r); return r; };

  // capsule (pharmacy)
  const capsule = new THREE.Group();
  const capHalf = (mat, dir) => { const h = new THREE.Group();
    add(h, new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.62, 48), mat), 0, 0.31 * dir, 0);
    const cap = add(h, new THREE.Mesh(new THREE.SphereGeometry(0.42, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), mat), 0, 0.62 * dir, 0); if (dir < 0) cap.rotation.x = Math.PI; return h; };
  capsule.add(capHalf(gloss(0xffffff), 1), capHalf(gloss(0x12a06a), -1));
  const tabletM = gloss(0xf7f7f2, { roughness: 0.35 });
  const tab1 = add(capsule, new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.13, 40), tabletM), -1.05, 0.75, 0.3);
  const tab2 = add(capsule, new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.12, 40), tabletM), 1.0, -0.7, 0.2);
  const capsuleRoot = mkRoot(capsule);

  // dumbbell (gym)
  const dumbbell = new THREE.Group();
  const rubber = gloss(0x1c1e24, { roughness: 0.45, clearcoat: 0.4 });
  const cyl = (r, h, m) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 48), m); c.rotation.z = Math.PI / 2; return c; };
  add(dumbbell, cyl(0.075, 1.9, chrome));
  [-1, 1].forEach((s) => { add(dumbbell, cyl(0.52, 0.17, rubber), 0.5 * s); add(dumbbell, cyl(0.43, 0.15, rubber), 0.67 * s); add(dumbbell, cyl(0.12, 0.09, chrome), 0.8 * s); add(dumbbell, cyl(0.2, 0.03, chrome), 0.405 * s); });
  const dumbbellRoot = mkRoot(dumbbell);

  // car (car wash) with bubbles
  const car = new THREE.Group();
  const paint = gloss(0xf3f5f8, { metalness: 0.25, roughness: 0.22 });
  const cpf = new THREE.Shape(); [[-1.2, 0.1], [1.2, 0.1], [1.22, 0.4], [0.8, 0.5], [0.36, 0.86], [-0.55, 0.86], [-0.98, 0.5], [-1.22, 0.45]].forEach(([x, y], i) => (i ? cpf.lineTo(x, y) : cpf.moveTo(x, y)));
  const cg = new THREE.ExtrudeGeometry(cpf, { depth: 0.86, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 4 }); cg.translate(0, 0, -0.43);
  add(car, new THREE.Mesh(cg, paint));
  const wsh = new THREE.Shape(); [[-0.9, 0.5], [0.72, 0.5], [0.34, 0.82], [-0.52, 0.82]].forEach(([x, y], i) => (i ? wsh.lineTo(x, y) : wsh.moveTo(x, y)));
  const wg2 = new THREE.ExtrudeGeometry(wsh, { depth: 1.0, bevelEnabled: false }); wg2.translate(0, 0, -0.5);
  add(car, new THREE.Mesh(wg2, dark));
  const carWheels = [];
  [[-0.72, 0.47], [0.72, 0.47], [-0.72, -0.47], [0.72, -0.47]].forEach(([x, z]) => { const w = new THREE.Group();
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.16, 32), tyre); tr.rotation.x = Math.PI / 2; w.add(tr);
    const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.17, 10), chrome); hb.rotation.x = Math.PI / 2; w.add(hb);
    add(car, w, x, 0.1, z); carWheels.push(w); });
  const bubbleM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.02, transparent: true, opacity: 0.3, clearcoat: 1, envMapIntensity: 2.5, depthWrite: false });
  const bubbles = [];
  for (let k = 0; k < 9; k++) { const r = 0.08 + ((k * 37) % 10) / 70; const b = add(car, new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), bubbleM), -1.1 + k * 0.28, 0.85 + ((k * 53) % 7) / 16, ((k * 29) % 9) / 10 - 0.45); b.userData.y0 = b.position.y; bubbles.push(b); }
  const carRoot = mkRoot(car, Y - 0.3);

  // coffee cup (cafe)
  const cup = new THREE.Group();
  const porc2 = porcelain.clone(); porc2.side = THREE.DoubleSide;
  const cupProf = [[0, 0.1], [0.42, 0.12], [0.54, 0.72], [0.57, 0.76], [0.62, 0.76], [0.6, 0.7], [0.46, 0.04], [0.38, 0], [0, 0]].map(([x, y]) => new THREE.Vector2(x, y));
  add(cup, new THREE.Mesh(new THREE.LatheGeometry(cupProf, 96), porc2));
  add(cup, new THREE.Mesh(new THREE.CylinderGeometry(0.53, 0.53, 0.02, 64), gloss(0x5a3216, { roughness: 0.25 })), 0, 0.64, 0);
  add(cup, new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.03, 12, 32), gloss(0xe9d7bd)), 0, 0.655, 0).rotation.x = Math.PI / 2;
  const handle = add(cup, new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.055, 16, 40, Math.PI * 1.25), porcelain), 0.6, 0.4, 0); handle.rotation.z = -Math.PI * 0.62;
  const saucerProf = [[0, 0], [0.95, 0.02], [1.05, 0.1], [1.0, 0.12], [0.62, 0.06], [0, 0.05]].map(([x, y]) => new THREE.Vector2(x, y));
  add(cup, new THREE.Mesh(new THREE.LatheGeometry(saucerProf, 96), porc2), 0, -0.06, 0);
  const cupRoot = mkRoot(cup, Y - 0.3);

  // scissors (salon)
  const scissors = new THREE.Group();
  const handleM = gloss(0x101216, { roughness: 0.3 });
  const arm = (side) => { const a = new THREE.Group();
    const bs2 = new THREE.Shape(); bs2.moveTo(-0.08, 0.07); bs2.lineTo(1.35, 0.01); bs2.lineTo(1.35, -0.01); bs2.lineTo(-0.08, -0.07); bs2.lineTo(-0.08, 0.07);
    add(a, new THREE.Mesh(new THREE.ExtrudeGeometry(bs2, { depth: 0.04, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.01 }), chrome), 0, 0, side * 0.03);
    const sh = add(a, new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.08, 0.05), chrome), -0.36, -side * 0.08, side * 0.03); sh.rotation.z = side * 0.28;
    add(a, new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.07, 16, 48), handleM), -0.82, -side * 0.28, side * 0.03);
    return a; };
  const armA = arm(1), armB = arm(-1); scissors.add(armA, armB);
  add(scissors, new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.16, 16), chrome)).rotation.x = Math.PI / 2;
  const scissorsRoot = mkRoot(scissors);

  // hard hat (construction)
  const hat = new THREE.Group();
  const hatM = gloss(0xf2a000, { roughness: 0.36, envMapIntensity: 0.7 });
  const hp = []; for (let k = 0; k <= 24; k++) { const a = (k / 24) * Math.PI / 2; hp.push(new THREE.Vector2(0.78 * Math.cos(a), 0.74 * Math.sin(a))); }
  hp.reverse(); hp.push(new THREE.Vector2(0.78, -0.02), new THREE.Vector2(1.08, -0.06), new THREE.Vector2(1.1, -0.1), new THREE.Vector2(0.76, -0.08));
  add(hat, new THREE.Mesh(new THREE.LatheGeometry(hp, 96), new THREE.MeshPhysicalMaterial({ color: 0xf2a000, roughness: 0.36, clearcoat: 1, envMapIntensity: 0.7, side: THREE.DoubleSide })));
  const ridge = add(hat, new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.055, 12, 64, Math.PI), hatM)); ridge.rotation.y = Math.PI / 2;
  const hatRoot = mkRoot(hat, Y - 0.25);

  // key (lettings)
  const keyObj = new THREE.Group();
  add(keyObj, new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.12, 24, 64), chrome), -0.95, 0, 0);
  add(keyObj, new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.16, 0.1), chrome), 0.2, 0, 0);
  [[0.62, 0.22], [0.8, 0.14], [0.96, 0.26]].forEach(([x, h]) => add(keyObj, new THREE.Mesh(new THREE.BoxGeometry(0.12, h, 0.1), chrome), x, -0.08 - h / 2, 0));
  const tagS = rr(0.42, 0.62, 0.1); const tag = add(keyObj, new THREE.Mesh(new THREE.ExtrudeGeometry(tagS, { depth: 0.05, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02 }), gloss(0x2ec4b6)), -1.15, -0.62, -0.03); tag.rotation.z = 0.35;
  add(keyObj, new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.025, 10, 32), chrome), -1.2, -0.3, 0);
  const keyRoot = mkRoot(keyObj);

  // tooth (dental)
  const tooth = new THREE.Group();
  const enamel = gloss(0xfdfbf6, { roughness: 0.1 });
  const crown = add(tooth, new THREE.Mesh(new THREE.SphereGeometry(0.62, 64, 48), enamel), 0, 0.42, 0); crown.scale.set(1, 0.72, 0.85);
  [-0.26, 0.26].forEach((x) => add(tooth, new THREE.Mesh(new THREE.SphereGeometry(0.3, 32, 24), enamel), x, 0.66, 0));
  add(tooth, new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.42, 0.45, 48), enamel), 0, 0.12, 0);
  [-1, 1].forEach((s) => { const r = add(tooth, new THREE.Mesh(new THREE.ConeGeometry(0.22, 1.0, 32), enamel), 0.24 * s, -0.5, 0); r.rotation.z = Math.PI - s * 0.12; });
  const toothRoot = mkRoot(tooth, Y + 0.05);

  // wrench (auto repair)
  const wrench = new THREE.Group();
  add(wrench, new THREE.Mesh(new THREE.ExtrudeGeometry(rr(1.9, 0.3, 0.14), { depth: 0.1, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03 }), chrome), -0.3, 0, -0.05);
  const hs = new THREE.Shape(); const R0 = 0.44, a0 = Math.asin(0.16 / R0);
  for (let k = 0; k <= 48; k++) { const a = lerp(a0, 2 * Math.PI - a0, k / 48); const x = R0 * Math.cos(a), y = R0 * Math.sin(a); k ? hs.lineTo(x, y) : hs.moveTo(x, y); }
  hs.lineTo(0.02, -0.16); hs.lineTo(0.02, 0.16); hs.lineTo(R0 * Math.cos(a0), 0.16);
  add(wrench, new THREE.Mesh(new THREE.ExtrudeGeometry(hs, { depth: 0.12, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03 }), chrome), 0.86, 0, -0.06);
  add(wrench, new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.05, 12, 32), dark), -1.1, 0, 0.06);
  const nut = add(wrench, new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.14, 6), chrome), -0.8, 0.8, 0.2); nut.rotation.x = Math.PI / 2;
  const wrenchRoot = mkRoot(wrench);

  // ---------- registry: each object = root + its motion from local time u ----------
  const spinIn = (root, inner, s0, s1, rx, ry0, ry1, spin, yb, amp = 0.04) => (u) => { const p = eOutC(u / 0.7);
    root.scale.setScalar(lerp(s0, s1, p)); inner.rotation.set(rx, lerp(ry0, ry1, p) + u * spin, inner.rotation.z); root.position.y = yb + Math.sin(u * 2.2) * amp; };
  const OBJ = {
    plate: { root: plateRoot, anim: (u) => { const p = eOutC(u / 0.7); plateRoot.scale.setScalar(lerp(0.45, 0.82, p)); plate.rotation.set(0.95, lerp(-2.6, 0, p) + u * 0.25, 0); plateRoot.position.y = -0.15 + Math.sin(u * 2) * 0.03; } },
    house: { root: houseRoot, anim: (u) => { const p = eOutC(u / 0.7); houseRoot.scale.setScalar(lerp(0.5, 1.0, p)); house.rotation.set(0.28, lerp(-1.9, -0.55, p) + u * 0.32, 0); houseRoot.position.y = -0.25 + Math.sin(u * 2.2) * 0.04; } },
    shirt: { root: shirtRoot, anim: (u) => { const p = eOutC(u / 0.7); shirtRoot.scale.setScalar(lerp(0.5, 0.95, p)); shirt.rotation.set(-0.55 + Math.sin(u * 1.8) * 0.05, lerp(1.2, 0, p) + Math.sin(u * 1.3) * 0.12, lerp(0.4, -0.08, p)); shirtRoot.position.y = -0.1 + Math.sin(u * 2.4) * 0.06; } },
    truck: { root: truckRoot, anim: (u) => { const p = eOutC(u / 0.85); const x = lerp(-5.2, 0, p); truckRoot.position.x = x; truckRoot.scale.setScalar(0.78);
      truck.rotation.set(0.12, -0.62, 0); truck.position.y = -0.55 + Math.abs(Math.sin(u * 14)) * 0.02 * (1 - p); wheels.forEach((w) => (w.rotation.z = -(x + 5.2) / 0.23)); } },
    capsule: { root: capsuleRoot, anim: (u) => { const p = eOutC(u / 0.7); capsuleRoot.scale.setScalar(lerp(0.5, 1.0, p)); capsule.rotation.set(0.25, lerp(-2.4, 0, p) + u * 0.5, 0.85 + Math.sin(u * 1.5) * 0.08);
      tab1.rotation.set(0.9 + u, u * 0.7, 0); tab2.rotation.set(-0.6 - u * 0.8, u, 0.4); capsuleRoot.position.y = Y + Math.sin(u * 2.2) * 0.05; } },
    dumbbell: { root: dumbbellRoot, anim: (u) => { const p = eOutC(u / 0.7); dumbbellRoot.scale.setScalar(lerp(0.5, 1.0, p)); dumbbell.rotation.set(0.3, lerp(-2.2, -0.55, p) + u * 0.35, 0.18); dumbbellRoot.position.y = Y + lerp(-0.6, 0, eOutBack(prog(u, 0, 0.6), 2)) + Math.sin(u * 2.4) * 0.04; } },
    car: { root: carRoot, anim: (u) => { const p = eOutC(u / 0.85); const x = lerp(-5.0, 0, p); carRoot.position.x = x; carRoot.scale.setScalar(1.0);
      car.rotation.set(0.14, -0.55, 0); carWheels.forEach((w) => (w.rotation.z = -(x + 5) / 0.23));
      bubbles.forEach((b, k) => { b.position.y = b.userData.y0 + ((u * 0.25 + k * 0.11) % 0.35); b.scale.setScalar(0.6 + 0.4 * eOutC(prog(u, 0.3 + k * 0.05, 0.4))); }); } },
    cup: { root: cupRoot, anim: (u) => { const p = eOutC(u / 0.7); cupRoot.scale.setScalar(lerp(0.6, 1.05, p)); cup.rotation.set(0.42, lerp(-2.0, -0.4, p) + u * 0.3, 0); cupRoot.position.y = Y - 0.12 + Math.sin(u * 2) * 0.03; } },
    scissors: { root: scissorsRoot, anim: (u) => { const p = eOutC(u / 0.7); scissorsRoot.scale.setScalar(lerp(0.5, 1.0, p)); scissors.rotation.set(0.4, lerp(-1.8, -0.2, p) + Math.sin(u) * 0.15, 0.55);
      const o = 0.12 + 0.2 * Math.abs(Math.sin(u * 4.2)); armA.rotation.z = o; armB.rotation.z = -o; scissorsRoot.position.y = Y + Math.sin(u * 2.2) * 0.04; } },
    hardhat: { root: hatRoot, anim: (u) => { const p = eOutC(u / 0.7); hatRoot.scale.setScalar(lerp(0.5, 0.95, p)); hat.rotation.set(0.5 + Math.sin(u * 1.6) * 0.05, lerp(-2.2, -0.3, p) + u * 0.3, 0.1);
      hatRoot.position.y = Y + 0.02 + lerp(1.2, 0, eOutBack(prog(u, 0, 0.55), 1.8)); } },
    key: { root: keyRoot, anim: (u) => { const p = eOutC(u / 0.7); keyRoot.scale.setScalar(lerp(0.5, 1.0, p)); keyObj.rotation.set(0.45, lerp(-2.4, -0.35, p) + u * 0.45, -0.3 + Math.sin(u * 1.7) * 0.06); keyRoot.position.y = Y + Math.sin(u * 2.2) * 0.05; } },
    tooth: { root: toothRoot, anim: (u) => { const p = eOutC(u / 0.7); toothRoot.scale.setScalar(lerp(0.5, 1.05, p)); tooth.rotation.set(0.2, lerp(-2.2, -0.3, p) + u * 0.45, 0.05); toothRoot.position.y = Y + 0.05 + Math.sin(u * 2.2) * 0.05; } },
    wrench: { root: wrenchRoot, anim: (u) => { const p = eOutC(u / 0.7); wrenchRoot.scale.setScalar(lerp(0.5, 0.95, p)); wrench.rotation.set(0.35, lerp(-2.0, -0.3, p) + Math.sin(u * 1.2) * 0.12, 0.62 + Math.sin(u * 1.5) * 0.05);
      nut.rotation.y = u * 2; wrenchRoot.position.y = Y + Math.sin(u * 2.2) * 0.04; } },
  };
  plateRoot.visible = houseRoot.visible = shirtRoot.visible = truckRoot.visible = false;
  R3 = { renderer, scene, camera, OBJ, gearRoot, gear, debris };
}
function render3D(t) {
  if (!R3) return;
  const { renderer, scene, camera, OBJ } = R3;
  const W = [[C.s8, C.s9], [C.s9, C.s10], [C.s10, C.s11], [C.s11, C.s12]];
  for (const k in OBJ) OBJ[k].root.visible = false;
  K.OBJS.forEach((name, i) => { const [a, b] = W[i]; if (t >= a && t < b) { OBJ[name].root.visible = true; OBJ[name].anim(t - a); } });
  R3.gearRoot.visible = t >= C.s13 && t < C.s14;
  if (R3.gearRoot.visible) { const u = t - C.s13, p = eOutC(u / 0.5);
    R3.gearRoot.scale.setScalar(lerp(0.6, 1.08, p)); R3.gear.rotation.set(0.35, -0.3, u * 0.5);
    R3.debris.forEach((d, k) => { d.position.z = 0.3 + u * 0.15 * (k + 1); d.rotation.set(u * 2 + k, u * 1.5, 0); }); }
  renderer.render(scene, camera);
}

/* ================= GSAP timeline ================= */
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
// kinetic words
$$(".tg .w").forEach((w) => {
  const t = parseFloat(w.dataset.t);
  const acc = w.classList.contains("acc");
  if (t <= 0.01) { tl.set(w, { opacity: 1 }, 0); return; }
  if (acc) tl.fromTo(w, { opacity: 0, y: 30, scale: 0.7, filter: "blur(10px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.34, ease: "back.out(2)" }, t - 0.02);
  else tl.fromTo(w, { opacity: 0, y: 34, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.28, ease: "power3.out" }, t - 0.02);
});
// big bubble (t12)
const firstBub = $("#t12 .bigbubble .w");
tl.fromTo("#t12 .bigbubble", { opacity: 0, scale: 0.8, y: 50 }, { opacity: 1, scale: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, parseFloat(firstBub.dataset.t) - 0.18);
tl.to("#t12", { opacity: 0, filter: "blur(10px)", duration: 0.4, ease: "power2.in" }, C.s15 + 0.45);
// hero text (t20) punch
tl.fromTo("#t20 .main", { scale: 1.5 }, { scale: 1, duration: 0.5, ease: "expo.out" }, C.s23);

// studio camera: focus pulls and push-ins
tl.fromTo("#t1 .lead", { scale: 1.12 }, { scale: 1, duration: 0.7, ease: "power3.out" }, 0);
tl.fromTo("#st-cam", { filter: "blur(12px)", scale: 1.06 }, { filter: "blur(0px)", scale: 1, duration: 0.75, ease: "power2.out" }, 0);
tl.fromTo("#st-cam", { filter: "blur(14px)", scale: 1.05 }, { filter: "blur(0px)", scale: 1, duration: 0.35, ease: "power2.out", immediateRender: false }, C.s12);
tl.fromTo("#st-cam", { filter: "blur(10px)" }, { filter: "blur(0px)", duration: 0.3, ease: "power2.out", immediateRender: false }, C.s14);
tl.to("#st-cam", { filter: "blur(7px)", scale: 1.03, duration: 1.2, ease: "sine.inOut" }, C.s15 + 0.9);
tl.to("#st-cam", { filter: "blur(0px)", scale: 1, duration: 0.3, ease: "power2.out" }, 24.3);
tl.fromTo("#st-cam", { filter: "blur(12px)" }, { filter: "blur(0px)", duration: 0.35, ease: "power2.out", immediateRender: false }, C.s21);
tl.fromTo("#st-cam", { scale: 1.0 }, { scale: 1.07, duration: 3.9, ease: "sine.out", immediateRender: false }, C.s21);
tl.set("#st-cam", { scale: 1 }, C.s22);
tl.fromTo("#st-cam", { scale: 1 }, { scale: 1.05, duration: 2.0, ease: "sine.inOut", immediateRender: false }, C.s22);
tl.fromTo("#st-cam", { scale: 1.12 }, { scale: 1.0, duration: 0.6, ease: "expo.out", immediateRender: false }, C.s23);

// phone states
tl.to("#ph-in", { scale: 0.2, opacity: 0, duration: 0.2, ease: "power2.in" }, K.CHIP_T[0] - 0.06);
tl.fromTo("#pill", { opacity: 0, x: 40, scale: 0.6 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: "back.out(2)" }, 4.55);
tl.fromTo("#badge", { opacity: 0, y: 30, scale: 0.6, rotation: -15 }, { opacity: 1, y: 0, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }, 4.75);
tl.to("#pill", { y: -14, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: 1 }, 5.0);
tl.set(["#pill", "#badge"], { opacity: 0 }, C.s5 + 0.05);
tl.fromTo("#ph-head .gs", { opacity: 0.75 }, { opacity: 1, duration: 0.2 }, 4.5);
tl.set("#ph-flood", { opacity: 1 }, C.s12);
tl.fromTo("#ph-flood-in", { y: 0 }, { y: -540, duration: C.s15 - C.s12, ease: "power1.out" }, C.s12);
tl.fromTo("#ph-unread", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(3)" }, C.s12 + 0.1);
tl.to("#phone", { opacity: 0.55, duration: 1.0 }, C.s15 + 0.3);
tl.to("#phone", { opacity: 1, duration: 0.5 }, 24.5);
tl.to("#phone-green", { opacity: 1, duration: 0.7 }, 24.55);
tl.to("#st-green", { opacity: 1, duration: 0.8, ease: "sine.inOut" }, 24.55);
// MYST mascot lands
tl.fromTo("#beam", { opacity: 0, scaleY: 0 }, { opacity: 1, scaleY: 1, duration: 0.18, ease: "power2.out" }, 24.22);
tl.to("#beam", { opacity: 0, scaleX: 2.2, duration: 0.7, ease: "power2.out" }, 24.8);
tl.fromTo("#mhero", { opacity: 0, y: -1250 }, { opacity: 1, y: -140, duration: 0.3, ease: "power2.in" }, 24.3);
tl.to("#mhero", { y: 0, duration: 0.32, ease: "power2.out" }, 24.6);
tl.to("#mhero", { scaleY: 0.92, scaleX: 1.06, duration: 0.1, ease: "power2.out" }, 24.9);
tl.to("#mhero", { scaleY: 1, scaleX: 1, duration: 0.35, ease: "back.out(3)" }, 25.0);
tl.fromTo("#landring", { opacity: 1, scale: 0.4 }, { opacity: 0, scale: 1.5, duration: 0.8, ease: "power2.out", immediateRender: false }, 24.9);
tl.set("#mhero", { opacity: 0 }, C.s17);
// solution: cube into the phone, dashboard
const T_HIT = K.T_MORNING - 0.25;
tl.set("#mhero", { opacity: 1, y: 0 }, C.s21);
tl.to("#mhero", { scaleY: 1.018, scaleX: 0.995, duration: 0.85, ease: "sine.inOut", yoyo: true, repeat: 3 }, C.s21 + 0.4);
tl.fromTo("#cube", { opacity: 0, x: 150, y: 1300, scale: 0.6, rotation: 0 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, C.s21 + 0.05);
tl.to("#cube", { x: 525, duration: T_HIT - C.s21 - 0.35, ease: "power1.inOut" }, C.s21 + 0.32);
tl.to("#cube", { y: 560, scale: 0.55, rotation: 360, duration: T_HIT - C.s21 - 0.35, ease: "power2.inOut" }, C.s21 + 0.32);
tl.to("#cube", { opacity: 0, scale: 0.2, duration: 0.12 }, T_HIT);
tl.fromTo("#flash", { opacity: 0 }, { opacity: 1, duration: 0.1 }, T_HIT);
tl.to("#flash", { opacity: 0, duration: 0.5 }, T_HIT + 0.12);
tl.to(["#ph-head", "#ph-flood", "#ph-unread"], { opacity: 0, duration: 0.15 }, T_HIT + 0.02);
tl.fromTo("#dash", { opacity: 0 }, { opacity: 1, duration: 0.2 }, T_HIT + 0.08);
tl.fromTo("#dash .dh", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T_HIT + 0.1);
$$("#dash .tile").forEach((el, i) => tl.fromTo(el, { opacity: 0, y: 30, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, T_HIT + 0.22 + i * 0.12));
tl.fromTo("#flag", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T_HIT + 0.9);
// growth
tl.set("#growline", { opacity: 1 }, C.s22);
tl.fromTo("#growbars rect", { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.5, ease: "back.out(1.5)", stagger: 0.12 }, C.s22 + 0.1);
tl.to(["#growp", "#growc"], { strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }, C.s22 + 0.15);
tl.to("#growhead", { opacity: 1, duration: 0.2 }, C.s22 + 1.2);
tl.set("#growline", { opacity: 0 }, C.s23);
// hero nod
tl.fromTo("#mhero", { opacity: 1, scale: 1, y: 0, rotation: 0 }, { scaleY: 0.96, rotation: -2, y: 6, duration: 0.18, ease: "power2.out", immediateRender: false }, C.s23 + 0.12);
tl.to("#mhero", { scaleY: 1, rotation: 0, y: 0, duration: 0.3, ease: "back.out(2)" }, C.s23 + 0.3);

// ---- arrow world
tl.fromTo("#acard", { x: -760, rotationY: 55, rotation: -8, transformPerspective: 1200 }, { x: 0, rotationY: 0, rotation: 0, duration: 0.55, ease: "expo.out" }, C.s5);
tl.to("#acard-red", { opacity: 1, duration: 0.22 }, C.s6);
tl.to("#arrowg", { rotation: 50, svgOrigin: "100 100", duration: 0.45, ease: "back.out(2.2)" }, C.s6);
tl.to("#acard", { rotation: 7, y: 40, duration: 0.5, ease: "power3.out" }, C.s6);
tl.to("#redglow", { opacity: 1, duration: 0.4 }, C.s6);
tl.set("#streak", { opacity: 1 }, C.s6);
tl.to(["#streakp", "#streakc"], { strokeDashoffset: 0, duration: 0.7, ease: "power2.out" }, C.s6 + 0.05);
tl.to("#acard", { scale: 1.1, duration: C.s8 - C.s7, ease: "sine.inOut" }, C.s7);
tl.to("#redglow", { opacity: 0.55, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 3 }, C.s7);

// ---- object worlds: message cards
K.WCARD_T.forEach((t, i) => tl.fromTo("#wc" + i, { opacity: 0, y: 70, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.7)" }, t));
K.WCARD_T.forEach((t, i) => tl.set("#wc" + i, { opacity: 0 }, [C.s9, C.s10, C.s11, C.s12][i]));
// ---- grey world: smoked bubbles pile up
$$(".smoke").forEach((el, i) => tl.fromTo(el, { opacity: 0, scale: 0.5, xPercent: -50, yPercent: -50 }, { opacity: 1, scale: 1, xPercent: -50, yPercent: -50, duration: 0.25, ease: "back.out(2.4)" }, C.s13 + 0.04 + i * 0.11));
$$(".smoke").forEach((el, i) => tl.to(el, { y: (i % 2 ? -1 : 1) * 26, x: (i % 3 - 1) * 18, duration: C.s14 - C.s13, ease: "none" }, C.s13));

// ---- green worlds
const GC_START = [[125, 600], [345, 520], [625, 520], [845, 600]];
const GC_NODE = [[125, 645], [365, 595], [605, 595], [845, 645]];
const absorbT = [K.T_REPORTED + 0.1, K.T_REPORTED + 0.42, K.T_ONEP, K.T_PLACE];
tl.fromTo("#p-analysis", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, C.s17);
[0, 1, 2, 3].forEach((i) => {
  tl.fromTo("#gc" + i, { opacity: 0, x: GC_START[i][0], y: GC_START[i][1], scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, C.s17 + 0.04 * i);
  tl.to("#gc" + i, { x: 745, y: 1040, scale: 0.15, duration: 0.34, ease: "power2.in" }, absorbT[i] - 0.3);
  tl.set("#gc" + i, { opacity: 0 }, absorbT[i] + 0.04);
});
tl.set("#p-analysis", { opacity: 0 }, C.s18);
tl.fromTo("#p-auto", { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, C.s18);
tl.set("#links", { opacity: 1 }, C.s18);
const nodeT = [K.T_MYST, K.T_AI, K.T_WATCHES, K.T_ALL];
[0, 1, 2, 3].forEach((i) => {
  tl.fromTo("#gc" + i, { opacity: 0, x: GC_NODE[i][0], y: GC_NODE[i][1], scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }, nodeT[i] - 0.05);
  tl.to("#lk" + i, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, nodeT[i]);
});
tl.fromTo("#hub", { opacity: 0, scale: 0.3, svgOrigin: "560 1010" }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(3)" }, K.T_ALL + 0.25);
tl.set(["#p-auto", "#links", "#gc0", "#gc1", "#gc2", "#gc3"], { opacity: 0 }, C.s19);
tl.fromTo("#p-exec", { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }, C.s19);
tl.fromTo("#ring24", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.4, ease: "power3.out" }, C.s19);
tl.fromTo("#sweep", { rotation: 0, svgOrigin: "400 400" }, { rotation: 720, svgOrigin: "400 400", duration: C.s20 - C.s19, ease: "power1.inOut" }, C.s19);
tl.set(["#p-exec", "#ring24"], { opacity: 0 }, C.s20);
tl.set("#check", { opacity: 0 }, 0);
tl.fromTo("#p-plan", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, C.s20);
tl.fromTo("#check", { opacity: 0, y: 40, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out" }, C.s20 - 0.05);
[K.T_SALES, K.T_STAFF, K.T_STOCK, K.T_PROB].forEach((t, i) => {
  tl.to("#ck" + i, { opacity: 1, duration: 0.2 }, t - 0.02);
  tl.fromTo("#ck" + i + " .ckp", { strokeDashoffset: 60 }, { strokeDashoffset: 0, duration: 0.25, ease: "power2.out" }, t + 0.05);
  tl.fromTo("#ck" + i + " .bx", { backgroundColor: "rgba(91,227,107,0)" }, { backgroundColor: "rgba(91,227,107,0.35)", duration: 0.2 }, t + 0.05);
});

// ---- end card
tl.fromTo("#mglobal", { opacity: 0, y: 90 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, C.s24);
tl.fromTo("#endlogo", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, K.T_DM - 0.55);
tl.fromTo("#dmpill", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, K.T_DM - 0.05);
tl.fromTo("#dmpill .gr", { opacity: 0.25, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(3)" }, K.T_GROUP - 0.03);
tl.to("#dmpill", { scale: 1.05, boxShadow: "0 0 90px rgba(91,227,107,0.55), inset 0 2px 0 rgba(255,255,255,0.5)", duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 1 }, K.T_GROUP + 0.35);

tl.set({}, {}, FILM);
tl.eventCallback("onUpdate", () => renderAll(tl.time()));
window.__timelines["main"] = tl;

/* ================= per-frame render ================= */
function renderAll(t) {
  renderStudio(t);
  renderBubbles(t);
  render3D(t);
}
try { build3D(); } catch (e) { console.error("3D build failed", e); }
const ready = document.fonts.ready.then(() => { measure(); renderAll(0); });
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady.film = ready;
window.addEventListener("hf-seek", (e) => { const t = e.detail.time; if (sizes) renderAll(t); else e.detail.waitUntil(ready.then(() => renderAll(t))); });
renderAll(0);
