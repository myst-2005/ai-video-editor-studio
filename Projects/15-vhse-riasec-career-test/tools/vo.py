"""Nazil VO per line (ElevenLabs eleven_v3, cloned voice) + Scribe word timings.
usage: python -X utf8 -I tools/vo.py tts|stt [line numbers...]  -> vo/lines/lineNN.mp3 / .json"""
import json, sys, pathlib, urllib.request, uuid, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
import os
VOICES = {"nazil": "0naUOaPsJQjKMakakAA3", "ajay": "yK5OyHRDkLof80lsqkUP"}   # Nazil clone | Ajay - Engaging Malayalam (library)
VOICE = VOICES[os.environ.get("VOICE", "ajay")]
L = json.loads((ROOT / "data/lines.json").read_text(encoding="utf-8"))
OUT = ROOT / "vo/lines"

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())

def tts(i):
    body = json.dumps({"text": f"{L['tags'][i-1]} {L['say'][i-1]}", "model_id": "eleven_v3",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    p = OUT / f"line{i:02d}.mp3"; p.write_bytes(urllib.request.urlopen(req, timeout=180).read())
    print("tts", i, round(dur(p), 2), "s")

def stt(i):
    f = (OUT / f"line{i:02d}.mp3").read_bytes(); b = uuid.uuid4().hex
    parts = [f"--{b}\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\nscribe_v1\r\n".encode(),
             f"--{b}\r\nContent-Disposition: form-data; name=\"language_code\"\r\n\r\nmal\r\n".encode(),
             f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode() + f + b"\r\n",
             f"--{b}--\r\n".encode()]
    req = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=b"".join(parts),
                                 headers={"xi-api-key": KEY, "Content-Type": f"multipart/form-data; boundary={b}"})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    (OUT / f"line{i:02d}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("stt", i, "|", r.get("text"))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    picks = [int(x) for x in sys.argv[2:]] or range(1, len(L["say"]) + 1)
    for i in picks:
        (tts if sys.argv[1] == "tts" else stt)(i)
