"""v7 mix, voice first (method from 16-crossroads-film/tools/mix2.py). usage: python -X utf8 tools/mix7.py en|ml|hi -> sound/v7/<lang>.wav
Music sits an even ~17 dB under speech and stays down across short gaps; effects drop under speech and tonal ones are skipped."""
import json, pathlib, re, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
R = pathlib.Path(__file__).resolve().parent.parent; L = sys.argv[1]; SR = 48000
T = json.load(open(R / "v7/timing.json", encoding="utf-8")); PB = T["PB"]; PH, D, SP = T["P"], T["total"], T["speed"]; N = int(round(D * 30) / 30 * SR)
LV, KIT, V3 = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx", R.parent.parent / "Motion-Graphics-Kit/sfx", R / "sound/v3"
OUT = R / "sound/v7"; OUT.mkdir(exist_ok=True)
def load(p, af="anull"): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]), np.float32).reshape(-1, 2).astype(float)
def put(buf, x, t, g=1.0): i = max(0, int(t * SR)); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
# voice: each phrase cut from its line and dropped on its slot
vo = np.zeros((N, 2)); speak = []
for c in sorted(T["clips"][L], key=lambda c: c["t"]):
    x = load(R / f"vo/v7/{L}/line{c['line']:02d}.mp3", f"atrim={c['a']}:{c['b']},asetpts=PTS-STARTPTS,atempo={SP},highpass=f=85,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,equalizer=f=3200:t=q:w=1:g=2").copy()
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    put(vo, x, c["t"]); speak.append((c["t"] + .04, c["t"] + len(x) / SR - .08))
mask = np.zeros(N, bool)
for a, b in speak: mask[int(a * SR):int(b * SR)] = True
# level each phrase towards the same loudness (the takes differ), then the whole track to -18 dB
for a, b in speak: s = slice(int((a - .04) * SR), int((b + .08) * SR)); g = np.clip(rms(vo[mask]) - rms(vo[s]), -4, 4) * .7; vo[s] *= 10 ** (g / 20)
vo *= 10 ** ((-18 - rms(vo[mask])) / 20)
ph = []
for a, b in speak:
    if ph and a - ph[-1][1] < .8: ph[-1][1] = b
    else: ph.append([a, b])
duck = np.zeros(N // 480 + 2)
for a, b in ph: duck[max(0, int((a - .2) * 100)):int((b + .1) * 100)] = 1
duck = np.interp(np.arange(N), np.arange(len(duck)) * 480, gaussian_filter1d(duck, 7))
# music: the drop (17.16 s in the track) lands on the PIN wipe, the last hit (45.00 s) on the logo; joined on a beat
BEAT = 60 / 112; wipe, mark = PH[4] - .5, PH[14] - .05
src = load(R / "sound/v4/music.mp3", "highpass=f=40,acompressor=threshold=-24dB:ratio=3:attack=20:release=250,equalizer=f=2000:t=o:w=1.8:g=-5")
A, B = 17.16 - wipe, 45.00 - mark                      # film time + offset = track time
gap = (B - A) / BEAT; k = round(gap); B2 = A + k * BEAT; slip = B - B2    # whole beats to skip; what is left over moves the logo hit by < half a beat
join = wipe + round((PH[11] - .3 - wipe) / BEAT) * BEAT                  # on a beat near the AI scene
mu = np.zeros((N, 2)); xf = int(.03 * SR); j = int(join * SR)
a = src[int(A * SR):int(A * SR) + j + xf].copy(); b = src[int((join + B2) * SR):int((join + B2) * SR) + N - j].copy()
a[-xf:] *= np.linspace(1, 0, xf)[:, None]; b[:xf] *= np.linspace(0, 1, xf)[:, None]; put(mu, a, 0); put(mu, b, join)
env = np.sqrt(gaussian_filter1d((mu ** 2).mean(1)[::480], 90)); env = np.maximum(env, env.max() * .06) ** .85; mu /= np.interp(np.arange(N), np.arange(len(env)) * 480, env)[:, None]
mu *= 10 ** ((-21 - rms(mu[:int(mark * SR)])) / 20); mu *= (10 ** (-14 * duck / 20))[:, None]
fade = int(1.0 * SR); mu[-fade:] *= np.linspace(1, 0, fade)[:, None]
# effects on the film's own cues
two, flood, tap, flip, cloud, quiz, pick, chart, miss = PH[2] - .06, PH[3] - .12, PH[4] + .62, PH[4] + 1.2, PH[6] - .32, PH[7] - .3, PH[7] + .72, PH[8] - .06, PH[8] + 1.05
speed, win, notes, scan, review, host, squash = PH[9] - .34, PH[10] + .62, PH[11] - .3, PH[12] + .1, PH[13] - .02, PH[13] + .95, PH[14] - .56
S = []; add = lambda t, f, g: S.append((t, f, g))
add(0, LV / "whoosh.wav", .3); add(PH[1] - .4, LV / "swish.wav", .3); add(two + .05, LV / "pop.wav", .3); add(two + .35, LV / "pop.wav", .3)
add(flood - .06, LV / "whoosh.wav", .4)
for i in range(6): add(flood + .5 + i * .09, KIT / "tick.wav", .3)
for t in (wipe - .14, cloud - .06, quiz - .06, speed - .06, notes - .06): add(t, LV / "swish.wav", .4)
for i in range(7): add(tap - .46 + i * .05, LV / f"key{i % 3 + 1}.wav", .22)
add(tap, LV / "click.wav", .5)
for i in range(10): add(flip + i * .075, LV / "pop.wav", .13 + (i % 3) * .03)
for i in range(9): add(cloud + .3 + [0, .1, .2, .3, .38, .46, .52, .58, .64][i] * 1.05, LV / "pop.wav", .26 - i * .015)
for i in range(3): add(quiz + .34 + i * .07, KIT / "tick.wav", .26)
add(pick, LV / "click.wav", .5)
for i in range(8): add(chart + .34 + i * .045, KIT / "tick.wav", .2)
add(miss + .05, LV / "boom.wav", .26)
for t in (.68, 1.1): add(speed + t, V3 / "thump.mp3", .34)
add(win + .05, LV / "ding.wav", .3); add(win + .44, LV / "boom.wav", .42)
add(scan - .05, LV / "swish.wav", .26)
for i in range(3): add(scan + .36 + i * .3, LV / "pop.wav", .26); add(review + .12 + i * .2, KIT / "tick.wav", .34)
add(PB[0] - .4, LV / "swish.wav", .4)
for i, t in enumerate(PB): add(t - .04, V3 / "thump.mp3", .4); add(t + .14, LV / "pop.wav", .26)
add(host, LV / "click.wav", .5); add(squash, LV / "swish.wav", .3); add(mark - .03, LV / "boom.wav", .22); add(PH[15] + 1.75, V3 / "shimmer.mp3", .2)
fx = np.zeros((N, 2)); used = 0
for t, f, g in S:
    talk = any(a - .05 < t + .05 < b + .02 for a, b in speak)
    if talk and f.stem in ("shimmer", "ding"): continue
    put(fx, load(f), t, g * .8); used += 1
fx *= (10 ** (-8 * duck / 20))[:, None]; fx[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
out = vo + mu + fx; raw = pathlib.Path(f"D:/hf-tmp/mix7_{L}.f32"); out.astype(np.float32).tofile(raw)
I = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]; LIM = "alimiter=limit=0.6:level=false:attack=3:release=60"
def lufs(af): e = subprocess.run(["ffmpeg", "-hide_banner", *I, "-af", af + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(json.loads(re.search(r"\{[^{}]*\}", e).group())["input_i"])
g = 0; chain = lambda g: f"{LIM},volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample={SR}"
for _ in range(3): g += -14 - lufs(chain(g))
subprocess.run(["ffmpeg", "-v", "error", "-y", *I, "-af", chain(g), "-c:a", "pcm_s24le", str(OUT / f"{L}.wav")], check=True); raw.unlink()
print(f"{L}: voice {rms(vo[mask]):.1f} dB, music {rms(mu[mask]):.1f}, effects {rms(fx[mask]):.1f} under speech | gain {g:.1f} | effects {used}/{len(S)} | join {join:.2f}, logo hit off by {slip * 1000:.0f} ms | length {N / SR:.2f}")
