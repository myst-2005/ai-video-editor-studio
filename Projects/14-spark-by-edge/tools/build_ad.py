"""Part B (beats 6-10): the 3D-iPhone app ad, as a launch-video project with our own timeline.
usage: python -X utf8 -I tools/build_ad.py ml|en|hi   -> v4/<lang>/ad/ (plan.json, timeline.json, assets/app.mp4)
then:  node <skill>/engine/render.mjs v4/<lang>/ad --no-audio ; python <skill>/audio.py mix v4/<lang>/ad --no-music
"""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = sys.argv[1]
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
# 6  "A quick quiz ... share the PIN"
S += [card("Ask one|quick question.", 1.05), phone("accent", "rise", 0.2, 2.9, L[5] - 1.05, status="dark")]
# 7  "Every student joins from their phone. No account."
S += [card("Every student|*joins.*", 0.95), phone("dark", "hero", 3.2, 7.5, L[6] - 0.95, flip=True, status="dark")]
# 8  "From zero replies to 32 of 32"
S += [phone("light", "hero", 8.25, 10.9, L[7] - 1.0, status="dark"), card("32 OF 32.", 1.0, bg="accent", size=170, color="#102426")]
# 9  "Even the quiet ones answer. You see who needs help."
S += [phone("dark", "flyover", 11.25, 13.9, L[8] - 1.15, status="dark"), card("Even the|*quiet ones.*", 1.15)]
# 10 "With a competitive live leaderboard, make every class fun and interesting."
S += [phone("accent", "hero", 14.5, 18.4, L[9] - 1.0, flip=True, status="dark"), card("Make class|*fun.*", 1.0)]
# 11 close
S += [card("Real participation.|*Every class.*", 1.7)]   # then the edge-logo end card (tools/build_outro.py)
#                                                   sub="by edge — spark.myst.international", subSize="s")]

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
