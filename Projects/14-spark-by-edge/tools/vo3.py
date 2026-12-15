"""v3 voiceover in three languages (ElevenLabs eleven_v3) + Scribe check + beat-timed preview mix.
usage: python -X utf8 -I tools/vo3.py tts|stt|mix <lang> [line numbers...]   lang = ml | en | hi
"""
import json, sys, pathlib, urllib.request, uuid, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = pathlib.Path.home() / ".claude/skills/launch-video/.env"
KEY = next(l.split("=", 1)[1].strip() for l in ENV.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
VOICES = {"ml": "YC7kIECPG5vM2RiP22Rd",   # Namitha - Young Malayalam
          "en": "2zRM7PkgwBPiau2jvVXc",   # Monika Sogam - Deep and Natural (Indian English)
          "hi": "1qEiC6qsybMkmnNdVMbK"}   # Monika Sogam - Calm and Natural (Hindi)
VOICES_M = {"ml": "yK5OyHRDkLof80lsqkUP",   # Ajay - Engaging Malayalam tone
            "en": "bajNon13EdhNMndG3z05",   # Viraj - Energetic and Confident (Indian English)
            "hi": "FmBhnvP58BK0vz65OOj7"}   # Viraj - Energetic, Clear Narrator (Hindi)
# dual voice: F = teacher's problem + warm moments, M = Spark reveal + product beats
SPK = ["F", "F", "F", "F", "M", "M", "M", "M", "F", "M", "F"]
# eleven_v3 audio tags (not spoken) for emotion, per line
TAGS = ["[curious]", "[sighs]", "[frustrated]", "[worried]", "[excited]", "[confident]", "[cheerfully]",
        "[excited]", "[warmly]", "[excited]", "[warmly]"]
STT_LANG = {"ml": "mal", "en": "eng", "hi": "hin"}
BEATS = [4, 4.5, 4.5, 4.5, 6, 4, 4, 4, 4, 6]   # beat lengths from script-v3-apple.md
LINES = json.loads((ROOT / "data/v3_lines.json").read_text(encoding="utf-8"))


def tts(lang, i, out):
    voice = VOICES_M[lang] if SPK[i - 1] == "M" else VOICES[lang]
    body = json.dumps({"text": f"{TAGS[i - 1]} {LINES[lang][i - 1]}", "model_id": "eleven_v3",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    (out / f"line{i:02d}.mp3").write_bytes(urllib.request.urlopen(req, timeout=180).read())
    print("tts", lang, i, "ok", dur(out / f"line{i:02d}.mp3"))


def stt(lang, i, out):
    f = (out / f"line{i:02d}.mp3").read_bytes(); b = uuid.uuid4().hex
    parts = [f"--{b}\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\nscribe_v1\r\n".encode(),
             f"--{b}\r\nContent-Disposition: form-data; name=\"language_code\"\r\n\r\n{STT_LANG[lang]}\r\n".encode(),
             f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode() + f + b"\r\n",
             f"--{b}--\r\n".encode()]
    req = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=b"".join(parts),
                                 headers={"xi-api-key": KEY, "Content-Type": f"multipart/form-data; boundary={b}"})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    (out / f"line{i:02d}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("stt", lang, i, "|", r.get("text"))


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode().strip())


def mix(lang, out):
    """Lay each line at its beat start (+0.3 s) so the take can be heard at reel pacing."""
    t, inputs, filt, report, prev_end = 0.0, [], [], [], 0.0
    for i, beat in enumerate(BEATS, 1):
        p = out / f"line{i:02d}.mp3"; d = dur(p)
        start = max(t + 0.3, prev_end + 0.45)   # never overlap the previous line
        t = max(t, start - 0.3); prev_end = start + d
        report.append(f"{i:2d} start {start:5.2f}  len {d:4.2f}  beat {beat}")
        inputs += ["-i", str(p)]
        filt.append(f"[{i-1}]adelay={int(start*1000)}|{int(start*1000)}[a{i}]")
        t += beat
    t = max(t, prev_end + 1.0)
    filt.append("".join(f"[a{i}]" for i in range(1, 11)) + f"amix=inputs=10:normalize=0,apad,atrim=0:{t}[m]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]",
                    "-ar", "44100", str(out.parent / f"spark_v3_vo_{lang}.wav")], check=True)
    print("\n".join(report)); print("mix ->", out.parent / f"spark_v3_vo_{lang}.wav", f"({t:.1f} s)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode, lang = sys.argv[1], sys.argv[2]
    picks = [int(x) for x in sys.argv[3:]] or range(1, len(LINES[lang]) + 1)
    out = ROOT / "vo/v3" / lang; out.mkdir(parents=True, exist_ok=True)
    if mode == "mix":
        mix(lang, out)
    else:
        for i in picks:
            (tts if mode == "tts" else stt)(lang, i, out)
