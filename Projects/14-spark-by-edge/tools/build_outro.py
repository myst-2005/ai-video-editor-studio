"""End card: the edge logo + S.P.A.R.K. + link, HyperFrames, length = last beat minus the 'Real participation' card.
usage: python -X utf8 -I tools/build_outro.py ml|en|hi   -> v4/<lang>/outro/ (render to outro.mp4, silent)
"""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = sys.argv[1]
T = json.load(open(ROOT / "v4" / LANG / "timing.json", encoding="utf-8"))
OUT = ROOT / "v4" / LANG / "outro"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "SourceSans3.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
shutil.copy(ROOT / "dl/edge-logo.png", OUT / "assets/edge-logo.png")
CARD = 1.7                                   # the "Real participation. Every class." card before it (build_ad.py)
DUR = round(T["len"][-1] - CARD, 3)

html = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>Spark end card</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  @font-face {{ font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }}
  @font-face {{ font-family: "SparkSans"; src: url("assets/fonts/SourceSans3.ttf") format("truetype"); font-weight: 200 900; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1080px; height: 1920px; background: #102426; overflow: hidden; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #102426; color: #EBF0EC; font-family: "SparkSans", sans-serif; }}
  .abs {{ position: absolute; }}
  #glow {{ left: 90px; top: 380px; width: 900px; height: 900px; border-radius: 50%;
          background: radial-gradient(circle, rgba(161,230,205,0.20) 0%, rgba(161,230,205,0.06) 40%, rgba(16,36,38,0) 70%); }}
  #logo {{ left: 270px; top: 470px; width: 540px; height: 240px; object-fit: contain; filter: drop-shadow(0 0 40px rgba(120,110,255,0.45)); }}
  #pres {{ left: 0; top: 735px; width: 1080px; text-align: center; font-size: 40px; letter-spacing: 0.32em; color: #A9BDB7; font-weight: 600; }}
  #word {{ left: 0; top: 800px; width: 1080px; text-align: center; font-family: "SparkSerif"; font-size: 210px; line-height: 1;
          letter-spacing: 0.01em; text-shadow: 0 0 60px rgba(161,230,205,0.40); }}
  #word span {{ display: inline-block; }}
  #acr {{ left: 140px; top: 1040px; width: 800px; text-align: center; font-size: 46px; line-height: 1.3; color: #8FA7A0; }}
  #acr b {{ color: #A1E6CD; font-weight: 700; }}
  #url {{ left: 230px; top: 1200px; width: 620px; height: 104px; border-radius: 52px; background: #A1E6CD; color: #102426;
         text-align: center; line-height: 104px; font-size: 44px; font-weight: 700; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="30">
  <div id="glow" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="0"></div>
  <img id="logo" class="abs clip" src="assets/edge-logo.png" data-start="0" data-duration="{DUR}" data-track-index="1">
  <div id="pres" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="2">PRESENTS</div>
  <div id="word" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="3"><span>S.</span><span>P.</span><span>A.</span><span>R.</span><span>K.</span></div>
  <div id="acr" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="4"><b>S</b>tudent <b>P</b>articipation<br><b>A</b>nd <b>R</b>eal-time <b>K</b>nowledge</div>
  <div id="url" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="5">spark.myst.international</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#glow", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 1.2, ease: "expo.out" }}, 0);
tl.fromTo("#glow", {{ scale: 1 }}, {{ scale: 1.08, duration: {DUR} - 1.2, ease: "sine.inOut" }}, 1.2);
tl.fromTo("#logo", {{ opacity: 0, scale: 0.7, y: 30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.8, ease: "back.out(1.6)" }}, 0.05);
tl.fromTo("#logo", {{ scale: 1 }}, {{ scale: 1.04, duration: {DUR} - 0.9, ease: "sine.inOut" }}, 0.85);
tl.fromTo("#pres", {{ opacity: 0, letterSpacing: "0.6em" }}, {{ opacity: 1, letterSpacing: "0.32em", duration: 0.6, ease: "expo.out" }}, 0.45);
tl.fromTo("#word span", {{ opacity: 0, y: 40, scale: 1.2 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, stagger: 0.06, ease: "expo.out" }}, 0.6);
tl.fromTo("#acr", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 1.1);
tl.fromTo("#url", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.8)" }}, 1.4);
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>"""
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": f"spark-outro-{LANG}", "entry": "index.html", "width": 1080, "height": 1920,
                                                  "fps": 30, "duration": DUR}), encoding="utf-8")
print(LANG, "outro", DUR, "s")
