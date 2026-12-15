"""v5 final assembly: Three.js intro + 3D app ad + end card, Namitha voice (1.12x), music (drop on "Spark"), SFX.
usage: python -X utf8 -I tools/assemble5.py [music_drop_seconds]  -> export/v5/spark_v5_ml.mp4
needs: v5/ml/intro/intro.mp4, v5/ml/ad/out/spark-ad-v5-ml.mp4, v5/ml/outro/outro.mp4, v5/ml/vo.wav, sound/v5/music.mp3
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
V5 = ROOT / "v5/ml"
T = json.load(open(V5 / "timing.json", encoding="utf-8"))
AD = json.load(open(V5 / "ad/timeline.json", encoding="utf-8"))
PLAN = json.load(open(V5 / "ad/plan.json", encoding="utf-8"))
KIT = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx"
SND = ROOT / "sound"
OUT = ROOT / "export/v5"; OUT.mkdir(parents=True, exist_ok=True)

MUSIC_DROP = float(sys.argv[1]) if len(sys.argv) > 1 else 27.0     # impact in sound/v5/music.mp3
A, S, V, D = T["anchors"], T["start"], T["vo_at"], T["vo_dur"]
TOTAL, SPLIT, OUTRO = T["total"], T["split"], T["outro"]

sfx = []                      # (time, file, gain)
def add(t, f, g): sfx.append((round(max(0.0, t), 3), f, g))

# ---- intro (lines 1-7)
add(0.0, KIT / "whoosh.wav", 0.45)                                   # wall flies in
add(V[0] + 0.1, SND / "v3/tick.mp3", 0.25)                           # hook words
add(S[1], KIT / "swish.wav", 0.25)                                   # camera pushes in
add(A["engage"], SND / "v3/shimmer.mp3", 0.3)                        # "engages"
add(V[2], KIT / "swish.wav", 0.3)                                    # "Did everyone understand?"
add(A["yes"], KIT / "pop.wav", 0.38); add(A["yes"] + 0.18, SND / "v3/tap.mp3", 0.35)   # two "Yes ma'am" tiles
for i in range(5):
    add(A["rest"] + i * 0.09, KIT / "click.wav", 0.22)               # the other 30 flip dark
add(A["rest"], SND / "v3/off.mp3", 0.5)
add(A["mute"], SND / "mute.mp3", 0.45)                               # mics go red
for k in ["q1", "q2", "q3"]:
    add(A[k], SND / "v3/tick.mp3", 0.25)                             # Understood? / Confused? / Too shy?
add(S[4], KIT / "whoosh.wav", 0.28)                                  # tiles drift apart
add(A["next"] - 0.05, KIT / "whoosh.wav", 0.45)                      # "Next topic ->" pushes the wall away
add(A["spark"] - 1.6, KIT / "riser.wav", 0.45)                       # build into the reveal
add(A["spark"], KIT / "boom.wav", 0.6)
add(A["spark"], SND / "spark.mp3", 0.45)
add(A["edge"], SND / "v3/shimmer.mp3", 0.35)                         # edge logo
for i in range(5):
    add(V[6] + D[6] + 0.05 + i * 0.16, KIT / "click.wav", 0.16)       # acronym words

# ---- app ad (lines 8-10), offset by the split
APP_SFX = [(3.5 + k * 0.2, KIT / f"key{k % 3 + 1}.wav", 0.3) for k in range(6)]          # PIN typed
APP_SFX += [(4.85, KIT / "click.wav", 0.35), (6.83, SND / "v3/tap.mp3", 0.45), (7.2, KIT / "pop.wav", 0.25)]
APP_SFX += [(8.45 + k * 0.25, SND / "v3/tick.mp3", 0.12 + k * 0.012) for k in range(8)]   # answers fill in
APP_SFX += [(10.6, KIT / "pop.wav", 0.28), (11.4, KIT / "whoosh.wav", 0.25), (12.9, KIT / "pop.wav", 0.3)]
for sc, tl in zip(PLAN["scenes"], AD["scenes"]):
    t = SPLIT + tl["start"]
    if sc["type"] == "phone":
        add(t, KIT / "swish.wav", 0.32)
        a, b = sc["in"], sc["in"] + sc["dur"] * sc["speed"]
        for rt, path, g in APP_SFX:
            if a <= rt < b:
                add(t + (rt - a) / sc["speed"], path, g)
    elif sc.get("bg") == "accent":
        add(t, KIT / "boom.wav", 0.3); add(t, KIT / "pop.wav", 0.3)
    else:
        add(t, KIT / "whoosh.wav", 0.3)

# ---- end card (line 11)
add(OUTRO, KIT / "whoosh.wav", 0.3); add(OUTRO + 0.05, SND / "v3/shimmer.mp3", 0.4)
add(A["s_by"], SND / "v3/shimmer.mp3", 0.25)
add(A["engaging"], KIT / "ding.wav", 0.4)
add(A["engaging"] + 0.5, KIT / "pop.wav", 0.3)

# ---- ffmpeg graph
music_at = A["spark"] - MUSIC_DROP
inputs = ["-i", str(V5 / "intro/intro.mp4"), "-i", str(V5 / "ad/out/spark-ad-v5-ml.mp4"),
          "-i", str(V5 / "vo.wav"), "-i", str(SND / "v5/music.mp3"), "-i", str(V5 / "outro/outro.mp4")]
f = ["[0:v]setsar=1,format=yuv420p,fps=30[v0]", "[1:v]setsar=1,format=yuv420p,fps=30[v1]", "[4:v]setsar=1,format=yuv420p,fps=30[v2]",
     "[v0][v1][v2]concat=n=3:v=1:a=0[v]"]
mtrim = f"atrim=start={-music_at:.3f}," if music_at < 0 else ""
mdel = int(max(0, music_at) * 1000)
f.append(f"[3:a]{mtrim}asetpts=PTS-STARTPTS,volume='if(lt(t,{MUSIC_DROP - 0.05 - max(0, -music_at):.3f}),1.8,1)':eval=frame,"
         f"adelay={mdel}|{mdel},volume=0.55,"
         f"afade=t=out:st={TOTAL - 2.0:.3f}:d=2.0,apad,atrim=0:{TOTAL}[mus]")
f.append("[2:a]asplit=2[vo][vosc]")
f.append("[mus][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[duck]")
labels = []
for i, (t, path, g) in enumerate(sfx):
    inputs += ["-i", str(path)]
    ms = int(t * 1000)
    f.append(f"[{5 + i}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}]")
    labels.append(f"[s{i}]")
f.append("[vo][duck]" + "".join(labels) + f"amix=inputs={2 + len(labels)}:normalize=0,atrim=0:{TOTAL},"
         "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.85:level=false,aresample=48000[a]")
dst = OUT / "spark_v5_ml.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(TOTAL), str(dst)],
               check=True)
print("->", dst, "music_at", round(music_at, 3), "sfx", len(sfx))
