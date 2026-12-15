---
name: nazil-voice-reel
description: Make a finished Instagram reel (1080x1920 MP4) from a Malayalam/Manglish script in Nazil's cloned ElevenLabs voice, with HyperFrames motion graphics or a 3D (Three.js) scene synced word-by-word to the voice, music + sound effects, a short Instagram caption, and optional WhatsApp delivery. Use this skill whenever Nazil pastes a script (Malayalam, English or mixed) and asks for a video, reel, voiceover, "use my voice", "make it 3D", motion graphics, an explainer or a story video; when he wants to redo the voiceover, change the hook, add visuals, rebrand, or "send it on WhatsApp"; and for MYST Edge reels as well as his personal page. Trigger even if he only says "make video with this script" or "anothe rvidoe need 3d using my voice over".
---

# Nazil voice reel

One script in, one finished reel out: voiceover in Nazil's cloned voice, visuals that follow
the voice word by word, sound, caption, delivery. This skill holds the workflow and what
Nazil has asked for again and again. It sits on top of the `hyperframes` skill (render
contract, CLI) — load that too when building the composition.

## What Nazil cares about (learned the hard way)

- **The picture says what the voice says.** On-screen text is the spoken line (translated to
  short English), appearing on the word it belongs to. A visual that tells a different story
  from the voiceover gets rejected ("the visual is one thing and the voice over is one thing").
- **Frame 0 is the hook.** The first frame is the thumbnail and people skip fast: the opening
  line must be readable at 0.0 s with motion from frame 0 (snap zoom / fly-in). Lines not yet
  spoken can sit dimmed and light up on their words — never an empty half-built card.
- **A new visual every ~3 seconds, so it feels like a journey.** Camera keeps travelling, new
  cards, tags, rings, plaques, lights switching on. No shot holds still for long.
- **Use the script exactly.** Never rewrite his words. Only spell things the voice would
  misread (numbers → words, `MYST` → `Myst`, `3S` → `three S`) and add light tone tags
  (`[curious]`, `[excited]`, `[thoughtful]`) — tags are not spoken. Remove markdown `**`.
- **He iterates on the script.** If he pastes a new version mid-way, stop and use the newest;
  don't finish the old one. Keep earlier takes in `vo-takes/unused/`.
- **Branding depends on who the reel is for** (see `references/brands.md`). Personal page =
  "Nazil." wordmark, warm museum palette, no MYST anything. MYST Edge content = MYST navy/violet
  liquid glass + logo. Ask in one question if it's unclear.
- **Facts are checked.** Real events, names, numbers: two independent sources, written to
  `sources.md`. Show nothing stronger than the sources (no invented quotes, handles, view counts,
  dates you can't confirm). Images: public domain or properly licensed (Wikimedia Commons),
  logged with links.
- **Captions: short English** unless he asks otherwise. Credit any CC BY sound in the caption.
- **Keep him posted in plain words**, and show frames you checked — he reads results, not logs.

## Workflow

### 1. Set up
Project folder: `D:\AI VIDEO EDTIOR\Projects\<nn>-<slug>\` on his PC (or any working folder in
the cloud). `npx hyperframes init <dir> --example blank --non-interactive --skip-skills`, then
copy what you need from this skill's `assets/` (sfx, music, brand). Vertical 1080x1920, 30 fps,
45–70 s unless he says otherwise.

### 2. Voiceover (Nazil's cloned voice)
Voice **"Nazil"**, Eleven v4, stability 50, similarity 75, speed 1.0. Two routes —
`references/voice-elevenlabs.md` has the details and gotchas:
- **API** (cloud or any device with `ELEVENLABS_API_KEY`): `python scripts/eleven_api.py tts`
  writes the MP3 and word timings in one call.
- **Browser** (his Chrome via Claude in Chrome, signed in at elevenlabs.io): paste, generate,
  download both takes, then Speech to Text → Export JSON for word timings.
Pick the take that fits the length; report characters used.

### 3. Word timings → film timeline
- Timings from the API, or the Speech-to-Text JSON export. If neither is reachable,
  `python scripts/pause_map.py` maps each script sentence onto the audio's pauses and estimates
  words inside sentences by length (say which moments are estimates).
- `python scripts/fit_vo.py` trims long pauses (keeps dramatic ones you name), applies at most
  ~9% speed-up to hit a target length, and writes `data/timing.json` with every word's time on
  the final film. Never speed up more than ~9–10% — Malayalam gets hard to follow; let the film
  run longer instead and say so.

### 4. Plan beats on the words
List each sentence → what is on screen → which word triggers it. Check the ~3 s rule across the
whole timeline. Write the plan to him briefly as a table before building when it's a new film.

### 5. Build
- **2D liquid glass** (MYST style, product/process stories): see
  `assets/examples/liquid-glass-reel-build.py` (a generator that derives every time from
  `timing.json` and outputs 9:16 and 16:9).
- **3D** (when he asks for 3D, or the story is a place/object): Three.js in HyperFrames, drawn
  from time in an `hf-seek` listener. `references/hyperframes-3d.md` has the patterns and the
  pitfalls; `assets/examples/3d-gallery-journey.html` is a complete working reel (museum gallery
  journey with framed paintings, tags, rings, plaques, lens, dust, journey camera).
- Overlays: glass cards with GSAP; text sizes ≥28 px; keep text inside y 290–1260 on 9:16
  (Instagram covers the top and the caption area); real images never stretched.

### 6. Sound
`python scripts/mix.py mix.json` — VO on top, music ~18 dB under the VO (lift to ~10 dB under at
the big reveal), effects set by peak (−20 to −27 dBFS; impacts −13 to −16), ambience ~26 dB under,
master −14 LUFS, −1 dBTP. Effects on visible actions only (ticks on list items/cards, glass on
big cards, thump on a tag landing, riser/impact hit on the reveal, whoosh on camera moves —
sparingly). Bundled sounds and credits: `assets/sfx/CREDITS.md`.

### 7. Check, look, render
`npx hyperframes check` (fix errors; TikTok/Shorts-only safe-zone warnings are fine for Reels),
then snapshot ~15–20 moments and actually look: tags off-frame, overlaps, empty cards,
unreadable text, side objects out of a portrait frame. Render with
`npx hyperframes render . -o renders/<name>.mp4 --crf 19`, then sample frames from the MP4 and run
`ffmpeg ... blackdetect`. On his PC also copy to `D:\AI VIDEO EDTIOR\Export\reels\`.

### 8. Hand-off
- `instagram-caption.md`: short English, 2–4 lines, a question, 6–8 hashtags, sound credits.
- `sources.md`: claims, sources, images and licences.
- WhatsApp only when he asks: `references/whatsapp.md` (720p copy under 10 MB, confirm the
  number in contact info before sending, no caption unless he gives one).

## Bundled files

| Path | What |
|---|---|
| `scripts/eleven_api.py` | ElevenLabs API: find voice, TTS with timestamps, Speech-to-Text |
| `scripts/pause_map.py` | Fallback timings from script sentences + audio pauses |
| `scripts/fit_vo.py` | Trim pauses, gentle speed-up, final word timeline |
| `scripts/mix.py` | Soundtrack mixer from a small JSON cue sheet |
| `references/voice-elevenlabs.md` | Both voice routes, settings, gotchas |
| `references/hyperframes-3d.md` | Three.js-in-HyperFrames patterns + journey camera |
| `references/brands.md` | Personal (Nazil) vs MYST Edge looks |
| `references/whatsapp.md` | Sending via WhatsApp Web in Claude in Chrome |
| `assets/examples/` | Working 3D reel, 2D liquid-glass generator + CSS |
| `assets/sfx/`, `assets/music/`, `assets/brand/` | Sounds, two music beds, MYST logo |
