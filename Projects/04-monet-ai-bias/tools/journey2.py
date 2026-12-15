import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open("index.html", encoding="utf-8").read()
def sub(a, b):
    global s
    assert a in s, a[:100]; s = s.replace(a, b, 1)
# narrower corridor so the side paintings are in a vertical frame
sub("for (const sx of [-4.2, 4.2]) {", "for (const sx of [-2.75, 2.75]) {")
sub("g.position.set(side_ * 4.12, 1.85, z);", "g.position.set(side_ * 2.68, 1.85, z);")
sub("const maxW = 1.9, maxH = 2.0;", "const maxW = 1.7, maxH = 1.8;")
sub("const sp = new THREE.SpotLight(0xffe2bb, 0, 7, 0.5, 0.6, 1.3);\n    sp.position.set(side_ * 2.6, 4.9, z); sp.target.position.set(side_ * 4.12, 1.7, z);",
    "const sp = new THREE.SpotLight(0xffe2bb, 0, 5.2, 0.36, 0.7, 1.4);\n    sp.position.set(side_ * 1.25, 4.7, z); sp.target.position.set(side_ * 2.68, 1.75, z);")
# no ceiling strips
sub("const s = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 2.6), stripMat); s.rotation.x = Math.PI / 2; s.position.set(0, 5.18, 1.8 + i * 3.4); scene.add(s);", "")
sub("const floorMat = new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 0.42, metalness: 0.12 });",
    "const floorMat = new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 0.6, metalness: 0.05 });")
# round, small dust motes
sub('dust = new THREE.Points(dg, new THREE.PointsMaterial({ color: 0xffe6bf, size: 0.022, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));',
    '''const dotTex = canvasTex(64, 64, (c, W, H) => { const gr = c.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,240,215,1)"); gr.addColorStop(1, "rgba(255,240,215,0)"); c.fillStyle = gr; c.fillRect(0, 0, W, H); });
  dust = new THREE.Points(dg, new THREE.PointsMaterial({ map: dotTex, color: 0xffe6bf, size: 0.03, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending }));''')
sub("for (let i = 0; i < N; i++) DUST.push([lerp(-2.4, 2.4, rnd()), lerp(0.4, 4.6, rnd()), lerp(0.4, 9.5, rnd()), rnd() * 6.28, 0.04 + rnd() * 0.08]);",
    "for (let i = 0; i < N; i++) DUST.push([lerp(-1.6, 1.6, rnd()), lerp(0.4, 4.6, rnd()), lerp(0.3, 3.2, rnd()), rnd() * 6.28, 0.04 + rnd() * 0.08]);")
# fly-in glances at the side paintings
sub("""  [0.0, [0.0, 1.7, 21.0], [0, 1.6, 0]],
  [1.3, [-0.35, 1.66, 14.0], [0, 1.6, 0]],
  [2.4, [0.3, 1.62, 8.6], [0, 1.6, 0]],""", """  [0.0, [0.0, 1.7, 21.0], [0, 1.6, 0]],
  [1.0, [0.45, 1.68, 15.0], [-2.7, 1.8, 10.2]],
  [2.1, [-0.45, 1.64, 9.8], [2.7, 1.8, 4.6]],""")
sub("[T.s8 + 0.9, [0.6, 1.95, 10.5], [0, 1.6, 0]],", "[T.s8 + 0.9, [0.4, 1.9, 10.5], [0, 1.6, 0]],")
sub("[T.s9 + 0.2, [-0.5, 1.95, 9.6], [0, 1.6, 0]],", "[T.s9 + 0.2, [-0.4, 1.9, 9.6], [0, 1.6, 0]],")
open("index.html", "w", encoding="utf-8").write(s); print("ok")
