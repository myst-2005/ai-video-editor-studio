"""Speed the voice lines up a little, lay them out, write build/timing.json + build/vo.wav.
usage: python -X utf8 -I tools/timing.py
Part A (Three.js intro) = lines 1-4, Part B (3D phone ad) = lines 5-7, Part C (end card) = line 8."""
import json, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEED = 1.10
SRC = ROOT / "vo/lines"; OUT = ROOT / "build"; (OUT / "vo").mkdir(parents=True, exist_ok=True)
ORDER = [1, 2, 3, 4, 5, 6, 7, 9, 8]          # file numbers in play order: line09 (Science Fair) sits before the end card
LEAD = [0.10, 0.15, 0.20, 0.25, 0.20, 0.15, 0.15, 0.25, 0.30]
TAIL = [0.25, 0.30, 0.35, 0.40, 0.20, 0.20, 0.30, 0.35, 2.40]
MIN = [3.6, 3.0, 7.0, 7.0, 4.6, 4.0, 6.6, 7.0, 8.8]
N = len(MIN)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())

vo_dur, words = [], []
for pos, i in enumerate(ORDER, 1):
    dst = OUT / "vo" / f"pos{pos:02d}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / f"line{i:02d}.mp3"), "-af", f"atempo={SPEED}", "-ar", "44100", "-ac", "2", str(dst)], check=True)
    vo_dur.append(round(dur(dst), 3))
    ws = [w for w in json.loads((SRC / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if w["type"] == "word"]
    words.append([{"w": w["text"], "s": round(w["start"] / SPEED, 3), "e": round(w["end"] / SPEED, 3)} for w in ws])

LEN = [round(max(MIN[i], LEAD[i] + vo_dur[i] + TAIL[i]), 3) for i in range(N)]
START = [round(sum(LEN[:i]), 3) for i in range(N)]
VO_AT = [round(START[i] + LEAD[i], 3) for i in range(N)]
TOTAL = round(sum(LEN), 3)

def at(line, pred, frac=0.5, nth=0):
    ws = words[line - 1]; hits = [w for w in ws if pred(w["w"].strip(" ,.?").lower())]
    return round(VO_AT[line - 1] + (hits[nth]["s"] if len(hits) > nth else frac * vo_dur[line - 1]), 3)

A = {
  "q": at(1, lambda t: t.startswith("ഓരോ"), 0.5),
  "real": at(3, lambda t: t.startswith("realistic"), 0.25), "inv": at(3, lambda t: t.startswith("investig"), 0.35),
  "art": at(3, lambda t: t.startswith("artistic"), 0.45), "soc": at(3, lambda t: t.startswith("social"), 0.55),
  "ent": at(3, lambda t: t.startswith("enterpris"), 0.65), "con": at(3, lambda t: t.startswith("conventional"), 0.75),
  "six": at(3, lambda t: t.startswith("ആറ്"), 0.85),
  "gov": at(4, lambda t: t.startswith("government"), 0.02), "studio": at(4, lambda t: t.startswith("career"), 0.3),
  "ensk": at(4, lambda t: "school" in t or t.startswith("ens") or t.startswith("nsch"), 0.45),
  "myst": at(4, lambda t: t.startswith("mist") or t.startswith("myst"), 0.6),
  "app": at(4, lambda t: t.startswith("app") or t.startswith("ആപ്പ"), 0.88),
  "tap": at(5, lambda t: t.startswith("tap") or t.startswith("ടാപ്പ"), 0.7),
  "holland": at(6, lambda t: t.startswith("holland"), 0.7),
  "careers": at(7, lambda t: t.startswith("careers"), 0.2), "courses": at(7, lambda t: t.startswith("courses"), 0.35),
  "higher": at(7, lambda t: t.startswith("higher"), 0.5), "pathway": at(7, lambda t: t.startswith("pathway"), 0.85),
  "f_fair": at(8, lambda t: t.startswith("science") or t.startswith("state"), 0.1),
  "f_stall": at(8, lambda t: t.startswith("career"), 0.3), "f_hund": at(8, lambda t: t.startswith("നൂറ"), 0.5),
  "f_self": at(8, lambda t: t.startswith("സ്വയം"), 0.72), "f_found": at(8, lambda t: t.startswith("കണ്ടെത്ത"), 0.88),
  "o_gov": at(9, lambda t: t.startswith("government"), 0.02), "o_collab": at(9, lambda t: t.startswith("collab"), 0.3),
  "o_ensk": at(9, lambda t: "സ്കൂള" in t or "school" in t, 0.45), "o_tech": at(9, lambda t: t.startswith("technology"), 0.55),
  "o_proud": at(9, lambda t: t.startswith("അഭിമാന"), 0.75), "o_myst": at(9, lambda t: t.startswith("mist") or t.startswith("myst"), 0.88),
}
inputs, filt = [], []
for i in range(N):
    inputs += ["-i", str(OUT / "vo" / f"pos{i + 1:02d}.wav")]; ms = int(VO_AT[i] * 1000)
    filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0,apad,atrim=0:{TOTAL}[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]", "-ar", "44100", str(OUT / "vo.wav")], check=True)
json.dump({"speed": SPEED, "total": TOTAL, "splitB": START[4], "splitF": START[7], "splitC": START[8], "start": START, "len": LEN, "vo_at": VO_AT,
           "vo_dur": vo_dur, "anchors": A, "words": words}, open(OUT / "timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", TOTAL, "len", LEN); print(json.dumps(A))
