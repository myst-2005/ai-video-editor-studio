import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for rel in ["tools/film.js", "tools/objs3d.js"]:
    p = os.path.join(ROOT, rel); s = open(p, encoding="utf-8").read()
    i = s.index("// key (lettings)")
    head, tail = s[:i], s[i:]
    tail = re.sub(r"\bkey\b(?!Root)", "keyObj", tail).replace("// keyObj (lettings)", "// key (lettings)")
    tail = tail.replace("keyObj: { root", "key: { root")
    open(p, "w", encoding="utf-8").write(head + tail)
p = os.path.join(ROOT, "tools", "build.py"); s = open(p, encoding="utf-8").read()
a = '<span class="cn">The Restaurant</span></div>'
assert a in s
s = s.replace(a, '<span class="cn">{BIZ[0][1]}</span></div>')
open(p, "w", encoding="utf-8").write(s)
print("ok")
