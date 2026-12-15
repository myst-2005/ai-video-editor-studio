"""Music bed timed to the film: tiles land at 4.5, app at 10.8, crowd lights up at 19.4, sign at 22.7. -> sound/music.mp3"""
import pathlib, requests
R = pathlib.Path(__file__).resolve().parent.parent
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(pathlib.Path.home() / ".claude/skills/launch-video/.env") if l.startswith("ELEVENLABS_API_KEY"))
S = lambda n, ms, pos, neg: {"section_name": n, "duration_ms": ms, "lines": [], "positive_local_styles": pos, "negative_local_styles": neg}
plan = {"positive_global_styles": ["uplifting cinematic electronic", "modern brand film", "sparse underscore that leaves room for a voiceover", "soft muted plucks", "light Indian percussion accents", "crisp punchy drums", "polished mix", "instrumental", "120 bpm", "D major"],
        "negative_global_styles": ["vocals", "singing", "lead melody", "busy arpeggio", "lo-fi", "cheesy", "horror", "dubstep", "ukulele", "whistling"],
        "sections": [
            S("Lost", 4500, ["restless ticking plucks", "low pulsing bass", "uncertain", "rising tension into the next section"], ["full drums", "happy"]),
            S("Answer", 7400, ["impact on the downbeat", "warm bright chords open up", "gentle pulse", "light claps and shakers", "hopeful"], ["heavy drums", "dark"]),
            S("App", 9000, ["full driving kick and claps", "bouncy bass", "simple short chord stabs", "energetic", "confident"], ["quiet", "breakdown"]),
            S("Crowd", 3200, ["biggest moment", "wide anthemic chords", "big celebratory drums with dhol accents"], ["breakdown", "silence"]),
            S("Credit", 5600, ["one strong final hit then drums stop", "warm sustained resolved chord", "soft pad", "rings out to silence"], ["new build up", "heavy drums"])]}
r = requests.post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", headers={"xi-api-key": KEY}, json={"composition_plan": plan, "model_id": "music_v1"}, timeout=600)
print(r.status_code, r.headers.get("content-type"), len(r.content))
if r.ok: (R / "sound/music.mp3").write_bytes(r.content)
else: print(r.text[:600])
