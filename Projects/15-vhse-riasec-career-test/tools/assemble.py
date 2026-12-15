"""Final reel: 3D intro + 3D phone ad + end card, Nazil VO, music (lift on the first phone shot), hand-placed SFX, -14 LUFS.
usage: python -X utf8 -I tools/assemble.py -> export/MYST_VHSE_CareerTest_9x16.mp4"""
import json, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
B = ROOT / "build"; SF = ROOT / "sound/sfx"
T = json.load(open(B / "timing.json", encoding="utf-8"))
AD = json.load(open(B / "ad/timeline.json")); PLAN = json.load(open(B / "ad/plan.json", encoding="utf-8"))
REC = json.load(open(ROOT / "rec/segments.json"))
OUT = ROOT / "export"; OUT.mkdir(exist_ok=True)
A, S, V = T["anchors"], T["start"], T["vo_at"]
TOTAL, SB, SF0, SC = T["total"], T["splitB"], T["splitF"], T["splitC"]
MUSIC_LIFT = T["splitB"]                 # tools/music.py makes its first section exactly this long
sfx = []
def add(t, f, g): sfx.append((round(max(0.0, t), 3), SF / f, g))
# ---- intro
add(0.0, "whoosh.wav", 0.40)                                    # snap zoom on the hook
for k in range(0, 12, 2): add(0.32 + k * 0.12, "tick.mp3", 0.16)  # signposts pop up
add(A["q"] - 0.05, "pop.wav", 0.30)
add(S[1] - 0.1, "swish.wav", 0.30)                               # camera rises over the junction
add(V[1] + 0.05, "shimmer.mp3", 0.35)                            # junction lights up
for k in ["real", "inv", "art", "soc", "ent", "con"]:
    add(A[k] - 0.02, "thump.wav", 0.42); add(A[k], "tick.mp3", 0.18)
add(A["six"], "whoosh.wav", 0.35); add(A["six"] + 0.05, "pop.wav", 0.25)
add(S[3] - 0.1, "swish.wav", 0.28)
add(A["gov"], "chime.mp3", 0.30); add(A["studio"], "tick.mp3", 0.22)
add(A["ensk"], "pop.wav", 0.30); add(A["myst"], "pop.wav", 0.32); add(A["myst"] + 0.05, "shimmer.mp3", 0.28)
add(A["app"] - 0.5, "whoosh.wav", 0.32)                          # tiles fold into the phone
add(SB - 1.5, "riser.wav", 0.40); add(SB, "boom.wav", 0.50)
# ---- phone ad
for sc, tl in zip(PLAN["scenes"], AD["scenes"]):
    t = SB + tl["start"]
    if sc["type"] == "phone":
        add(t, "swish.wav", 0.30)
        a, b = sc["in"], sc["in"] + sc["dur"] * sc["speed"]
        for p in REC["taps"]:
            if a <= p["t"] < b: add(t + (p["t"] - a) / sc["speed"], "tap.mp3", 0.40)
        if a <= 8.2 < b: add(t + (8.2 - a) / sc["speed"], "ding.wav", 0.30)   # result appears
    else:
        add(t, "whoosh.wav", 0.26)
# ---- Science Fair beat
add(SF0, "whoosh.wav", 0.28); add(V[7], "tick.mp3", 0.22); add(A["f_stall"] - 0.1, "pop.wav", 0.28)
for k in range(10): add(SF0 + 0.12 + k * 0.17, "tick.mp3", 0.10)                 # the crowd gathers
add(A["f_hund"] - 0.1, "shimmer.mp3", 0.38)
for k in range(8): add(A["f_hund"] + k * 0.19, "pop.wav", 0.12)                   # students light up
add(A["f_self"], "swish.wav", 0.22); add(A["f_found"] - 0.1, "chime.mp3", 0.32)
# ---- end card (times inside build_outro are relative to SC)
O = {k: A[k] for k in ["o_gov", "o_collab", "o_ensk", "o_myst"]}
add(SC, "whoosh.wav", 0.28); add(O["o_gov"], "chime.mp3", 0.28); add(O["o_collab"], "tick.mp3", 0.22)
add(O["o_ensk"], "pop.wav", 0.30); add(O["o_myst"] - 0.05, "shimmer.mp3", 0.40); add(O["o_myst"] + 0.4, "ding.wav", 0.30)
add(O["o_myst"] + 0.5, "pop.wav", 0.25)
# ---- graph
music_at = SB - MUSIC_LIFT
inputs = ["-i", str(B / "intro/intro.mp4"), "-i", str(B / "ad/out/crossroads-ad.mp4"), "-i", str(B / "fair/fair.mp4"), "-i", str(B / "outro/outro.mp4"),
          "-i", str(B / "vo.wav"), "-i", str(ROOT / "sound/music.mp3")]
f = ["[0:v]setsar=1,fps=30,format=yuv420p[v0]", "[1:v]setsar=1,fps=30,format=yuv420p[v1]", "[2:v]setsar=1,fps=30,format=yuv420p[v2]",
     "[3:v]setsar=1,fps=30,format=yuv420p[v3]", "[v0][v1][v2][v3]concat=n=4:v=1:a=0[v]"]
mtrim = f"atrim=start={-music_at:.3f}," if music_at < 0 else ""
mdel = int(max(0, music_at) * 1000)
f.append(f"[5:a]{mtrim}asetpts=PTS-STARTPTS,adelay={mdel}|{mdel},volume=0.5,afade=t=out:st={TOTAL - 1.8:.3f}:d=1.8,apad,atrim=0:{TOTAL}[mus]")
f.append("[4:a]asplit=2[vo][vosc]")
f.append("[mus][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[duck]")
labels = []
for i, (t, path, g) in enumerate(sfx):
    inputs += ["-i", str(path)]; ms = int(t * 1000)
    f.append(f"[{6 + i}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}]"); labels.append(f"[s{i}]")
f.append("[vo][duck]" + "".join(labels) + f"amix=inputs={2 + len(labels)}:normalize=0,atrim=0:{TOTAL},"
         "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.85:level=false,aresample=48000[a]")
dst = OUT / "MYST_VHSE_CareerTest_9x16.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(TOTAL), str(dst)], check=True)
print("->", dst, "music_at", round(music_at, 3), "sfx", len(sfx))
