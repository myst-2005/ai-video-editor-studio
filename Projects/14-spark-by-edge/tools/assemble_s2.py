"""Script v2 (teacher hook) final assembly: Three.js intro + 3D app ad + end card, voice, music, SFX.
usage: python -X utf8 -I tools/assemble_s2.py   -> export/teacher-v2/spark_teacher_ml.mp4
needs: v4/mlv2/intro/intro.mp4, v4/mlv2/ad/out/spark-ad-mlv2.mp4, v4/mlv2/outro/outro.mp4, v4/mlv2/vo.wav,
       sound/v5/music_mlv2.mp3 (impact at 17.15 s; 3 bars of the build-up are looped so it lands on "Spark")
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = "mlv2"
V4 = ROOT / "v4" / LANG
T = json.load(open(V4 / "timing.json", encoding="utf-8"))
AD = json.load(open(V4 / "ad/timeline.json", encoding="utf-8"))
PLAN = json.load(open(V4 / "ad/plan.json", encoding="utf-8"))
KIT = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx"
OUT = ROOT / "export/teacher-v2"; OUT.mkdir(parents=True, exist_ok=True)

MUSIC_DROP = 17.15            # impact in sound/v5/music_mlv2.mp3
BAR = 60 / 112 * 4             # 112 bpm
A, S, V = T["anchors"], T["start"], T["vo_at"]
TOTAL, SPLIT = T["total"], T["split"]

sfx = []                      # (time, file, gain)
def add(t, f, g): sfx.append((round(max(0.0, t), 3), f, g))

# ---- intro (beats 1-6)
add(0.0, KIT / "whoosh.wav", 0.45)                                   # wall flies in
add(V[0] + 0.1, ROOT / "sound/v3/tick.mp3", 0.25)                     # hook words
add(S[1], KIT / "swish.wav", 0.25)                                    # camera pushes in
add(A["ask"], ROOT / "sound/v3/tick.mp3", 0.25)                       # "Did everyone understand?"
add(A["yes"], ROOT / "sound/v3/tap.mp3", 0.4)                          # two tiles light up
add(A["yes"] + 0.18, KIT / "pop.wav", 0.32)
for i in range(6):
    add(A["rest"] + i * 0.3, KIT / "click.wav", 0.2)                 # the other thirty flip dark
add(A["rest"], ROOT / "sound/v3/off.mp3", 0.45)
add(A["mute"], ROOT / "sound/mute.mp3", 0.5)                         # mics go red
for k in ["q1", "q2", "q3"]:
    add(A[k], ROOT / "sound/v3/tick.mp3", 0.22)                       # Understood? Confused? Too shy?
add(S[3] + 0.3, KIT / "whoosh.wav", 0.22)                             # tiles start to drift
add(A["next"], KIT / "swish.wav", 0.35)                                # "Next topic ->"
add(A["spark"] - 1.6, KIT / "riser.wav", 0.45)                       # build into the reveal
add(A["spark"], KIT / "boom.wav", 0.6)
add(A["spark"], ROOT / "sound/spark.mp3", 0.45)
add(A["edge"], ROOT / "sound/v3/shimmer.mp3", 0.35)                    # "by edge" logo
for k in ["student", "particip", "and", "real", "know"]:
    add(A[k], KIT / "click.wav", 0.16)

# ---- app ad (beats 7-10), offset by the split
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
# music: reel r -> track r - JUMP after the loop point, so the impact lands on "Spark";
# before it the track runs JUMP_BARS*BAR - JUMP ahead (the jump back is whole bars)
JUMP = A["spark"] - MUSIC_DROP
JUMP_BARS = max(1, round(JUMP / BAR + 0.5))
LEAD_IN = round(JUMP_BARS * BAR - JUMP, 3)
LOOP_AT, XF = 12.0, 1.2                                              # reel time of the loop, crossfade
inputs = ["-i", str(V4 / "intro/intro.mp4"), "-i", str(V4 / f"ad/out/spark-ad-{LANG}.mp4"),
          "-i", str(V4 / "vo.wav"), "-i", str(ROOT / "sound/v4/music.mp3"), "-i", str(V4 / "outro/outro.mp4")]
f = ["[0:v]setsar=1,format=yuv420p[v0]", "[1:v]setsar=1,format=yuv420p[v1]", "[4:v]setsar=1,format=yuv420p[v2]",
     "[v0][v1][v2]concat=n=3:v=1:a=0[v]"]
f.append("[3:a]asplit=2[m1][m2]")
f.append(f"[m1]atrim=start={LEAD_IN:.3f}:end={LEAD_IN + LOOP_AT + XF:.3f},asetpts=PTS-STARTPTS[m1t]")
f.append(f"[m2]atrim=start={LOOP_AT - JUMP:.3f},asetpts=PTS-STARTPTS[m2t]")
f.append(f"[m1t][m2t]acrossfade=d={XF}:c1=tri:c2=tri,volume='if(lt(t,{A['spark'] - 0.05:.3f}),2.5,1)':eval=frame,volume=0.55,"
         f"afade=t=in:st=0:d=0.6,afade=t=out:st={TOTAL - 2.2:.3f}:d=2.2,apad,atrim=0:{TOTAL}[mus]")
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
dst = OUT / "spark_teacher_ml.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(TOTAL), str(dst)],
               check=True)
print(LANG, "->", dst, "jump", round(JUMP, 3), "bars", JUMP_BARS, "lead_in", LEAD_IN, "sfx", len(sfx))
