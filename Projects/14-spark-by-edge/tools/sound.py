"""ElevenLabs music bed + SFX for the SPARK reel. usage: python -I tools/sound.py [names...]"""
import json, sys, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip() for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
OUT = ROOT / "sound"; OUT.mkdir(exist_ok=True)

MUSIC = ("46 second instrumental bed for an edtech Instagram reel, no vocals. "
         "0 to 18 seconds: hushed and slightly uneasy, sparse soft clock-like ticks, a low warm pad, "
         "a single muted piano note now and then, no drums, lots of space. "
         "At 18 seconds a clear bright lift: warm plucked synths, soft claps, gentle kick, "
         "optimistic modern lo-fi pop at 100 BPM, light and friendly, never loud. "
         "From 42 seconds it resolves on a clean final chord that rings out to 46 seconds.")

SFX = {
    "pop": ("soft friendly UI pop notification, short, clean", 0.6),
    "mute": ("everything goes quiet, soft low thud then a hushed downward air sweep, eerie silence", 1.5),
    "whoosh": ("fast soft airy whoosh transition, modern UI", 0.8),
    "tap": ("single light phone screen tap click", 0.5),
    "rise": ("soft rising shimmer swell building up to a reveal", 1.6),
    "ding": ("bright positive correct-answer chime, warm, short", 1.0),
    "spark": ("tiny electric spark crackle then a warm bright sparkle shimmer, logo reveal", 1.4),
}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=600).read()


if __name__ == "__main__":
    names = sys.argv[1:] or ["music", *SFX]
    for n in names:
        if n == "music":
            data = post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",
                        {"prompt": MUSIC, "music_length_ms": 46000, "model_id": "music_v1"})
        else:
            text, dur = SFX[n]
            data = post("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                        {"text": text, "duration_seconds": dur, "prompt_influence": 0.6})
        (OUT / f"{n}.mp3").write_bytes(data)
        print(n, len(data))
