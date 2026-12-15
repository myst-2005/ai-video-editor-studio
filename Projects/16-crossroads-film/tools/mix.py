"""Voice (cut only in its silences) + ducked music + effects on picture events, -14 LUFS two-pass -> sound/master.wav"""
import json, pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parent.parent; D = 27.0; SF = R / "sound/sfx"
VO = [(0.35, 1, 0, 9), (3.25, 2, 0, 9), (6.6, 3, 0, 9), (11.5, 4, 0, 1.05), (13.0, 4, 1.05, 3.0), (15.3, 4, 3.0, 9), (18.1, 5, 0, 9), (22.9, 6, 0, 9)]   # film time, line, from, to
S = []; add = lambda t, f, g: S.append((max(0, t), f, g))
for t, g in ((0, .34), (.55, .2), (1.05, .24), (1.5, .2), (1.9, .18)): add(t, "swish.wav" if t else "whoosh.wav", g)      # signs pass the lens
for k in range(8): add(2.3 + k * .11, "tick.mp3", .16)                                                              # signs spin
add(3.3, "whoosh.wav", .3); add(3.1, "riser.wav", .28)                                                              # signs sink, light builds
for k in range(6): add(4.72 + k * .16, "thump.wav", .34); add(4.75 + k * .16, "tick.mp3", .18)                       # tiles rise
add(5.7, "shimmer.mp3", .28); add(6.2, "swish.wav", .28)
for t in (6.75, 8.63, 9.43): add(t, "pop.wav", .3); add(t - .1, "swish.wav", .2)                                      # logo boards
add(9.5, "shimmer.mp3", .22); add(10.2, "whoosh.wav", .34)
for k in range(6): add(10.6 + k * .035, "click.wav", .2)                                                             # tiles lock on
add(10.68, "boom.wav", .34); add(11.0, "swish.wav", .26)
for t in (11.6, 12.0, 12.38, 12.76): add(t, "tap.mp3", .42)
for t in (11.82, 12.2, 12.56): add(t, "swish.wav", .12)
add(12.98, "ding.wav", .3)
for k in range(3): add(14.1 + k * .13, "pop.wav", .1)                                                               # A S E
add(15.05, "whoosh.wav", .36)
for k in range(5): add(15.5 + k * .2, "thump.wav", .24)                                                             # milestones
add(17.5, "whoosh.wav", .38)
for k in range(9): add(17.8 + k * .09, "tick.mp3", .12)
add(19.35, "chime.mp3", .34); add(19.35, "shimmer.mp3", .34)
for k in range(8): add(19.45 + k * .12, "pop.wav", .12)                                                             # students light up
add(20.75, "swish.wav", .2); add(21.7, "whoosh.wav", .38); add(22.65, "boom.wav", .36)
for t in (23.3, 23.7): add(t, "pop.wav", .22)
add(24.08, "shimmer.mp3", .34); add(24.1, "pop.wav", .22)
inp = ["-i", str(R / "sound/music.mp3")]; f = []
for i, (t, l, a, b) in enumerate(VO):
    inp += ["-i", str(R / f"vo/l{l}.mp3")]; ms = int(t * 1000)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(R / f"vo/l{l}.mp3")])); b = min(b, d)
    f.append(f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-.015:.3f}:d=0.015,adelay={ms}|{ms}[v{i}]")
n = len(VO)
f.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,highpass=f=80,apad,atrim=0:{D},asplit=2[vo][sc]")
f.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume='if(lt(t,15.1),0.68,if(lt(t,15.4),0.68-(t-15.1)*0.53,0.52))':eval=frame,apad,atrim=0:{D},afade=t=out:st={D-1.2}:d=1.2[m];[m][sc]sidechaincompress=threshold=0.035:ratio=6:attack=12:release=320[duck]")
for i, (t, p, g) in enumerate(S):
    inp += ["-i", str(SF / p)]; ms = int(t * 1000); f.append(f"[{n+1+i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}]")
f.append("[vo][duck]" + "".join(f"[s{i}]" for i in range(len(S))) + f"amix=inputs={2+len(S)}:normalize=0,highpass=f=30,atrim=0:{D},afade=t=out:st={D-.4}:d=0.4,alimiter=limit=0.8:level=false[a]")
raw = R / "tmp/raw.wav"; (R / "tmp/graph.txt").write_text(";\n".join(f))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-/filter_complex", str(R / "tmp/graph.txt"), "-map", "[a]", "-c:a", "pcm_f32le", str(raw)], check=True)
e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\}", e).group())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", str(R / "sound/master.wav")], check=True)
print("raw", j["input_i"], j["input_tp"], "cues", len(S))
