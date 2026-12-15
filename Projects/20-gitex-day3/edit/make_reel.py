"""Instagram snippet (1080x1920): the vlog's trailer (0-22.63 s of base.mp4) as a 9:16 reel + a 3 s end card.
Layout: blurred, darkened fill behind a 1080x1080 square of the shot (cropped on the subject, no upscaling),
hook text above, captions below, all inside Instagram's safe zone (y 200-1640).
-> Export/instagram/GITEX_2026_reel_9x16.mp4"""
import json, os, re, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
P = json.load(open("edit/picks.json", encoding="utf-8"))
TITLE = next(p for p in P if p["caption"].startswith("TITLE"))
T_END = TITLE["rec_in"] + TITLE["dur"]          # trailer ends here (22.63)
CARD = 3.0; TOTAL = T_END + CARD
OUT = "../../Export/instagram/GITEX_2026_reel_9x16.mp4"; os.makedirs(os.path.dirname(OUT), exist_ok=True)

# subject centre (fraction of frame width) for each trailer piece; faces from edit/face_scan.json
CX = {1: .38, 2: .50, 3: .32, 4: .52, 5: .38, 6: .50, 7: .52, 8: .48, 9: .30, 10: .50, 11: .60, 12: .60}
CX.update(json.load(open("edit/reel_cx.json")) if os.path.exists("edit/reel_cx.json") else {})
pieces = [p for p in P if p["rec_in"] < T_END - 0.01]
def xexpr(scale_w, out_w):
    e = None
    for p in reversed(pieces):
        x = min(max(CX[p["n"]] * scale_w - out_w / 2, 0), scale_w - out_w)
        e = f"{x:.0f}" if e is None else f"if(lt(t,{p['rec_in'] + p['dur']:.3f}),{x:.0f},{e})"
    return e

# ---- ASS: hook, captions, end card ----
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
srt = open("edit/captions_en.srt", encoding="utf-8").read().strip().split("\n\n")
caps = []
for blk in srt:
    lines = blk.splitlines(); a, b = re.findall(r"(\d+):(\d+):(\d+),(\d+)", lines[1])
    t0 = int(a[0]) * 3600 + int(a[1]) * 60 + int(a[2]) + int(a[3]) / 1000
    t1 = int(b[0]) * 3600 + int(b[1]) * 60 + int(b[2]) + int(b[3]) / 1000
    if t0 < T_END - 0.3: caps.append((t0, min(t1, T_END), " ".join(lines[2:])))
BLUE = "&H00F98205&"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kick,Segoe UI,40,{BLUE},{BLUE},&H00101010&,&H80000000&,-1,0,0,0,100,100,6,0,1,0,0,8,60,60,0,1
Style: Hook,Segoe UI Black,84,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,5,8,60,60,0,1
Style: Cap,Segoe UI,62,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&HA0000000&,-1,0,0,0,100,100,0,0,1,3,4,8,70,70,0,1
Style: End,Segoe UI Black,96,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,6,5,60,60,0,1
Style: EndS,Segoe UI,48,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,2,0,1,0,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 5,{ts(0)},{ts(T_END)},Kick,,0,0,0,,{{\\pos(540,232)\\fad(0,200)}}GITEX GLOBAL 2026  ·  DUBAI
Dialogue: 5,{ts(0)},{ts(T_END)},Hook,,0,0,0,,{{\\pos(540,290)\\fad(0,200)}}Robots. Air taxis. AI.
"""
for t0, t1, txt in caps:
    ass += f"Dialogue: 4,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{\\pos(540,1530)\\fad(80,80)}}{txt}\n"
ass += (f"Dialogue: 6,{ts(T_END + 0.15)},{ts(TOTAL)},End,,0,0,0,,{{\\pos(540,860)\\fad(250,0)}}Full vlog\\Non {{\\c{BLUE}}}YouTube\n"
        f"Dialogue: 6,{ts(T_END + 0.45)},{ts(TOTAL)},EndS,,0,0,0,,{{\\pos(540,1120)\\fad(250,0)}}link in bio\n")
open("edit/reel.ass", "w", encoding="utf-8").write(ass)

# ---- picture ----
BW = 3413  # base scaled to 1920 tall for the blurred fill
vf = (f"[0:v]trim=0:{T_END:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={CARD},split[a][b];"
      f"[a]scale={BW}:1920,crop=1080:1920:x='{xexpr(BW, 1080)}':y=0,boxblur=30:2,eq=brightness=-0.18:saturation=0.85[bg];"
      f"[b]crop=1080:1080:x='{xexpr(1920, 1080)}':y=0[fg];"
      f"[bg][fg]overlay=0:400[c];"
      f"[c]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.62:t=fill:enable='gte(t,{T_END:.3f})',ass=edit/reel.ass,format=yuv420p[v]")
# ---- sound: same chain as the vlog mix, voice stops at the trailer's end, music/sfx fade over the card ----
af = (f"[1:a]atrim=0:{T_END:.3f},apad,atrim=0:{TOTAL:.3f},highpass=f=80,afftdn=nf=-28,dynaudnorm=f=150:g=15:m=10:p=0.9,"
      "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,asplit=2[vo][vsc];"
      f"[2:a]atrim=0:{TOTAL:.3f},volume=1.4[m];[m][vsc]sidechaincompress=threshold=0.06:ratio=4:attack=25:release=450[md];"
      f"[3:a]atrim=0:{TOTAL:.3f}[s];[vo][md][s]amix=inputs=3:normalize=0:duration=first,afade=t=out:st={TOTAL - 1.4:.2f}:d=1.4[mix]")
ins = ["-i", "edit/base.mp4", "-i", "edit/voice_raw.wav", "-i", "edit/music.wav", "-i", "edit/sfx.wav"]
r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *ins, "-filter_complex", af + ";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)[-1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", vf + ";" + af + f";[mix]{ln}[aout]", "-map", "[v]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-r", "30", "-c:a", "aac", "-b:a", "256k",
                "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", OUT], check=True)
print("wrote", OUT, f"{TOTAL:.2f}s")
