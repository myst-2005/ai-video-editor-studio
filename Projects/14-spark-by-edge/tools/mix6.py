"""v6 15 s film: voice + two-part music edit + effects on picture events -> v6/mix.wav, then mux.
usage: python -X utf8 -I tools/mix6.py <silent.mp4> <out.mp4>"""
import pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
KIT = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx"; SND = R / "sound"; DK = R.parent.parent / "Motion-Graphics-Kit/sfx"
DUR, SP = 15.0, 1.12
V = R / "vo/v6"; END = R / "vo/v5/ml/line11.mp3"
# (film time, file, cut from, cut to) - cut only in silences, 1.12x like the other Spark reels
VO = [(0.42, V / "line01.mp3", .10, 1.22), (1.50, V / "line01.mp3", 1.42, 2.56), (3.25, V / "line02.mp3", .08, .95), (5.18, V / "line03.mp3", .08, 1.75),
      (6.92, V / "line04.mp3", .10, 2.72), (9.43, V / "line05.mp3", .08, .60), (9.96, V / "line05.mp3", 1.02, 1.62), (10.50, V / "line05.mp3", 2.10, 2.72),
      (12.08, END, .02, 1.36), (13.21, END, 1.60, 3.55)]
FX = [(0.0, KIT / "whoosh.wav", .4), (.02, SND / "v3/thump.mp3", .3), (1.02, KIT / "whoosh.wav", .5), (1.45, SND / "mute.mp3", .3), (2.62, KIT / "click.wav", .3), (2.87, KIT / "click.wav", .3),
      (2.0, KIT / "riser.wav", .5), (3.0, KIT / "boom.wav", .4), (3.0, KIT / "enter.wav", .6), (3.06, KIT / "swish.wav", .3)]
FX += [(3.44 + k * .1, KIT / f"key{k % 3 + 1}.wav", .45 + k * .05) for k in range(6)]                       # PIN digits land
FX += [(3.97, KIT / "whoosh.wav", .75), (4.10, KIT / "boom.wav", .45), (4.34, KIT / "swish.wav", .35)]       # wipe
FX += [(4.62 + i * .08, KIT / "click.wav", .25) for i in range(3)]
FX += [(5.17, SND / "v3/tap.mp3", .6), (5.26, KIT / "pop.wav", .35), (5.56, KIT / "whoosh.wav", .5)]         # tap, card lies down
FX += [(6.05 + i * .085, DK / "tick.wav", .16 + i * .018) for i in range(12)]                                # tiles flip
FX += [(7.02, KIT / "ding.wav", .4), (7.27, KIT / "whoosh.wav", .6)]
FX += [(7.72 + i * .05, KIT / "click.wav", .25) for i in range(7)]                                           # columns stack
FX += [(8.36, SND / "v3/thump.mp3", .5), (8.36, KIT / "pop.wav", .4), (9.06, KIT / "whoosh.wav", .55)]
FX += [(b, KIT / "enter.wav", .5) for b in (9.44, 9.97, 10.51)]
FX += [(9.80, KIT / "swish.wav", .3), (10.08, KIT / "pop.wav", .4), (10.28, KIT / "swish.wav", .3), (10.56, KIT / "pop.wav", .45)]
FX += [(10.96, KIT / "swish.wav", .4), (11.36, DK / "snap.wav", .4), (11.14, KIT / "riser.wav", .5), (12.12, KIT / "boom.wav", .55), (12.5, SND / "spark.mp3", .22),
       (12.84, SND / "v3/shimmer.mp3", .3), (13.16, KIT / "swish.wav", .2), (13.62, KIT / "pop.wav", .35)]
inp, f = [], []
def add(p): inp.extend(["-i", str(p)]); return len(inp) // 2 - 1
F = "aformat=sample_rates=48000:channel_layouts=stereo"
lab = []
for i, (t, p, a, b) in enumerate(VO):
    d = (b - a) / SP; n = add(p)
    f.append(f"[{n}:a]{F},atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={SP},afade=t=in:d=0.015,afade=t=out:st={d - .03:.3f}:d=0.03,adelay={int(t * 1000)}:all=1[v{i}]"); lab.append(f"[v{i}]")
f.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0,highpass=f=80,loudnorm=I=-16:TP=-2:LRA=11,{F},apad,atrim=0:{DUR},asplit[vo][sc]")
# music: drop (17.16 in the track) on the wipe at 4.10; last hit (45.00) on the logo at 12.135; joined on the beat at 11.60
m = add(SND / "v4/music.mp3")
f.append(f"[{m}:a]{F},asplit[ma][mb]")
f.append(f"[ma]atrim=13.06:24.68,asetpts=PTS-STARTPTS,volume='if(lt(t,4.08),3.2,1)':eval=frame,afade=t=in:d=0.2,afade=t=out:st=11.59:d=0.03[m1]")
f.append(f"[mb]atrim=44.465:47.9,asetpts=PTS-STARTPTS,volume=1.25,afade=t=in:d=0.03,adelay=11600:all=1[m2]")
f.append(f"[m1][m2]amix=inputs=2:normalize=0:duration=longest,volume=0.5,apad,atrim=0:{DUR}[mu]")
f.append("[mu]afade=t=out:st=14.4:d=0.6[muf];[muf][sc]sidechaincompress=threshold=0.03:ratio=7:attack=8:release=250[duck]")
fl = []
for i, (t, p, g) in enumerate(FX):
    n = add(p); f.append(f"[{n}:a]{F},volume={g * .8:.3f},adelay={int(t * 1000)}:all=1[s{i}]"); fl.append(f"[s{i}]")
f.append("".join(fl) + f"amix=inputs={len(fl)}:normalize=0,highpass=f=45,apad,atrim=0:{DUR},afade=t=out:st=14.6:d=0.4[fx]")
f.append(f"[vo][duck][fx]amix=inputs=3:normalize=0,apad,atrim=0:{DUR},afade=t=out:st={DUR - .06}:d=0.06[pre]")
pre, wav = R / "v6/pre.wav", R / "v6/mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f), "-map", "[pre]", "-c:a", "pcm_f32le", "-ar", "48000", str(pre)], check=True)
def lufs(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8").stderr.split("Summary:")[1]
    return float(e.split("I:")[1].split()[0]), float(e.split("Peak:")[1].split()[0])
g = -14 - lufs(pre)[0]
for _ in range(3):   # plain gain into a limiter, repeated until the result measures -14 LUFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000", "-c:a", "pcm_s24le", str(wav)], check=True)
    I, pk = lufs(wav); g += -14 - I
print("mix", I, "LUFS, peak", pk, "effects", len(FX))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "256k", "-t", "15", "-movflags", "+faststart", sys.argv[2]], check=True)
print("final", *lufs(sys.argv[2]))
