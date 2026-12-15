"""v8 'Spark is now on Claude' mix, voice first (method from mix7). usage: python -X utf8 -I tools/mix8.py -> sound/v8/mix.wav
Music: sound/v4/music.mp3, its drop (17.16 s) on the Claude slam and its last hit (45.00 s) on the S.P.A.R.K. letters landing, joined on a beat."""
import json, pathlib, re, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter1d
R = pathlib.Path(__file__).resolve().parent.parent; SR = 48000
T = json.load(open(R / "v10/timing.json", encoding="utf-8")); D, SP = T["total"], T["speed"]; N = int(round(D * 30) / 30 * SR)
LV, KIT, V3 = pathlib.Path.home() / ".claude/skills/launch-video/assets/sfx", R.parent.parent / "Motion-Graphics-Kit/sfx", R / "sound/v3"
OUT = R / "sound/v10"; OUT.mkdir(exist_ok=True)
def load(p, af="anull"): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]), np.float32).reshape(-1, 2).astype(float)
def put(buf, x, t, g=1.0): i = max(0, int(t * SR)); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def W(l, w, n=0): return [o for o in T["words"] if o["line"] == l and o["w"].lower() == w.lower()][n]
# the same beats the film uses (v8/film.template.html)
K = dict(teachers=W(1, "teachers")["s"], spark1=W(1, "Spark")["s"], is1=W(1, "is")["s"], now1=W(1, "now")["s"], on1=W(1, "on")["s"], claude1=W(1, "Claude")["s"],
         live=W(2, "Live")["s"], three=W(2, "three")["s"], simple=W(2, "simple")["s"], steps=W(2, "steps")["s"],
         s1=W(3, "Step")["s"], add=W(3, "add")["s"], custom=W(3, "custom")["s"], connE=W(3, "connector")["e"], paste=W(3, "paste")["s"], spark3=W(3, "Spark")["s"], link3=W(3, "link")["e"],
         s2=W(4, "Step")["s"], pdf=W(4, "PDF")["s"], ask=W(4, "ask")["s"], quiz=W(4, "quiz")["e"], s3=W(5, "Step")["s"], host=W(5, "Host")["s"], pin=W(5, "pin")["s"], cls=W(5, "class")["s"], plays=W(5, "plays")["s"], share=W(5, "Share")["s"], live5=W(5, "live")["e"],
         and6=W(6, "And")["s"], best=W(6, "best")["s"], free=W(6, "free")["s"], s6=W(6, "Spark")["s"], edge=W(6, "Edge")["s"], now6=W(6, "now")["s"], link=W(6, "link")["s"], bio=W(6, "bio")["e"])
hit = K["claude1"] + .02; split = K["live"] - .12; blocks = [K["three"] - .06, K["simple"] - .02, K["steps"] - .02]
go = [K["s1"], K["s2"], K["s3"]]; dock = [g + .62 for g in go]; card = [g + .66 for g in go]; click0 = K["add"] + .28; click = K["link3"] + .04
type2 = [K["pdf"] + .2, K["ask"] - .1]; reply = K["ask"] + .05; lobby = K["host"] + .5; endIn = K["s6"] - .12; ctaIn = K["link"] - .1
land = endIn + .75
# ---- voice
vo = np.zeros((N, 2)); speak = []
for c in T["cuts"]:
    x = load(R / f"vo/v10/line{c['line']:02d}.mp3", f"atrim={c['a']}:{c['b']},asetpts=PTS-STARTPTS,atempo={SP},highpass=f=85,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,equalizer=f=3200:t=q:w=1:g=2").copy()
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    put(vo, x, c["t"]); speak.append((c["t"] + .04, c["t"] + len(x) / SR - .08))
mask = np.zeros(N, bool)
for a, b in speak: mask[int(a * SR):int(b * SR)] = True
for a, b in speak: s = slice(int((a - .04) * SR), int((b + .08) * SR)); g = np.clip(rms(vo[mask]) - rms(vo[s]), -4, 4) * .7; vo[s] *= 10 ** (g / 20)
vo *= 10 ** ((-18 - rms(vo[mask])) / 20)
ph = []
for a, b in speak:
    if ph and a - ph[-1][1] < .8: ph[-1][1] = b
    else: ph.append([a, b])
duck = np.zeros(N // 480 + 2)
for a, b in ph: duck[max(0, int((a - .2) * 100)):int((b + .1) * 100)] = 1
duck = np.interp(np.arange(N), np.arange(len(duck)) * 480, gaussian_filter1d(duck, 7))
# ---- music
BEAT = 60 / 112
src = load(R / "sound/v4/music.mp3", "highpass=f=40,acompressor=threshold=-24dB:ratio=3:attack=20:release=250,equalizer=f=2000:t=o:w=1.8:g=-5")
A, B = 17.16 - hit, 45.00 - land
k = round((B - A) / BEAT); B2 = A + k * BEAT; slip = B - B2
join = hit + round((go[2] - .3 - hit) / BEAT) * BEAT
mu = np.zeros((N, 2)); xf = int(.03 * SR); j = int(join * SR)
a = src[int(A * SR):int(A * SR) + j + xf].copy(); b = src[int((join + B2) * SR):int((join + B2) * SR) + N - j].copy()
a[-xf:] *= np.linspace(1, 0, xf)[:, None]; b[:xf] *= np.linspace(0, 1, xf)[:, None]; put(mu, a, 0); put(mu, b, join)
env = np.sqrt(gaussian_filter1d((mu ** 2).mean(1)[::480], 90)); env = np.maximum(env, env.max() * .06) ** .85; mu /= np.interp(np.arange(N), np.arange(len(env)) * 480, env)[:, None]
mu *= 10 ** ((-20 - rms(mu[:int(land * SR)])) / 20); mu *= (10 ** (-13 * duck / 20))[:, None]
fi = int(.04 * SR); mu[:fi] *= np.linspace(0, 1, fi)[:, None]
fade = int(1.2 * SR); mu[-fade:] *= np.linspace(1, 0, fade)[:, None]
# ---- effects on the film's own cues
S = []; add = lambda t, f, g: S.append((t, f, g))
add(0, LV / "boom.wav", .32); add(0, LV / "swish.wav", .4)                      # BIG NEWS slams in on frame 0
add(K["teachers"] - .05, LV / "pop.wav", .4)
for w in ("spark1", "is1", "now1", "on1"): add(K[w] - .05, LV / "pop.wav", .16)
add(hit - 1.0, LV / "riser.wav", .45); add(hit - .32, LV / "whoosh.wav", .5)  # Claude tile flies in
add(hit, LV / "boom.wav", .6); add(hit, V3 / "thump.mp3", .55); add(hit + .06, V3 / "shimmer.mp3", .22); add(hit + .2, LV / "ding.wav", .26)
add(split, LV / "whoosh.wav", .4)
for i, t in enumerate(blocks): add(t, V3 / "thump.mp3", .45); add(t + .02, KIT / "snap.wav", .35)
for i in range(3):
    add(go[i] - .28, LV / "whoosh.wav", .42); add(dock[i] + .3, KIT / "snap.wav", .3); add(card[i], LV / "swish.wav", .35)
    if i: add(go[i] - .32, LV / "swish.wav", .3)                               # previous card leaves
# step 1: custom connector card
add(K["add"] - .05, LV / "pop.wav", .3); add(click0, LV / "click.wav", .55); add(click0 + .08, LV / "swish.wav", .35)
for i in range(9): add(K["custom"] - .05 + i * (K["connE"] - K["custom"] + .1) / 9, LV / f"key{i % 3 + 1}.wav", .26)
add(K["paste"], KIT / "snap.wav", .45); add(K["paste"] + .02, LV / "swish.wav", .25)
add(K["spark3"] - .08, LV / "pop.wav", .38); add(click, LV / "click.wav", .6); add(click + .1, KIT / "success.wav", .35)
# step 2: real screen cuts
add(K["pdf"] - .15, KIT / "snap.wav", .4)
for i in range(10): add(K["ask"] - .5 + i * .056, LV / f"key{i % 3 + 1}.wav", .22)
add(K["quiz"] - .24, LV / "enter.wav", .4); add(K["quiz"] - .2, LV / "swish.wav", .3); add(K["quiz"] - .1, LV / "pop.wav", .25)
# step 3: real screen cuts
add(K["host"] + .4, LV / "enter.wav", .4); add(K["host"] + .45, LV / "swish.wav", .3)
add(K["pin"] - .12, KIT / "snap.wav", .4); add(K["pin"] - .05, LV / "ding.wav", .2)
add(K["pin"] + .42, LV / "whoosh.wav", .3)
for i in range(5): add(K["cls"] - .1 + i * .07, LV / f"key{i % 3 + 1}.wav", .22)
add(K["plays"] - .05, LV / "click.wav", .5); add(K["plays"], KIT / "success.wav", .35); add(K["plays"] + .05, LV / "pop.wav", .3)
add(endIn - .3, LV / "whoosh.wav", .5)
for i in range(5): add(endIn + i * .09 + .23, V3 / "thump.mp3", .32)
add(land, LV / "boom.wav", .45); add(land + .05, V3 / "shimmer.mp3", .25)
add(K["edge"] - .12, LV / "pop.wav", .35); add(K["now6"] - .4, LV / "whoosh.wav", .35); add(K["now6"] + .1, V3 / "thump.mp3", .35)
add(ctaIn, LV / "swish.wav", .4); add(ctaIn + .15, LV / "boom.wav", .35); add(ctaIn + .2, KIT / "success.wav", .35)
add(K["bio"] + .2, V3 / "shimmer.mp3", .3)
add(K["and6"] - .3, LV / "whoosh.wav", .4); add(K["best"] - .12, LV / "pop.wav", .4)                    # free beat
add(K["free"] - .45, LV / "riser.wav", .35); add(K["free"] - .08, LV / "boom.wav", .55); add(K["free"] - .08, V3 / "thump.mp3", .5)
add(K["free"], KIT / "success.wav", .45); add(K["free"] + .05, V3 / "shimmer.mp3", .25)
for i in range(8): add(K["free"] + .05 + i * .06, LV / "pop.wav", .12)
add(ctaIn + .35, LV / "pop.wav", .4)                                          # FREE corner sticker
fx = np.zeros((N, 2))
for t, f, g in S: put(fx, load(f), t, g * .8)
fx *= (10 ** (-7 * duck / 20))[:, None]; fx[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
out = vo + mu + fx; raw = pathlib.Path("D:/hf-tmp/mix10.f32"); out.astype(np.float32).tofile(raw)
I = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]; LIM = "alimiter=limit=0.6:level=false:attack=3:release=60"
def lufs(af): e = subprocess.run(["ffmpeg", "-hide_banner", *I, "-af", af + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(json.loads(re.search(r"\{[^{}]*\}", e).group())["input_i"])
g = 0; chain = lambda g: f"{LIM},volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample={SR}"
for _ in range(3): g += -14 - lufs(chain(g))
subprocess.run(["ffmpeg", "-v", "error", "-y", *I, "-af", chain(g), "-c:a", "pcm_s24le", str(OUT / "mix.wav")], check=True); raw.unlink()
print(f"voice {rms(vo[mask]):.1f} dB, music {rms(mu[mask]):.1f}, effects {rms(fx[mask]):.1f} under speech | gain {g:.1f} | effects {len(S)} | join {join:.2f}, end hit off by {slip * 1000:.0f} ms | length {N / SR:.2f}")
