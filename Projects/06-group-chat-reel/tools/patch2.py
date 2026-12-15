import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def patch(rel, reps):
    p = os.path.join(ROOT, rel); s = open(p, encoding="utf-8").read()
    for a, b in reps:
        if a not in s:
            print("MISSING in", rel, ":", a[:70]); continue
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
patch("tools/film.js", [
 ('tl.fromTo("#st-cam", { filter: "blur(12px)", scale: 1.0 }, { filter: "blur(0px)", scale: 1.07, duration: 3.9, ease: "sine.out", immediateRender: false }, C.s21);',
  'tl.fromTo("#st-cam", { filter: "blur(12px)" }, { filter: "blur(0px)", duration: 0.35, ease: "power2.out", immediateRender: false }, C.s21);\ntl.fromTo("#st-cam", { scale: 1.0 }, { scale: 1.07, duration: 3.9, ease: "sine.out", immediateRender: false }, C.s21);'),
 ('tl.to("#t12", { opacity: 0, filter: "blur(10px)", duration: 0.45, ease: "power2.in" }, C.s15 + 0.05);',
  'tl.to("#t12", { opacity: 0, filter: "blur(10px)", duration: 0.4, ease: "power2.in" }, C.s15 + 0.45);'),
 ('tl.fromTo(el, { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1,',
  'tl.fromTo(el, { opacity: 0, scale: 0.5, xPercent: -50, yPercent: -50 }, { opacity: 1, scale: 1, xPercent: -50, yPercent: -50,'),
])
patch("tools/build.py", [
 ('grp("t12", C["s14"], C["s15"] + 0.5,', 'grp("t12", C["s14"], C["s15"] + 0.9,'),
 ('.smoke{position:absolute;transform:translate(-50%,-50%);', '.smoke{position:absolute;'),
 ('#endlogo{position:absolute;left:300px;top:610px;width:480px;', '#endlogo{position:absolute;left:310px;top:575px;width:460px;'),
 ('#dmpill{position:absolute;left:250px;top:790px;', '#dmpill{position:absolute;left:250px;top:820px;'),
])
print("patched")
