"""Original music + SFX, made locally (no samples, no downloads).
 - edit/music.wav : trailer cue (124 BPM, builds -> riser -> hit on the title) + vlog bed (100 BPM, light)
 - edit/sfx.wav   : whooshes / swishes / hit / riser / tag pops at the cue times in edit/events.json
"""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
SR = 48000
P = json.load(open("edit/picks.json", encoding="utf-8"))
END = P[-1]["rec_in"] + P[-1]["dur"]
TITLE = next(p for p in P if p["caption"].startswith("TITLE"))
T_HIT, T_BED = TITLE["rec_in"], TITLE["rec_in"] + TITLE["dur"]
N = int(END * SR) + SR
rng = np.random.default_rng(7)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def env(n, a=0.005, d=0.1, s=0.6, r=0.2, hold=None):
    t = np.arange(n) / SR; hold = hold if hold is not None else n / SR - r
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s))
    rel = np.clip((t - hold) / r, 0, 1); return e * (1 - rel)
def put(buf, x, t, gain=1.0, pan=0.0):
    i = int(t * SR); x = x[: max(0, len(buf) - i)]
    if i < 0 or not len(x): return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * gain * l * 1.41; buf[i:i + len(x), 1] += x * gain * r * 1.41
def saw(f, n, det=0.0):
    t = np.arange(n) / SR; out = np.zeros(n)
    for d in (-det, 0, det):
        ph = (t * f * (1 + d)) % 1.0; out += 2 * ph - 1
    return out / 3
def tone(f, n, harm=(1, .5, .25, .12)):
    t = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm)) / sum(harm)
def kick(n=int(0.45 * SR), punch=1.0):
    t = np.arange(n) / SR; f = 48 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * punch + lp(rng.standard_normal(n), 3000) * np.exp(-t * 120) * 0.15
def clap(n=int(0.25 * SR)):
    t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 4500) * np.exp(-t * 22) * 0.8
def hat(n=int(0.07 * SR), open_=False):
    t = np.arange(n) / SR; return hp(rng.standard_normal(n), 7000) * np.exp(-t * (25 if open_ else 70)) * 0.35
def reverb(x, secs=1.8, wet=0.25):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1) * np.exp(-t * 6.9 / secs)[:, None]
    ir = np.stack([lp(ir[:, 0], 6000), lp(ir[:, 1], 6000)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    return x * (1 - wet) + y * wet * 3

drums, synth = np.zeros((N, 2)), np.zeros((N, 2))
# ---------------- trailer cue: 124 BPM, Am F C G ----------------
bpm = 124; beat = 60 / bpm; bar = 4 * beat
prog = [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (48, [55, 60, 64, 67]), (55, [55, 59, 62, 67])]
nbars = int(np.ceil(T_HIT / bar))
for b in range(nbars):
    t0 = b * bar; root, ch = prog[b % 4]
    if t0 >= T_HIT: break
    pad = sum(saw(hz(m), int(bar * SR), 0.004) for m in ch) / 4
    pad = lp(pad, 900 + 2600 * min(1, t0 / T_HIT)) * env(len(pad), 0.08, 0.3, 0.8, 0.25)
    put(synth, pad, t0, 0.22)
    for i in range(8):                                   # driving 8th bass
        tt = t0 + i * beat / 2
        if tt >= T_HIT - 0.05: break
        bs = lp(saw(hz(root - 12), int(beat / 2 * SR)), 420) * env(int(beat / 2 * SR), 0.003, 0.08, 0.5, 0.05)
        put(synth, bs, tt, 0.34 if b > 0 else 0.0)
    for i in range(4):
        tt = t0 + i * beat
        if tt >= T_HIT - 1.7: break                      # drums drop out under the riser
        put(drums, kick(), tt, 0.62 if b > 0 else 0.0)
        if i in (1, 3) and b > 1: put(drums, clap(), tt, 0.32, 0.1)
        for h in range(2):
            if b > 0: put(drums, hat(), tt + h * beat / 2 + (beat / 2 if h == 0 else 0) * 0, 0.22 if h else 0.12, -0.3)
    for i in range(8):                                   # arp pluck from bar 3
        if b < 2: break
        tt = t0 + i * beat / 2
        if tt >= T_HIT - 1.7: break
        m = ch[[0, 2, 1, 3, 2, 1, 3, 2][i]] + 12
        pl = tone(hz(m), int(0.3 * SR)) * env(int(0.3 * SR), 0.002, 0.1, 0.2, 0.1)
        put(synth, pl, tt, 0.13, 0.35 if i % 2 else -0.35)
# title: held Am(add9) chord + sub swell
n = int((T_BED - T_HIT + 1.5) * SR)
chord = sum(saw(hz(m), n, 0.005) for m in (45, 57, 64, 69, 71, 76)) / 6
put(synth, lp(chord, 2200) * env(n, 0.01, 0.6, 0.45, 1.2, hold=n / SR - 1.2), T_HIT, 0.3)

# ---------------- vlog bed: 100 BPM, C G Am F, light ----------------
bpm = 100; beat = 60 / bpm; bar = 4 * beat
prog = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
t0, b = T_BED, 0
while t0 < END:
    root, ch = prog[b % 4]; L = int(bar * SR)
    pad = lp(sum(saw(hz(m), L, 0.006) for m in ch) / 4, 1500) * env(L, 0.25, 0.5, 0.85, 0.4)
    put(synth, pad, t0, 0.15)
    bs = lp(tone(hz(root - 12), L, (1, .3)), 300) * env(L, 0.02, 0.4, 0.7, 0.3); put(synth, bs, t0, 0.22)
    fade_out = t0 > END - 12
    for i in range(8):
        tt = t0 + i * beat / 2
        m = ch[[0, 1, 2, 3, 2, 1, 2, 3][i]] + (12 if i in (3, 7) else 0)
        pl = tone(hz(m), int(0.5 * SR), (1, .4, .15)) * env(int(0.5 * SR), 0.002, 0.25, 0.1, 0.15)
        put(synth, pl, tt, 0.10, -0.4 if i % 2 else 0.4)
        if not fade_out:
            put(drums, hat(), tt + beat / 4, 0.09, 0.3)
    if not fade_out:
        for i in (0, 2): put(drums, kick(punch=0.8), t0 + i * beat, 0.42)
        for i in (1, 3): put(drums, clap(), t0 + i * beat, 0.13)
    t0 += bar; b += 1

music = reverb(synth, 1.6, 0.22) + drums
fade = np.ones(len(music)); fe = int((END - 2.5) * SR); fade[fe:] = np.clip(1 - (np.arange(len(music) - fe)) / (2.5 * SR), 0, 1)
music *= fade[:, None]; music = music[: int(END * SR)]
music *= 10 ** (-3 / 20) / max(1e-9, np.abs(music).max())
sf.write("edit/music.wav", music.astype(np.float32), SR)

# ---------------- SFX ----------------
sfx = np.zeros((int(END * SR) + SR, 2))
skill_sfx = os.path.expanduser("~/.claude/skills/ai-video-editor/assets/sfx")
def load(name):
    x, sr = sf.read(os.path.join(skill_sfx, name)); x = x.mean(1) if x.ndim > 1 else x
    return x if sr == SR else np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
def whoosh(d=0.6, lo=300, hi=5000):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    out = np.zeros(n); blocks = 24
    for k in range(blocks):                               # sweep the band up then down
        a, b2 = k * n // blocks, (k + 1) * n // blocks; c = lo + (hi - lo) * np.sin(np.pi * k / blocks)
        out[a:b2] = bp(x, max(80, c * 0.5), min(20000, c * 1.6))[a:b2]
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2; return out * e
def hit():
    n = int(1.6 * SR); t = np.arange(n) / SR; f = 42 + 80 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + lp(rng.standard_normal(n), 1800) * np.exp(-t * 9) * 0.5
def riser(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; f = 180 + 1100 * (t / d) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(rng.standard_normal(n), 1500, 7000) * 0.7
    return s * (t / d) ** 2.2
def norm(x, db): return x / max(1e-9, np.abs(x).max()) * 10 ** (db / 20)
cues = json.load(open("edit/events.json"))
for c in cues:
    if c["type"] == "whoosh": put(sfx, norm(whoosh(0.55), -21), c["t"] - 0.28, 1, 0)
    elif c["type"] == "swish": put(sfx, norm(whoosh(0.3, 800, 7000), -25), c["t"] - 0.15, 1, rng.uniform(-.4, .4))
    elif c["type"] == "hit": put(sfx, norm(hit(), -17), c["t"], 1)
    elif c["type"] == "riser": put(sfx, norm(riser(1.6), -21), c["t"], 1)
    elif c["type"] == "tag": put(sfx, norm(load("switch.wav"), -25), c["t"], 1)
    elif c["type"] == "pop": put(sfx, norm(load("pop.wav"), -23), c["t"], 1)
sfx = reverb(sfx, 0.9, 0.15)[: int(END * SR)]
sf.write("edit/sfx.wav", sfx.astype(np.float32), SR)
print(f"music {len(music)/SR:.2f}s  sfx {len(sfx)/SR:.2f}s  hit@{T_HIT:.2f} bed@{T_BED:.2f}  cues {len(cues)}")
