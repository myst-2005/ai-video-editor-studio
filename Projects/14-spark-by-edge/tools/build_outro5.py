"""v5 end card (line 11: "Spark by edge. ഓരോ ക്ലാസും engaging ആക്കാം."), HyperFrames, silent.
usage: python -X utf8 -I tools/build_outro5.py   -> v5/ml/outro/ (render to outro.mp4)
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "v5/ml/timing.json", encoding="utf-8"))
OUT = ROOT / "v5/ml/outro"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "SourceSans3.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
shutil.copy(ROOT / "dl/edge-logo.png", OUT / "assets/edge-logo.png")
DUR = T["len"][10]
O = T["outro"]
t_by = round(T["anchors"]["s_by"] - O, 3)
t_eng = round(T["anchors"]["engaging"] - O, 3)
w = [x for x in T["words"][10]]
t_each = round(T["vo_at"][10] + next((x["s"] for x in w if x["w"].startswith("ഓരോ")), 1.5) - O, 3)

html = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>Spark end card v5</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  @font-face {{ font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }}
  @font-face {{ font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-style: italic; }}
  @font-face {{ font-family: "SparkSans"; src: url("assets/fonts/SourceSans3.ttf") format("truetype"); font-weight: 200 900; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1080px; height: 1920px; background: #102426; overflow: hidden; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #102426; color: #EBF0EC; font-family: "SparkSans", sans-serif; }}
  .abs {{ position: absolute; }}
  #glow {{ left: 40px; top: 300px; width: 1000px; height: 1000px; border-radius: 50%;
          background: radial-gradient(circle, rgba(161,230,205,0.20) 0%, rgba(161,230,205,0.06) 40%, rgba(16,36,38,0) 70%); }}
  #word {{ left: 0; top: 420px; width: 1080px; text-align: center; font-family: "SparkSerif"; font-size: 210px; line-height: 1;
          letter-spacing: 0.01em; text-shadow: 0 0 60px rgba(161,230,205,0.40); }}
  #word span {{ display: inline-block; }}
  #by {{ left: 0; top: 660px; width: 1080px; text-align: center; font-size: 56px; color: #A9BDB7; line-height: 120px; }}
  #by img {{ height: 112px; vertical-align: middle; margin: -14px 0 0 14px; filter: drop-shadow(0 0 30px rgba(120,110,255,0.5)); }}
  #tag {{ left: 60px; top: 880px; width: 960px; text-align: center; font-family: "SparkSerif"; font-size: 118px; line-height: 1.02; }}
  #tag em {{ font-style: italic; color: #A1E6CD; text-shadow: 0 0 40px rgba(161,230,205,0.45); display: inline-block; }}
  #tag .l {{ display: inline-block; }}
  #url {{ left: 200px; top: 1190px; width: 680px; height: 108px; border-radius: 54px; background: #A1E6CD; color: #102426;
         text-align: center; line-height: 108px; font-size: 46px; font-weight: 700; }}
  #sub {{ left: 0; top: 1340px; width: 1080px; text-align: center; font-size: 40px; color: #8FA7A0; font-weight: 600; letter-spacing: 0.02em; }}
  #sub b {{ color: #EBF0EC; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="30">
  <div id="glow" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="0"></div>
  <div id="word" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="1"><span>S.</span><span>P.</span><span>A.</span><span>R.</span><span>K.</span></div>
  <div id="by" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="2">by<img src="assets/edge-logo.png" alt="edge"></div>
  <div id="tag" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="3"><span class="l" id="tag1">Make every class</span><br><em id="tag2">engaging.</em></div>
  <div id="url" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="4">spark.myst.international</div>
  <div id="sub" class="abs clip" data-start="0" data-duration="{DUR}" data-track-index="5"><b>Host</b> a quiz &nbsp;·&nbsp; <b>Join</b> with a PIN</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#glow", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 1.2, ease: "expo.out" }}, 0);
tl.fromTo("#glow", {{ scale: 1 }}, {{ scale: 1.08, duration: {DUR} - 1.2, ease: "sine.inOut" }}, 1.2);
tl.fromTo("#word span", {{ opacity: 0, y: 40, scale: 1.2, filter: "blur(14px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.55, stagger: 0.06, ease: "expo.out" }}, 0.05);
tl.fromTo("#by", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }}, {t_by} - 0.05);
tl.fromTo("#tag1", {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, {t_each} - 0.05);
tl.fromTo("#tag2", {{ opacity: 0, scale: 1.3, filter: "blur(16px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }}, {t_eng} - 0.05);
tl.fromTo("#url", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.8)" }}, {t_eng} + 0.45);
tl.fromTo("#sub", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t_eng} + 0.75);
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>"""
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "spark-outro-v5-ml", "entry": "index.html", "width": 1080, "height": 1920,
                                                  "fps": 30, "duration": DUR}), encoding="utf-8")
print("outro", DUR, "s  by", t_by, "each", t_each, "engaging", t_eng)
