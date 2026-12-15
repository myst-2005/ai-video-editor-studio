"""Voice (cut only in its silences) + ducked music + effects on picture events, -14 LUFS two-pass -> sound/master.wav"""
import json, pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parent.parent; D = 27.0; SF = R / "sound/sfx"
VO = [(0.25, 1, 0, 9), (4.35, 2, 0, 9), (6.1, 3, 0, .84), (7.75, 3, .85, 1.42), (9.0, 3, 1.45, 2.42), (10.55, 3, 2.43, 9), (12.7, 4, 0, 9), (15.0, 5, 0, 9), (20.6, 6, 0, 9)]
S = []; add = lambda t, f, g: S.append((max(0, t), f, g))
add(0, "whoosh.wav", .22); add(.3, "pop.wav", .18); add(4.3, "swish.wav", .26); add(4.45, "riser.wav", .16); add(4.72, "whoosh.wav", .3); add(4.98, "boom.wav", .42); add(5.0, "thump.wav", .4); add(5.05, "pop.wav", .22)
for k in range(4): add(6.12 + k * .11, "tick.mp3", .2)
add(6.55, "ding.wav", .34); add(6.64, "swish.wav", .34); add(6.75, "whoosh.wav", .4); add(7.08, "thump.wav", .34)
for t in (7.65, 9.75, 11.1): add(t, "jump.wav", .34); add(t + .6, "thump.wav", .22)
for t in (8.86, 10.36, 11.71): add(t, "slide.wav", .36)
for t in (8.25, 9.32, 10.78, 11.6): add(t, "lane.wav", .34)
for t in (8.0, 8.62, 9.67, 10.1, 11.12, 11.45): add(t, "pass.wav", .28)
for t in (9.12, 10.62, 11.97): add(t, "tier.wav", .24)
add(11.8, "whoosh.wav", .36); add(12.28, "boom.wav", .42); add(12.3, "win.wav", .3); add(12.34, "shimmer.mp3", .3); add(13.1, "swish.wav", .2)
for k in range(9): add(13.0 + k * .2, "tap.mp3", .1)
add(14.82, "jump.wav", .26); add(14.9, "whoosh.wav", .36); add(15.38, "thump.wav", .2)
for t in (18.45,): add(t, "click.wav", .2)
add(18.12, "pop.wav", .24); add(18.12, "shimmer.mp3", .26); add(19.2, "chime.mp3", .24)
add(20.5, "whoosh.wav", .36); add(20.75, "pop.wav", .2); add(21.2, "thump.wav", .34); add(22.98, "boom.wav", .32); add(23.0, "shimmer.mp3", .28); add(24.02, "pop.wav", .28); add(24.37, "pop.wav", .28)
inp = ["-i", str(R / "sound/music.mp3")]; f = []
for i, (t, l, a, b) in enumerate(VO):
    inp += ["-i", str(R / f"vo/l{l}.mp3")]; ms = int(t * 1000)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(R / f"vo/l{l}.mp3")])); b = min(b, d)
    f.append(f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-.015:.3f}:d=0.015,adelay={ms}|{ms}[v{i}]")
n = len(VO)
f.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,highpass=f=80,apad,atrim=0:{D},asplit=2[vo][sc]")
f.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume='if(between(t,15.7,16.7),0.34,0.6)':eval=frame,apad,atrim=0:{D},afade=t=out:st={D-1.2}:d=1.2[m];[m][sc]sidechaincompress=threshold=0.022:ratio=9:attack=12:release=320[duck]")
for i, (t, p, g) in enumerate(S):
    inp += ["-i", str(SF / p)]; ms = int(t * 1000); f.append(f"[{n+1+i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}]")
f.append("[vo][duck]" + "".join(f"[s{i}]" for i in range(len(S))) + f"amix=inputs={2+len(S)}:normalize=0,highpass=f=30,atrim=0:{D},afade=t=out:st={D-.4}:d=0.4,alimiter=limit=0.8:level=false[a]")
raw = R / "tmp/raw.wav"; (R / "tmp/graph.txt").write_text(";\n".join(f))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-/filter_complex", str(R / "tmp/graph.txt"), "-map", "[a]", "-c:a", "pcm_f32le", str(raw)], check=True)
e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\}", e).group())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", str(R / "sound/master.wav")], check=True)
print("raw", j["input_i"], j["input_tp"], "cues", len(S))
