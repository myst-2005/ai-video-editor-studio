"""Spark tutorial voiceover in Nazil's cloned voice (English), with character timings.
usage: python -X utf8 -I tools/vo.py [line numbers]   -> vo/lineNN.mp3 + vo/lineNN.json (words with start/end)"""
import base64, json, pathlib, subprocess, sys, urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip() for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
VOICE = "0naUOaPsJQjKMakakAA3"   # Nazil (cloned)
OUT = R / "vo"; OUT.mkdir(exist_ok=True)
LINES = json.loads((R / "data/lines.json").read_text(encoding="utf-8"))


def tts(i):
    prev = LINES[i - 2] if i > 1 else ""
    nxt = LINES[i] if i < len(LINES) else ""
    body = json.dumps({"text": LINES[i - 1], "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.85, "style": 0.15, "use_speaker_boost": True, "speed": 1.0}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192",
                                 data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    (OUT / f"line{i:02d}.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
    a = r["alignment"]; words, cur = [], None
    for ch, s, e in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.isspace():
            cur = None; continue
        if cur is None:
            cur = {"text": "", "start": s, "end": e}; words.append(cur)
        cur["text"] += ch; cur["end"] = e
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(OUT / f"line{i:02d}.mp3")]).decode())
    (OUT / f"line{i:02d}.json").write_text(json.dumps({"text": LINES[i - 1], "dur": d, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{i:2d} {d:5.2f}s  {LINES[i - 1][:70]}")


if __name__ == "__main__":
    for i in ([int(x) for x in sys.argv[1:]] or range(1, len(LINES) + 1)):
        tts(i)
