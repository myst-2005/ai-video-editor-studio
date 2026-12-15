"""v4 (3D) timing: speed the v3 voice lines up, lay them out tight, write v4/<lang>/timing.json + vo.wav.
usage: python -X utf8 -I tools/v4_timing.py ml|en|hi
Part A (Three.js, HyperFrames) = beats 1-5, Part B (launch-video app ad) = beats 6-10.
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = sys.argv[1]
SPEED = 1.12
SRC = ROOT / "vo/v3" / LANG
OUT = ROOT / "v4" / LANG; (OUT / "vo").mkdir(parents=True, exist_ok=True)

LEAD = [0.20, 0.20, 0.15, 0.25, 0.30, 0.15, 0.15, 0.15, 0.15, 0.15, 0.25]
TAIL = [0.15, 0.15, 0.55, 0.40, 0.45, 0.15, 0.15, 0.20, 0.25, 0.25, 2.40]
MIN = [2.6, 3.4, 2.8, 3.0, 4.6, 3.0, 3.2, 3.2, 3.2, 3.8, 4.6]
N = len(MIN)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode())


vo_dur, words = [], []
for i in range(1, N + 1):
    src, dst = SRC / f"line{i:02d}.mp3", OUT / "vo" / f"line{i:02d}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"atempo={SPEED}", "-ar", "44100", "-ac", "2", str(dst)], check=True)
    vo_dur.append(round(dur(dst), 3))
    ws = [w for w in json.loads((SRC / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if w["type"] == "word"]
    words.append([{"w": w["text"], "s": round(w["start"] / SPEED, 3), "e": round(w["end"] / SPEED, 3)} for w in ws])

LEN = [round(max(MIN[i], LEAD[i] + vo_dur[i] + TAIL[i]), 3) for i in range(N)]
START = [round(sum(LEN[:i]), 3) for i in range(N)]
VO_AT = [round(START[i] + LEAD[i], 3) for i in range(N)]
TOTAL = round(sum(LEN), 3)
SPLIT = START[5]                                   # part A | part B


def at(beat, pred, frac=0.5, nth=0, after=False):
    ws = words[beat - 1]
    hits = [w for w in ws if pred(w["w"].strip().lower())]
    if len(hits) > nth:
        w = hits[nth]
        if after:
            k = ws.index(w)
            return round(VO_AT[beat - 1] + (ws[k + 1]["s"] if k + 1 < len(ws) else w["e"]), 3)
        return round(VO_AT[beat - 1] + w["s"], 3)
    return round(VO_AT[beat - 1] + frac * vo_dur[beat - 1], 3)


A = {"camera": at(2, lambda t: t.startswith("camera"), 0.05),
     "mic": at(2, lambda t: t.startswith("mic"), 0.35),
     "boxes": at(2, lambda t: t.startswith("off"), 0.6, nth=1, after=True),
     "spark": at(5, lambda t: t.startswith("spark"), 0.35),
     "student": at(5, lambda t: t.startswith("student"), 0.5),
     "particip": at(5, lambda t: t.startswith("particip"), 0.6),
     "and": at(5, lambda t: t.strip(",.") == "and", 0.7),
     "real": at(5, lambda t: t.startswith("real"), 0.78),
     "know": at(5, lambda t: t.startswith("know"), 0.88)}
for a, b in [("student", "particip"), ("particip", "and"), ("and", "real"), ("real", "know")]:
    if A[b] <= A[a] + 0.15:
        A[b] = round(A[a] + 0.3, 3)

# one voice track for the whole reel
inputs, filt = [], []
for i in range(N):
    inputs += ["-i", str(OUT / "vo" / f"line{i + 1:02d}.wav")]
    ms = int(VO_AT[i] * 1000)
    filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0,apad,atrim=0:{TOTAL}[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]", "-ar", "44100",
                str(OUT / "vo.wav")], check=True)

json.dump({"lang": LANG, "speed": SPEED, "total": TOTAL, "split": SPLIT, "start": START, "len": LEN, "vo_at": VO_AT,
           "vo_dur": vo_dur, "anchors": A, "words": words}, open(OUT / "timing.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(LANG, "total", TOTAL, "split", SPLIT, "len", LEN)
