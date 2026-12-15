import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "film.js"); s = open(p, encoding="utf-8").read()
a = s.index("  R3 = { renderer, scene, camera, plateRoot")
b = s.index("  renderer.render(scene, camera);\n}", a) + len("  renderer.render(scene, camera);\n}")
new = open(os.path.join(ROOT, "tools", "objs3d.js"), encoding="utf-8").read().rstrip("\n")
s = s[:a] + new + s[b:]
open(p, "w", encoding="utf-8").write(s)
print("film.js patched")
