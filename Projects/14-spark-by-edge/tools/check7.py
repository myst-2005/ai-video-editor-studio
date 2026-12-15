"""Transcribe the finished v7 mixes: python -X utf8 -I tools/check7.py"""
import importlib.util, json, pathlib, subprocess, sys, urllib.request, uuid
R = pathlib.Path(__file__).resolve().parent.parent; sys.stdout.reconfigure(encoding="utf-8")
s = importlib.util.spec_from_file_location("vo5", R / "tools/vo5.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
for l, c in (("en", "eng"), ("ml", "mal"), ("hi", "hin")):
    f = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(R / f"sound/v7/{l}.wav"), "-b:a", "128k", "-f", "mp3", "-"]); b = uuid.uuid4().hex
    P = "".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{x}\r\n' for k, x in (("model_id", "scribe_v1"), ("language_code", c), ("tag_audio_events", "false"))).encode()
    body = P + f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode() + f + f"\r\n--{b}--\r\n".encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, headers={"xi-api-key": v.KEY, "Content-Type": f"multipart/form-data; boundary={b}"}), timeout=180).read())
    w = [x for x in r["words"] if x["type"] == "word"]; print(l, "|", r["text"], "| last word ends", w[-1]["end"])
