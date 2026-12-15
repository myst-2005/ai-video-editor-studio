import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open("index.html", encoding="utf-8").read()
def sub(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b)
# tag: smaller, bottom-right corner, falls from there
sub("let tx = 0.78, ty = 2.62 + (1 - tagDrop) * 1.4, tz = 0.2, rz = -0.14, op = tagDrop > 0 ? 1 : 0;",
    "let tx = 0.62, ty = 0.86 + (1 - tagDrop) * 1.6, tz = 0.22, rz = 0.1, op = tagDrop > 0 ? 1 : 0;")
sub("if (fall > 0) { const f = eo(fall); ty = lerp(2.62, 0.05, f * f); tx = lerp(0.78, 1.35, f); rz = lerp(-0.14, -1.2, f); tz = lerp(0.2, 0.9, f);",
    "if (fall > 0) { const f = eo(fall); ty = lerp(0.86, 0.04, f * f); tx = lerp(0.62, 1.1, f); rz = lerp(0.1, -1.0, f); tz = lerp(0.22, 0.9, f);")
sub("tagAI.position.set(tx, ty, tz);", "tagAI.scale.setScalar(0.72); tagAI.position.set(tx, ty, tz);")
# label-bias tags: bottom-left of each painting
sub("tagAI2.position.set(G1.position.x + 0.62, G1.position.y + 0.82, 0.25); tagAI2.rotation.set(0, 0, -0.12);",
    "tagAI2.position.set(G1.position.x - 0.55, G1.position.y - 0.6, 0.25); tagAI2.rotation.set(0, 0, 0.06);")
sub("tagMonet.position.set(G2.position.x + 0.62, G2.position.y + 0.82, 0.25); tagMonet.rotation.set(0, 0, -0.12);",
    "tagMonet.position.set(G2.position.x - 0.55, G2.position.y - 0.6, 0.25); tagMonet.rotation.set(0, 0, 0.06);")
sub("tagAI2.scale.setScalar(0.8 * tagIn);", "tagAI2.scale.setScalar(0.66 * tagIn);")
sub("tagMonet.scale.setScalar(0.8 * tagIn);", "tagMonet.scale.setScalar(0.66 * tagIn);")
# dimmer ceiling strips
sub("const stripMat = new THREE.MeshBasicMaterial({ color: 0x8f86ff });", "const stripMat = new THREE.MeshBasicMaterial({ color: 0x4a44a8 });")
sub("stripMat.color.setHex(0x8f86ff);", "")
sub("new THREE.PlaneGeometry(0.12, 2.2), stripMat", "new THREE.PlaneGeometry(0.06, 2.6), stripMat")
# remove separate credit (plaque carries it)
i = s.index("  <!-- painting credit (public domain) -->"); j = s.index("  <audio id=\"soundtrack\"")
s = s[:i] + s[j:]
sub('fin("#o-credit-g", 21.0); tl.to("#o-credit-g", { opacity: 0, duration: 0.3 }, 25.6);\n', "")
# twist: two cards
sub('''    <div class="top"><div class="glass card" id="o-twist-g">
      <div class="big" id="o-twist-1">IT WAS <span class="accent2">NOT</span> AI.</div>
      <div class="mid" id="o-twist-2" style="margin-top:12px">IT WAS A REAL<br><span class="accent">CLAUDE MONET</span></div></div></div>''',
'''    <div class="top"><div class="glass card" id="o-twist-g"><div class="big" id="o-twist-1">IT WAS <span class="accent2">NOT</span> AI.</div></div><br>
      <div class="glass card" id="o-twist-2" style="margin-top:18px"><div class="mid">IT WAS A REAL<br><span class="accent">CLAUDE MONET</span></div></div></div>''')
sub('''tl.fromTo("#o-twist-2", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T.s7);
cout("#o-twist-g", 23.0);''', '''cin("#o-twist-2", T.s7, 0.5);
cout(["#o-twist-g", "#o-twist-2"], 23.0);''')
open("index.html", "w", encoding="utf-8").write(s); print("ok")
