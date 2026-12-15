"""Cut the three voice takes into lines and lay them out as one dialogue track.
Writes assets/audio/vo/<line>.wav, assets/audio/vo_full.wav and data/timing.json."""
import json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
TAKES = ROOT / "assets/vo-takes"
OUT = ROOT / "assets/audio/vo"; OUT.mkdir(parents=True, exist_ok=True)

def words(name):
    d = json.load(open(TAKES / f"{name}.words.json", encoding="utf-8"))
    return [w for s in d["segments"] for w in s["words"] if w["text"].strip()]

src = {"client": ("client_a", words("client_a")),
       "architect": ("architect_a", words("architect_a")),
       "nazil": ("nazil_b", words("nazil_b")),
       "hook": ("hook2_a", words("hook2_a"))}

# (id, speaker, first word index, last word index inclusive, gap before in seconds)
def find(ws, startswith, frm=0):
    for i in range(frm, len(ws)):
        if ws[i]["text"].strip().strip('"').startswith(startswith):
            return i
    raise SystemExit(f"not found: {startswith}")

C, A, N = src["client"][1], src["architect"][1], src["nazil"][1]
c7 = find(C, "അയ്യോ")
a5 = find(A, "ഇത്ര"); a9 = find(A, "bro")
n4 = find(N, "ഞങ്ങള"); n6 = find(N, "പക്ഷേ"); n8 = find(N, "അതും"); n10 = find(N, "Brick")
LINES = [
    ("l0a", "architect", 0,  0,           0.00),   # cold open: the panic, out of context
    ("l00", "hook",      0,  len(src["hook"][1]) - 1, 0.06),
    ("l01", "client",    0,  c7 - 1,      0.62),   # room for the VHS rewind
    ("l02", "architect", 0,  a5 - 1,      0.18),
    ("l03", "nazil",     0,  n4 - 1,      0.30),
    ("l04", "nazil",     n4, n6 - 1,      0.30),
    ("l05", "architect", a5, a9 - 1,      0.15),
    ("l06", "nazil",     n6, n8 - 1,      0.20),
    ("l07", "client",    c7, len(C) - 1,  0.45),   # after VR reveal, beat for the walkthrough
    ("l08", "nazil",     n8, n10 - 1,     0.25),
    ("l09", "architect", a9, len(A) - 1,  0.15),
    ("l10", "nazil",     n10, len(N) - 1, 0.20),
]
PAD_IN, PAD_OUT = 0.06, 0.12
t = 0.06  # the hook line starts almost at once; the title is on screen from frame 0
timeline, segs = [], []
for lid, spk, a, b, gap in LINES:
    take, ws = src[spk]
    s0 = max(0.0, ws[a]["start_time"] - PAD_IN); s1 = ws[b]["end_time"] + PAD_OUT
    dur = s1 - s0
    t += gap
    wav = OUT / f"{lid}.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{dur:.3f}",
                    "-i", str(TAKES / f"{take}.mp3"), "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse",
                    "-ar", "48000", "-ac", "1", str(wav)], check=True)
    wl = [{"w": w["text"].strip(), "t0": round(t + (w["start_time"] - s0), 3),
           "t1": round(t + (w["end_time"] - s0), 3)} for w in ws[a:b + 1]]
    timeline.append({"id": lid, "speaker": "nazil" if spk == "hook" else spk, "start": round(t, 3), "end": round(t + dur, 3), "words": wl})
    segs.append((wav, t))
    t += dur
total = t
# one VO track
inputs, filt = [], []
for i, (wav, st) in enumerate(segs):
    inputs += ["-i", str(wav)]
    filt.append(f"[{i}]adelay={int(st*1000)}|{int(st*1000)}[d{i}]")
filt.append("".join(f"[d{i}]" for i in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0[o]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[o]", "-t", f"{total+0.05:.3f}", "-ar", "48000", str(ROOT / "assets/audio/vo_full.wav")], check=True)
json.dump({"total": round(total, 3), "lines": timeline}, open(ROOT / "data/timing.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
for l in timeline:
    print(l["id"], l["speaker"].ljust(9), f'{l["start"]:6.2f}-{l["end"]:6.2f}', " ".join(w["w"] for w in l["words"])[:70])
print("TOTAL", round(total, 2))
