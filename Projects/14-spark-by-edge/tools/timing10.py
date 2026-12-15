"""v8: lay the six lines end to end at 1.1x, squeeze long pauses -> v8/timing.json (every word's film time + voice cut list)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; SP = 1.12; MAXGAP = .26
KEEP = {(1, "Claude."): .46, (6, "Spark"): .52}   # the dramatic beat before "Claude!"
GAPS = [.12, .28, .34, .34, .34, .42]          # silence before each line (film seconds)
t, words, cuts = 0, [], []
for i in range(1, 7):
    ws = [w for w in json.load(open(R / f"vo/v10/line{i:02d}.json", encoding="utf-8"))["words"] if w["type"] == "word"]
    t += GAPS[i - 1]
    # group words into runs separated by long pauses
    runs = [[ws[0]]]
    gaps = [MAXGAP]
    for a, b in zip(ws, ws[1:]):
        if b["start"] - a["end"] > KEEP.get((i, b["text"]), MAXGAP) + .04: runs.append([b]); gaps.append(KEEP.get((i, b["text"]), MAXGAP))
        else: runs[-1].append(b)
    for k, run in enumerate(runs):
        a = max(0, run[0]["start"] - .06); z = run[-1]["end"] + (.14 if k == len(runs) - 1 else .05)
        if k: t += (gaps[k] - .11) / SP
        cuts.append(dict(line=i, a=round(a, 3), b=round(z, 3), t=round(t, 3)))
        for w in run: words.append(dict(line=i, w=w["text"].strip('.,!?:"'), s=round(t + (w["start"] - a) / SP, 3), e=round(t + (w["end"] - a) / SP, 3)))
        t += (z - a) / SP
total = round(t + 2.1, 2)   # hold the end card
json.dump(dict(speed=SP, total=total, words=words, cuts=cuts), open(R / "v10/timing.json", "w", encoding="utf-8"), indent=1)
for w in words: print(f"{w['line']} {w['s']:6.2f}-{w['e']:5.2f} {w['w']}")
print("total", total)
