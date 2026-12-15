"""Part C (line 8): partnership end card, words on the voice. usage: python -X utf8 -I tools/build_outro.py -> build/outro/"""
import json, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "build/timing.json", encoding="utf-8"))
OUT = ROOT / "build/outro"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Inter.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
for f in ["kerala-white.png", "enskool-dark.png", "myst-logo.png", "crossroads-dark.png"]:
    shutil.copy(ROOT / "dl" / f, OUT / "assets" / f)
shutil.copy(ROOT / "app/img/cgcc.jpg", OUT / "assets/cgcc.jpg")
C0 = T["splitC"]; DUR = round(T["total"] - C0, 3); A = T["anchors"]
P = {k: round(A[k] - C0, 3) for k in ["o_gov", "o_collab", "o_ensk", "o_tech", "o_proud", "o_myst"]}
P["vo"] = round(T["vo_at"][8] - C0, 3); P["end"] = DUR
if P["o_tech"] - P["o_ensk"] < 0.45: P["o_tech"] = round(P["o_ensk"] + 0.45, 3)
html = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>Partnership end card</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }
@font-face { font-family: "CRSerif"; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-style: italic; }
@font-face { font-family: "CRSans"; src: url("assets/fonts/Inter.ttf") format("truetype"); font-weight: 100 900; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; background: #0B0A24; overflow: hidden; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: radial-gradient(120% 70% at 50% 40%, #1C1856 0%, #0B0A24 60%); color: #F2F0FF; font-family: "CRSans", sans-serif; }
.abs { position: absolute; }
.row { left: 0; width: 1080px; display: flex; justify-content: center; align-items: center; }
#kick { left: 0; top: 300px; width: 1080px; text-align: center; font-size: 36px; font-weight: 700; letter-spacing: 0.32em; color: #B9A4FF; }
#gov { top: 370px; gap: 54px; }
#gov .em { height: 170px; }
#gov .cg { width: 164px; height: 164px; border-radius: 50%; background: #fff; padding: 5px; box-shadow: 0 0 46px rgba(185,164,255,0.35); }
#gov-t { left: 0; top: 570px; width: 1080px; text-align: center; font-size: 50px; font-weight: 700; }
#gov-t span { color: #B9A4FF; }
#rule { left: 390px; top: 668px; width: 300px; height: 3px; border-radius: 2px; background: linear-gradient(90deg, rgba(185,164,255,0), #B9A4FF, rgba(185,164,255,0)); }
#ens { left: 0; top: 715px; width: 1080px; text-align: center; }
#ens img { height: 112px; }
#pill { left: 50%; top: 1215px; transform: translateX(-50%); padding: 16px 40px; border-radius: 999px; border: 2px solid rgba(185,164,255,0.55); background: rgba(139,108,255,0.16);
        font-size: 34px; font-weight: 700; letter-spacing: 0.22em; color: #E4DCFF; white-space: nowrap; }
#glow { left: 140px; top: 760px; width: 800px; height: 520px; border-radius: 50%; background: radial-gradient(closest-side, rgba(91,216,106,0.22), rgba(139,108,255,0.18) 55%, rgba(139,108,255,0)); }
#edge { left: 0; top: 860px; width: 1080px; text-align: center; }
#edge img { height: 210px; margin-top: 20px; filter: drop-shadow(0 0 36px rgba(91,216,106,0.35)); }
#proud { left: 0; top: 1205px; width: 1080px; text-align: center; font-family: "CRSerif"; font-size: 64px; line-height: 1; }
#proud em { font-style: italic; color: #B9A4FF; }
#cross { left: 0; top: 1360px; width: 1080px; text-align: center; }
#cross img { height: 92px; opacity: 0.9; }
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920" data-fps="30">
  <div id="glow" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="0"></div>
  <div id="kick" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="1">IN COLLABORATION WITH</div>
  <div id="gov" class="abs row clip" data-start="0" data-duration="__DUR__" data-track-index="2"><img class="em" src="assets/kerala-white.png"><img class="cg" src="assets/cgcc.jpg"></div>
  <div id="gov-t" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="3">Government of Kerala <span>·</span> VHSE</div>
  <div id="rule" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="4"></div>
  <div id="ens" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="5"><img src="assets/enskool-dark.png"></div>
  <div id="pill" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="6">TECHNOLOGY PARTNER</div>
  <div id="edge" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="7"><img src="assets/myst-logo.png"></div>
  <div id="cross" class="abs clip" data-start="0" data-duration="__DUR__" data-track-index="9"><img src="assets/crossroads-dark.png"></div>
</div>
<script>
const P = __P__;
const tl = gsap.timeline({ paused: true });
tl.set("#kick, #gov img, #gov-t, #rule, #ens, #pill, #edge, #cross, #glow", { opacity: 0 }, 0);
tl.fromTo("#gov img", { opacity: 0, y: 40, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, stagger: 0.12, ease: "back.out(1.5)" }, Math.max(0.05, P.o_gov - 0.05));
tl.fromTo("#gov-t", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, P.o_gov + 0.3);
tl.fromTo("#kick", { opacity: 0, letterSpacing: "0.6em" }, { opacity: 1, letterSpacing: "0.32em", duration: 0.6, ease: "expo.out" }, P.o_collab - 0.1);
tl.fromTo("#rule", { opacity: 0, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: 0.5, ease: "expo.out" }, P.o_collab + 0.2);
tl.fromTo("#ens", { opacity: 0, y: 30, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, P.o_ensk - 0.05);
tl.fromTo("#pill", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }, P.o_myst + 0.45);
tl.fromTo("#glow", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 1.0, ease: "expo.out" }, P.o_myst - 0.1);
tl.fromTo("#edge", { opacity: 0, scale: 0.7, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.8, ease: "back.out(1.6)" }, P.o_myst - 0.05);
tl.fromTo("#edge", { scale: 1 }, { scale: 1.04, duration: P.end - P.o_myst - 0.8, ease: "sine.inOut", immediateRender: false }, P.o_myst + 0.75);
tl.fromTo("#cross", { opacity: 0 }, { opacity: 0.9, duration: 0.6, ease: "power2.out" }, P.o_myst + 0.9);
tl.set({}, {}, P.end);
window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;
</script></body></html>"""
(OUT / "index.html").write_text(html.replace("__DUR__", str(DUR)).replace("__P__", json.dumps(P)), encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "crossroads-outro", "entry": "index.html", "width": 1080, "height": 1920, "fps": 30, "duration": DUR}))
print("outro", DUR, P)
