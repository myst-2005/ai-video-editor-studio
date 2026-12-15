// The Sippu world. One place: a beach track (z 240 -> 34) that ends at the event plaza with the stall at z 0. No timing here.
THREE.ColorManagement.enabled = true;
const W = 1080, H = 1920, DUR = 27;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), span = (t, a, b) => clamp((t - a) / (b - a)), mix = (a, b, u) => a + (b - a) * u;
const OUT = x => 1 - Math.pow(1 - clamp(x), 4), IO = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }, SOFT = x => { x = clamp(x); return x * x * (3 - 2 * x); }, IN = x => { x = clamp(x); return x * x * x; }, LIN = x => clamp(x),
  POP = x => { x = clamp(x); return 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2); };
let seed = 7; const R = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const V = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c), IMG = {};
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), preserveDrawingBuffer: true, powerPreference: "high-performance" });
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0, 30, 140);
const cam = new THREE.PerspectiveCamera(45, W / H, .15, 600);
const hemi = new THREE.HemisphereLight(0xffffff, 0x8a5a6a, .6), sun = new THREE.DirectionalLight(0xffffff, 1), rim = new THREE.DirectionalLight(0xff66cc, .5); scene.add(hemi, sun, sun.target, rim, rim.target);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
const std = o => new THREE.MeshStandardMaterial(Object.assign({ roughness: .7, metalness: 0 }, o));
const gloss = (c, o) => new THREE.MeshPhysicalMaterial(Object.assign({ color: c, roughness: .38, clearcoat: .6, clearcoatRoughness: .25 }, o));
const mesh = (g, m, x = 0, y = 0, z = 0, p = scene, sh = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = sh; p.add(o); return o; };
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 24) => new THREE.CylinderGeometry(a, b, h, n), sph = r => new THREE.SphereGeometry(r, 48, 32);
function tex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 16; return t; }
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
function rshape(w, h, r) { const P = [], n = 10;[[1, -1, -.5], [1, 1, 0], [-1, 1, .5], [-1, -1, 1]].forEach(([sx, sy, a]) => { for (let i = 0; i <= n; i++) { const t = (a + i / n / 2) * Math.PI; P.push(new THREE.Vector2(sx * (w / 2 - r) + r * Math.cos(t), sy * (h / 2 - r) + r * Math.sin(t))); } }); return new THREE.Shape(P); }
function slab(w, h, r, d, bv = .04) { const g = new THREE.ExtrudeGeometry(rshape(w - bv * 2, h - bv * 2, r), { depth: d - bv * 2, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 4 }); g.translate(0, 0, -(d - bv * 2) / 2); return g; }
function face(w, h, r) { const g = new THREE.ShapeGeometry(rshape(w, h, r), 12), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; }
function merge(list) { const P = [], N = [], K = []; for (const [g0, col, x = 0, y = 0, z = 0, rz = 0, rx = 0] of list) { const g = g0.index ? g0.toNonIndexed() : g0.clone(); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); const c = C(col); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) K.push(c.r, c.g, c.b); } const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); o.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); o.setAttribute("color", new THREE.Float32BufferAttribute(K, 3)); return o; }

// ---------- sky: k 0 = event night, 1 = game sunset
const U = { top: { value: C("#000") }, mid: { value: C("#000") }, hor: { value: C("#000") }, sunA: { value: 0 }, star: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(450, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: "varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
  fragmentShader: `varying vec3 d;uniform vec3 top,mid,hor;uniform float sunA,star;float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.71)))*43758.5453);}
  void main(){vec3 n=normalize(d);float y=clamp(n.y,0.,1.);vec3 c=mix(mix(hor,mid,smoothstep(0.,.2,y)),top,smoothstep(.16,.62,y));float s=max(dot(n,normalize(vec3(-.13,.035,-1.))),0.);c+=vec3(1.,.8,.4)*sunA*(smoothstep(.9965,.9972,s)*.9+pow(s,60.)*.35);
  vec3 f=fract(n*110.)-.5;c+=star*step(.988,h(floor(n*110.)))*smoothstep(.28,0.,length(f))*smoothstep(.1,.4,n.y);gl_FragColor=vec4(c,1.);}` })); sky.frustumCulled = false; scene.add(sky);
const E0 = ["#070320", "#170838", "#38125E", "#9C90F0", "#FFDDBA"].map(C), E1 = ["#33208A", "#DB3F78", "#FF9C48", "#FFCDB8", "#FFDCAA"].map(C), tc = C("#000");
const beams = [];
function env(k, f) {
  U.top.value.copy(E0[0]).lerp(E1[0], k); U.mid.value.copy(E0[1]).lerp(E1[1], k); U.hor.value.copy(E0[2]).lerp(E1[2], k); U.sunA.value = k; U.star.value = .8 * (1 - k);
  scene.fog.color.copy(U.hor.value); scene.fog.near = mix(34, 45, k); scene.fog.far = mix(170, 170, k);
  hemi.color.copy(E0[3]).lerp(E1[3], k); hemi.intensity = mix(.36, .5, k); sun.color.copy(E0[4]).lerp(E1[4], k); sun.intensity = mix(.66, .74, k); rim.intensity = mix(.75, .3, k); rim.color.set(k > .5 ? "#FF8A4A" : "#D94BFF");
  sun.target.position.copy(f); sun.position.copy(f).add(V(-9, 22, 14)); rim.target.position.copy(f); rim.position.copy(f).add(V(10, 9, -14));
  const z = f.z === 4.01 ? 22 : 15; Object.assign(sun.shadow.camera, { left: -z, right: z, top: z, bottom: -z, near: 1, far: 70 }); sun.shadow.camera.updateProjectionMatrix();
}

// ---------- game beach
const LW = 2.2, flat = (w, l, m, x, y, z) => { const o = mesh(new THREE.PlaneGeometry(w, l), m, x, y, z); o.rotation.x = -Math.PI / 2; o.castShadow = false; return o; };
const sandT = tex(512, 512, g => { g.fillStyle = "#F0CB92"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 2600; i++) { g.fillStyle = R() < .5 ? "rgba(190,130,70,.16)" : "rgba(255,240,210,.2)"; g.fillRect(R() * 512, R() * 512, 3, 3); } }); sandT.wrapS = sandT.wrapT = THREE.RepeatWrapping; sandT.repeat.set(20, 60);
flat(130, 460, std({ map: sandT, roughness: 1 }), 59.5, -.02, 150);
const sea = flat(260, 620, std({ color: "#2E9DC4", roughness: .28, emissive: "#1B4F9A", emissiveIntensity: .25 }), -135, -.3, 120);
const foam = []; for (let i = 0; i < 26; i++) foam.push(flat(1, 1, new THREE.MeshBasicMaterial({ color: "#fff", transparent: true, opacity: .55 }), 0, -.25, 0));
flat(7.4, 330, std({ color: "#D98F4E", roughness: .95 }), 0, .01, 200);
for (const s of [-1, 1]) flat(.16, 330, new THREE.MeshBasicMaterial({ color: "#FFF6E6" }), s * 3.6, .03, 200);
for (let z = 36; z < 280; z += 4) for (const s of [-.5, .5]) flat(.12, 1.8, new THREE.MeshBasicMaterial({ color: "#FFF0D8" }), s * LW, .03, z);
const frond = (() => { const L = []; for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2, g = new THREE.SphereGeometry(1, 12, 8); g.scale(1.55, .07, .34); g.translate(1.4, 0, 0); g.rotateZ(-.42); g.rotateY(a); L.push([g, i % 2 ? "#26A35A" : "#36BD63", .55, 6.3, 0]); } L.push([sph(.3), "#7A4A22", .5, 6.05, .25], [sph(.28), "#8B5526", .75, 6, -.1]); for (let k = 0; k < 8; k++) L.push([cyl(.17 - k * .007, .2 - k * .007, .84, 12), k % 2 ? "#94633B" : "#7F5230", .55 * (k / 8) ** 2, .4 + k * .79, 0, -.1 * k / 8]); return merge(L); })(), vcol = std({ vertexColors: true, roughness: .75 });
for (let i = 0; i < 26; i++) { const p = mesh(frond, vcol, 5.6 + (i % 3) * 1.9 + R(), 0, 44 + i * 8.6); p.rotation.y = R() * 6; p.scale.setScalar(.8 + R() * .35); }
const boat = merge([[new THREE.SphereGeometry(1, 20, 10, 0, 6.3, Math.PI / 2, Math.PI / 2).scale(2.6, .9, .8), "#C23A2E", 0, .75], [cyl(.06, .06, 3, 8), "#5B3416", 0, 2], [new THREE.ConeGeometry(1.1, 2.4, 3).scale(1, 1, .1), "#FFE9C4", .6, 2.2]]);
[[-13, 190], [-19, 150], [-12, 112], [-22, 80]].forEach(([x, z]) => mesh(boat, vcol, x, -.35, z));
const lightH = z => { const L = []; for (let k = 0; k < 6; k++) L.push([cyl(1.5 - k * .13, 1.63 - k * .13, 2, 28), k % 2 ? "#D8382E" : "#FFF7EA", 0, 1 + k * 2]); L.push([cyl(1.1, 1.1, .3), "#3A2352", 0, 12.1], [cyl(.6, .6, 1.2), "#FFE08A", 0, 12.8], [new THREE.ConeGeometry(.95, .9, 24), "#D8382E", 0, 13.8]); return mesh(merge(L), vcol, 10.6, 0, z); }; lightH(-9);
// barriers, same as the real game: net = jump, banner = slide, cart = change lane
const bannerT = tex(512, 160, (g, w, h) => { g.fillStyle = "#E8467C"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = "68px Arial Black"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("RUN, SHE CAN", w / 2, h / 2, w - 40); });
const cartT = tex(512, 220, (g, w, h) => { g.fillStyle = "#1E8A50"; g.fillRect(0, 0, w, h); g.fillStyle = "#FFE39A"; g.fillRect(0, 0, w, 34); g.fillStyle = "#fff"; g.font = "88px Arial Black"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("ELANEER", w / 2, h * .58, w - 40); });
const netG = (() => { const L = [[cyl(.07, .07, 1), "#7A4D2B", -.95, .5], [cyl(.07, .07, 1), "#7A4D2B", .95, .5]]; for (let i = 0; i < 9; i++) L.push([box(.035, .8, .035), "#24507C", -.86 + i * .215, .48]); for (let j = 0; j < 5; j++) L.push([box(1.9, .035, .035), "#24507C", 0, .1 + j * .19]); for (let i = 0; i < 5; i++) L.push([new THREE.SphereGeometry(.12, 16, 12), "#FF8A1F", -.76 + i * .38, .92]); return merge(L); })();
function barrier(type, lane, z) {
  const G = new THREE.Group(); G.position.set(lane * LW, 0, z); scene.add(G);
  if (type === "net") mesh(netG, vcol, 0, 0, 0, G);
  if (type === "banner") { for (const s of [-1, 1]) mesh(cyl(.07, .07, 2.9), std({ color: "#4B3A63" }), s * 1.02, 1.45, 0, G); mesh(box(2.04, .85, .1), [0, 0, 0, 0, 1, 1].map(k => std(k ? { map: bannerT } : { color: "#B82C5C" })), 0, 2.35, 0, G); }
  if (type === "cart") { mesh(box(1.8, .95, 1.3), [0, 0, 0, 0, 1, 0].map(k => std(k ? { map: cartT } : { color: "#1E8A50" })), 0, .95, 0, G); const c = mesh(new THREE.ConeGeometry(1.5, .7, 4), std({ color: "#E03B30" }), 0, 2.75, 0, G); c.rotation.y = Math.PI / 4; for (const s of [-1, 1]) { mesh(cyl(.04, .04, 1.1, 8), std({ color: "#FFF1D0" }), s * .82, 1.95, .55, G); const w = mesh(cyl(.4, .4, .12), std({ color: "#33241C" }), s * .95, .4, .2, G); w.rotation.z = Math.PI / 2; } for (let i = 0; i < 5; i++) mesh(sph(.22), std({ color: i % 2 ? "#4FAE3E" : "#78C043" }), -.64 + i * .32, 1.6, .3, G); }
}
const archT = tex(1400, 260, (g, w, h) => { g.fillStyle = "#FFD21E"; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2) { g.fillStyle = "#2B1046"; g.fillRect(i * 35, h - 50 + j * 25, 35, 25); } g.fillStyle = "#2B1046"; g.font = "150px Arial Black"; g.textAlign = "center"; g.fillText("FINISH", w / 2, 170); });
const arch = new THREE.Group(); arch.position.z = 34; scene.add(arch); for (const s of [-1, 1]) mesh(box(.5, 6.6, .5), gloss("#7A2BD0"), s * 4.1, 3.3, 0, arch); mesh(box(8.7, 1.6, .5), [0, 0, 0, 0, 1, 0].map(k => std(k ? { map: archT, emissiveMap: archT, emissive: "#fff", emissiveIntensity: .25 } : { color: "#E0A800" })), 0, 6.4, 0, arch);

// ---------- event plaza
const paveT = tex(1024, 1024, (g, w) => { g.fillStyle = "#4A3F66"; g.fillRect(0, 0, w, w); for (let y = 0; y < 8; y++) for (let x = -1; x < 5; x++) { g.fillStyle = ["#6D5F8E", "#655785", "#766897", "#5F527E"][Math.floor(R() * 4)]; g.fillRect(x * 256 + (y % 2) * 128 + 3, y * 128 + 3, 250, 122); } }); paveT.wrapS = paveT.wrapT = THREE.RepeatWrapping; paveT.repeat.set(16, 16);
flat(96, 96, std({ map: paveT, roughness: .7 }), 0, .04, -13.5);
const stall = new THREE.Group(); scene.add(stall); let LOGO, LOGOW;
function wordmark(g, x, y, s, col) { g.font = `${s}px Rnd`; g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillStyle = col; g.strokeStyle = col; g.lineWidth = s * .035; g.lineJoin = "round"; g.fillText("sippu", x, y); g.strokeText("sippu", x, y); return g.measureText("sippu").width; }
const lock = (g, cx, cy, s, col) => { g.font = `${s}px Rnd`; const w = g.measureText("sippu").width, ih = s * 1.35, iw = ih * 236 / 320, x = cx - (w + iw + s * .12) / 2; g.drawImage(IMG.sippu, x, cy - ih / 2, iw, ih); wordmark(g, x + iw + s * .12, cy + s * .26, s, col); };
function buildStall() {
  const wave = (g, w, h) => { [["#FF9A2E", .62], ["#F27A1A", .76], ["#D95A12", .9]].forEach(([c, y], i) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 10) g.lineTo(x, h * y + Math.sin(x / w * 9 + i * .8) * h * .08); g.lineTo(w, h); g.fill(); }); };
  const front = tex(1560, 390, (g, w, h) => { g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); wave(g, w, h); for (const x of [.2, .5, .8]) lock(g, w * x, h * .34, 100, "#F27A1A"); });
  const ban = tex(1400, 250, (g, w, h) => { g.fillStyle = "#F7861C"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(255,255,255,.85)"; g.lineWidth = 12; for (const s of [0, 1]) { g.beginPath(); for (let x = 0; x <= 330; x += 10) { const X = s ? w - x : x; g.lineTo(X, 190 + Math.sin(x / 60) * 22); } g.stroke(); } lock(g, w / 2, h / 2, 150, "#fff"); });
  const side = std({ color: "#F4F0FA" }); mesh(box(6.4, 1.6, 1.4), [0, 0, 0, 0, 1, 0].map(k => k ? std({ map: front, emissiveMap: front, emissive: "#fff", emissiveIntensity: .28 }) : side), 0, .8, 0, stall);
  for (const x of [-3.2, 3.2]) for (const z of [-3, 2.5]) mesh(cyl(.07, .07, 3.8), std({ color: "#DDD", metalness: .4 }), x * 1.12, 1.9, z, stall);
  const roof = mesh(new THREE.ConeGeometry(5.3, 1.5, 4), std({ color: "#D80F1C", emissive: "#8A0610", emissiveIntensity: .3, roughness: .95, flatShading: true }), 0, 4.5, -1.1, stall); roof.rotation.y = Math.PI / 4; roof.scale.z = 1;
  mesh(box(5.0, .9, .08), [0, 0, 0, 0, 1, 0].map(k => k ? std({ map: ban, emissiveMap: ban, emissive: "#fff", emissiveIntensity: .45 }) : side), 0, 3.22, 2.7, stall);
  mesh(box(6.4, 2.6, .1), std({ color: "#FFB765", emissive: "#FF8A2A", emissiveIntensity: .25 }), 0, 2.3, -3, stall, false);
  const cols = ["#FFC21A", "#F2382E", "#FFF0CF", "#A6D12E", "#E8935C"], lab = tex(256, 160, g => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 160); g.font = "84px Rnd"; g.fillStyle = "#F2641A"; g.textAlign = "center"; g.fillText("sippu", 128, 102); });
  for (let i = 0; i < 13; i++) { const B = new THREE.Group(); B.position.set(-2.7 + i * .45, 1.6, .25 + (i % 2) * .16); stall.add(B); mesh(cyl(.13, .14, .5), gloss(cols[i % 5]), 0, .25, 0, B); mesh(cyl(.07, .13, .12), gloss(cols[i % 5]), 0, .56, 0, B); mesh(cyl(.075, .075, .1), std({ color: "#222" }), 0, .66, 0, B); const l = mesh(new THREE.CylinderGeometry(.145, .145, .24, 24, 1, true, -.8, 1.6), std({ map: lab }), 0, .27, 0, B); l.castShadow = false; }
  const pl = new THREE.PointLight("#FFC98A", 1.1, 12, 1.6); pl.position.set(0, 2.9, 2.6); stall.add(pl);
}
// LED wall behind the stall
const ledC = document.createElement("canvas"); ledC.width = 1476; ledC.height = 1332; const ledT = new THREE.CanvasTexture(ledC); ledT.encoding = THREE.sRGBEncoding; ledT.anisotropy = 8;
const led = new THREE.Group(); led.position.set(0, 9.2, -16); led.scale.setScalar(1.9); scene.add(led); mesh(box(8.6, 7.8, .4), std({ color: "#15102A" }), 0, 0, -.24, led); mesh(new THREE.PlaneGeometry(8.2, 7.4), new THREE.MeshBasicMaterial({ map: ledT, fog: false }), 0, 0, 0, led, false);
for (const s of [-1, 1]) { for (const d of [0, .6]) mesh(cyl(.07, .07, 15.5, 8), std({ color: "#8E86A8", metalness: .5 }), s * (4.75 + d), -1.8, -.3, led); for (let k = 0; k < 16; k++) { const b = mesh(cyl(.035, .035, 1.1, 6), std({ color: "#8E86A8" }), s * 5.05, -9 + k * .95, -.3, led); b.rotation.z = k % 2 ? .65 : -.65; } }
for (let i = 0; i < 6; i++) { const g = new THREE.ConeGeometry(2.2, 34, 32, 1, true); g.translate(0, -17, 0); g.rotateX(Math.PI); const m = mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: C(["#FF3FB0", "#7A4BFF", "#FF9A2E"][i % 3]) }, a: { value: 1 } }, vertexShader: "varying vec2 v;varying float f;void main(){v=uv;vec3 n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);f=abs(dot(n,normalize(p.xyz)));gl_Position=projectionMatrix*p;}", fragmentShader: "varying vec2 v;varying float f;uniform vec3 c;uniform float a;void main(){gl_FragColor=vec4(c*a*pow(clamp(f,.0001,1.),1.8)*pow(clamp(v.y,.0001,1.),1.7)*.5,1.);}" }), (i - 2.5) * 6.5, .5, -20, scene, false); m.renderOrder = 5; beams.push(m); }
const treeG = (() => { const L = [[cyl(.25, .4, 4, 10), "#4B2E4E", 0, 2]]; for (let i = 0; i < 9; i++) L.push([new THREE.IcosahedronGeometry(1.2 + R() * .7, 1), ["#A23BC9", "#7C34B8", "#C64FC4"][i % 3], (R() - .5) * 3.6, 4.4 + R() * 2.2, (R() - .5) * 2.6]); return merge(L); })();
[[-10, -3], [-13, 5], [-9.5, -12], [14.5, -3], [12.5, 5], [17, -8], [-18, -6]].forEach(([x, z]) => mesh(treeG, vcol, x, 0, z));
const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 10, 8), new THREE.MeshBasicMaterial({ color: "#FFE3A0" }), 84); for (let i = 0; i < 84; i++) { const s = Math.floor(i / 28), u = i % 28 / 27; bulbs.setMatrixAt(i, new THREE.Matrix4().setPosition(s ? (s * 2 - 3) * 3.8 : mix(-3.8, 3.8, u), 3.86 - .12 * Math.abs(Math.sin(u * Math.PI * 5)), s ? mix(2.7, -4.9, u) : 2.7)); } scene.add(bulbs);

// ---------- the Sippu orange (3D version of sippu.png; feet at y 0, faces +z)
const OR = gloss("#FF8A04", { emissive: "#C24A00", emissiveIntensity: .14 }), BR = gloss("#4A240C", { roughness: .2 }), sip = new THREE.Group(); scene.add(sip);
const sipB = new THREE.Group(); sip.add(sipB);
const headG = new THREE.Group(); headG.position.y = 1.5; sipB.add(headG);
const hd = mesh(sph(.8), OR, 0, 0, 0, headG); hd.scale.set(1.04, .95, .95); const bd = mesh(sph(.5), OR, 0, .74, 0, sipB); bd.scale.set(1, 1.02, .9);
[[-.28, .95, .75, "#5DB233"], [.16, 1.0, -.45, "#78C83C"]].forEach(([x, y, r, c]) => { const g = sph(.26); g.scale(1.25, .5, .28); const l = mesh(g, gloss(c), x, y - .08, 0, headG); l.rotation.z = -r; }); mesh(cyl(.035, .05, .2), std({ color: "#5B3416" }), 0, .8, 0, headG);
const eyes = [-1, 1].map(s => { const G = new THREE.Group(); G.position.set(s * .31, .1, .68); G.rotation.y = s * .36; headG.add(G); const w = mesh(sph(.2), gloss("#FFFFFF"), 0, 0, 0, G, false); w.scale.set(.92, 1.15, .42); const p = mesh(sph(.14), BR, -s * .02, -.01, .055, G, false); p.scale.set(.95, 1.15, .4); mesh(sph(.042), new THREE.MeshBasicMaterial({ color: "#fff" }), -.045, .07, .105, G, false); return G; });
const brows = [-1, 1].map(s => { const b = mesh(new THREE.TorusGeometry(.12, .024, 8, 20, 1.9), BR, s * .33, .4, .64, headG, false); b.rotation.set(-.3, s * .4, .62); return b; });
[-1, 1].forEach(s => { const b = mesh(sph(.12), std({ color: "#FF6A2E", transparent: true, opacity: .75 }), s * .53, -.19, .555, headG, false); b.scale.set(1, .6, .25); b.rotation.y = s * .7; });
const smile = mesh(new THREE.TorusGeometry(.12, .026, 8, 20, Math.PI), BR, 0, -.12, .755, headG, false); smile.rotation.z = Math.PI;
const mouth = mesh(sph(.13), std({ color: "#7A1B1B" }), 0, -.2, .7, headG, false), tongue = mesh(sph(.07), std({ color: "#FF7A6B" }), 0, -.25, .775, headG, false);
const limb = (x, y, r, l, end) => { const G = new THREE.Group(); G.position.set(x, y, 0); sipB.add(G); mesh(new THREE.CapsuleGeometry(r, l, 6, 14), OR, 0, -l / 2, 0, G); end(G); return G; };
const legs = [-1, 1].map(s => limb(s * .22, .46, .115, .26, G => { const f = mesh(sph(.17), gloss("#2FA84A"), 0, -.34, .08, G); f.scale.set(.85, .6, 1.35); const k = mesh(sph(.175), std({ color: "#fff" }), 0, -.39, .08, G); k.scale.set(.88, .3, 1.38); }));
const arms = [-1, 1].map(s => limb(s * .45, .98, .095, .36, G => { mesh(sph(.135), OR, 0, -.42, 0, G); }));
const cup = new THREE.Group(); cup.position.set(0, -.5, .16); arms[1].add(cup); mesh(cyl(.17, .13, .36), gloss("#FFB81C"), 0, .05, 0, cup); mesh(cyl(.19, .19, .05), gloss("#fff"), 0, .25, 0, cup); mesh(cyl(.02, .02, .34, 8), gloss("#fff"), .03, .42, 0, cup).rotation.z = -.2;

// ---------- phone
const phone = new THREE.Group(); scene.add(phone); const SW = 1.9, SH = SW * 2328 / 1080; mesh(slab(SW + .18, SH + .18, .3, .24, .06), gloss("#3A1370", { metalness: .3 }), 0, 0, 0, phone);
const RTp = new THREE.WebGLRenderTarget(1080, 2328, { type: THREE.HalfFloatType, samples: 4 }), pcam = new THREE.PerspectiveCamera(45, 1080 / 2328, .15, 600); pcam.fov = 2 * Math.atan(Math.tan(22.5 * Math.PI / 180) * 2328 / 1920) * 180 / Math.PI; pcam.updateProjectionMatrix();
const scrG = mesh(face(SW, SH, .26), new THREE.MeshBasicMaterial({ map: RTp.texture, fog: false }), 0, 0, .125, phone, false), scrQ = mesh(face(SW, SH, .26), new THREE.MeshBasicMaterial({ transparent: true, fog: false }), 0, 0, .13, phone, false), beam = mesh(new THREE.PlaneGeometry(1.5, .05), new THREE.MeshBasicMaterial({ color: "#7BFF5A", fog: false }), 0, 0, .145, phone, false);
function buildQR() {
  scrQ.material.map = tex(900, 1940, (g, w, h) => {
    const L = g.createLinearGradient(0, 0, 0, h); L.addColorStop(0, "#5A17A8"); L.addColorStop(.6, "#8A1FB0"); L.addColorStop(1, "#FF8A1F"); g.fillStyle = L; g.fillRect(0, 0, w, h); g.textAlign = "center"; lock(g, w / 2, 250, 110, "#fff");
    g.textAlign = "center"; g.lineJoin = "round"; g.font = "170px Bri"; for (const [s, y, c] of [["SUPER", 500, "#fff"], ["SIPPU", 660, "#FFD21E"]]) { g.lineWidth = 34; g.strokeStyle = "#2B1046"; g.strokeText(s, w / 2, y); g.fillStyle = c; g.fillText(s, w / 2, y); }
    g.fillStyle = "#fff"; rr(g, 110, 760, 680, 680, 60); g.fill(); const q = qrcode(0, "M"); q.addData("https://myst.international"); q.make(); const n = q.getModuleCount(), s = Math.floor(580 / n), o = (w - n * s) / 2; g.fillStyle = "#1B0B33"; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (q.isDark(i, j)) g.fillRect(o + j * s, 1100 - n * s / 2 + i * s, s, s);
    g.fillStyle = "#FFD21E"; rr(g, 170, 1540, 560, 150, 75); g.fill(); g.fillStyle = "#2B1046"; g.font = "78px Bri"; g.fillText("Scan & Play", w / 2, 1641);
  }); scrQ.material.needsUpdate = true;
}

// ---------- crowd
const NP = 200, inst = (g, m, n = NP) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; scene.add(o); return o; };
const torso = (() => { const b = new THREE.CapsuleGeometry(.23, .36, 6, 16); b.scale(1, 1, .72); return merge([[b, "#fff", 0, 1.12], [new THREE.CapsuleGeometry(.075, .26, 4, 10), "#fff", -.29, 1.14, 0, -.16], [new THREE.CapsuleGeometry(.075, .26, 4, 10), "#fff", .27, 1.18, .1, .1, -.6]]); })();
const headI = merge([[sph(.185), "#B97A50", 0, 1.68, 0], [new THREE.SphereGeometry(.205, 24, 16, 0, 6.3, 0, 1.75), "#1C1220", 0, 1.71, -.03, 0, -.35], [new THREE.SphereGeometry(.065, 10, 8), "#B97A50", .25, 1.08, .33], [new THREE.SphereGeometry(.065, 10, 8), "#B97A50", -.34, .93, 0]]);
const legI = new THREE.CapsuleGeometry(.095, .56, 4, 10); legI.translate(0, -.38, 0);
const pT = inst(torso, std({ vertexColors: true })), pH = inst(headI, std({ vertexColors: true })), pL = [inst(legI, std({ color: "#2A2746" })), inst(legI, std({ color: "#2A2746" }))], pP = inst(box(.13, .24, .03), new THREE.MeshBasicMaterial({ color: "#FFE9A8" })); pP.castShadow = false;
const SHIRT = ["#FF5FA8", "#FF5FA8", "#FF86BE", "#FFC21A", "#3FB6FF", "#FFFFFF", "#7BDB5A", "#FF8A2E", "#A77BFF"].map(C), DULL = ["#59527F", "#6A6291", "#4C4670", "#7B73A0"].map(C);
const people = []; for (let i = 0; i < NP; i++) {
  const row = i % 5, dir = i % 2 ? 1 : -1; let x, z, tr = 0; do { const r = 2.6 + Math.pow(R(), .62) * 9, a = -.12 + R() * (Math.PI + .24); x = Math.cos(a) * r * 1.05; z = 1 + Math.sin(a) * r; tr++; } while (tr < 60 && (z < 1.6 || Math.abs(x) < 3.5 && z < 2.1 || Math.hypot(x, z - 5.6) < 1.5 || people.some(q => Math.hypot(q.tx - x, q.tz - z) < .72)));
  people.push({ x0: R() * 34, z0: [-5.2, 8.5, 9.4, 10.3, -6.6][row] + R() * .9, v: 1.5 + R() * .9, dir, tx: x, tz: z, sx: Math.sign(x || 1) * (11 + R() * 9), sz: z + (R() - .5) * 8, r: R(), s: .9 + R() * .2, c: SHIRT[Math.floor(R() * 9)], d: DULL[Math.floor(R() * 4)] });
}
// confetti
const CF = 260, conf = inst(box(.16, .1, .015), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), CF), cfP = []; conf.castShadow = false; for (let i = 0; i < CF; i++) { cfP.push([(R() - .5) * 9, R() * 5, (R() - .5) * 8, R() * 6, R()]); conf.setColorAt(i, C(["#FFD21E", "#FF5FA8", "#FF8A1F", "#7BDB5A", "#fff"][i % 5])); }
