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
  for (let k = 0; k < 9; k++) { const r = 0.08 + ((k * 37) % 10) / 70; const b = add(car, new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), bubbleM), -1.1 + k * 0.28, 1.0 + ((k * 53) % 7) / 10, ((k * 29) % 9) / 10 - 0.45); b.userData.y0 = b.position.y; bubbles.push(b); }
  const carRoot = mkRoot(car, Y - 0.3);

  // coffee cup (cafe)
  const cup = new THREE.Group();
  const cupProf = [[0, 0.1], [0.42, 0.12], [0.54, 0.72], [0.57, 0.76], [0.62, 0.76], [0.6, 0.7], [0.46, 0.04], [0.38, 0], [0, 0]].map(([x, y]) => new THREE.Vector2(x, y));
  add(cup, new THREE.Mesh(new THREE.LatheGeometry(cupProf, 96), porcelain));
  add(cup, new THREE.Mesh(new THREE.CylinderGeometry(0.53, 0.53, 0.02, 64), gloss(0x5a3216, { roughness: 0.25 })), 0, 0.64, 0);
  add(cup, new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.03, 12, 32), gloss(0xe9d7bd)), 0, 0.655, 0).rotation.x = Math.PI / 2;
  const handle = add(cup, new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.055, 16, 40, Math.PI * 1.25), porcelain), 0.6, 0.4, 0); handle.rotation.z = -Math.PI * 0.62;
  const saucerProf = [[0, 0], [0.95, 0.02], [1.05, 0.1], [1.0, 0.12], [0.62, 0.06], [0, 0.05]].map(([x, y]) => new THREE.Vector2(x, y));
  add(cup, new THREE.Mesh(new THREE.LatheGeometry(saucerProf, 96), porcelain), 0, -0.06, 0);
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
  const hatM = gloss(0xffb21c, { roughness: 0.28 });
  const hp = []; for (let k = 0; k <= 24; k++) { const a = (k / 24) * Math.PI / 2; hp.push(new THREE.Vector2(0.78 * Math.cos(a), 0.74 * Math.sin(a))); }
  hp.reverse(); hp.push(new THREE.Vector2(0.78, -0.02), new THREE.Vector2(1.08, -0.06), new THREE.Vector2(1.1, -0.1), new THREE.Vector2(0.76, -0.08));
  add(hat, new THREE.Mesh(new THREE.LatheGeometry(hp, 96), new THREE.MeshPhysicalMaterial({ color: 0xffb21c, roughness: 0.28, clearcoat: 1, side: THREE.DoubleSide })));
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
      bubbles.forEach((b, k) => { b.position.y = b.userData.y0 + ((u * 0.35 + k * 0.13) % 0.6); b.scale.setScalar(0.6 + 0.4 * eOutC(prog(u, 0.3 + k * 0.05, 0.4))); }); } },
    cup: { root: cupRoot, anim: (u) => { const p = eOutC(u / 0.7); cupRoot.scale.setScalar(lerp(0.6, 1.25, p)); cup.rotation.set(0.42, lerp(-2.0, -0.4, p) + u * 0.3, 0); cupRoot.position.y = Y - 0.3 + Math.sin(u * 2) * 0.03; } },
    scissors: { root: scissorsRoot, anim: (u) => { const p = eOutC(u / 0.7); scissorsRoot.scale.setScalar(lerp(0.5, 1.0, p)); scissors.rotation.set(0.4, lerp(-1.8, -0.2, p) + Math.sin(u) * 0.15, 0.55);
      const o = 0.12 + 0.2 * Math.abs(Math.sin(u * 4.2)); armA.rotation.z = o; armB.rotation.z = -o; scissorsRoot.position.y = Y + Math.sin(u * 2.2) * 0.04; } },
    hardhat: { root: hatRoot, anim: (u) => { const p = eOutC(u / 0.7); hatRoot.scale.setScalar(lerp(0.5, 1.15, p)); hat.rotation.set(0.5 + Math.sin(u * 1.6) * 0.05, lerp(-2.2, -0.3, p) + u * 0.3, 0.1);
      hatRoot.position.y = Y - 0.25 + lerp(1.2, 0, eOutBack(prog(u, 0, 0.55), 1.8)); } },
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
