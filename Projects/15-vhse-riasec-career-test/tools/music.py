"""Music bed: ElevenLabs music API with a composition plan timed to the reel (build -> lift at the phone shots -> warm end).
usage: python -X utf8 -I tools/music.py -> sound/music.mp3"""
import json, pathlib, requests
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "build/timing.json", encoding="utf-8"))
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(pathlib.Path.home() / ".claude/skills/launch-video/.env") if l.startswith("ELEVENLABS_API_KEY"))
a, b, f, c = T["splitB"], T["splitF"] - T["splitB"], T["splitC"] - T["splitF"], T["total"] - T["splitC"] + 1.0
plan = {"positive_global_styles": ["uplifting cinematic electronic", "inspiring education and future", "modern tech brand film", "warm synth pads",
                                   "crisp punchy drums", "polished mix", "instrumental", "118 bpm", "C major"],
        "negative_global_styles": ["vocals", "singing", "lo-fi", "cheesy", "dark horror", "dubstep", "acoustic guitar"],
        "sections": [
            {"section_name": "Question", "duration_ms": int(a * 1000), "lines": [],
             "positive_local_styles": ["curious plucked synth arpeggio", "soft pulsing bass", "light ticking hi-hats", "gradually building",
                                       "hopeful", "riser in the last 3 seconds"], "negative_local_styles": ["full drums", "big drop"]},
            {"section_name": "App", "duration_ms": int(b * 1000), "lines": [],
             "positive_local_styles": ["impact hit on the downbeat", "energetic driving kick and claps", "bright synth arps", "uplifting", "confident"],
             "negative_local_styles": ["quiet", "slow build"]},
            {"section_name": "Fair", "duration_ms": int(f * 1000), "lines": [],
             "positive_local_styles": ["same groove continues", "warm emotional lift", "bright piano chords over the beat", "proud", "celebratory"],
             "negative_local_styles": ["breakdown", "silence", "new genre"]},
            {"section_name": "Partners", "duration_ms": int(c * 1000), "lines": [],
             "positive_local_styles": ["drums thin out", "warm wide pad", "proud resolved chord", "gentle bell melody", "fades to silence"],
             "negative_local_styles": ["new build up", "heavy drums"]}]}
r = requests.post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", headers={"xi-api-key": KEY},
                  json={"composition_plan": plan, "model_id": "music_v1"}, timeout=600)
print(r.status_code, r.headers.get("content-type"))
if r.ok and r.headers.get("content-type", "").startswith("audio"):
    (ROOT / "sound/music.mp3").write_bytes(r.content); print("saved", len(r.content), "sections", a, b, f, c)
else:
    print(r.text[:800])
