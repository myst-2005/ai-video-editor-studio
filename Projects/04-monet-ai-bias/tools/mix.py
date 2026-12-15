"""Mix VO + music + effects for the Monet reel -> assets/audio/soundtrack.wav (-14 LUFS, -1 dBTP)."""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FILM, O, SR = 57.6, 0.1, 48000
VO = "assets/vo-takes/take_a.mp3"

# VO-time cue points (from the pause map) + film offset
T = dict(s2=3.17, ai=6.05, colours=10.51, brush=11.4, comp=13.0, s5=14.91, notai=18.95, monet=20.8,
         s8=23.3, s9=26.0, s10=27.55, s11=33.29, s12=35.14, s12e=40.7, obj=42.3, origin=45.3,
         s14=47.45, s15=51.02, follow=55.7)
T = {k: v + O for k, v in T.items()}
lens_hits = [T["s12"] + (i + 1) * (T["s12e"] - T["s12"] - 0.2) / 4 - 0.15 for i in range(3)]

# (file, time, peak dBFS)
CUES = [
    ("assets/sfx/whoosh.wav", 0.0, -24), ("assets/sfx/glass.mp3", 0.05, -24),
    ("assets/sfx/tick.wav", 3.2, -22), ("assets/sfx/tick.wav", T["ai"] - 0.35, -22),
    ("assets/sfx/thump.wav", T["ai"] + 0.3, -16),
    ("assets/sfx/tick.wav", 7.9, -23),
    ("assets/sfx/tick.wav", T["colours"], -20), ("assets/sfx/tick.wav", T["brush"], -20), ("assets/sfx/tick.wav", T["comp"], -20),
    ("assets/audio/riser_impact.mp3", T["notai"] - 2.6 + 0.1, -13),
    ("assets/sfx/glass.mp3", T["monet"], -22),
    ("assets/sfx/whoosh.wav", T["s8"], -24), ("assets/sfx/glass.mp3", T["s9"], -24),
    ("assets/sfx/paper.mp3", T["s10"] + 0.2, -22),
    ("assets/sfx/glass.mp3", T["s11"], -24),
    *[("assets/sfx/tick.wav", h, -22) for h in lens_hits],
    ("assets/sfx/whoosh.wav", T["obj"], -27), ("assets/sfx/whoosh.wav", T["origin"], -27),
    ("assets/sfx/glass.mp3", T["s14"], -25), ("assets/sfx/whoosh.wav", T["s14"] + 0.2, -26),
    ("assets/sfx/glass.mp3", T["s15"], -23), ("assets/sfx/tick.wav", T["follow"] - 0.1, -21),
    ("assets/sfx/whoosh.wav", 0.75, -26), ("assets/sfx/whoosh.wav", 1.85, -26),
    ("assets/sfx/whoosh.wav", T["s14"] + 1.0, -27), ("assets/sfx/whoosh.wav", T["s15"] - 0.4, -27),
]
# music offset in dB relative to "18 dB under the VO"
MUSIC = [(0, 0), (T["s5"], -2), (T["notai"] - 0.3, -3), (T["notai"] + 0.4, 3), (T["s8"], 1), (T["s15"], 2), (FILM - 2.2, 3)]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-2500:]); sys.exit(1)
    return r


def lufs(p):
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"]).stderr)[-1])


def peak(p):
    m = re.findall(r"Peak level dB:\s+(-?[\d.]+)", run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "astats=measure_overall=Peak_level:measure_perchannel=0", "-f", "null", "-"]).stderr)
    return float(m[-1]) if m else -20.0


vo_i = lufs(VO)
run(["ffmpeg", "-v", "error", "-y", "-i", "assets/audio/bed_calm.wav", "-t", str(FILM), "-ar", str(SR), "data/_bed.wav"])
bed_i = lufs("data/_bed.wav")
base = (vo_i - 18) - bed_i
pts = [(t, 10 ** ((base + o) / 20)) for t, o in MUSIC]
expr = f"{pts[-1][1]:.5f}"
for (t0, g0), (t1, g1) in reversed(list(zip(pts[:-1], pts[1:]))):
    expr = f"if(lt(t,{t1:.3f}),{g0:.5f}+({g1:.5f}-{g0:.5f})*(t-{t0:.3f})/{max(t1-t0,0.001):.3f},{expr})"

inputs = ["-i", VO, "-i", "data/_bed.wav"]
fc = [f"[0:a]aresample={SR},aformat=channel_layouts=stereo,adelay={int(O*1000)}|{int(O*1000)},apad=whole_dur={FILM}[vo]",
      f"[1:a]aformat=channel_layouts=stereo,afade=t=in:d=1.0,afade=t=out:st={FILM-2.2}:d=2.2,volume='{expr}':eval=frame[mus]"]
mix = ["[vo]", "[mus]"]
pk_cache = {}
for k, (f, t, pk) in enumerate(CUES):
    inputs += ["-i", f]
    if f not in pk_cache:
        pk_cache[f] = peak(f)
    g = pk - pk_cache[f]
    fc.append(f"[{k+2}:a]aresample={SR},aformat=channel_layouts=stereo,volume={g:.2f}dB,adelay={int(max(0,t)*1000)}|{int(max(0,t)*1000)}[x{k}]")
    mix.append(f"[x{k}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{FILM}[pre]")
run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[pre]", "-ac", "2", "-ar", str(SR), "data/_pre.wav"])
r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", "data/_pre.wav", "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"])
m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
run(["ffmpeg", "-v", "error", "-y", "-i", "data/_pre.wav", "-af", ln + f",aresample={SR}", "-ac", "2", "-t", str(FILM), "assets/audio/soundtrack.wav"])
for p in ("data/_bed.wav", "data/_pre.wav"):
    os.remove(p)
print(f"VO {vo_i:.1f} LUFS, music base {base:.1f} dB, {len(CUES)} cues; master -> {lufs('assets/audio/soundtrack.wav'):.1f} LUFS")
