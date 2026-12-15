"""ElevenLabs REST helper (needs ELEVENLABS_API_KEY).

  python eleven_api.py voices
  python eleven_api.py tts --text-file script.txt --voice Nazil --out vo/take_a.mp3 [--model ID]
  python eleven_api.py stt --audio vo/take_a.mp3 --out vo/take_a.words.json

Word timings are written as {"words": [{"i", "text", "start", "end"}]} (seconds), the format
fit_vo.py reads. Settings follow Nazil's voice: stability 0.5, similarity 0.75, speed 1.0.
Written against the public API; if an endpoint or model name differs on the account, the error is
printed as-is so you can adjust or use the browser route.
"""
import argparse, base64, json, os, re, sys, uuid, urllib.request, urllib.error

API = "https://api.elevenlabs.io"


def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        sys.exit("ELEVENLABS_API_KEY is not set. Ask Nazil for it or use the browser route.")
    return k


def call(method, path, body=None, headers=None, raw=False):
    h = {"xi-api-key": key(), "Accept": "application/json"}
    h.update(headers or {})
    data = None
    if body is not None and not isinstance(body, (bytes, bytearray)):
        data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    elif body is not None:
        data = body
    req = urllib.request.Request(API + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            b = r.read()
            return b if raw else json.loads(b)
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {method} {path} -> {e.code}: {e.read().decode(errors='replace')[:800]}")


def find_voice(name):
    vs = call("GET", "/v1/voices").get("voices", [])
    for v in vs:
        if v.get("name", "").strip().lower() == name.lower():
            return v["voice_id"]
    sys.exit(f"Voice '{name}' not found. Available: {[v.get('name') for v in vs]}")


def pick_model(explicit):
    if explicit:
        return explicit
    ids = [m.get("model_id", "") for m in call("GET", "/v1/models")]
    for tag in ("v4", "v3", "multilingual_v2"):
        hit = [i for i in ids if tag in i]
        if hit:
            return sorted(hit)[-1]
    return ids[0]


def words_from_alignment(al):
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, s0, e0, in_tag = [], "", None, None, False
    for c, a, b in zip(chars, st, en):
        if c == "[": in_tag = True
        if in_tag:
            if c == "]": in_tag = False
            continue
        if c.isspace():
            if cur: words.append((cur, s0, e0)); cur = ""
            continue
        if not cur: s0 = a
        cur += c; e0 = b
    if cur: words.append((cur, s0, e0))
    return [{"i": i, "text": w, "start": round(s, 3), "end": round(e, 3)} for i, (w, s, e) in enumerate(words)]


def cmd_tts(a):
    text = open(a.text_file, encoding="utf-8").read().replace("**", "").strip()
    vid = a.voice_id or find_voice(a.voice)
    model = pick_model(a.model)
    body = {"text": text, "model_id": model,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": 1.0}}
    r = call("POST", f"/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128", body)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "wb").write(base64.b64decode(r["audio_base64"]))
    al = r.get("normalized_alignment") or r.get("alignment")
    words = words_from_alignment(al) if al else []
    wj = re.sub(r"\.mp3$", "", a.out) + ".words.json"
    json.dump({"source": "tts-alignment", "model": model, "words": words}, open(wj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"model {model}; {len(text)} chars; audio -> {a.out}; {len(words)} words -> {wj}")


def cmd_stt(a):
    boundary = uuid.uuid4().hex
    audio = open(a.audio, "rb").read()
    last = None
    for model in ([a.model] if a.model else ["scribe_v2", "scribe_v1"]):
        parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\n{model}\r\n'.encode(),
                 f'--{boundary}\r\nContent-Disposition: form-data; name="timestamps_granularity"\r\n\r\nword\r\n'.encode(),
                 f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(a.audio)}"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode(),
                 audio, f"\r\n--{boundary}--\r\n".encode()]
        try:
            req = urllib.request.Request(API + "/v1/speech-to-text", data=b"".join(parts), method="POST",
                                         headers={"xi-api-key": key(), "Content-Type": f"multipart/form-data; boundary={boundary}"})
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            last = f"{e.code}: {e.read().decode(errors='replace')[:400]}"
            d = None
    if d is None:
        sys.exit(f"Speech-to-text failed: {last}")
    words = [w for w in d.get("words", []) if w.get("type", "word") == "word" and w.get("text", "").strip()]
    out = [{"i": i, "text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for i, w in enumerate(words)]
    json.dump({"source": "stt", "language": d.get("language_code"), "words": out}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(out)} words -> {a.out}")


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("voices")
    t = sp.add_parser("tts"); t.add_argument("--text-file", required=True); t.add_argument("--voice", default="Nazil")
    t.add_argument("--voice-id"); t.add_argument("--model"); t.add_argument("--out", required=True)
    s = sp.add_parser("stt"); s.add_argument("--audio", required=True); s.add_argument("--out", required=True); s.add_argument("--model")
    a = p.parse_args()
    if a.cmd == "voices":
        for v in call("GET", "/v1/voices").get("voices", []):
            print(v.get("voice_id"), "|", v.get("name"), "|", v.get("category"))
    elif a.cmd == "tts":
        cmd_tts(a)
    else:
        cmd_stt(a)


if __name__ == "__main__":
    main()
