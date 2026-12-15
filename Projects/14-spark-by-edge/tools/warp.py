"""Time-warp map from the Nazil layout (old) to the Namitha layout (new).
Anchors = every spoken word start in both takes (same word count per line), line ends, gaps kept equal."""
import json, pathlib, bisect
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPO = 1.12
OLD_START = [0.4, 5.5, 9.3, 14.7, 17.9, 20.4, 28.0, 32.9, 38.0]
OLD_DUR = [4.8, 3.44, 5.04, 2.4, 1.84, 7.12, 4.4, 4.32, 4.08]
OLD_TOTAL = 44.5


def words(p):
    return [x for x in json.load(open(p, encoding="utf-8"))["words"] if x["type"] == "word"]


def build():
    new_dur = [round(float(json.load(open(ROOT / f"vo/fast/line{i:02d}.dur.json"))) , 3) for i in range(1, 10)]
    new_start, anchors = [], [(0.0, 0.0)]
    t = OLD_START[0]
    for i in range(9):
        new_start.append(round(t, 3))
        ow = words(ROOT / f"vo/nazil/line{i + 1:02d}.json")
        nw = words(ROOT / f"vo/line{i + 1:02d}.json")
        assert len(ow) == len(nw), i
        for a, b in zip(ow, nw):
            anchors.append((OLD_START[i] + a["start"], t + b["start"] / TEMPO))
        anchors.append((OLD_START[i] + ow[-1]["end"], t + nw[-1]["end"] / TEMPO))
        nxt = OLD_START[i + 1] if i < 8 else OLD_TOTAL
        gap = nxt - (OLD_START[i] + ow[-1]["end"])
        t = t + nw[-1]["end"] / TEMPO + gap
        anchors.append((nxt, t))
    anchors.sort()
    return new_start, new_dur, anchors, round(t, 2)


NEW_START, NEW_DUR, ANCH, NEW_TOTAL = build()
_X = [a for a, _ in ANCH]


def W(x):
    j = max(1, min(len(ANCH) - 1, bisect.bisect_left(_X, x)))
    (x0, y0), (x1, y1) = ANCH[j - 1], ANCH[j]
    return y0 if x1 == x0 else y0 + (x - x0) * (y1 - y0) / (x1 - x0)


if __name__ == "__main__":
    print("NEW_START", NEW_START)
    print("NEW_DUR", NEW_DUR)
    print("NEW_TOTAL", NEW_TOTAL)
    for s in [0, 17.9, 18.5, 20.4, 23.15, 25.8, 28.0, 31.0, 32.9, 38.0, 41.4, 44.5]:
        print(s, "->", round(W(s), 2))
