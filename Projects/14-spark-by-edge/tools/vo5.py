"""v5 Malayalam voiceover (Namitha, eleven_v3) + Scribe check + back-to-back preview.
usage: python -X utf8 -I tools/vo5.py tts|stt|mix [line numbers...]
"""
import json, sys, pathlib, urllib.request, uuid, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip() for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
VOICE = "YC7kIECPG5vM2RiP22Rd"   # Namitha - Young Malayalam
TAGS = ["[curious]", "[thoughtful]", "[curious]", "[sighs]", "[worried]", "[sighs]",
        "[excited]", "[cheerfully]", "[confident]", "[warmly]", "[excited]"]
LINES = json.loads((ROOT / "data/v5_lines.json").read_text(encoding="utf-8"))
OUT = ROOT / "vo/v5/ml"
GAP = 0.35   # silence between lines in the preview
SPEED = 1.12  # v4 reels play the voice at 1.12x


def tts(i):
    body = json.dumps({"text": f"{TAGS[i - 1]} {LINES[i - 1]}", "model_id": "eleven_v3",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    (OUT / f"line{i:02d}.mp3").write_bytes(urllib.request.urlopen(req, timeout=180).read())
    print("tts", i, "ok", round(dur(OUT / f"line{i:02d}.mp3"), 2))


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
    print(f"stt {i:2d} | {r.get('text')}")


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode().strip())


def mix():
    """Trim each line's edge silence, join with GAP, loudnorm -16. Writes 1.0x and 1.12x previews."""
    n = len(LINES); inputs, filt = [], []
    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    for i in range(1, n + 1):
        inputs += ["-i", str(OUT / f"line{i:02d}.mp3")]
        filt.append(f"[{i-1}]{trim},apad=pad_dur={GAP}[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(1, n + 1)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-16:TP=-1.5[m]")
    wav = OUT.parent / "spark_v5_vo_ml.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]",
                    "-ar", "44100", str(wav)], check=True)
    base = OUT.parent / "spark_v5_vo_ml.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-b:a", "192k", str(base)], check=True)
    fast = OUT.parent / "spark_v5_vo_ml_1.12x.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(base), "-af", f"atempo={SPEED}",
                    "-b:a", "192k", str(fast)], check=True)
    for i in range(1, n + 1):
        print(f"line {i:2d}  {dur(OUT / f'line{i:02d}.mp3'):5.2f} s (raw)")
    print(f"preview 1.0x  {dur(base):5.2f} s -> {base}")
    print(f"preview {SPEED}x {dur(fast):5.2f} s -> {fast}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1]
    picks = [int(x) for x in sys.argv[2:]] or range(1, len(LINES) + 1)
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "mix":
        mix()
    else:
        for i in picks:
            (tts if mode == "tts" else stt)(i)
