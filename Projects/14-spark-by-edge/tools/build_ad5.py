"""v5 Part B (lines 8-10): the 3D-iPhone app ad (launch-video), cut to the v5 Namitha voice.
usage: python -X utf8 -I tools/build_ad5.py   -> v5/ml/ad/ (plan.json, timeline.json, assets/app.mp4)
then:  node ~/.claude/skills/launch-video/engine/render.mjs v5/ml/ad --no-audio
Recording (app/app_kf.mp4): host PIN 0-3 | join + type PIN 3-5.4 | question + tap 5.4-8.2 | live answers 8.2-11.2
                            | bars 11.4, Root highlighted 12.7, "Common mistake · 11" tag 12.9 | leaderboard 14.5-18.5
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "v5/ml/timing.json", encoding="utf-8"))
OUT = ROOT / "v5/ml/ad"; (OUT / "assets").mkdir(parents=True, exist_ok=True)
shutil.copy(ROOT / "app/app_kf.mp4", OUT / "assets/app.mp4")
S, L, A = T["start"], T["len"], T["anchors"]


def rel(key, line):                        # anchor time relative to the start of that line
    return A[key] - S[line - 1]


def phone(bg, cam, a, b, d, **kw):
    sp = round(min(2.0, max(0.6, (b - a) / d)), 3)
    return dict({"type": "phone", "bg": bg, "src": "assets/app.mp4", "in": a, "speed": sp, "cam": cam, "dur": round(d, 3)}, **kw)


def card(text, d, bg="dark", **kw):
    return dict({"type": "text", "bg": bg, "text": text, "weight": 400, "dur": round(d, 3)}, **kw)


sc = []
# 8  "ക്ലാസിനിടയിൽ ഒരു quick live quiz. PIN share ചെയ്യൂ, students ഫോണിൽ answer ചെയ്യും. Account വേണ്ട."
c1 = 1.05
p1 = 2.2                                                 # host PIN screen ("PIN share ചെയ്യൂ")
p2 = rel("account", 8) - 0.05 - c1 - p1                  # join, type PIN, tap A (from "students")
sc += [card("A quick|*live quiz.*", c1),
       phone("accent", "rise", 0.2, 3.0, p1, status="dark"),
       phone("dark", "hero", 3.3, 7.4, p2, flip=True, status="dark"),
       card("No account|*needed.*", L[7] - c1 - p1 - p2)]
# 9  "ഓരോ question കഴിയുമ്പോഴും, class-ന്റെ answers അപ്പോൾ തന്നെ കാണാം."
c9 = 1.0
sc += [phone("light", "hero", 8.3, 12.3, L[8] - c9, status="dark"),
       card("Every answer.|*Live.*", c9, bg="accent", color="#102426")]
# 10 "പതിനൊന്ന് പേർക്ക് ഒരേ തെറ്റ്? Topic fresh ആയിരിക്കെ തന്നെ explain ചെയ്യാം."
p10 = rel("fresh", 10) - 0.1
sc += [phone("dark", "flyover", 12.2, 14.4, p10, status="dark"),
       card("Explain it|*while it's fresh.*", L[9] - p10)]
# 11 = the end card (tools/build_outro5.py)

plan = {"name": "spark-ad-v5-ml", "format": "9:16", "style": "app-ad", "look": "clean",
        "brand": {"name": "S.P.A.R.K."},
        "theme": {"accent": "#A1E6CD", "dark": "#102426", "light": "#EBF0EC", "ink": "#102426", "paper": "#EBF0EC",
                  "font": "Instrument Serif", "track": "-0.01em", "weight": 400, "pillRadius": "0.3em"},
        "music": False, "mix": {"sfx": 0.6}, "scenes": sc}
json.dump(plan, open(OUT / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

t, scenes = 0.0, []
for s in sc:
    scenes.append({"start": round(t, 3), "end": round(t + s["dur"], 3), "vo_start": round(t, 3), "vo_end": round(t, 3), "words": []})
    t += s["dur"]
json.dump({"duration": round(t, 3), "vo": "vo/none.wav", "scenes": scenes}, open(OUT / "timeline.json", "w"), indent=1)
print("ad", round(t, 3), "s, expected", round(T["outro"] - T["split"], 3))
for s in sc:
    print(f"  {s['type']:5s} {s['dur']:5.2f}", s.get("text", ""), s.get("in", ""), s.get("speed", ""))
