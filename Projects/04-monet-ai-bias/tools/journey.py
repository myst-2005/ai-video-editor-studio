"""Warm museum look + journey: longer gallery, six more Monets with plaques and their own spots,
spotlights switching on as the camera passes, dust in the light, camera that keeps travelling."""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open("index.html", encoding="utf-8").read()


def sub(a, b):
    global s
    assert a in s, a[:100]
    s = s.replace(a, b, 1)


# ---- warm palette for the room and lights
sub("scene.background = new THREE.Color(0x0b0a24);\nscene.fog = new THREE.Fog(0x0b0a24, 9, 22);",
    "scene.background = new THREE.Color(0x141210);\nscene.fog = new THREE.Fog(0x141210, 13, 32);")
sub("const wallMat = new THREE.MeshStandardMaterial({ color: 0x1b1a3d, roughness: 0.92 });",
    "const wallMat = new THREE.MeshStandardMaterial({ color: 0x2e2822, roughness: 0.92 });")
sub("const floorMat = new THREE.MeshStandardMaterial({ color: 0x0f0e28, roughness: 0.55, metalness: 0.15 });",
    "const floorMat = new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 0.42, metalness: 0.12 });")
sub("new THREE.PlaneGeometry(9, 26), floorMat); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 10);",
    "new THREE.PlaneGeometry(9, 36), floorMat); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 16);")
sub("new THREE.PlaneGeometry(9, 26), new THREE.MeshStandardMaterial({ color: 0x0c0b22, roughness: 1 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 5.2, 10);",
    "new THREE.PlaneGeometry(9, 36), new THREE.MeshStandardMaterial({ color: 0x110f0d, roughness: 1 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 5.2, 16);")
sub("const w = new THREE.Mesh(new THREE.PlaneGeometry(26, 7), wallMat); w.rotation.y = sx < 0 ? Math.PI / 2 : -Math.PI / 2; w.position.set(sx, 3.0, 10);",
    "const w = new THREE.Mesh(new THREE.PlaneGeometry(36, 7), wallMat); w.rotation.y = sx < 0 ? Math.PI / 2 : -Math.PI / 2; w.position.set(sx, 3.0, 16);")
sub("const stripMat = new THREE.MeshBasicMaterial({ color: 0x4a44a8 });\nfor (let i = 0; i < 6; i++) {",
    "const stripMat = new THREE.MeshBasicMaterial({ color: 0x7a6440 });\nfor (let i = 0; i < 9; i++) {")
sub("// floor accent line (brand blue)\nconst line = new THREE.Mesh(new THREE.PlaneGeometry(0.04, 24), new THREE.MeshBasicMaterial({ color: 0x3b5bff })); line.rotation.x = -Math.PI / 2; line.position.set(0, 0.003, 11);",
    "// floor guide line (gold)\nconst line = new THREE.Mesh(new THREE.PlaneGeometry(0.035, 34), new THREE.MeshBasicMaterial({ color: 0xc9a35a })); line.rotation.x = -Math.PI / 2; line.position.set(0, 0.003, 17);")
sub("const amb = new THREE.AmbientLight(0x5a5aa0, 0.35);", "const amb = new THREE.AmbientLight(0x8a7a66, 0.32);")
sub("const rim = new THREE.PointLight(0x6f7dff, 0.9, 12, 2);", "const rim = new THREE.PointLight(0x9fb0ff, 0.55, 12, 2);")
sub("const fill = new THREE.PointLight(0x8b5cf6, 0.45, 14, 2);", "const fill = new THREE.PointLight(0xd9b26a, 0.4, 14, 2);")

# ---- canvas text fonts / AI tag colour (no Poppins, no violet)
sub('roundRect(g, 8, 8, w - 16, h - 16, 60); g.fillStyle = "#7C3AED"; g.fill();', 'roundRect(g, 8, 8, w - 16, h - 16, 60); g.fillStyle = "#E4572E"; g.fill();')
sub('g.font = "800 120px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("AI-GENERATED"',
    'g.font = "900 118px Inter, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("AI-GENERATED"')
sub('g.font = "800 112px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CLAUDE MONET"',
    'g.font = "700 112px \'Playfair Display\', serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CLAUDE MONET"')
sub('g.font = "800 104px Poppins, sans-serif"; g.fillText("CLAUDE MONET", w / 2, 128);', 'g.font = "700 104px \'Playfair Display\', serif"; g.fillText("CLAUDE MONET", w / 2, 128);')
sub('g.font = "500 64px Poppins, sans-serif"; g.fillText("Water Lilies · oil on canvas", w / 2, 250);', 'g.font = "italic 400 64px \'Playfair Display\', serif"; g.fillText("Water Lilies · oil on canvas", w / 2, 250);')

# ---- replace the single side painting with the six-painting gallery
sub("""  // second Monet on the left wall (establishing shots)
  side = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5 * 809 / 843), new THREE.MeshStandardMaterial({ map: tex2, roughness: 0.8 }));
  side.rotation.y = Math.PI / 2; side.position.set(-4.15, 1.7, 5.5); scene.add(side);
""", """  // the gallery: six more Monets, each with a plaque and its own spot
  const GAL = [
    ["assets/img/m_impression_sunrise.jpg", 1000, 776, "Impression, Sunrise", -1, 4.6],
    ["assets/img/m_woman_parasol.jpg", 1000, 1242, "Woman with a Parasol", 1, 4.6],
    ["assets/img/m_japanese_bridge.jpg", 1000, 1250, "The Water-Lily Pond", -1, 10.2],
    ["assets/img/m_parliament_sunset.jpg", 1000, 903, "Houses of Parliament, Sunset", 1, 10.2],
    ["assets/img/m_poppy_field.jpg", 1000, 762, "Poppy Field", -1, 15.8],
    ["assets/img/m_haystacks.jpg", 1000, 588, "Haystacks", 1, 15.8],
  ];
  const texs = await Promise.all(GAL.map((g) => loader.loadAsync(g[0])));
  const fmG = new THREE.MeshStandardMaterial({ color: 0xb08d57, metalness: 0.6, roughness: 0.45 });
  GAL.forEach(([src, iw, ih, title, side_, z], i) => {
    const tx = texs[i]; tx.encoding = THREE.sRGBEncoding; tx.anisotropy = 8;
    const maxW = 1.9, maxH = 2.0; const sc = Math.min(maxW / iw, maxH / ih); const w = iw * sc, h = ih * sc;
    const g = new THREE.Group();
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.78 })); p.position.z = 0.05; g.add(p);
    const b = 0.08;
    for (const [fw, fh, x, y] of [[w + 2 * b, b, 0, h / 2 + b / 2], [w + 2 * b, b, 0, -h / 2 - b / 2], [b, h, -w / 2 - b / 2, 0], [b, h, w / 2 + b / 2, 0]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(fw, fh, 0.09), fmG); m.position.set(x, y, 0.05); g.add(m);
    }
    const ptex = canvasTex(900, 220, (c, W, H) => {
      c.fillStyle = "#F4EDE0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#B08D57"; c.lineWidth = 10; c.strokeRect(5, 5, W - 10, H - 10);
      c.fillStyle = "#1E1A12"; c.textAlign = "center"; c.textBaseline = "middle";
      c.font = "700 64px 'Playfair Display', serif"; c.fillText("CLAUDE MONET", W / 2, 76);
      c.font = "italic 400 50px 'Playfair Display', serif"; c.fillText(title, W / 2, 158);
    });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 0.2), new THREE.MeshStandardMaterial({ map: ptex, roughness: 0.6 }));
    pl.position.set(0, -h / 2 - 0.34, 0.03); g.add(pl);
    g.rotation.y = side_ < 0 ? Math.PI / 2 : -Math.PI / 2;
    g.position.set(side_ * 4.12, 1.85, z);
    scene.add(g);
    const sp = new THREE.SpotLight(0xffe2bb, 0, 7, 0.5, 0.6, 1.3);
    sp.position.set(side_ * 2.6, 4.9, z); sp.target.position.set(side_ * 4.12, 1.7, z); scene.add(sp, sp.target);
    GALLERY.push({ z, sp });
  });
  // dust in the light (seeded, drawn from time)
  const N = 420, pos = new Float32Array(N * 3);
  let seed = 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  for (let i = 0; i < N; i++) DUST.push([lerp(-2.4, 2.4, rnd()), lerp(0.4, 4.6, rnd()), lerp(0.4, 9.5, rnd()), rnd() * 6.28, 0.04 + rnd() * 0.08]);
  const dg = new THREE.BufferGeometry(); dg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  dust = new THREE.Points(dg, new THREE.PointsMaterial({ color: 0xffe6bf, size: 0.022, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(dust);
""")
sub("let G1, G2, tagAI, tagAI2, tagMonet, plaque, ringsA = [], ringsB = [], lens, side;",
    "let G1, G2, tagAI, tagAI2, tagMonet, plaque, ringsA = [], ringsB = [], lens, dust; const GALLERY = [], DUST = [];")

# ---- journey camera
sub("""const CAM = [
  [0.0, [0, 1.62, 10.5], [0, 1.6, 0]],
  [2.7, [0, 1.6, 7.0], [0, 1.6, 0]],
  [T.s2, [0, 1.6, 6.0], [0, 1.6, 0]],""", """const CAM = [
  [0.0, [0.0, 1.7, 21.0], [0, 1.6, 0]],
  [1.3, [-0.35, 1.66, 14.0], [0, 1.6, 0]],
  [2.4, [0.3, 1.62, 8.6], [0, 1.6, 0]],
  [T.s2, [0, 1.6, 6.0], [0, 1.6, 0]],""")
sub("""  [T.s8 + 0.6, [0, 1.95, 9.0], [0, 1.6, 0]],
  [T.s9 + 0.2, [0, 1.95, 8.6], [0, 1.6, 0]],
  [T.s10 - 0.3, [0, 1.68, 6.0], [0, 1.68, 0]],
  [T.s11 - 0.1, [0, 1.68, 5.6], [0, 1.68, 0]],
  [T.s11 + 0.6, [0, 1.6, 4.4], [0, 1.6, 0]],
  [T.s12e, [0, 1.6, 4.0], [0, 1.6, 0]],""", """  [T.s8 + 0.9, [0.6, 1.95, 10.5], [0, 1.6, 0]],
  [T.s9 + 0.2, [-0.5, 1.95, 9.6], [0, 1.6, 0]],
  [T.s10 - 0.3, [-0.25, 1.68, 6.0], [0, 1.68, 0]],
  [T.s11 - 0.1, [0.25, 1.68, 5.6], [0, 1.68, 0]],
  [T.s11 + 0.6, [0.3, 1.6, 4.4], [0, 1.6, 0]],
  [T.s12e, [-0.25, 1.6, 4.0], [0, 1.6, 0]],""")
sub("""  [T.s14 + 0.9, [0, 2.0, 9.8], [0, 1.6, 0]],
  [T.s15, [0, 2.1, 10.8], [0, 1.6, 0]],
  [T.end, [0, 2.25, 12.2], [0, 1.65, 0]],""", """  [T.s14 + 1.2, [0.35, 1.9, 11.5], [0, 1.6, 0]],
  [T.s15, [-0.3, 2.0, 16.0], [0, 1.6, 0]],
  [T.end, [0, 2.2, 20.5], [0, 1.65, 0]],""")

# ---- per-frame: gallery spots switch on as the camera passes, dim in the suspense; dust drifts
sub("  renderer.render(scene, camera);\n}", """  // gallery spots: each switches on when the camera first passes it, dims with the suspense, glows on the reveal
  GALLERY.forEach(({ z, sp }) => {
    const on = ease(prog(t, Math.max(0, (21.0 - (z + 4.5)) / 15.0 * 2.4), 0.35));
    sp.intensity = 1.7 * on * (1 - 0.75 * dimK) + 0.8 * burst;
  });
  // dust
  if (dust) {
    const a = dust.geometry.attributes.position.array;
    DUST.forEach(([x, y, z, ph, sp], i) => {
      a[i * 3] = x + 0.12 * Math.sin(t * 0.21 + ph);
      a[i * 3 + 1] = 0.4 + ((y - 0.4 + t * sp) % 4.2);
      a[i * 3 + 2] = z + 0.1 * Math.cos(t * 0.17 + ph);
    });
    dust.geometry.attributes.position.needsUpdate = true;
  }
  renderer.render(scene, camera);
}""")
open("index.html", "w", encoding="utf-8").write(s)
print("journey applied")
