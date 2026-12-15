"""Script-v2 (teacher hook) timing for the 3D build: speed the mlv2 lines up 1.12x, lay them out tight,
write v4/mlv2/timing.json + vo.wav.  usage: python -X utf8 -I tools/timing_s2.py
Part A (Three.js intro) = beats 1-6, Part B (app ad) = beats 7-9 + the close card, then the outro.
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = "mlv2"
SPEED = 1.12
SRC = ROOT / "vo/v3" / LANG
OUT = ROOT / "v4" / LANG; (OUT / "vo").mkdir(parents=True, exist_ok=True)

LEAD = [0.20, 0.15, 0.15, 0.20, 0.20, 0.25, 0.15, 0.15, 0.15, 0.20]
TAIL = [0.15, 0.20, 0.35, 0.30, 0.25, 0.15, 0.15, 0.20, 0.25, 1.60]
MIN = [2.6, 3.0, 4.0, 4.8, 2.8, 4.2, 5.0, 3.6, 4.0, 6.0]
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
SPLIT = START[6]                                   # part A | part B


def at(beat, pred, frac=0.5, nth=0):
    hits = [w for w in words[beat - 1] if pred(w["w"].strip(" ,.?!\"'").lower())]
    if len(hits) > nth:
        return round(VO_AT[beat - 1] + hits[nth]["s"], 3)
    print("anchor fallback", beat, frac)
    return round(VO_AT[beat - 1] + frac * vo_dur[beat - 1], 3)


A = {"online": at(1, lambda t: t.startswith("online"), 0.25),
     "ask": at(2, lambda t: t.startswith("എല്ലാവർ"), 0.35),
     "yes": at(3, lambda t: t.startswith("yes"), 0.25),
     "rest": at(3, lambda t: t.startswith("ബാക്കി"), 0.42),
     "mute": at(3, lambda t: t.startswith("mute") or t.startswith("മ്യൂ"), 0.8),
     "q1": at(4, lambda t: t.startswith("മനസ്സി"), 0.33),
     "q2": at(4, lambda t: t.startswith("confus"), 0.5),
     "q3": at(4, lambda t: t.startswith("ചോദിക്ക"), 0.8),
     "next": at(5, lambda t: t.startswith("അടുത്ത"), 0.5),
     "spark": at(6, lambda t: t.startswith("spark"), 0.4),
     "edge": at(6, lambda t: t.startswith("edge") or t.startswith("എഡ്ജ"), 0.8)}
# acronym words follow "edge" on a fixed rhythm (the line does not speak them)
for k, n in enumerate(["student", "particip", "and", "real", "know"]):
    A[n] = round(A["edge"] + 0.45 + k * 0.28, 3)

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
print(LANG, "total", TOTAL, "split", SPLIT, "\nlen", LEN, "\nstart", START, "\nanchors", A)
