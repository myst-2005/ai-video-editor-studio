# Mixes assets/audio/soundtrack.wav: VO (with the quiet beat), music (drop + lift), effects on visible actions.
import json, os, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import REGIONS
REG = sys.argv[1] if len(sys.argv) > 1 else "master"
RG = REGIONS[REG]
OUTN = "soundtrack.wav" if REG == "master" else f"soundtrack_{REG}.wav"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
K = json.load(open(os.path.join(ROOT, "data", "timeline.json" if REG == "master" else f"timeline_{REG}.json")))
C = K["C"]; FILM = K["FILM"]

def load(path, rate=1.0):
    af = f"aresample={SR}" if rate == 1.0 else f"asetrate={int(SR*rate)},aresample={SR}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def fade(a, fi=0.0, fo=0.0):
    a = a.copy(); n = len(a)
    if fi > 0: k = min(n, int(fi * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]
    if fo > 0: k = min(n, int(fo * SR)); a[n - k:] *= np.linspace(1, 0, k)[:, None]
    return a
OUT = np.zeros((int((FILM + 0.5) * SR), 2), np.float32)
def place(a, t, gain_db=0.0):
    i = int(round(t * SR))
    if i < 0: a = a[-i:]; i = 0
    j = min(len(OUT), i + len(a)); OUT[i:j] += a[: j - i] * db(gain_db)
def seg(a, t0, t1): return a[int(t0 * SR): int(t1 * SR)]

A = lambda p: os.path.join(ROOT, "assets", p)
# ---- voice
vo = load(A("vo-takes/take_a.mp3"))
vo = vo / (np.sqrt(np.mean(vo[np.abs(vo).max(axis=1) > 0.01] ** 2)) + 1e-9) * db(-19)  # speech RMS -> -19 dBFS
if RG["vo"]:
    # swap the "needs you" line for this region's take, first word landing on 10.82 s like the master
    rv = load(A("vo-takes/region_a.mp3"))
    rv = rv / (np.sqrt(np.mean(rv[np.abs(rv).max(axis=1) > 0.01] ** 2)) + 1e-9) * db(-19)
    rd = json.load(open(os.path.join(ROOT, "data", "region_a_eng.json"), encoding="utf-8"))
    first = min(w["start_time"] for s_ in rd["segments"] for w in s_["words"] if w["text"].strip() and w["start_time"] >= RG["vo"][0])
    v0, v1 = RG["vo"]
    i0, i1 = int(10.55 * SR), int(17.10 * SR)
    vo[i0:i1] = 0
    chunk = fade(rv[int(v0 * SR): int(v1 * SR)], 0.03, 0.06)
    j = int((10.82 - (first - v0)) * SR)
    vo[j: j + len(chunk)] += chunk[: len(vo) - j]
place(fade(seg(vo, 0, 22.40), 0, 0.05), 0.0)
place(fade(seg(vo, 22.40, len(vo) / SR), 0.03, 0.2), 22.40 + 2.2)
# ---- music: groove to the quiet beat, cut, then the fuller return as the mascot lands
mu = load(A("audio/music_clean_signal.wav"))
mu = mu / (np.sqrt(np.mean(mu ** 2)) + 1e-9) * db(-33)
place(fade(seg(mu, 0, C["s15"] + 0.05), 0.0, 0.18), 0.0)
mb = seg(mu, 28.1, 49.0)
place(fade(mb, 0.06, 1.2), 24.6, 3.5)
# ---- quiet beat: low hum + exhale
hum = load(A("sfx/el_hum_exhale.wav"))
place(fade(seg(hum, 0.9, 4.4), 0.25, 0.9), C["s15"], 17.0)

# ---- effects
fx = {k: {} for k in ["whoosh", "kwhoosh", "ping", "pop", "tick", "snap", "thump", "success", "chime"]}
SRC = {"whoosh": "el_whoosh.wav", "kwhoosh": "kit_whoosh.wav", "ping": "el_ping.wav", "pop": "pop.wav", "tick": "tick.wav", "snap": "snap.wav",
       "thump": "thump.wav", "success": "success.wav", "chime": "el_myst_chime.wav"}
def sfx(name, t, g=0.0, rate=1.0):
    key = round(rate, 3)
    if key not in fx[name]: fx[name][key] = load(A("sfx/" + SRC[name]), rate)
    place(fx[name][key], t, g)

WR = [1.0, 1.1, 0.92, 1.05, 0.96]
cuts = [C["s5"], C["s8"], C["s9"], C["s10"], C["s11"], C["s12"], C["s13"], C["s14"], C["s17"], C["s18"], C["s19"], C["s20"], C["s21"], C["s24"]]
for k, t in enumerate(cuts):
    r = WR[k % len(WR)]
    sfx("whoosh", t - 0.53 / r + 0.03, -9, r)
sfx("whoosh", 0.0, -14, 0.85)                      # opening focus pull
sfx("kwhoosh", C["s22"] - 0.05, -6); sfx("kwhoosh", C["s23"] - 0.05, -6)
# business pings (pitched per business)
PR = [1.0, 1.12, 1.26, 0.89]
for i, t in enumerate(K["CHIP_T"]): sfx("ping", t + 0.03, -10, PR[i])
for i, t in enumerate(K["WCARD_T"]): sfx("ping", t + 0.03, -9, PR[i])
# pile-up: pings stack faster and overlap
for i in range(10): sfx("ping", C["s12"] + i * 0.055 + 0.03, -15 + i * 0.4, PR[i % 4] * (1 + 0.02 * i))
rng = np.random.default_rng(7)
for i in range(10): sfx("ping", C["s13"] + 0.07 + i * 0.11, -13, float(rng.choice([0.84, 0.95, 1.06, 1.18, 1.3])))
# arrow world
sfx("thump", C["s6"] + 0.02, -8); sfx("kwhoosh", C["s6"], -8)
# big question bubble
sfx("pop", 20.74, -9, 0.9)
# MYST chime: swell through the quiet beat, peak on the landing (+0.9 s into its clip -> peak 2.1 s)
sfx("chime", 24.92 - 2.12, -1.0)
sfx("thump", 24.92, -10, 0.8)
# green worlds
absorb = [K["T_REPORTED"] + 0.1, K["T_REPORTED"] + 0.42, K["T_ONEP"], K["T_PLACE"]]
for i, t in enumerate(absorb): sfx("pop", t + 0.03, -10, 1.0 + 0.1 * i)
for i, t in enumerate([K["T_MYST"], K["T_AI"], K["T_WATCHES"], K["T_ALL"]]): sfx("snap", t + 0.02, -8, 1.0 + 0.08 * i)
for i, t in enumerate([K["T_SALES"], K["T_STAFF"], K["T_STOCK"], K["T_PROB"]]): sfx("tick", t + 0.07, -4, 1.0 + 0.06 * i)
# solution: cube into the phone, dashboard
T_HIT = K["T_MORNING"] - 0.25
sfx("kwhoosh", C["s21"] + 0.3, -7, 0.9)
sfx("success", T_HIT + 0.02, -8)
for i in range(4): sfx("tick", T_HIT + 0.24 + i * 0.12, -12, 1.1 + 0.05 * i)
sfx("thump", C["s23"] + 0.14, -12, 0.9)
# end card
sfx("pop", K["T_DM"] - 0.02, -8); sfx("ping", K["T_GROUP"] + 0.0, -8, 1.0)

# ---- write + loudness
tmp = os.path.join(ROOT, "data", "mix_raw.wav")
OUT = OUT[: int(FILM * SR)]
import wave
pcm = np.clip(OUT, -1, 1)
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((pcm * 32767).astype("<i2").tobytes())
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(meas[meas.rfind("{"):meas.rfind("}")+1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample={SR}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", A("audio/" + OUTN)], check=True)
print("raw I", js["input_i"], "TP", js["input_tp"], "->", A("audio/" + OUTN))
