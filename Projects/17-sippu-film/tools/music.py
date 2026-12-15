"""Music timed to the film: phone lands 5.0, finish line 12.3, call to action 20.6 -> sound/music.mp3"""
import pathlib, requests
R = pathlib.Path(__file__).resolve().parent.parent
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(pathlib.Path.home() / ".claude/skills/launch-video/.env") if l.startswith("ELEVENLABS_API_KEY"))
S = lambda n, ms, pos, neg: {"section_name": n, "duration_ms": ms, "lines": [], "positive_local_styles": pos, "negative_local_styles": neg}
plan = {"positive_global_styles": ["playful high-energy electronic pop", "bright arcade game synths", "Kerala chenda drum accents", "punchy kick and claps", "bouncy bass", "festival feel", "polished ad mix", "instrumental", "130 bpm"],
 "negative_global_styles": ["vocals", "singing", "lo-fi", "sad", "horror", "ukulele", "whistling"],
 "sections": [S("Tease", 5000, ["light plucky groove", "curious playful bass", "small build into the next section"], ["full drums"]),
  S("Game", 7300, ["big drop on the downbeat", "fast driving arcade lead", "racing energy", "rising excitement"], ["quiet", "breakdown"]),
  S("Crowd", 8300, ["impact on the downbeat", "biggest celebratory moment", "chenda melam drums with wide chords"], ["silence"]),
  S("Contact", 6400, ["confident groove", "warm bright chords", "one clean final hit", "rings out"], ["new build up"])]}
r = requests.post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", headers={"xi-api-key": KEY}, json={"composition_plan": plan, "model_id": "music_v1"}, timeout=600)
print(r.status_code, len(r.content))
if r.ok: (R / "sound/music.mp3").write_bytes(r.content)
else: print(r.text[:600])
