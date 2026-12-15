"""v4 final assembly: Three.js intro + 3D app ad, voice, music (drop on the spark) and hand-placed SFX.
usage: python -X utf8 -I tools/assemble4.py ml|en|hi   -> export/v4/spark_v4_<lang>.mp4
needs: v4/<lang>/intro/intro.mp4, v4/<lang>/ad/out/spark-ad-<lang>.mp4, v4/<lang>/vo.wav, sound/v4/music.mp3
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = sys.argv[1]
V4 = ROOT / "v4" / LANG
T = json.load(open(V4 / "timing.json", encoding="utf-8"))
AD = json.load(open(V4 / "ad/timeline.json", encoding="utf-8"))
PLAN = json.load(open(V4 / "ad/plan.json", encoding="utf-8"))
KIT = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx"
OUT = ROOT / "export/v4"; OUT.mkdir(parents=True, exist_ok=True)

MUSIC_DROP = 17.15            # impact in sound/v4/music.mp3
A, S, V = T["anchors"], T["start"], T["vo_at"]
TOTAL, SPLIT = T["total"], T["split"]

sfx = []                      # (time, file, gain)
def add(t, f, g): sfx.append((round(max(0.0, t), 3), f, g))

# ---- intro (beats 1-5)
add(0.0, KIT / "whoosh.wav", 0.45)                                   # wall flies in
for i in range(5):
    add(A["camera"] + i * 0.09, KIT / "click.wav", 0.22)             # tiles flip dark
add(A["camera"], ROOT / "sound/v3/off.mp3", 0.5)
add(A["mic"], ROOT / "sound/mute.mp3", 0.45)                         # mics go red
add(A["boxes"], KIT / "pop.wav", 0.4)                                # "32 students. 0 faces."
add(V[2], KIT / "swish.wav", 0.35)                                   # "Anyone?"
add(V[2] + 1.0, KIT / "pop.wav", 0.32)                               # "0 replies"
add(S[3], KIT / "whoosh.wav", 0.28)                                  # tiles drift apart
add(A["spark"] - 1.6, KIT / "riser.wav", 0.45)                       # build into the reveal
add(A["spark"], KIT / "boom.wav", 0.6)
add(A["spark"], ROOT / "sound/spark.mp3", 0.45)
add(V[4] + 0.05, ROOT / "sound/v3/shimmer.mp3", 0.35)                 # edge logo "introduces"
add(V[0] + 0.1, ROOT / "sound/v3/tick.mp3", 0.25)                     # hook words
add(S[1], KIT / "swish.wav", 0.25)                                    # camera pushes in
for k in range(3):
    add(V[3] + 0.05 + k * 0.14, ROOT / "sound/v3/tick.mp3", 0.2)       # "Here. But not here."
for k in ["student", "particip", "and", "real", "know"]:
    add(A[k], KIT / "click.wav", 0.16)

# ---- app ad (beats 6-10), offset by the split
# events in app/app_kf.mp4 (tools/build_app.py timeline), recording seconds
APP_SFX = [(3.5 + k * 0.2, KIT / f"key{k % 3 + 1}.wav", 0.3) for k in range(6)]          # PIN typed
APP_SFX += [(4.85, KIT / "click.wav", 0.35), (6.83, ROOT / "sound/v3/tap.mp3", 0.45), (7.2, KIT / "pop.wav", 0.25)]
APP_SFX += [(8.45 + k * 0.25, ROOT / "sound/v3/tick.mp3", 0.12 + k * 0.012) for k in range(8)]   # answers fill in
APP_SFX += [(10.6, KIT / "pop.wav", 0.28), (11.4, KIT / "whoosh.wav", 0.25), (12.9, KIT / "pop.wav", 0.3)]
APP_SFX += [(14.5 + k * 0.05, ROOT / "sound/v3/tick.mp3", 0.12) for k in range(0, 6, 2)]       # leaderboard rows
APP_SFX += [(15.4, KIT / "pop.wav", 0.32), (16.1, KIT / "whoosh.wav", 0.3), (16.85, KIT / "ding.wav", 0.35)]
for sc, tl in zip(PLAN["scenes"], AD["scenes"]):
    t = SPLIT + tl["start"]
    if sc["type"] == "phone":
        add(t, KIT / "swish.wav", 0.32)
        a, b = sc["in"], sc["in"] + sc["dur"] * sc["speed"]
        for rt, path, g in APP_SFX:                                  # what happens inside the recording
            if a <= rt < b:
                add(t + (rt - a) / sc["speed"], path, g)
    elif sc["text"] == "32 OF 32.":
        add(t, KIT / "boom.wav", 0.4); add(t, KIT / "pop.wav", 0.3)
    else:
        add(t, KIT / "whoosh.wav", 0.3)

# ---- end card (tools/build_outro.py)
OUTRO = TOTAL - (T["len"][-1] - 1.7)
add(OUTRO, KIT / "whoosh.wav", 0.3); add(OUTRO + 0.05, ROOT / "sound/v3/shimmer.mp3", 0.4)
add(OUTRO + 0.6, KIT / "ding.wav", 0.35); add(OUTRO + 1.4, KIT / "pop.wav", 0.3)

# ---- ffmpeg graph
music_at = A["spark"] - MUSIC_DROP                                   # where the track starts in the reel
inputs = ["-i", str(V4 / "intro/intro.mp4"), "-i", str(V4 / f"ad/out/spark-ad-{LANG}.mp4"),
          "-i", str(V4 / "vo.wav"), "-i", str(ROOT / "sound/v4/music.mp3"), "-i", str(V4 / "outro/outro.mp4")]
f = ["[0:v]setsar=1,format=yuv420p[v0]", "[1:v]setsar=1,format=yuv420p[v1]", "[4:v]setsar=1,format=yuv420p[v2]",
     "[v0][v1][v2]concat=n=3:v=1:a=0[v]"]
mtrim = f"atrim=start={-music_at:.3f}," if music_at < 0 else ""
mdel = int(max(0, music_at) * 1000)
f.append(f"[3:a]{mtrim}asetpts=PTS-STARTPTS,volume='if(lt(t,{MUSIC_DROP - 0.05 - max(0, -music_at):.3f}),2.5,1)':eval=frame,"
         f"adelay={mdel}|{mdel},volume=0.55,"
         f"afade=t=out:st={TOTAL - 2.2:.3f}:d=2.2,apad,atrim=0:{TOTAL}[mus]")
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
dst = OUT / f"spark_v4_{LANG}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(TOTAL), str(dst)],
               check=True)
print(LANG, "->", dst, "music_at", round(music_at, 3), "sfx", len(sfx))
