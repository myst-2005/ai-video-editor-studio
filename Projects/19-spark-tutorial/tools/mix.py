"""Soundtrack for the Spark tutorial: voice first, calm bed ~17 dB under speech, UI effects on the picture's cues, -14 LUFS / -1 dBTP.
usage: python -X utf8 tools/mix.py -> sound/soundtrack.wav"""
import json, pathlib, re, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter1d

R = pathlib.Path(__file__).resolve().parent.parent; SR = 48000
T = json.load(open(R / "data/timeline.json")); D = T["total"]; N = int(D * SR)
SFXD = R / "film/assets/sfx"; MUSIC = pathlib.Path.home() / ".claude/skills/nazil-voice-reel/assets/music/bed_calm.mp3"
OUT = R / "sound"; OUT.mkdir(exist_ok=True)
def load(p, af="anull"): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]), np.float32).reshape(-1, 2).astype(float)
def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)

# voice
vo = np.zeros((N, 2)); speak = []
for n, a in T["aud"].items():
    x = load(R / f"vo/line{int(n):02d}.mp3", "highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,equalizer=f=3000:t=q:w=1:g=1.5")
    put(vo, x, a); speak.append((T["ls"][n], T["le"][n]))
mask = np.zeros(N, bool)
for a, b in speak: mask[int(a * SR):int(b * SR)] = True
vo *= 10 ** ((-18 - rms(vo[mask])) / 20)
duck = np.zeros(N // 480 + 2)
for a, b in speak: duck[max(0, int((a - .25) * 100)):int((b + .15) * 100)] = 1
duck = np.interp(np.arange(N), np.arange(len(duck)) * 480, gaussian_filter1d(duck, 12))

# music: loop the calm bed with 2 s crossfades
src = load(MUSIC, "highpass=f=45,equalizer=f=2500:t=o:w=1.5:g=-3"); L = len(src); xf = 2 * SR
mu = np.zeros((N, 2)); pos = 0
while pos < N:
    seg = src.copy()
    if pos: seg[:xf] *= np.linspace(0, 1, xf)[:, None]
    seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
    put(mu, seg, pos / SR); pos += L - xf
mu *= 10 ** ((-29 - rms(mu)) / 20)                 # bed level in gaps
mu *= (10 ** (-6 * duck / 20))[:, None]            # ~ -35 under speech (about 17 dB below the voice)
mu[:int(.6 * SR)] *= np.linspace(0, 1, int(.6 * SR))[:, None]
fo = int(2.5 * SR); mu[-fo:] *= np.linspace(1, 0, fo)[:, None]

# effects
fx = np.zeros((N, 2)); cache = {}
def S(name):
    if name not in cache: cache[name] = load(SFXD / f"{name}.wav")
    return cache[name]
events = [(t, n, g) for t, n, g in T["sfx"]] + [(c, "click", .55) for c in T["clicks"]]
for t, n, g in sorted(events):
    put(fx, S(n), t + 1 / 30, g * .55)
fx *= (10 ** (-5 * duck / 20))[:, None]

out = vo + mu + fx
raw = pathlib.Path("D:/hf-tmp/spark_mix.f32"); out.astype(np.float32).tofile(raw)
I = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]
def lufs(af):
    e = subprocess.run(["ffmpeg", "-hide_banner", *I, "-af", af + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(json.loads(re.search(r"\{[^{}]*\}", e).group())["input_i"])
chain = lambda g: f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.85:level=false:attack=2:release=60,aresample={SR}"
g = 0
for _ in range(3): g += -14 - lufs(chain(g))
subprocess.run(["ffmpeg", "-v", "error", "-y", *I, "-af", chain(g), "-c:a", "pcm_s24le", str(OUT / "soundtrack.wav")], check=True); raw.unlink()
print(f"voice {rms(vo[mask]):.1f} dB, music under speech {rms(mu[mask]):.1f}, music in gaps {rms(mu[~mask]):.1f}, gain {g:.1f}, effects {len(events)}, length {D:.2f}s")
