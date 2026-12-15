// CrossRoads film timeline. window.renderAt(t, samples) poses everything from t alone.
const SHOTS = [[0, "q01_a"], [11.62, "q01_b", 0], [11.82, "q02_a", 1], [12.02, "q02_b", 0], [12.2, "q04_a", 1], [12.4, "q04_b", 0], [12.56, "q05_a", 1], [12.78, "q05_b", 0], [12.98, "r_full", 1]];
function drawScreen(t) {
  const g = scrC.getContext("2d"); let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i + 1][0]) i++;
  const sc = 620 * IO(span(t, 13.3, 14.0)), put = (n, x) => g.drawImage(IMG[n], x, 92 - (n === "r_full" ? sc : 0));
  g.fillStyle = "#F2F5FA"; g.fillRect(0, 0, 900, 1940);
  const s = SHOTS[i], u = s[2] ? OUT(span(t, s[0], s[0] + .2)) : 1; if (u < 1) put(SHOTS[i - 1][1], -900 * u); put(s[1], 900 * (1 - u));
  g.fillStyle = "#fff"; g.fillRect(0, 0, 900, 92); g.fillStyle = "#0B0B12"; rr(g, 325, 24, 250, 62, 31); g.fill(); g.font = FONT(700, 36); g.textAlign = "left"; g.fillText("9:41", 96, 68); scrT.needsUpdate = true;
}

// ---------- headline type: [in, out, top, lines, size, plain]
const TXT = [[-1, 2.95, 250, ["What after", "<b>Plus Two?</b>"]], [4.1, 6.25, 250, ["Start with", "<b>who you are.</b>"]], [10.55, 11.5, 235, ["Now <b>an app.</b>"]], [11.6, 12.95, 235, ["A few <b>questions.</b>"], 112],
  [13.1, 15.1, 235, ["Your <b>Holland code.</b>"], 96], [15.65, 17.55, 250, ["A clear", "<b>career pathway.</b>"], 116], [18.2, 22.1, 235, ["Kerala State School Science Fair"], 46, 1], [19.35, 22.1, 300, ["Hundreds of students."], 92], [20.75, 22.1, 400, ["<b>Found their path.</b>"], 108]];
const tEl = TXT.map(([a, b, y, L, s, k]) => { const d = document.createElement("div"); d.className = "t"; d.style.top = y + "px"; if (s) d.style.fontSize = s + "px"; if (k) { d.style.letterSpacing = "-.01em"; d.style.fontWeight = 700; } d.innerHTML = L.map(x => `<span class="l"><span>${x}</span></span>`).join(""); document.getElementById("ov").appendChild(d); return { d, l: [...d.querySelectorAll(".l>span")] }; });
function type(t) { TXT.forEach(([a, b], i) => { const e = tEl[i]; e.d.style.opacity = t < a || t > b + .22 ? 0 : 1; e.l.forEach((s, j) => { const u = a < 0 ? 1 : OUT(span(t, a + j * .1, a + j * .1 + .42)), o = IN(span(t, b, b + .22)); s.style.transform = `translateY(${(1 - u) * 118 - o * 118}%)`; }); }); }

// ---------- one camera: [t, position, look-at, aperture, focus distance, ease into this key]
const LIN = x => x, AX = roadX(2, -14);
const CK = [[0, [.2, 2.3, 60], [0, 2.7, 40], .05, 9],
  [2.75, [0, 2.9, 8.4], [0, 3.7, -4], .05, 9, x => 1 - Math.pow(1 - x, 1.9)], [3.4, [0, 2.9, 7.8], [0, 3.7, -4], .05, 8.5, SOFT],
  [4.9, [0, 4.6, 12.5], [0, 4.5, -4], .08, 16, IO], [6.2, [.5, 4.5, 11.6], [0, 4.55, -4], .08, 15.5, SOFT],
  [7.0, [-.9, 4.7, 9.2], [0, 5.0, -7], .1, 16.3, IO], [10.3, [.9, 4.8, 8.3], [0, 5.1, -7], .1, 15.4, LIN],
  [11.0, [0, 5.2, 11.6], [0, 5.15, 0], .16, 11.4, IO], [13.0, [.5, 5.2, 11.2], [0, 5.15, 0], .16, 11, LIN], [14.2, [-.1, 5.2, 10.8], [0, 5.12, 0], .1, 9.6, LIN], [15.05, [-.5, 5.2, 10.5], [0, 5.1, 0], .1, 9.1, LIN],
  [15.85, [-.6, 3.7, -.6], [AX, 1.9, -14], .05, 10, IO], [17.45, [AX, 3.5, -19], [X6(2), 3.2, -34], .05, 11, LIN],
  [19.0, [0, 28, 35], [0, 14.4, -26], .1, 62, IO], [21.6, [0, 26, 29], [0, 13.4, -30], .1, 58, LIN],
  [23.0, [0, 7.2, -43.0], [0, 7.7, -64], .05, 21, IO], [28.2, [0, 7.2, -43.9], [0, 7.75, -64], .05, 20.1, x => OUT(x) * .5 + x * .5]];
function camRaw(t) { t = clamp(t, 0, DUR); let k = 1; while (k < CK.length - 1 && t > CK[k][0]) k++; const a = CK[k - 1], b = CK[k], u = (b[5] || IO)(span(t, a[0], b[0])), o = []; for (const q of [1, 2]) for (let i = 0; i < 3; i++) o.push(mix(a[q][i], b[q][i], u)); o.push(mix(a[3], b[3], u), mix(a[4], b[4], u)); return o; }
function camAt(t) { // a short Gaussian over time keeps joins between moves smooth
  const o = new Array(8).fill(0); let w = 0; for (let i = -5; i <= 5; i++) { const g = Math.exp(-i * i / 10), r = camRaw(t + i * .028); w += g; r.forEach((v, j) => o[j] += v * g); }
  const c = o.map(v => v / w), f = 1 - span(t, 2, 2.9); c[0] += .75 * Math.sin(t * 2.3) * f; c[1] += .16 * Math.sin(t * 3.7) * f; return c;
}

// ---------- light: night (lost) -> dawn (the answer) -> day (path found)
const LP = [["#02040F", "#16215E", "#7F9BFF", .34, .15, 0], ["#1C1C80", "#FF7A48", "#FFB27A", .8, .34, 0], ["#0646C4", "#3F9DF5", "#FFEFD0", .92, .42, 0]].map(a => ({ top: C(a[0]), hor: C(a[1]), sun: C(a[2]), si: a[3], hi: a[4], st: a[5] }));
function light(t, cy) {
  const u = SOFT(span(t, 3.5, 5.9)) + SOFT(span(t, 10.4, 18.4)), i = u >= 1 ? 1 : 0, v = u - i, a = LP[i], b = LP[i + 1], d = span(u, 1, 2);
  skyU.top.value.copy(a.top).lerp(b.top, v); skyU.hor.value.copy(a.hor).lerp(b.hor, v); skyU.sunC.value.copy(a.sun).lerp(b.sun, v); skyU.star.value = mix(a.st, b.st, v); skyU.sunA.value = SOFT(span(u, .3, 1)) * .8; skyU.sunD.value.set(mix(-.32, -.5, d), mix(.1, .5, d), -1);
  sun.color.copy(skyU.sunC.value); sun.intensity = mix(a.si, b.si, v); hemi.intensity = mix(a.hi, b.hi, v); hemi.color.copy(skyU.top.value).lerp(C("#fff"), .25 + .2 * u); hemi.groundColor.copy(skyU.hor.value).lerp(C("#5E7F60"), .4);
  scene.fog.color.copy(skyU.hor.value); const h = clamp(cy / 30), n = span(u, 0, 1.2); scene.fog.near = mix(mix(14, 60, n), 90, h); scene.fog.far = mix(mix(85, 300, n), 380, h); return d;
}

// ---------- pose
const q0 = new THREE.Quaternion(), m4 = new THREE.Matrix4(), cc = C("#000"), COLS = KEYS6.map(k => C(COL[k])), RISE = KEYS6.map((_, k) => 4.5 + k * .16);
const eul = (x, y, z) => new THREE.Euler(x, y, z);
function pose(t, c) {
  const day = light(t, c[1]);
  signs.forEach(s => {
    const sink = IN(span(t, 3.25 + s.r * .35, 3.95 + s.r * .35)); s.G.visible = sink < 1; s.G.position.y = -11 * sink;
    s.G.rotation.y = s.ry + (s.cl ? IO(span(t, 2.15 + s.r * .25, 3.3 + s.r * .2)) * Math.PI * 2 * (s.r < .5 ? -1 : 1) : 0);
    const d = Math.hypot(s.x - c[0], s.z - c[2]); s.b.f.material.color.setScalar(.22 + .78 * Math.exp(-Math.pow(d / (s.cl ? 21 : 17), 2)));
  });
  fills.forEach((f, k) => { const late = t > 18.6, g = late ? IO(span(t, 20.8, 22.3)) : IO(span(t, RISE[k] + .05, RISE[k] + 1.5)) * (1 - IO(span(t, 17.6, 18.5))); f.m.material.color.copy(COLS[k]).multiplyScalar(late ? .5 : 1); f.m.material.emissiveIntensity = late ? 0 : .12; f.m.visible = g > 0; f.m.geometry.setDrawRange(0, Math.floor(f.n * g / 6) * 6); });
  // the student
  const hw = 1 - Math.pow(1 - span(t, 15.2, 17.6), 1.3), hz = mix(0, -27, hw); hero.position.set(mix(0, roadX(2, hz), span(-hz, 0, 3)), hw > 0 && hw < 1 ? Math.abs(Math.sin(hw * 26)) * .1 : 0, hz); hero.scale.setScalar(Math.max(.001, 1 - IN(span(t, 22.2, 22.5))));
  hero.rotation.y = .7 * Math.sin(t * 2.4) * (1 - span(t, 2.6, 4.2)) * span(t, 1.5, 2.2); heroM.color.copy(GREY).lerp(COLS[2], SOFT(span(t, 15.25, 15.6)));
  // phone
  const bob = .05 * Math.sin(t * 1.7), pa = POP(span(t, 10.68, 11.0)), down = IO(span(t, 15.05, 15.6)), turn = IO(span(t, 10.92, 11.55));
  phone.visible = t > 10.68 && down < 1; phone.scale.setScalar(Math.max(.001, pa * (1 - .9 * down))); phone.position.set(0, mix(4.55, 1, down) + bob, mix(0, .5, down)); phone.rotation.set(-.9 * down, Math.PI * (1 - turn) + .22 * Math.sin((t - 11.5) * .9) * span(t, 11.5, 12), 0);
  // tiles: rise -> hexagon -> carousel round the student -> back of the phone -> A S E lift off the screen -> into the student
  tiles.forEach((T, k) => {
    const a = Math.PI / 2 - k * Math.PI / 3, r = POP(span(t, RISE[k], RISE[k] + .6)), j = "ASE".indexOf(KEYS6[k]);
    T.visible = t > RISE[k] && (t < 11.6 || (j >= 0 && t > 14 + j * .13 && t < 15.5)); if (!T.visible) return;
    let s = 1, sz = 1; const P = V(Math.cos(a) * 1.85, mix(-1.2, 3.75 + Math.sin(a) * 1.85, r), -4);
    if (t < 11.6) {
      const ca = IO(span(t, 6.15 + k * .03, 6.95 + k * .03)), th = a + (t - 6.2) * .9; P.lerp(V(Math.cos(th) * 1.75, 1.75 + .1 * Math.sin(t * 2 + k), Math.sin(th) * 1.3 - 3.4), ca); s = mix(1, .62, ca);
      T.quaternion.setFromEuler(eul(0, (1 - r) * 4, 0));
      const g = IO(span(t, 10.2 + k * .035, 10.68 + k * .035));
      if (g > 0) { const loc = V(k % 2 ? -.69 : .69, 1.4 - Math.floor(k / 2) * 1.4, -.2).applyEuler(phone.rotation); P.lerp(loc.add(V(0, 4.55 + bob, 0)), g); s = mix(s, 1, g); sz = mix(1, .35, g); T.quaternion.slerp(q0.setFromEuler(eul(0, phone.rotation.y + Math.PI, 0)), g); }
    } else {
      const o = POP(span(t, 14 + j * .13, 14.5 + j * .13)), e = IO(span(t, 15, 15.5)); P.set((j - 1) * mix(.9, 1.24, o), mix(4.2, 3.75, o) + .05 * Math.sin(t * 3 + j), mix(.2, 1.5, o)); s = mix(.6, .9, o) * (1 - .93 * e);
      T.quaternion.setFromEuler(eul(0, (1 - o) * -1.6 + .12 * Math.sin(t * 1.6 + j), 0)); P.lerp(V(0, 1.1, 0), e);
    }
    T.position.copy(P); T.scale.set(s, s, s * sz);
  });
  // partner signpost
  const pr = OUT(span(t, 6.2, 6.85)), pd = IN(span(t, 10.3, 10.75)); post.visible = t > 6.2 && pd < 1; post.position.y = -12.5 * (1 - pr) - 13 * pd;
  [6.6, 7.62, 9.16].forEach((a, i) => { planks[i].visible = t > a; planks[i].rotation.y = (1 - POP(span(t, a, a + .55))) * (i % 2 ? -1.75 : 1.75) + .05 * Math.sin(t * 1.5 + i * 2); });
  miles.forEach((G, i) => { const a = POP(span(t, 15.35 + i * .2, 15.8 + i * .2)), d = IN(span(t, 17.75, 18.4)); G.visible = t > 15.35 + i * .2 && d < 1; G.position.y = -7 * (1 - a) - 8 * d; });
  // crowd: arrive grey, light up from the middle, comb out into six streams
  cI.visible = cB.visible = t > 17.5;
  if (cI.visible) {
    crowd.forEach((p, i) => {
      const D = Math.hypot(p.x, p.z + 20), a = POP(span(t, 17.65 + D * .022 + p.r * .25, 18.1 + D * .022 + p.r * .25)), lit = 19.35 + D * .05 + p.r * .25, mv = IO(span(t, 20.2 + p.r * .3, 21.9 + p.r * .3)), wk = Math.max(0, t - 20.6 - p.r * .3), w1 = Math.min(wk, .8);
      const z = p.z - p.w * .34 * (w1 * w1 / 1.6 + Math.max(0, wk - .8)), y = .08 + Math.sin(Math.PI * span(t, lit, lit + .4)) * .55 + Math.abs(Math.sin(t * 8 + p.r * 9)) * .09 * Math.min(1, wk), x = mix(p.x, roadX(p.k, z) + p.j, mv), s = p.s * Math.max(.001, a);
      cI.setMatrixAt(i, m4.makeScale(s, s, s).setPosition(x, y, z)); cB.setMatrixAt(i, m4.makeScale(s, s, s).setPosition(x, y + .74 * s, z + .3 * s)); cI.setColorAt(i, cc.copy(GREY).lerp(COLS[p.k], SOFT(span(t, lit, lit + .22))));
    }); cI.instanceMatrix.needsUpdate = cB.instanceMatrix.needsUpdate = cI.instanceColor.needsUpdate = true;
  }
  // the highway sign
  gantry.visible = t > 21.75; gantry.position.y = -16.5 * (1 - OUT(span(t, 21.75, 22.75)));
  [22.6, 23.8, 24.95, 25.25].forEach((a, i) => { gRows[i].visible = t > a; gRows[i].scale.setScalar(mix(.7, 1, POP(span(t, a, a + .45)))); gRows[i].material.opacity = span(t, a, a + .12); });
  // sun and its shadow box follow the action
  const big = span(c[1], 8, 26), f = V(mix(c[3], 0, big), 0, mix(Math.min(c[5] + 4, c[2] - 8), -24, big)), z = mix(19, 40, big); sun.target.position.copy(f); sun.position.copy(f).add(V(-26, mix(26, 44, day), 22));
  Object.assign(sun.shadow.camera, { left: -z, right: z, top: z, bottom: -z, near: 1, far: 130 }); sun.shadow.camera.updateProjectionMatrix();
}

// ---------- accumulate motion blur + lens blur + anti-aliasing, then grade
const RT = (ty, s) => new THREE.WebGLRenderTarget(W, H, { type: ty, samples: s, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtS = RT(THREE.HalfFloatType, 4), rtA = RT(THREE.FloatType, 0);
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad);
const VS = "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}";
const addM = new THREE.ShaderMaterial({ uniforms: { a: { value: null }, w: { value: 1 } }, vertexShader: VS, fragmentShader: "varying vec2 v;uniform sampler2D a;uniform float w;void main(){gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(4.))*w,1.);}", transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false });
const outM = new THREE.ShaderMaterial({ uniforms: { a: { value: null }, s: { value: 0 }, top: { value: 0 } }, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 v;uniform sampler2D a;uniform float s,top;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec3 c=texture2D(a,v).rgb;float l=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(l),c,1.14),0.);c*=1.-.22*pow(length((v-.5)*vec2(.9,1.15))*1.25,3.);c*=1.-top*smoothstep(.62,.95,v.y);vec3 k=max(c-.8,0.);c=min(c,.8)+.2*(1.-exp(-k/.2));c=mix(c*12.92,1.055*pow(max(c,vec3(.0001)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+s)-.5)*.012;gl_FragColor=vec4(c,1.);}` });
// film time -> scene time: the makers scene (7.0-10.2) is stretched by 1.5 s for the longer voice line
const warp = t => t < 7 ? t : t < 11.7 ? 7 + (t - 7) * 3.2 / 4.7 : t - 1.5;
window.renderAt = function (ft, n = 24) {
  const t = warp(ft);
  drawScreen(t); type(t); renderer.setClearColor(0, 1); renderer.autoClear = true; renderer.setRenderTarget(rtA); renderer.clear();
  for (let i = 0; i < n; i++) {
    const st = clamp(warp(ft + ((i + .5) / n - .5) * .62 / 30), 0, DUR), c = camAt(st); pose(st, c); cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], c[5]); cam.updateMatrixWorld();
    const j = (i * 7) % n, r = Math.sqrt((j + .5) / n) * c[6], th = j * 2.399963, e = cam.matrixWorld.elements, F = V(0, 0, -c[7]).applyMatrix4(cam.matrixWorld), dx = r * Math.cos(th), dy = r * Math.sin(th);
    if (n > 1) cam.position.add(V(e[0] * dx + e[4] * dy, e[1] * dx + e[5] * dy, e[2] * dx + e[6] * dy)); cam.lookAt(F); cam.updateMatrixWorld(); sky.position.copy(cam.position);
    renderer.autoClear = true; renderer.setRenderTarget(rtS); renderer.render(scene, cam);
    quad.material = addM; addM.uniforms.a.value = rtS.texture; addM.uniforms.w.value = 1 / n; renderer.autoClear = false; renderer.setRenderTarget(rtA); renderer.render(qs, qc);
  }
  quad.material = outM; outM.uniforms.a.value = rtA.texture; outM.uniforms.s.value = Math.round(t * 30) % 97; outM.uniforms.top.value = .25 * SOFT(span(t, 10.4, 11)) * (1 - SOFT(span(t, 21.9, 22.6)));
  renderer.setRenderTarget(null); renderer.render(qs, qc); renderer.getContext().finish(); return true;
};
window.ready = (async () => {
  await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 40px CRSans`)));
  const F = { kerala: "kerala.png", keralaW: "kerala-white.png", cgcc: "cgcc.jpg", enskool: "enskool.png", enskoolW: "enskool-dark.png", cross: "crossroads-dark.png", edge: "myst-edge-logo.png" }; for (const q of new Set(SHOTS.map(s => s[1]))) F[q] = q + ".png";
  await Promise.all(Object.entries(F).map(([k, f]) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[k] = i; ok(); }; i.onerror = () => no(new Error(f)); i.src = "assets/" + f; })));
  buildSigns(); buildTiles(); buildLogos(); buildMiles(); const g = renderer.getContext(), x = g.getExtension("WEBGL_debug_renderer_info"); return x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : "?";
})();
