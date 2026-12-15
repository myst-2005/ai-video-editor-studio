"""Script v2 (teacher hook), Part B (beats 7-10): the 3D-iPhone app ad, as a launch-video project.
usage: python -X utf8 -I tools/build_ad_s2.py   -> v4/mlv2/ad/ (plan.json, timeline.json, assets/app.mp4)
then:  node <skill>/engine/render.mjs v4/<lang>/ad --no-audio ; python <skill>/audio.py mix v4/<lang>/ad --no-music
"""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = "mlv2"
T = json.load(open(ROOT / "v4" / LANG / "timing.json", encoding="utf-8"))
OUT = ROOT / "v4" / LANG / "ad"; (OUT / "assets").mkdir(parents=True, exist_ok=True)
shutil.copy(ROOT / "app/app_kf.mp4", OUT / "assets/app.mp4")
L = T["len"]

# recording segments (app/segments.json): host 0-3 | join 3-5.4 | quiz 5.4-8.2 | live 8.2-11.2 | reveal 11.2-14.5
def phone(bg, cam, a, b, d, **kw):
    sp = round(min(1.9, max(0.6, (b - a) / d)), 3)
    return dict({"type": "phone", "bg": bg, "src": "assets/app.mp4", "in": a, "speed": sp, "cam": cam, "dur": round(d, 3)}, **kw)

def card(text, d, bg="dark", **kw):
    return dict({"type": "text", "bg": bg, "text": text, "weight": 400, "dur": round(d, 3)}, **kw)

S = []
# 7  "A quick live quiz mid-class. Just share the PIN. Students answer from their phones, no account needed."
S += [card("One quick|*live quiz.*", 1.0), phone("accent", "rise", 0.2, 2.9, 2.1, status="dark"),
      phone("dark", "hero", 3.2, 8.1, L[6] - 1.0 - 2.1 - 1.0, flip=True, status="dark"), card("No account|*needed.*", 1.0)]
# 8  "After every question, you see right away how the class answered."
S += [phone("light", "hero", 8.25, 11.0, L[7] - 1.0, status="dark"), card("32 OF 32.", 1.0, bg="accent", size=170, color="#102426")]
# 9  "Eleven made the same mistake? Explain it while the topic is still fresh."
S += [card("11 got it|*wrong?*", 1.0), phone("dark", "flyover", 11.25, 14.3, L[8] - 1.0 - 1.1, status="dark"),
      card("Explain it|*right now.*", 1.1)]
# 10 close (then the edge-logo end card, tools/build_outro.py)
S += [card("Every student.|*A way to answer.*", 1.7)]

plan = {"name": f"spark-ad-{LANG}", "format": "9:16", "style": "app-ad", "look": "clean",
        "brand": {"name": "S.P.A.R.K."},
        "theme": {"accent": "#A1E6CD", "dark": "#102426", "light": "#EBF0EC", "ink": "#102426", "paper": "#EBF0EC",
                  "font": "Instrument Serif", "track": "-0.01em", "weight": 400, "pillRadius": "0.3em"},
        "music": False, "mix": {"sfx": 0.6}, "scenes": S}
json.dump(plan, open(OUT / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

t, scenes = 0.0, []
for sc in S:
    scenes.append({"start": round(t, 3), "end": round(t + sc["dur"], 3), "vo_start": round(t, 3), "vo_end": round(t, 3), "words": []})
    t += sc["dur"]
json.dump({"duration": round(t, 3), "vo": "vo/none.wav", "scenes": scenes}, open(OUT / "timeline.json", "w"), indent=1)
print(LANG, "ad", round(t, 3), "s, expected", round(T["total"] - T["split"] - (L[-1] - 1.7), 3))
