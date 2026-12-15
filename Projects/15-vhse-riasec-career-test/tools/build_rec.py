"""A 'screen recording' of the real CrossRoads app (captured in ?demo mode) for the 3D phone shots.
usage: python -X utf8 -I tools/build_rec.py -> rec/ (HyperFrames, 1080x2340) ; render to rec/rec.mp4
Taps are found by diffing each question's before/after screenshot. Segments (s): intro 0-2.3 | quiz 2.3-8.1 | result 8.1-16.5"""
import json, pathlib, shutil
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
SH = ROOT / "capture/shots"; OUT = ROOT / "rec"; (OUT / "assets").mkdir(parents=True, exist_ok=True)
W, H, TOP = 1080, 2340, 132              # TOP: room for the phone's status bar
K = W / 1170                             # screenshot px -> recording px (screenshots are 3x of 390 css)
DUR = 16.5

def prep(name, crop=True):
    im = Image.open(SH / f"{name}.png").convert("RGB")
    im = im.resize((W, round(im.size[1] * K)), Image.LANCZOS)
    if crop: im = im.crop((0, 0, W, H - TOP))
    im.save(OUT / "assets" / f"{name}.jpg", quality=92)
    return im.size

def taps(a, b, n=1):
    """centres of the top-most n changed regions between two screenshots (in recording px)"""
    A = np.asarray(Image.open(SH / f"{a}.png").convert("L"), dtype=np.int16)
    B = np.asarray(Image.open(SH / f"{b}.png").convert("L"), dtype=np.int16)
    m = np.abs(A - B) > 40
    rows = np.where(m.sum(1) > 20)[0]
    groups, cur = [], [rows[0]]
    for r in rows[1:]:
        if r - cur[-1] > 12: groups.append(cur); cur = [r]
        else: cur.append(r)
    groups.append(cur)
    groups = [g for g in groups if len(g) > 40]          # real buttons, not a 1-line progress bar
    out = []
    for g in groups[:n]:
        cols = np.where(m[g[0]:g[-1] + 1].any(0))[0]
        out.append([round((cols.min() + cols.max()) / 2 * K), round((g[0] + g[-1]) / 2 * K) + TOP])
    return out

# timeline: (time, image) cuts and (time, x, y) taps
cuts, tp = [], []
def cut(t, img, kind="fade"): cuts.append({"t": t, "img": img, "kind": kind})
def tap(t, xy): tp.append({"t": t, "x": xy[0], "y": xy[1]})

for n in ["00_intro", "01_intro_filled"] + [f"q{i:02d}_{s}" for i in range(1, 13) for s in "ab"]:
    prep(n)
rh = prep("r_full", crop=False)[1]

cut(0.0, "00_intro", "none")
cut(0.8, "01_intro_filled")
tap(1.95, [W // 2, round(770 * 3 * K) + TOP])            # Start the test
t = 2.3
plan = [("q01", 1), ("q02", 1), ("q04", 2), ("q05", 1), ("q10", 1), ("q12", 2)]
NEXT = None
for q, n in plan:
    cut(t, f"{q}_a", "slide")
    pts = taps(f"{q}_a", f"{q}_b", n)
    for k, p in enumerate(pts):
        tap(t + 0.42 + k * 0.2, p)
    cut(t + 0.42 + (n - 1) * 0.2 + 0.06, f"{q}_b")
    t += 0.42 + (n - 1) * 0.2 + 0.4
    if n == 2:                                            # pick-two and the last question need Next / Finish
        nb = taps(f"{q}_a", f"{q}_b", 3)[-1]
        tap(t - 0.1, nb); t += 0.25
QUIZ_END = round(t, 3)
RES = QUIZ_END + 0.05
css = 3 * K                                               # css px -> recording px
SCROLL = [(RES, 0), (RES + 2.1, 0), (RES + 3.0, 760), (RES + 3.6, 760), (RES + 4.5, 1180), (RES + 5.4, 1180), (RES + 6.6, 2050), (DUR, 2050)]

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>CrossRoads app flow</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; background: #fff; overflow: hidden; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #F4F6FA; }}
.shot {{ position: absolute; left: 0; top: {TOP}px; width: {W}px; opacity: 0; }}
#res {{ position: absolute; left: 0; top: {TOP}px; width: {W}px; height: {H - TOP}px; overflow: hidden; opacity: 0; background: #F4F6FA; }}
#res img {{ position: absolute; left: 0; top: 0; width: {W}px; height: {rh}px; }}
.tap {{ position: absolute; width: 120px; height: 120px; margin: -60px 0 0 -60px; border-radius: 50%; background: rgba(30,40,60,0.28); border: 4px solid rgba(255,255,255,0.85); opacity: 0; }}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
{''.join(f'<img class="shot" id="c{i}" src="assets/{c["img"]}.jpg">' for i, c in enumerate(cuts))}
<div id="res"><img id="resimg" src="assets/r_full.jpg"></div>
{''.join(f'<div class="tap" id="t{i}" style="left:{p["x"]}px;top:{p["y"]}px"></div>' for i, p in enumerate(tp))}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
const C = {json.dumps(cuts)}, T = {json.dumps(tp)};
C.forEach((c, i) => {{
  const nxt = i + 1 < C.length ? C[i + 1].t : {RES};
  if (c.kind === "slide") tl.fromTo("#c" + i, {{ opacity: 0, x: 90 }}, {{ opacity: 1, x: 0, duration: 0.22, ease: "power3.out" }}, c.t);
  else if (c.kind === "fade") tl.fromTo("#c" + i, {{ opacity: 0 }}, {{ opacity: 1, duration: c.t < 1 ? 0.25 : 0.06 }}, c.t);
  else tl.set("#c" + i, {{ opacity: 1 }}, c.t);
  tl.set("#c" + i, {{ opacity: 0 }}, nxt + 0.23);
}});
T.forEach((p, i) => {{
  tl.fromTo("#t" + i, {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.12, ease: "power2.out" }}, p.t - 0.1);
  tl.to("#t" + i, {{ opacity: 0, scale: 1.35, duration: 0.25, ease: "power2.in" }}, p.t + 0.04);
}});
tl.fromTo("#res", {{ opacity: 0, y: 120 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {RES});
const S = {json.dumps(SCROLL)};
for (let k = 1; k < S.length; k++) if (S[k][1] !== S[k - 1][1])
  tl.fromTo("#resimg", {{ y: -S[k - 1][1] * {css} }}, {{ y: -S[k][1] * {css}, duration: S[k][0] - S[k - 1][0], ease: "power2.inOut", immediateRender: false }}, S[k - 1][0]);
tl.set({{}}, {{}}, {DUR});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>"""
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "crossroads-app-flow", "entry": "index.html", "width": W, "height": H, "fps": 30, "duration": DUR}))
seg = {"intro": [0, 2.3], "quiz": [2.3, QUIZ_END], "result": [RES, RES + 2.1], "scroll": [RES + 2.1, DUR], "taps": tp, "cuts": cuts}
json.dump(seg, open(ROOT / "rec/segments.json", "w"), indent=1)
print("quiz end", QUIZ_END, "taps", [(p["t"], p["x"], p["y"]) for p in tp])
