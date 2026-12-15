"""v5 timing: Namitha v5 lines at 1.12x, laid out tight -> v5/ml/timing.json + vo.wav.
usage: python -X utf8 -I tools/v5_timing.py
Part A (Three.js intro) = lines 1-7, Part B (app ad) = lines 8-10, end card = line 11.
"""
import json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = "ml"
SPEED = 1.12
SRC = ROOT / "vo/v5" / LANG
OUT = ROOT / "v5" / LANG; (OUT / "vo").mkdir(parents=True, exist_ok=True)

LEAD = [0.25, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.20]
TAIL = [0.15, 0.20, 0.30, 0.35, 0.30, 0.45, 0.15, 0.20, 0.20, 0.25, 1.90]
MIN = [2.6, 4.0, 3.0, 3.6, 4.2, 3.0, 4.1, 6.0, 4.2, 4.4, 5.2]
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
SPLIT = START[7]                                   # intro | ad
OUTRO = START[10]                                  # ad | end card


def at(line, pred, frac=0.5):
    ws = words[line - 1]
    hits = [w for w in ws if pred(w["w"].strip(" ,.?").lower())]
    return round(VO_AT[line - 1] + (hits[0]["s"] if hits else frac * vo_dur[line - 1]), 3)


A = {"engage": at(2, lambda t: t.startswith("engage"), 0.6),
     "everyone": at(3, lambda t: t.startswith("എല്ലാവർ"), 0.35),
     "yes": at(4, lambda t: t == "yes", 0.35),
     "rest": at(4, lambda t: t.startswith("ബാക്കി"), 0.55),
     "mute": at(4, lambda t: t.startswith("mute"), 0.88),
     "q1": at(5, lambda t: t.startswith("മനസ്സിലായോ"), 0.4),
     "q2": at(5, lambda t: t.startswith("confused"), 0.6),
     "q3": at(5, lambda t: t.startswith("ചോദിക്കാൻ"), 0.85),
     "next": at(6, lambda t: t.startswith("അടുത്ത"), 0.6),
     "spark": at(7, lambda t: t.startswith("spark"), 0.35),
     "by": at(7, lambda t: t == "by", 0.6),
     "edge": at(7, lambda t: t.startswith("edge"), 0.8),
     "pin": at(8, lambda t: t.startswith("പിൻ") or t == "pin", 0.42),
     "students": at(8, lambda t: t.startswith("students"), 0.6),
     "account": at(8, lambda t: t.startswith("account"), 0.85),
     "fresh": at(10, lambda t: t.startswith("topic"), 0.6),
     "engaging": at(11, lambda t: t.startswith("engaging"), 0.75),
     "s_by": at(11, lambda t: t == "by", 0.2)}

inputs, filt = [], []
for i in range(N):
    inputs += ["-i", str(OUT / "vo" / f"line{i + 1:02d}.wav")]
    ms = int(VO_AT[i] * 1000)
    filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0,apad,atrim=0:{TOTAL}[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]", "-ar", "44100",
                str(OUT / "vo.wav")], check=True)

json.dump({"lang": LANG, "speed": SPEED, "total": TOTAL, "split": SPLIT, "outro": OUTRO, "start": START, "len": LEN,
           "vo_at": VO_AT, "vo_dur": vo_dur, "anchors": A, "words": words},
          open(OUT / "timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", TOTAL, "split", SPLIT, "outro", OUTRO, "\nlen", LEN, "\nanchors", A)
