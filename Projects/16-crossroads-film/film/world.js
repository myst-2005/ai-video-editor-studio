// The CrossRoads world: land, roads, signs, tiles, students, phone, logo boards. No timing in this file.
THREE.ColorManagement.enabled = true;
const W = 1080, H = 1920, DUR = 28.2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), span = (t, a, b) => clamp((t - a) / (b - a)), mix = (a, b, u) => a + (b - a) * u;
const OUT = x => 1 - Math.pow(1 - clamp(x), 4), IO = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; },
  SOFT = x => { x = clamp(x); return x * x * (3 - 2 * x); }, IN = x => { x = clamp(x); return x * x * x; },
  POP = x => { x = clamp(x); return 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2); };
let seed = 11;
const R = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const V = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c);
const KEYS6 = ["R", "I", "A", "S", "E", "C"];
const COL = { R: "#F0662B", I: "#2C74F0", A: "#D6339B", S: "#16A870", E: "#F5AE14", C: "#7C5CF0" };
const NAME = { R: "Realistic", I: "Investigative", A: "Artistic", S: "Social", E: "Enterprising", C: "Conventional" };

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), preserveDrawingBuffer: true, powerPreference: "high-performance" });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0x1B2450, 20, 120);
const cam = new THREE.PerspectiveCamera(45, W / H, .2, 500);
const hemi = new THREE.HemisphereLight(0xffffff, 0x446644, .4); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; scene.add(sun, sun.target);
const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: .75, metalness: 0 }, o));

// ---------- helpers
function tex(w, h, draw) { const c = document.createElement("canvas"); c.width = Math.round(w); c.height = Math.round(h); draw(c.getContext("2d"), c.width, c.height); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 16; return t; }
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function rshape(w, h, r) { // explicit points, no duplicates, so bevels stay clean
  const P = [], n = 10; [[1, -1, -.5], [1, 1, 0], [-1, 1, .5], [-1, -1, 1]].forEach(([sx, sy, a]) => { for (let i = 0; i <= n; i++) { const t = (a + i / n / 2) * Math.PI; P.push(new THREE.Vector2(sx * (w / 2 - r) + r * Math.cos(t), sy * (h / 2 - r) + r * Math.sin(t))); } });
  return new THREE.Shape(P);
}
function slab(w, h, r, d, bv = .04) { const g = new THREE.ExtrudeGeometry(rshape(w - bv * 2, h - bv * 2, r), { depth: d - bv * 2, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 4, curveSegments: 12 }); g.translate(0, 0, -(d - bv * 2) / 2); return g; }
function face(w, h, r) { const g = new THREE.ShapeGeometry(rshape(w, h, r), 12), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; }
function merge(list) {
  const P = [], N = [], Cc = [];
  for (const [g0, col, m] of list) { const g = g0.index ? g0.toNonIndexed() : g0.clone(); if (m) g.applyMatrix4(m); g.computeVertexNormals(); const c = C(col); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) Cc.push(c.r, c.g, c.b); }
  const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); o.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); o.setAttribute("color", new THREE.Float32BufferAttribute(Cc, 3)); return o;
}
const M = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(s, s, s));

// ---------- sky
const skyU = { top: { value: C("#050817") }, hor: { value: C("#1B2450") }, sunC: { value: C("#fff") }, sunD: { value: V(0, .1, -1) }, sunA: { value: 0 }, star: { value: 1 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
  vertexShader: "varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
  fragmentShader: `varying vec3 d;uniform vec3 top,hor,sunC,sunD;uniform float sunA,star;
  float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.71)))*43758.5453);}
  void main(){vec3 n=normalize(d);float y=clamp(n.y,0.,1.);vec3 c=mix(hor,top,pow(y,.45));float s=max(dot(n,normalize(sunD)),0.);
  c+=sunC*sunA*(smoothstep(.9985,.9992,s)*.9+pow(s,24.)*.35);
  vec3 g=floor(n*110.);float r=h(g);vec3 f=fract(n*110.)-.5;c+=star*step(.986,r)*smoothstep(.28,.0,length(f))*vec3(.75,.82,1.)*smoothstep(.04,.3,n.y);gl_FragColor=vec4(c,1.);}` }));
sky.frustumCulled = false; scene.add(sky);

// ---------- land: paddy fields, hills
const landT = tex(2048, 2048, (g, w) => {
  g.fillStyle = "#57B457"; g.fillRect(0, 0, w, w); const G = ["#63C05C", "#4EA854", "#74CC62", "#5AB760", "#86D46A", "#49A050"];
  let y = 0; while (y < w) { const h = 90 + R() * 130; let x = -R() * 100; while (x < w) { const ww = 150 + R() * 260; g.fillStyle = G[Math.floor(R() * 6)]; g.fillRect(x + 4, y + 4, ww - 8, h - 8); g.globalAlpha = .12; g.fillStyle = "#1F6B3A"; for (let k = 10; k < h - 8; k += 12) g.fillRect(x + 8, y + k, ww - 16, 3); g.globalAlpha = 1; x += ww; } y += h; }
});
landT.wrapS = landT.wrapT = THREE.RepeatWrapping; landT.repeat.set(9, 9);
const land = new THREE.Mesh(new THREE.PlaneGeometry(560, 560), std({ map: landT, roughness: 1 })); land.rotation.x = -Math.PI / 2; land.receiveShadow = true; scene.add(land);
for (let i = 0; i < 26; i++) { const a = -Math.PI * (i / 25), r = 165 + R() * 60, m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), std({ color: ["#2C7F52", "#37905C", "#23714C"][i % 3], roughness: 1 })); m.scale.set(26 + R() * 24, 8 + R() * 12, 26); m.position.set(Math.cos(a) * r, -2, Math.sin(a) * r - 10); scene.add(m); }

// ---------- roads: one road in, six roads out
const X6 = k => (k - 2.5) * 4.1;
const roadC = KEYS6.map((_, k) => { const x = X6(k); return new THREE.CubicBezierCurve3(V(x * .12, 0, 1), V(x * .35, 0, -6), V(x, 0, -8), V(x, 0, -18)); });
function roadX(k, z) { if (z <= -18) return X6(k); if (z >= 1) return X6(k) * .12; const b = roadC[k]; let lo = 0, hi = 1; for (let i = 0; i < 20; i++) { const m = (lo + hi) / 2; if (b.getPoint(m).z > z) lo = m; else hi = m; } return b.getPoint(lo).x; }
function ribbon(pts, off, w, y, mat) {
  const P = [], I = [];
  pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], d = b.clone().sub(a).normalize(), n = V(-d.z, 0, d.x); for (const s of [-1, 1]) P.push(p.x + n.x * (off + s * w / 2), y, p.z + n.z * (off + s * w / 2)); if (i) { const k = i * 2; I.push(k - 2, k, k - 1, k - 1, k, k + 1); } });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, n.getY(i) < 0 ? -1 : 1, 0);
  if (n.getY(0) < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const q = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = q; } for (let i = 0; i < n.count; i++) n.setY(i, 1); }
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m;
}
const asphalt = std({ color: "#4A4F63", roughness: .9 }), paint = std({ color: "#ffffff", emissive: "#ffffff", emissiveIntensity: .12 });
const fills = [], RW = 2.7;
roadC.forEach((c, k) => {
  const p = []; for (let i = 0; i <= 60; i++) p.push(c.getPoint(i / 60)); for (let i = 1; i <= 66; i++) p.push(V(X6(k), 0, -18 - i * 2));
  ribbon(p, 0, RW, .02 + k * .002, asphalt);
  const col = C(COL[KEYS6[k]]), m = ribbon(p, 0, RW, .05 + k * .003, std({ color: col, emissive: col, emissiveIntensity: .12, roughness: .6 })); fills.push({ m, n: m.geometry.index.count });
  for (let i = 18; i < p.length - 1; i += (i < 60 ? 5 : 2)) ribbon([p[i], i < 60 ? p[i + 2] : p[i].clone().lerp(p[i + 1], .6)], 0, .12, .085, paint);
});
const appr = [V(0, 0, 130), V(0, 0, 2)]; ribbon(appr, 0, 4.2, .03, asphalt); for (const s of [-1, 1]) ribbon(appr, s * 1.9, .12, .07, paint);
for (let z = 128; z > 5; z -= 3.2) ribbon([V(0, 0, z), V(0, 0, z - 1.5)], 0, .16, .07, paint);
const disc = new THREE.Mesh(new THREE.CircleGeometry(2.7, 64), asphalt); disc.rotation.x = -Math.PI / 2; disc.position.y = .078; disc.receiveShadow = true; scene.add(disc);
const ringM = new THREE.Mesh(new THREE.RingGeometry(2.35, 2.5, 64), paint); ringM.rotation.x = -Math.PI / 2; ringM.position.y = .09; scene.add(ringM);

// ---------- coconut palms
{
  const L = [[new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, 0, 0), V(.25, 1.8, 0), V(.75, 3.6, 0), V(1.35, 5.1, 0)]), 10, .13, 6), "#9A7350"]];
  for (let i = 0; i < 9; i++) { const g = new THREE.PlaneGeometry(2.7, .62, 6, 2), p = g.attributes.position; for (let j = 0; j < p.count; j++) { const x = (p.getX(j) + 1.35) / 2.7, y = p.getY(j); p.setXYZ(j, x * 2.7, .5 * Math.sin(x * 2.2) - x * x * 1.5 - Math.abs(y) * .6, y * Math.sin(Math.PI * Math.min(1, x * .9 + .12)) * 1.3); } L.push([g, i % 2 ? "#3FA34D" : "#2F8F45", M(1.35, 5.1, 0, 0, i / 9 * 6.283 + .2, 0)]); }
  for (let i = 0; i < 4; i++) L.push([new THREE.SphereGeometry(.17, 8, 6), "#C98B3C", M(1.35 + .2 * Math.cos(i * 1.6), 4.9, .2 * Math.sin(i * 1.6))]);
  const N = 210, I = new THREE.InstancedMesh(merge(L), std({ vertexColors: true, side: 2, roughness: .8 }), N); I.castShadow = true; I.frustumCulled = false;
  for (let n = 0; n < N; n++) { const z = 75 - R() * 210, s = R() < .5 ? -1 : 1, x = s * ((z > 3 ? 7.5 : 15.5) + Math.pow(R(), 1.6) * 46); I.setMatrixAt(n, M(x, 0, z, 0, R() * 6.28, 0, .85 + R() * .6)); }
  scene.add(I);
}

// ---------- students (game pieces with a school bag)
const prof = [[0, 0], [.4, 0], [.43, .06], [.4, .14], [.3, .34], [.23, .66], [.2, .9], [.26, .98], [.2, 1.05]];
for (let i = 1; i <= 12; i++) { const a = -Math.PI / 2 + .62 + (Math.PI - .62) * i / 12; prof.push([Math.max(0, .31 * Math.cos(a)), 1.32 + .31 * Math.sin(a)]); }
const pawnG = new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), 24), bagG = slab(.4, .46, .1, .2, .04), GREY = C("#8B90A6");
const hero = new THREE.Group(), heroM = std({ color: GREY.clone(), roughness: .45 });
{ const a = new THREE.Mesh(pawnG, heroM), b = new THREE.Mesh(bagG, std({ color: "#2B2F55", roughness: .6 })); b.position.set(0, .74, .3); a.castShadow = b.castShadow = true; hero.add(a, b); scene.add(hero); }
const crowd = [];
{ let tries = 0; while (crowd.length < 430 && tries++ < 60000) {
    const z = -2.5 - R() * 45, x = (R() * 2 - 1) * Math.min(12.2, 4.5 - z * .55);
    if (crowd.some(c => (c.x - x) ** 2 + (c.z - z) ** 2 < .95)) continue;
    let k = 0, best = 1e9; for (let i = 0; i < 6; i++) { const d = Math.abs(roadX(i, z) - x) + R() * 1.2; if (d < best) { best = d; k = i; } }
    crowd.push({ x, z, k, j: (R() * 2 - 1) * .95, w: 5 + R() * 2.5, r: R(), s: .95 + R() * .2 });
} }
const cI = new THREE.InstancedMesh(pawnG, std({ roughness: .45 }), crowd.length), cB = new THREE.InstancedMesh(bagG, std({ color: "#2B2F55" }), crowd.length);
cI.castShadow = cB.castShadow = true; cI.frustumCulled = cB.frustumCulled = false; crowd.forEach((_, i) => cI.setColorAt(i, GREY)); scene.add(cI, cB);

// ---------- boards
const FONT = (w, s) => `${w} ${s}px CRSans`;
function fit(g, txt, w, size, wt = 800) { g.font = FONT(wt, size); while (g.measureText(txt).width > w) g.font = FONT(wt, --size); return size; }
function board(w, h, t, side = "#C9CEDA", r = .14) { const G = new THREE.Group(), b = new THREE.Mesh(slab(w, h, r, .12, .03), std({ color: side, roughness: .5 })), f = new THREE.Mesh(face(w - .04, h - .04, r), new THREE.MeshBasicMaterial({ map: t })); f.position.z = .066; b.castShadow = true; G.add(b, f); G.f = f; return G; }
const pole = (h, r = .07) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 12), std({ color: "#B8BECC", metalness: .3, roughness: .4 })); m.castShadow = true; return m; };
function arrow(g, x, y, s, a, c) { g.save(); g.translate(x, y); g.rotate(a); g.strokeStyle = c; g.lineWidth = s * .2; g.lineCap = g.lineJoin = "round"; g.beginPath(); g.moveTo(-s * .5, 0); g.lineTo(s * .5, 0); g.moveTo(s * .1, -s * .4); g.lineTo(s * .5, 0); g.lineTo(s * .1, s * .4); g.stroke(); g.restore(); }
const signs = [], JOBS = ["Nurse", "Accountant", "Entrepreneur", "Engineer", "Doctor", "Designer", "Teacher", "Architect", "Lawyer", "Data Scientist", "Chef", "Film Maker", "Pilot", "Pharmacist", "Banker", "Journalist", "Animator", "Farmer", "Police", "Musician", "Psychologist", "Electrician", "Coach", "Civil Services"];
const PAL = [["#0F8A55", "#fff"], ["#1F5FE0", "#fff"], ["#FFC928", "#15172B"], ["#F4F6FB", "#15172B"], ["#E4472F", "#fff"]];
function buildSigns() {
  const T = JOBS.map((j, i) => { const [bg, fg] = PAL[i % 5], a = [0, Math.PI, -Math.PI / 2, -Math.PI / 4, -Math.PI * .75][(i * 3 + 1) % 5];
    return tex(768, 256, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 9; rr(g, 16, 16, w - 32, h - 32, 30); g.stroke(); const left = i % 2; arrow(g, left ? 104 : w - 104, h / 2, 92, a, fg); g.fillStyle = fg; fit(g, j, 500, 98); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(j, left ? w / 2 + 68 : w / 2 - 68, h / 2 + 5); }); });
  const add = (x, y, z, ry, s, i, cl) => { const G = new THREE.Group(), b = board(2.55, .85, T[i % T.length]); b.position.y = y; b.scale.setScalar(s); const p = pole(y + .3 * s, .05); p.position.set(0, (y + .3 * s) / 2, -.12); G.add(p, b); G.position.set(x, 0, z); G.rotation.y = ry; scene.add(G); signs.push({ G, b, ry, cl, r: R(), x, z }); };
  let i = 0; for (let z = 54; z > 10; z -= 1.25) { const s = i % 2 ? 1 : -1; add(s * (2.95 + R() * 1.7), 1.3 + R() * 2.6, z, -s * (.12 + R() * .4), .9 + R() * .5, i * 7 + 3, 0); i++; }
  [[-1.75, 2.5, -5], [1.75, 3.1, -5.5], [-2.1, 3.7, -6.5], [1.6, 4.35, -7], [-1.5, 4.95, -7.5], [2.3, 5.6, -8.5], [-2.5, 6.2, -9], [.6, 6.9, -9.5], [-3.4, 1.9, -4], [3.5, 2, -4.2], [0, 5.6, -11], [3.4, 7.4, -11]].forEach((p, j) => add(p[0], p[1], p[2], (R() - .5) * .5, 1.02, j * 7 + 1, 1));
}

// ---------- RIASEC tiles
const tiles = [];
function buildTiles() {
  const g = slab(1.3, 1.3, .26, .4, .06), f = face(1.2, 1.2, .24);
  KEYS6.forEach((L) => { const G = new THREE.Group(), b = new THREE.Mesh(g, std({ color: COL[L], roughness: .35, emissive: COL[L], emissiveIntensity: .28 }));
    const m = new THREE.Mesh(f, new THREE.MeshBasicMaterial({ map: tex(512, 512, (c, w, h) => { c.fillStyle = COL[L]; c.fillRect(0, 0, w, h); c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = FONT(800, 290); c.fillText(L, w / 2, h * .43); fit(c, NAME[L], 430, 72, 700); c.fillText(NAME[L], w / 2, h * .83); }) }));
    m.position.z = .205; b.castShadow = true; G.add(b, m); scene.add(G); tiles.push(G); });
}

// ---------- partner signpost and the final highway sign
const IMG = {}, post = new THREE.Group(), planks = [], gantry = new THREE.Group(), gRows = [], INDIGO = "#0E0B33";
function drawFit(g, im, cx, cy, w, h) { const s = Math.min(w / im.width, h / im.height); g.drawImage(im, cx - im.width * s / 2, cy - im.height * s / 2, im.width * s, im.height * s); }
function seal(g, cx, cy, r) { g.save(); g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fillStyle = "#fff"; g.fill(); g.clip(); drawFit(g, IMG.cgcc, cx, cy, r * 2, r * 2); g.restore(); }
function edgeGlow(g, cx, cy, r) { const q = g.createRadialGradient(cx, cy, 0, cx, cy, r); q.addColorStop(0, "rgba(98,72,255,.55)"); q.addColorStop(1, "rgba(98,72,255,0)"); g.fillStyle = q; g.fillRect(cx - r, cy - r, r * 2, r * 2); }
function govText(g, x, y, s, c) { g.fillStyle = c; g.textAlign = "center"; g.font = FONT(600, 50 * s); g.fillText("Government", x, y - 62 * s); g.fillText("of Kerala", x, y - 4 * s); g.font = FONT(800, 104 * s); g.fillText("VHSE", x, y + 100 * s); }
function edgeLockup(g, cx, cy, w, label) { edgeGlow(g, cx, cy, w * .62); drawFit(g, IMG.edge, cx, cy, w, w * .5); if (label) { g.fillStyle = "#fff"; g.textAlign = "center"; g.font = FONT(700, label); g.fillText("MYST Edge", cx, cy + w * .2 + label * 1.35); } }
function buildLogos() {
  const K = 280, mk = (pw, ph, bg, d) => tex(pw * K, ph * K, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); d(g, w, h); });
  // signpost: edge first and biggest, partners under it   [width, height, centre y, texture, side colour]
  const B = [[5.3, 3.05, 8.2, INDIGO, (g, w, h) => edgeLockup(g, w / 2, h * .41, 1160, 112), "#3A2FA8"],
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
  row(2.45, 4.3, (g, w, h) => { const q = g.createRadialGradient(w / 2, h * .44, 0, w / 2, h * .44, h * .43); q.addColorStop(0, "rgba(98,72,255,.6)"); q.addColorStop(1, "rgba(98,72,255,0)"); g.fillStyle = q; g.fillRect(0, 0, w, h); drawFit(g, IMG.edge, w / 2, h * .44, 1180, 560); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = FONT(700, 104); g.fillText("MYST Edge", w / 2, h * .94); });
  row(5.75, 2.1, (g, w, h) => { g.textAlign = "center"; g.letterSpacing = "-5px"; g.fillStyle = "#fff"; g.font = FONT(800, 142); g.fillText("We built the tech", w / 2, h * .42); g.fillStyle = "#FFD24A"; g.fillText("for education.", w / 2, h * .86); });
  row(8.45, 2.1, (g, w, h) => { drawFit(g, IMG.keralaW, w / 2 - 340, h / 2, 380, 270); seal(g, w / 2 + 365, h / 2, 162); govText(g, w / 2 + 14, h / 2, .82, "#fff"); });
  row(10.25, 1.3, (g, w, h) => { drawFit(g, IMG.enskoolW, w * .27, h / 2, 520, 150); drawFit(g, IMG.cross, w * .745, h / 2, 590, 190); });
  gantry.position.z = -64; scene.add(gantry);
}

// ---------- milestones on the Artistic road (from the app's own result page)
const miles = [];
function buildMiles() {
  [["Now", "Plus Two"], ["Group A", "Engineering"], ["Entrance", "UCEED / NID DAT"], ["Course", "B.Des"], ["Career", "Graphic Designer"]].forEach(([a, b], i) => {
    const last = i === 4, w = last ? 4.6 : 2.45, h = last ? 1.7 : 1.05, t = tex(w * 260, h * 260, (g, W, H) => { g.fillStyle = last ? COL.A : "#fff"; g.fillRect(0, 0, W, H); g.fillStyle = last ? "#fff" : COL.A; g.textAlign = "center"; g.font = FONT(700, H * .21); g.fillText(a, W / 2, H * .36); g.fillStyle = last ? "#fff" : "#15172B"; fit(g, b, W * .86, Math.round(H * .34)); g.fillText(b, W / 2, H * .74); });
    const B = board(w, h, t, last ? "#8E1F66" : "#F3C6E2", .18), G = new THREE.Group(), z = -13.5 - i * 5.2, s = i % 2 ? 1 : -1, y = last ? 4.4 : 1.55; B.position.y = y;
    if (last) for (const q of [-1, 1]) { const p = pole(y, .08); p.position.set(q * 1.75, y / 2, -.12); G.add(p); } else { const p = pole(y, .06); p.position.set(0, y / 2, -.12); G.add(p); }
    G.add(B); G.position.set(roadX(2, z) + (last ? 0 : s * 1.4), 0, z); G.rotation.y = last ? 0 : -s * .12; scene.add(G); miles.push(G);
  });
}

// ---------- phone
const phone = new THREE.Group(), PW = 2.95, PH = 6.2, scrC = document.createElement("canvas"); scrC.width = 900; scrC.height = 1940;
const scrT = new THREE.CanvasTexture(scrC); scrT.encoding = THREE.sRGBEncoding; scrT.anisotropy = 16;
{ const b = new THREE.Mesh(slab(PW, PH, .42, .3, .05), std({ color: "#1B1A3A", metalness: .5, roughness: .3 })); b.castShadow = true; phone.add(b);
  const f = new THREE.Mesh(face(PW - .16, (PW - .16) * 1940 / 900, .36), new THREE.MeshBasicMaterial({ map: scrT })); f.position.z = .157; phone.add(f); scene.add(phone); }
