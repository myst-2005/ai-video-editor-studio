"""v5 (script v2, mlv2) music: ElevenLabs music API with a composition plan (tense build -> drop at ~23 s -> outro).
usage: python -X utf8 -I tools/music4.py  -> sound/v5/music_mlv2.mp3"""
import json, pathlib, requests
ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(pathlib.Path.home() / ".claude/skills/launch-video/.env")
           if l.startswith("ELEVENLABS_API_KEY"))
plan = {"positive_global_styles": ["modern cinematic electronic", "tech product launch", "deep sub bass", "crisp punchy drums",
                                   "polished mix", "instrumental", "112 bpm", "D minor"],
        "negative_global_styles": ["vocals", "singing", "lo-fi", "acoustic guitar", "piano ballad", "orchestral", "cheesy"],
        "sections": [
            {"section_name": "Tension", "duration_ms": 23500, "lines": [],
             "positive_local_styles": ["dark tense pulsing synth", "ticking clock hi-hat", "low drone", "sparse", "slowly building",
                                       "filtered", "riser in the last 4 seconds"],
             "negative_local_styles": ["full drums", "kick on every beat"]},
            {"section_name": "Drop", "duration_ms": 19000, "lines": [],
             "positive_local_styles": ["big impact hit on the downbeat", "energetic driving four-on-the-floor kick", "bright synth arps",
                                       "uplifting", "confident", "wide stereo"],
             "negative_local_styles": ["quiet intro", "slow build"]},
            {"section_name": "Outro", "duration_ms": 9000, "lines": [],
             "positive_local_styles": ["bright resolved synth chord", "drums drop out", "warm pad", "fades to silence"],
             "negative_local_styles": ["new melody", "build up"]}]}
r = requests.post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", headers={"xi-api-key": KEY},
                  json={"composition_plan": plan, "model_id": "music_v1"}, timeout=600)
print(r.status_code, r.headers.get("content-type"))
if r.ok and r.headers.get("content-type", "").startswith("audio"):
    (ROOT / "sound/v5/music_mlv2.mp3").write_bytes(r.content); print("saved", len(r.content))
else:
    print(r.text[:800])
