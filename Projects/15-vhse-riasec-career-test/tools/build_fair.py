"""Science Fair beat (play position 8, file line09): the stall at the Kerala State School Science Fair and the hundreds of
students who took the test. A crowd of student figures fades in grey, then lights up in RIASEC colours on "hundreds",
a wave on "themselves", ticks on "found". usage: python -X utf8 -I tools/build_fair.py -> build/fair/"""
import json, pathlib, shutil, random
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "build/timing.json", encoding="utf-8"))
OUT = ROOT / "build/fair"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Inter.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
shutil.copy(ROOT / "app/img/cgcc.jpg", OUT / "assets/cgcc.jpg")
F0 = T["splitF"]; DUR = round(T["splitC"] - F0, 3); A = T["anchors"]
P = {k: round(A[k] - F0, 3) for k in ["f_fair", "f_stall", "f_hund", "f_self", "f_found"]}
P["vo"] = round(T["vo_at"][7] - F0, 3); P["end"] = DUR

COLS, ROWS, PITCH = 16, 10, 58
X0, Y0 = (1080 - COLS * PITCH) // 2 + PITCH // 2, 540
COL = ["#D4602A", "#2A67D4", "#B8398A", "#23946A", "#C48A0E", "#6A56CC"]
rnd = random.Random(5)
people = []
for r in range(ROWS):
    for c in range(COLS):
        x = X0 + c * PITCH + (PITCH // 2 if r % 2 else 0) - PITCH // 4
        y = Y0 + r * PITCH * 0.92
        people.append({"x": round(x), "y": round(y), "c": rnd.choice(COL), "k": rnd.random(), "d": abs(c - COLS / 2) / COLS + abs(r - ROWS / 2) / ROWS})
fig = ('<svg viewBox="0 0 40 48" width="40" height="48"><circle cx="20" cy="11" r="9"/>'
       '<path d="M4 46c0-10 7-18 16-18s16 8 16 18z"/></svg>')
crowd = "".join(f'<div class="p" style="left:{p["x"] - 20}px;top:{p["y"]}px;--c:{p["c"]}" data-k="{p["k"]:.3f}" data-d="{p["d"]:.3f}">{fig}</div>' for p in people)

html = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>Science Fair stall</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }
@font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-style: italic; }
@font-face { font-family: "CRSans"; src: url("assets/fonts/Inter.ttf") format("truetype"); font-weight: 100 900; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; background: #0B0A24; overflow: hidden; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: radial-gradient(110% 60% at 50% 45%, #1C1856 0%, #0B0A24 65%); color: #F2F0FF; font-family: "CRSans", sans-serif; }
.abs { position: absolute; }
#kick { left: 0; top: 296px; width: 1080px; text-align: center; font-size: 33px; font-weight: 800; letter-spacing: 0.22em; color: #B9A4FF; }
#stall { left: 0; top: 362px; width: 1080px; display: flex; justify-content: center; align-items: center; gap: 22px; font-size: 54px; font-weight: 700; }
#stall img { width: 92px; height: 92px; border-radius: 50%; background: #fff; padding: 3px; }
#crowd { left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 540px 800px; }
.p { position: absolute; width: 40px; height: 48px; }
.p svg { display: block; fill: #3A3570; transition: none; }
.p .glow { position: absolute; left: -14px; top: -10px; width: 68px; height: 68px; border-radius: 50%; background: radial-gradient(closest-side, var(--c), transparent); opacity: 0; }
#ttl { left: 60px; top: 1100px; width: 960px; text-align: center; font-family: "CRSerif"; font-size: 104px; line-height: 1.0; text-shadow: 0 8px 40px rgba(0,0,0,0.6); }
#ttl em { font-style: italic; color: #B9A4FF; }
#ttl .w { display: inline-block; }
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920" data-fps="30">
  <div id="crowd" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="0">__CROWD__</div>
  <div id="kick" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="1">KERALA STATE SCHOOL SCIENCE FAIR</div>
  <div id="stall" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="2"><img src="assets/cgcc.jpg"><span>VHSE Career Guidance stall</span></div>
  <div id="ttl" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="3"><span class="w" id="w1">Hundreds of students.</span><br><span class="w" id="w2"><em>Found their path.</em></span></div>
</div>
<script>
const P = __P__;
document.querySelectorAll(".p").forEach(p => { const g = document.createElement("div"); g.className = "glow"; p.prepend(g); });
const tl = gsap.timeline({ paused: true });
tl.set("#kick, #stall, #w1, #w2", { opacity: 0 }, 0);
tl.fromTo("#kick", { opacity: 0, letterSpacing: "0.5em" }, { opacity: 1, letterSpacing: "0.22em", duration: 0.6, ease: "expo.out" }, Math.max(0.02, P.vo - 0.05));
tl.fromTo("#stall", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, P.f_stall - 0.1);
const ps = [...document.querySelectorAll(".p")];
// the crowd gathers (grey) from the centre outwards
ps.forEach(p => tl.fromTo(p, { opacity: 0, y: 24, scale: 0.6 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }, 0.1 + (+p.dataset.d) * 1.6));
// "hundreds": each student lights up in their RIASEC colour
ps.forEach(p => {
  const t = P.f_hund - 0.1 + (+p.dataset.k) * 1.5;
  tl.to(p.querySelector("svg"), { fill: getComputedStyle(p).getPropertyValue("--c").trim(), duration: 0.2, ease: "none" }, t);
  tl.fromTo(p.querySelector(".glow"), { opacity: 0 }, { opacity: 0.55, duration: 0.25 }, t);
  tl.fromTo(p, { scale: 1 }, { scale: 1.25, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, t);
});
// "themselves": a wave runs through the crowd
ps.forEach(p => tl.fromTo(p, { y: 0 }, { y: -12, duration: 0.18, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, P.f_self + (+p.style.left.replace("px", "")) / 1080 * 0.7));
tl.fromTo("#crowd", { scale: 1 }, { scale: 1.07, duration: P.end, ease: "none" }, 0);
tl.fromTo("#w1", { opacity: 0, y: 24, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, P.f_hund);
tl.fromTo("#w2", { opacity: 0, scale: 1.12, filter: "blur(12px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, P.f_found - 0.1);
tl.set({}, {}, P.end);
window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;
</script></body></html>"""
html = html.replace("__DUR__", str(DUR)).replace("__P__", json.dumps(P)).replace("__CROWD__", crowd)
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "crossroads-fair", "entry": "index.html", "width": 1080, "height": 1920, "fps": 30, "duration": DUR}))
print("fair", DUR, P, len(people), "students")
