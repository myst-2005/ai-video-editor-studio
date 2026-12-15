"""Part B (lines 5-7): the 3D-phone app ad on the real app recording (rec/rec.mp4), as a launch-video project.
usage: python -X utf8 -I tools/build_ad.py -> build/ad/ ; node <launch-video>/engine/render.mjs build/ad --no-audio"""
import json, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "build/timing.json", encoding="utf-8"))
OUT = ROOT / "build/ad"; (OUT / "assets").mkdir(parents=True, exist_ok=True)
shutil.copy(ROOT / "rec/rec.mp4", OUT / "assets/app.mp4")
L = T["len"]
# rec segments: intro 0-2.3 (Start tap 1.95) | quiz 2.3-8.1 | result 8.17, scroll 10.3-16.5
def phone(bg, cam, a, b, d, **kw):
    sp = round(min(1.9, max(0.6, (b - a) / d)), 3)
    return dict({"type": "phone", "bg": bg, "src": "assets/app.mp4", "in": a, "speed": sp, "cam": cam, "dur": round(d, 3)}, **kw)
def card(text, d, bg="dark", **kw):
    return dict({"type": "text", "bg": bg, "text": text, "weight": 400, "dur": round(d, 3)}, **kw)
S = []
S += [card("A few|*questions.*", 0.9), phone("accent", "rise", 1.6, 8.1, L[4] - 0.9)]            # 5 one tap each
S += [phone("light", "hero", 8.1, 10.25, L[5] - 1.5, flip=True), card("Your own|*Holland code.*", 1.5)]   # 6
S += [phone("dark", "flyover", 10.25, 16.45, L[6] - 1.4), card("A clear|*career pathway.*", 1.4)]          # 7
plan = {"name": "crossroads-ad", "format": "9:16", "style": "app-ad", "look": "clean", "brand": {"name": "CrossRoads"},
        "theme": {"accent": "#8B6CFF", "dark": "#0B0A24", "light": "#ECE8FF", "ink": "#0B0A24", "paper": "#F2F0FF",
                  "font": "Instrument Serif", "track": "-0.01em", "weight": 400, "pillRadius": "0.3em"},
        "music": False, "mix": {"sfx": 0.6}, "scenes": S}
json.dump(plan, open(OUT / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t, scenes = 0.0, []
for sc in S:
    scenes.append({"start": round(t, 3), "end": round(t + sc["dur"], 3), "vo_start": round(t, 3), "vo_end": round(t, 3), "words": []}); t += sc["dur"]
json.dump({"duration": round(t, 3), "vo": "vo/none.wav", "scenes": scenes}, open(OUT / "timeline.json", "w"), indent=1)
print("ad", round(t, 3), "s; expected", round(sum(L[4:7]), 3))
