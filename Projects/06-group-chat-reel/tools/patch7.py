import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "film.js"); s = open(p, encoding="utf-8").read()
reps = [
 ("  const cup = new THREE.Group();\n", "  const cup = new THREE.Group();\n  const porc2 = porcelain.clone(); porc2.side = THREE.DoubleSide;\n"),
 ("add(cup, new THREE.Mesh(new THREE.LatheGeometry(cupProf, 96), porcelain));", "add(cup, new THREE.Mesh(new THREE.LatheGeometry(cupProf, 96), porc2));"),
 ("add(cup, new THREE.Mesh(new THREE.LatheGeometry(saucerProf, 96), porcelain), 0, -0.06, 0);", "add(cup, new THREE.Mesh(new THREE.LatheGeometry(saucerProf, 96), porc2), 0, -0.06, 0);"),
 ("cupRoot.scale.setScalar(lerp(0.6, 1.25, p));", "cupRoot.scale.setScalar(lerp(0.6, 1.05, p));"),
 ("cupRoot.position.y = Y - 0.3 + Math.sin(u * 2) * 0.03;", "cupRoot.position.y = Y - 0.12 + Math.sin(u * 2) * 0.03;"),
 ("const hatM = gloss(0xffb21c, { roughness: 0.28 });", "const hatM = gloss(0xf2a000, { roughness: 0.36, envMapIntensity: 0.7 });"),
 ("new THREE.MeshPhysicalMaterial({ color: 0xffb21c, roughness: 0.28, clearcoat: 1, side: THREE.DoubleSide })", "new THREE.MeshPhysicalMaterial({ color: 0xf2a000, roughness: 0.36, clearcoat: 1, envMapIntensity: 0.7, side: THREE.DoubleSide })"),
 ("hatRoot.scale.setScalar(lerp(0.5, 1.15, p));", "hatRoot.scale.setScalar(lerp(0.5, 0.95, p));"),
 ("hatRoot.position.y = Y - 0.25 + lerp(1.2, 0, eOutBack(prog(u, 0, 0.55), 1.8));", "hatRoot.position.y = Y + 0.02 + lerp(1.2, 0, eOutBack(prog(u, 0, 0.55), 1.8));"),
]
for a, b in reps:
    assert a in s, "MISSING " + a[:60]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("ok")
