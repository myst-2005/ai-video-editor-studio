"""v2 mix. The voice always wins: music drops about 20 dB under every spoken phrase (and stays down across short gaps),
music loses 1-4 kHz, effects are turned down while someone is speaking and tonal ones are skipped. -> sound/master_en.wav"""
import json, pathlib, re, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter1d
R = pathlib.Path(__file__).resolve().parent.parent; SF = R / "sound/sfx"; SR = 48000; D = 27.0; N = int(D * SR)
def load(p, af="anull"): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]), np.float32).reshape(-1, 2).astype(float)
def put(buf, x, t, g=1.0): i = int(t * SR); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
# voice: film time, line, from, to
VO = [(.2, 1, 0, 9), (4.35, 2, 0, 9), (6.02, 3, 0, .75), (7.74, 3, .8, 1.35), (9.0, 3, 1.42, 2.5), (10.55, 3, 2.6, 9), (12.65, 4, 0, 9), (15.3, 5, 0, 1.25), (16.95, 5, 1.3, 2.69), (18.8, 5, 2.72, 9), (20.5, 6, 0, 1.52), (22.7, 6, 1.6, 9)]
vo = np.zeros((N, 2)); speak = []
for t, l, a, b in VO:
    x = load(R / f"vo/e{l}.mp3", "highpass=f=85,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,equalizer=f=3200:t=q:w=1:g=2")[int(a * SR):int(b * SR)].copy()
    f = int(.015 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; put(vo, x, t)
    ws = [w for w in json.load(open(R / f"vo/e{l}.json", encoding="utf-8"))["words"] if w["type"] == "word" and a <= w["start"] < b]
    for w in ws: speak.append((t + w["start"] - a, t + w["end"] - a))
mask = np.zeros(N, bool)
for a, b in speak: mask[int(a * SR):int(b * SR)] = True
vo *= 10 ** ((-18 - rms(vo[mask])) / 20)
# merge words into phrases; gaps under 0.8 s stay ducked, so the music does not pump
ph = []
for a, b in speak:
    if ph and a - ph[-1][1] < .8: ph[-1][1] = b
    else: ph.append([a, b])
duck = np.zeros(N // 480 + 1)
for a, b in ph: duck[max(0, int((a - .22) * 100)):int((b + .12) * 100)] = 1
duck = np.interp(np.arange(N), np.arange(len(duck)) * 480, gaussian_filter1d(duck, 7))
mu = np.zeros((N, 2)); put(mu, load(R / "sound/music.mp3", "highpass=f=40,acompressor=threshold=-24dB:ratio=3:attack=20:release=250,equalizer=f=2000:t=o:w=1.8:g=-5"), 0)
env = np.sqrt(gaussian_filter1d((mu ** 2).mean(1)[::480], 90)); env = np.maximum(env, env.max() * .06) ** .85; mu /= np.interp(np.arange(N), np.arange(len(env)) * 480, env)[:, None]   # even out quiet and loud sections
mu *= 10 ** ((-21 - rms(mu[:int(25 * SR)])) / 20); mu *= (10 ** (-14 * duck / 20))[:, None]
fade = int(1.4 * SR); mu[-fade:] *= np.linspace(1, 0, fade)[:, None]
# effects, in scene time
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
fx = np.zeros((N, 2)); used = 0
for t, f, g in S:
    talk = any(a - .05 < t + .05 < b + .02 for a, b in speak)
    if talk and f in ("shimmer.mp3", "chime.mp3", "ding.wav"): continue
    put(fx, load(SF / f), t, g * .8); used += 1
fx *= (10 ** (-8 * duck / 20))[:, None]
import wave
out = vo + mu + fx; raw = R / "tmp/raw.f32"; out.astype(np.float32).tofile(raw)
I = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]; LIM = "alimiter=limit=0.6:level=false:attack=3:release=60"
e = subprocess.run(["ffmpeg", "-hide_banner", *I, "-af", LIM + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\}", e).group()); g = -14 - float(j["input_i"])
subprocess.run(["ffmpeg", "-v", "error", "-y", *I, "-af", f"{LIM},volume={g:.2f}dB,aresample=192000,alimiter=limit=0.83:level=false:attack=2:release=60,aresample={SR}", "-c:a", "pcm_s24le", str(R / "sound/master_en.wav")], check=True)
print("music under speech by 5 s:", [round(rms(mu[i * 5 * SR:(i + 1) * 5 * SR][mask[i * 5 * SR:(i + 1) * 5 * SR]]), 1) for i in range(6)]); print("phrases", [(round(a, 2), round(b, 2)) for a, b in ph]); print(f"under speech: voice {rms(vo[mask]):.1f} dB, music {rms(mu[mask]):.1f} dB, effects {rms(fx[mask]):.1f} dB | gain {g:.1f} | effects {used}/{len(S)}")
