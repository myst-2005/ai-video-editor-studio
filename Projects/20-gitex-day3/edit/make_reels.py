"""Three 9:16 Instagram trailers for the GITEX Day 3 vlog, video only (no photos), each built to stop the scroll:
hook text on the very first frame, a moving shot under it, a cut every 1-3 s, captions, original beat, CTA card.
Shots come from edit/base.mp4 (already graded / un-mirrored), sound from edit/voice_raw.wav.
  python edit/make_reels.py            -> Export/instagram/GITEX_reel_v1_robots.mp4 (v2_airtaxi, v3_ai)
  python edit/make_reels.py --preview  -> analysis/frames/reels_crops.jpg (crop check, no render)"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
SR, FPS, CTA = 48000, 30, 2.6
OUT = "../../Export/instagram"; TMP = "edit/_reels"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

# (base start, base end, subject centre x 0-1, caption)  — times are vlog (base.mp4) times
V = {
 "v1_rugged": dict(kick="GITEX 2026  ·  DUBAI  ·  DAY 3", hook="100 minutes UNDERWATER.", shots=[
    (189.10, 191.10, .50, "It's been in the water for 100 minutes."),
    (186.10, 189.10, .55, "It's in ice and water."),
    (191.10, 195.90, .50, "This one's in ice, and this one's in rocks."),
    (195.90, 196.83, .50, "This is a projector."),
    (198.80, 201.13, .50, "This is the projector."),
    (201.13, 202.43, .50, "It's very tough.")]),
 "v2_dubai_ai": dict(kick="GITEX 2026  ·  DUBAI  ·  DAY 3", hook="Dubai puts AI in EVERYTHING", shots=[
    (77.77, 80.87, .50, "They bring AI into everything."),
    (72.03, 77.77, .50, "From the finance sector to health..."),
    (80.87, 85.57, .50, "That's one of the really good things about Dubai."),
    (98.57, 100.47, .58, "Dubai is basically data-driven."),
    (100.47, 106.97, .50, "Really good data governance. The data is all connected."),
    (113.27, 118.27, .50, "Data-driven governance at its peak.")]),
 "v3_finalday": dict(kick="GITEX 2026  ·  DUBAI  ·  FINAL DAY", hook="GITEX final day was WILD", shots=[
    (207.63, 209.83, .50, "5,049 Mbps download?!"),
    (209.83, 211.77, .50, "Okay, this is so crazy!"),
    (31.93, 34.40, .56, "An electric air taxi."),
    (43.13, 46.20, .30, "We just took the ticket!"),
    (56.20, 61.33, .50, "A screen you can see right through."),
    (68.63, 70.40, .50, ""),
    (224.87, 228.20, .45, "You can open your eyes. You can touch the snow.")]),
}

GRADE = "eq=contrast=1.05:saturation=0.95,unsharp=5:5:0.35:5:5:0"
FLIP = {"19"}
def src_of(shot):
    """-> (file, start, end, cx, cap, prefix filter, voice file or None, voice volume)"""
    if isinstance(shot[0], str):
        c, a, b, cx, cap = shot; f = f"footage_30fps/Nazilvlog_{c}_video.mp4"
        pre = ("hflip," if c in FLIP else "") + f"scale=1920:1080:flags=lanczos,{GRADE},"
        return f, a, b, cx, cap, pre, f, 0.35
    a, b, cx, cap = shot
    return "edit/base.mp4", a, b, cx, cap, "", "edit/voice_raw.wav", 1.0

def crop_x(cx, w, out):
    return int(min(max(cx * w - out / 2, 0), w - out))

if "--preview" in sys.argv:
    import io
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22); tiles = []
    for name, v in V.items():
        for k, shot in enumerate(v["shots"]):
            f, a, b, cx, cap, pre, _, _ = src_of(shot)
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(a + b) / 2}", "-i", f, "-frames:v", "1", "-vf", (pre or "null,").rstrip(","), "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
            im = Image.open(io.BytesIO(r.stdout)).convert("RGB").resize((640, 360)); d = ImageDraw.Draw(im)
            x = crop_x(cx, 640, 360); d.rectangle([x, 0, x + 360, 359], outline=(255, 220, 0), width=4)
            d.rectangle([0, 0, 200, 28], fill=(0, 0, 0)); d.text((4, 2), f"{name[:2]} #{k + 1} @{a:.0f}s", fill=(255, 220, 0), font=F); tiles.append(im)
    S = Image.new("RGB", (640 * 5, 360 * ((len(tiles) + 4) // 5)))
    for i, t in enumerate(tiles): S.paste(t, ((i % 5) * 640, (i // 5) * 360))
    S.save("analysis/frames/reels_crops.jpg", quality=78); sys.exit()

# ---------------- original music + sfx (same synth family as the vlog's trailer cue) ----------------
rng = np.random.default_rng(11)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def env(n, a=.005, d=.1, s=.6, r=.2):
    t = np.arange(n) / SR; hold = n / SR - r
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s)); return e * (1 - np.clip((t - hold) / r, 0, 1))
def put(buf, x, t, g=1.0):
    i = int(t * SR); x = x[: max(0, len(buf) - i)]
    if i >= 0 and len(x): buf[i:i + len(x)] += x * g
def saw(f, n, det=.004):
    t = np.arange(n) / SR; return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3
def kick(n=int(.4 * SR)):
    t = np.arange(n) / SR; f = 48 + 120 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def clap(n=int(.22 * SR)): t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 4500) * np.exp(-t * 22) * .8
def hat(n=int(.06 * SR)): t = np.arange(n) / SR; return hp(rng.standard_normal(n), 7000) * np.exp(-t * 70) * .35
def whoosh(d=.3, lo=800, hi=7000):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(16):
        a, b = k * n // 16, (k + 1) * n // 16; c = lo + (hi - lo) * np.sin(np.pi * k / 16); out[a:b] = bp(x, max(80, c * .5), min(20000, c * 1.6))[a:b]
    return out * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
def hit():
    n = int(1.6 * SR); t = np.arange(n) / SR; f = 42 + 80 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + lp(rng.standard_normal(n), 1800) * np.exp(-t * 9) * .5
def riser(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR; f = 200 + 1200 * (t / d) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + bp(rng.standard_normal(n), 1500, 7000) * .7) * (t / d) ** 2.2
def norm(x, db): return x / max(1e-9, np.abs(x).max()) * 10 ** (db / 20)

def music(L, t_cta, cuts, bpm=124, key=57):
    m = np.zeros(int((L + 1) * SR)); beat = 60 / bpm; bar = 4 * beat
    prog = [(key, [0, 3, 7, 12]), (key - 4, [0, 4, 7, 12]), (key - 9, [7, 12, 16, 19]), (key - 2, [0, 4, 7, 12])]
    b = 0
    while b * bar < L:
        t0 = b * bar; root, iv = prog[b % 4]
        pad = lp(sum(saw(hz(root + i), int(bar * SR)) for i in iv) / 4, 2400) * env(int(bar * SR), .05, .3, .8, .2); put(m, pad, t0, .2)
        for i in range(8):
            tt = t0 + i * beat / 2
            if t_cta - 1.4 <= tt < t_cta: continue          # drop out under the riser
            put(m, lp(saw(hz(root - 12), int(beat / 2 * SR)), 420) * env(int(beat / 2 * SR), .003, .08, .5, .05), tt, .32)
            put(m, hat(), tt + beat / 4, .2)
            if i % 2 == 0: put(m, kick(), tt, .6)
            if i in (2, 6): put(m, clap(), tt, .3)
        b += 1
    n = int((L - t_cta + .5) * SR)                          # held chord on the CTA
    put(m, lp(sum(saw(hz(key - 12 + i), n, .005) for i in (0, 12, 19, 24, 26)) / 5, 2000) * env(n, .01, .6, .5, 1.0), t_cta, .3)
    s = np.zeros_like(m)
    put(s, norm(whoosh(.25), -26), 0.0)                    # tiny swish so frame 1 already has sound
    for t in cuts: put(s, norm(whoosh(.3), -25), t - .15)
    put(s, norm(riser(1.4), -21), t_cta - 1.4); put(s, norm(hit(), -16), t_cta)
    m = m[: int(L * SR)]; s = s[: int(L * SR)]
    fade = np.clip((L - np.arange(len(m)) / SR) / 1.0, 0, 1); m *= fade
    return m / max(1e-9, np.abs(m).max()) * 10 ** (-3 / 20), s

def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
BLUE = "&H00F98205&"
HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kick,Segoe UI,38,{BLUE},{BLUE},&H00101010&,&H80000000&,-1,0,0,0,100,100,6,0,1,0,0,8,60,60,0,1
Style: Hook,Segoe UI Black,92,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,6,8,50,50,0,1
Style: Cap,Segoe UI,62,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&HA0000000&,-1,0,0,0,100,100,0,0,1,3,4,8,70,70,0,1
Style: End,Segoe UI Black,100,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,6,5,60,60,0,1
Style: EndS,Segoe UI,48,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H90000000&,-1,0,0,0,100,100,2,0,1,0,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
VO = ("highpass=f=80,afftdn=nf=-28,dynaudnorm=f=150:g=15:m=10:p=0.9,"
      "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2")

for name, v in V.items():
    if len(sys.argv) > 1 and not any(name.startswith(a) for a in sys.argv[1:]): continue
    parts, t, cuts, ass = [], 0.0, [], HEAD
    ass += f"Dialogue: 5,{ts(0)},{ts(999)},Kick,,0,0,0,,{{\\pos(540,214)}}{v['kick']}\n"
    ass += f"Dialogue: 5,{ts(0)},{ts(999)},Hook,,0,0,0,,{{\\pos(540,262)\\t(0,180,\\fscx100\\fscy100)\\fscx108\\fscy108}}{v['hook']}\n"
    shots = v["shots"]
    for k, shot in enumerate(shots):
        f, a, b, cx, cap, pre, _, _ = src_of(shot)
        a, b = round(a * FPS) / FPS, round(b * FPS) / FPS      # snap to the frame grid (else a shot starts a frame late
        n = round((b - a) * FPS); d = n / FPS; last = k == len(shots) - 1   # and ends on the next shot's first frame)
        vf = (f"{pre}trim=end_frame={n},setpts=PTS-STARTPTS,split[a][b];[a]scale=3413:1920,crop=1080:1920:{crop_x(cx, 3413, 1080)}:0,boxblur=30:2,eq=brightness=-0.18:saturation=0.85[bg];"
              f"[b]crop=1080:1080:{crop_x(cx, 1920, 1080)}:0[fg];[bg][fg]overlay=0:400,setsar=1"
              + (f",tpad=stop_mode=clone:stop_duration={CTA}" if last else "") + ",format=yuv420p")
        out = f"{TMP}/{name}_{k:02d}.mp4"; parts.append(out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - 0.5 / FPS:.4f}", "-i", f, "-frames:v", str(n + (round(CTA * FPS) if last else 0)),
                        "-filter_complex", vf, "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-r", str(FPS), out], check=True)
        if cap: ass += f"Dialogue: 4,{ts(t + .03)},{ts(t + d - .03)},Cap,,0,0,0,,{{\\pos(540,1520)\\fad(60,60)}}{cap}\n"
        if k: cuts.append(t)
        t += d
    t_cta, L = t, t + CTA
    ass += (f"Dialogue: 6,{ts(t_cta + .12)},{ts(L)},End,,0,0,0,,{{\\pos(540,860)\\fad(200,0)}}Full vlog\\Non {{\\c{BLUE}}}YouTube\n"
            f"Dialogue: 6,{ts(t_cta + .4)},{ts(L)},EndS,,0,0,0,,{{\\pos(540,1120)\\fad(200,0)}}link in bio\n")
    open(f"{TMP}/{name}.ass", "w", encoding="utf-8").write(ass)
    open(f"{TMP}/{name}.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    # voice: same shots from voice_raw, 10 ms fades at every cut, silence under the CTA
    vparts = []
    for k, shot in enumerate(shots):
        _, a, b, _, _, _, vfile, vol = src_of(shot)
        a, b = round(a * FPS) / FPS, round(b * FPS) / FPS
        n = round((b - a) * FPS) / FPS; o = f"{TMP}/{name}_{k:02d}.wav"; vparts.append(o)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{n:.4f}", "-i", vfile,
                        "-af", f"volume={vol},afade=t=in:d=0.01,afade=t=out:st={n - .012:.4f}:d=0.012,apad,atrim=0:{n:.4f}", "-ar", str(SR), "-ac", "2", o], check=True)
    m, s = music(L, t_cta, cuts)
    sf.write(f"{TMP}/{name}_music.wav", np.stack([m, m], 1).astype(np.float32), SR)
    sf.write(f"{TMP}/{name}_sfx.wav", np.stack([s, s], 1).astype(np.float32), SR)
    vin = sum((["-i", p] for p in vparts), [])
    nv = len(vparts)
    af = ("".join(f"[{i}:a]" for i in range(nv)) + f"concat=n={nv}:v=0:a=1,apad,atrim=0:{L:.3f},{VO},asplit=2[vo][vsc];"
          f"[{nv}:a]volume=1.0[mu];[mu][vsc]sidechaincompress=threshold=0.06:ratio=4:attack=25:release=450[md];"
          f"[vo][md][{nv + 1}:a]amix=inputs=3:normalize=0:duration=first[mix]")
    ains = vin + ["-i", f"{TMP}/{name}_music.wav", "-i", f"{TMP}/{name}_sfx.wav"]
    r = subprocess.run(["ffmpeg", "-hide_banner", *ains, "-filter_complex", af + ";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    mm = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)[-1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}:"
          f"measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ains, "-filter_complex", af + f";[mix]{ln}", "-c:a", "pcm_s16le", f"{TMP}/{name}_mix.wav"], check=True)
    final = f"{OUT}/GITEX_Day3_reel_{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/{name}.txt", "-i", f"{TMP}/{name}_mix.wav",
                    "-filter_complex", f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.62:t=fill:enable='gte(t,{t_cta:.3f})',ass={TMP}/{name}.ass,format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", final], check=True)
    print(f"{final}  {L:.2f}s  {len(shots)} shots  cuts@{[round(c, 1) for c in cuts]}")
