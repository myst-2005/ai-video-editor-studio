"""Apple-style music bed + soft UI SFX for the v3 reel (ElevenLabs). usage: python -I tools/sound3.py [names...]"""
import json, sys, urllib.request, pathlib, concurrent.futures as cf

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip() for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
OUT = ROOT / "sound/v3"; OUT.mkdir(parents=True, exist_ok=True)

MUSIC = ("54 second minimal instrumental for a premium Apple-style product film, no vocals, no drums at first. "
         "0 to 20 seconds: very sparse, quiet felt piano single notes with long silences and a soft low pad, "
         "slightly melancholic, lots of air. "
         "At 20 seconds a gentle lift: a soft warm electronic pulse at 92 BPM, clean muted plucks, "
         "light subtle percussion, optimistic and calm, elegant and minimal, never loud or busy. "
         "From 48 seconds it resolves on one clean warm chord that rings out to the end.")

SFX = {
    "tick":   ("very soft subtle UI tick, tiny clean click, minimal Apple interface sound", 0.5),
    "tap":    ("soft glass touchscreen tap, short clean click, premium phone UI", 0.5),
    "chime":  ("soft elegant glass chime, single warm bell tone, premium success notification, gentle", 1.6),
    "swish":  ("very soft gentle air swish, subtle and smooth transition, quiet", 0.8),
    "thump":  ("deep soft cinematic sub bass hit with a short warm tail, minimal, clean", 1.5),
    "off":    ("soft muted UI switch-off sound, tiny low blip going down", 0.5),
    "type":   ("three quick soft keyboard key clicks, minimal, quiet", 0.6),
    "shimmer":("soft airy rising shimmer, delicate, short, elegant reveal", 1.4),
}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=600).read()


def make(n):
    if n == "music":
        data = post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",
                    {"prompt": MUSIC, "music_length_ms": 54000, "model_id": "music_v1"})
    else:
        text, dur = SFX[n]
        data = post("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                    {"text": text, "duration_seconds": dur, "prompt_influence": 0.6})
    (OUT / f"{n}.mp3").write_bytes(data)
    return n, len(data)


if __name__ == "__main__":
    names = sys.argv[1:] or ["music", *SFX]
    with cf.ThreadPoolExecutor(5) as ex:
        for n, size in ex.map(make, names):
            print(n, size)
