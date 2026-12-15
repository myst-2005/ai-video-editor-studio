"""v7: split each line into phrases, give every phrase a slot that fits the slowest language -> v7/timing.json + v7/timing.js
so one picture render serves English, Malayalam and Hindi."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; SP = 1.15
# phrase -> (line, {lang: (first word index, last word index)}), gap before it
PH = [(1, dict(en=(0, 3), ml=(0, 3), hi=(0, 4)), .25), (1, dict(en=(4, 5), ml=(4, 6), hi=(5, 7)), .12), (1, dict(en=(6, 7), ml=(7, 9), hi=(8, 12)), .14),
      (2, dict(en=(0, 6), ml=(0, -1), hi=(0, 6)), .30), (3, dict(en=(0, 6), ml=(0, 4), hi=(0, 6)), .34), (3, dict(en=(7, 9), ml=(5, 6), hi=(7, 10)), .10),
      (4, dict(en=(0, 4), ml=(0, 3), hi=(0, 5)), .32), (5, dict(en=(0, 3), ml=(0, 2), hi=(0, 4)), .32), (5, dict(en=(4, 11), ml=(3, 7), hi=(5, 11)), .12),
      (6, dict(en=(0, 4), ml=(0, 2), hi=(0, 3)), .32), (6, dict(en=(5, 11), ml=(3, 6), hi=(4, 9)), .14),
      (7, dict(en=(0, 3), ml=(0, 2), hi=(0, 4)), .34), (7, dict(en=(4, 10), ml=(3, 8), hi=(5, 11)), .14), (7, dict(en=(11, 15), ml=(9, 11), hi=(12, 17)), .12),
      (9, dict(en=(0, 1), ml=(0, 2), hi=(0, 3)), .46), (9, dict(en=(2, 3), ml=(3, 4), hi=(4, 6)), .12), (9, dict(en=(4, 6), ml=(5, 7), hi=(7, 9)), .12), (9, dict(en=(7, 10), ml=(8, 10), hi=(10, 15)), .12),   # benefits -> PB
      (8, dict(en=(0, 2), ml=(0, 2), hi=(0, 2)), .52), (8, dict(en=(3, 7), ml=(3, 7), hi=(3, 8)), .12)]
W = {l: {i: [w for w in json.load(open(R / f"vo/v7/{l}/line{i:02d}.json", encoding="utf-8"))["words"] if w["type"] == "word"] for i in range(1, 10)} for l in ("en", "ml", "hi")}
t, starts, clips = 0, [], {l: [] for l in W}
for k, (line, ix, gap) in enumerate(PH):
    t += gap; starts.append(round(t, 3)); m = 0
    for l, (a, b) in ix.items():
        ws = W[l][line]; b = b % len(ws); s, e = ws[a]["start"], ws[b]["end"]
        pre = min(.07, (s - ws[a - 1]["end"]) / 2) if a else min(.07, s); post = min(.14, (ws[b + 1]["start"] - e) / 2) if b + 1 < len(ws) else .14
        clips[l].append(dict(t=round(t - pre / SP, 3), line=line, a=round(s - pre, 3), b=round(e + post, 3), dur=round((e - s) / SP, 3), text=" ".join(w["text"] for w in ws[a:b + 1]))); m = max(m, (e - s) / SP)
    t += m
total = round(t + .75, 2)
(R / "v7").mkdir(exist_ok=True)
PB = [s for s, p in zip(starts, PH) if p[0] == 9]; starts = [s for s, p in zip(starts, PH) if p[0] != 9]
json.dump(dict(P=starts, PB=PB, total=total, speed=SP, clips=clips), open(R / "v7/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
(R / "v7/timing.js").write_text(f"window.PH={json.dumps(starts)};window.PB={json.dumps(PB)};window.TOTAL={total};", encoding="utf-8")
for k, s in enumerate(sorted(starts + PB)): print(f"P{k:<2} {s:6.2f} ", " | ".join(f"{c[k]['dur']:.2f} {c[k]['text']}" for c in clips.values()))
print("total", total)
