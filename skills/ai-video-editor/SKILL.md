---
name: ai-video-editor
description: Edit Nazil's own camera footage (talking-head clips, Malayalam/Manglish/English) into a finished 9:16 Instagram reel in the MYST Edge house style. Transcribe the raw clips, pick the best takes, cut every pause, write a storyboard for approval, reframe on the face into split-screen / punch-in / card layouts, grade the iPhone HDR footage, add word-by-word captions and explainer cards in HyperFrames, mix sound, and export at -14 LUFS. Also the map of the whole D:\AI VIDEO EDTIOR studio, which routes other video requests to the right pipeline. Use this skill whenever Nazil drops clips in "Raw footage", says "edit my video", "cut my clips", "make a reel from this footage", "I recorded a video", "remove the pauses", "talking head", "split screen like Nick Saraev", "storyboard", "use the style sheet", or asks what's in the video-editor folder or how the studio works. Trigger even for short requests like "edit this" or "new video from raw footage".
---

# AI video editor: talking-head edits

Raw camera clips in, one finished reel out, cut and styled like the reference reels in
`D:\AI VIDEO EDTIOR\Reference` and following `references/style-sheet.md`.
This skill sits on top of the **hyperframes** skill (the render contract and CLI). Load that one
too before building the overlay.

## First: is this the right pipeline?

| The request | Use |
|---|---|
| Nazil filmed himself and wants it edited | **This skill** |
| A script to voice in his cloned voice, with motion graphics or 3D | `nazil-voice-reel` skill |
| A faceless animated explainer in the Remotion template | `Reel-Studio/` (read its `CLAUDE.md`; commands in `references/studio-map.md`) |
| A product/app launch video | `launch-video` skill |
| A Vox-style documentary explainer from a topic | `vox-explainer` skill |
| Any other HyperFrames motion graphic | `hyperframes` + `hyperframes-registry` |

`references/studio-map.md` holds the folder layout, setup scripts, transcription caveats and machine limits.

## What Nazil wants from an edit
- **Intellectual storytelling, minimalist cinematic editing.** Every visual has to *prove* the
  sentence under it. Nothing decorative: no stock filler, neon, robots, glitch or shake.
- **His words, his meaning.** Keep his order and claims. Tighten captions for the screen, but
  wherever a translation could have changed his meaning, mark it ⚠️ and ask. Never put study names
  or numbers on screen that he didn't give you (with sources).
- **The storyboard gets approved before anything is built.** It costs minutes and saves a render.
- **Keep him posted in plain words, and show him the frames you checked.**

## Workflow
Work in `D:\AI VIDEO EDTIOR\Projects\<nn>-<slug>\`. Keep every big file on **D:**, because C: is nearly full.
Scripts are in this skill's `scripts/` folder (Python 3 + ffmpeg + OpenCV).

### 1. Transcribe
Word-timed transcripts for each clip in `Raw footage/`:
- English speech: `setup\transcribe-raw.bat` (Whisper small) → `transcripts/`.
- Malayalam/Manglish: `setup\transcribe-raw-medium.bat` (Whisper medium, translate) →
  `transcripts_en/`. Or, for better Malayalam text, ElevenLabs Speech to Text in his Chrome
  (export the JSON).
Ask Nazil to run the `.bat` himself if it's long: the first run downloads models.
Then read each clip as phrases with the pauses marked:
`python scripts/words.py "Raw footage/transcripts_en/IMG_3593.json" --from 0 --to 120`

### 2. Pick takes, write the storyboard
He repeats lines, so pick the cleanest take of each. Drop false starts and repeats. Target
**35–50 s**, story arc Hook → Context → Tension → Insight → Takeaway + CTA (style sheet §10).
Write `storyboard.md` in the shape of `references/storyboard-example.md`:
- the rewritten script
- a beat table: time, source clip @ seconds, caption text, layout A/B/C/D and what's on screen,
  the one emphasis word, sound
- the ⚠️ questions
Then **stop and get his approval.**

### 3. Cut list
Write `picks.json` (one entry per kept take, film order) and build the EDL:
```json
[{"beat":"B1","clip":"IMG_3591","in":5.08,"out":8.12,"layout":"A"},
 {"beat":"B3","clip":"IMG_3593","in":19.55,"out":24.70,"layout":"B","keep_pauses":false}]
```
`python scripts/build_edl.py picks.json --footage "D:/AI VIDEO EDTIOR/Raw footage" --transcripts "D:/AI VIDEO EDTIOR/Raw footage/transcripts_en" --out edit/edl.json`
This cuts every pause over 0.25 s (keeping 0.06 s tails) and snaps each piece to 30 fps frames.

### 4. Find the face
`python scripts/face_track.py edit/edl.json`. This adds `cx, cy, fh` (in a 1080×1920 frame).
Detection uses the bundled OpenCV YuNet model `assets/models/face_detection_yunet_2023mar.onnx`
(from github.com/opencv/opencv_zoo, MIT licence). It is ignorable noise if OpenCV prints a "Targets are not
supported by the new graph engine" warning. A piece where no face is found is marked
"guessed". Fix it by putting `"cx","cy","fh"` on the pick (his desk setup is usually
cx 530–640, cy 960–1030, fh 330–510) and look at the frames.

### 5. Base layer: cut, reframe, grade
`python scripts/build_base.py edit/edl.json --out edit/base.mp4 --voice edit/voice.wav`
- **A** split-screen: light background `#EBEBEE→#DFEAF0` + face panel x78–1002, y1340–1920, 60 px top corners
- **B** full-face punch-in: at least 15% tighter than the source (face ≥470 px tall), eyes ≈ y 750
- **C** blurred, darkened backdrop for a full card
- **D** CTA, framed like B
It also tone-maps iPhone HLG to SDR, grades (contrast 1.06, sat 0.90, gamma 0.98, light grain)
and cuts the voice on the same frames with 10 ms fades. Snapshot a frame of each layout and look at it.

### 6. Overlay: cards and captions (HyperFrames)
Build a HyperFrames project whose body is **transparent**, holding only the graphics and
captions, timed from the EDL's `rec_in/rec_out`. Start from `assets/examples/` (a generator,
the CSS, the README with its conventions), `assets/fonts/` and `assets/gsap.min.js`.
- **Captions:** 1–3 words, one line, **≤16 characters** at 100 px Inter Display Bold. Words blur
  in on their spoken time. Dark `#1A191A` on layout A, `#EEF5FC` with a shadow on B/C/D. At most
  one emphasis word per sentence, in Instrument Serif Italic `#0582F9`.
- **Cards:** white, 3 px `#2C6CC5` border with a blue glow, radius 24. Something changes every
  ≤1.5 s. Hook title on screen by 0.6 s, proof visual by 1.0 s.
- **MYST Edge branded videos:** swap the accent for `#7B5CFF` and the dark backgrounds for `#0B1026`. Never use both accents in one video.
Then `npx hyperframes check`, snapshot 15–20 moments, fix, and render with alpha:
`npx hyperframes render . --format webm -o renders/overlay.webm`

### 7. Sound
`python scripts/mix.py mix.json` (cue-sheet format in the script's docstring), with `"vo": "edit/voice.wav"`.
Levels:

| Sound | Level |
|---|---|
| Music bed | ~10 dB under the voice: calm, no vocals, fade out over the last 0.5 s |
| Soft hit at frame 0 | −18 dBFS |
| Whoosh | −21 dBFS, only on layout changes, max 1 per 3 s |
| Section hit | −20 dBFS |
| UI tick | −24 dBFS, max ~4 per video |

Master: −14 LUFS, −1 dBTP. Sounds are in `assets/sfx/`.

### 8. Finish and export
```
python scripts/finish.py --base edit/base.mp4 --overlay renders/overlay.webm --audio edit/soundtrack.wav --out "D:/AI VIDEO EDTIOR/Export/reels/<Name>_9x16.mp4"
```
This prints loudness, true peak and any black frames. Then sample 6–8 frames from the MP4 and
look at each one: overflowing captions, clipped labels, a face cut off by the panel, text in
Instagram's covered zones (keep text inside x 80–1000, y 200–1640).

### 9. Hand-off
- `instagram-caption.md`: 2–4 lines, ends with a question or CTA, 6–8 hashtags.
- `sources.md` for any claim shown on screen.
- A short summary: length, what was cut, the ⚠️ points still open.

## Quality gate (every export)
1. Does it sound like Nazil (curious, direct, a little provocative), not a motivational ad?
2. Hook claim on screen by 0.6 s and a proof visual by 1.0 s?
3. Does every visual prove its sentence?
4. Max one emphasis word per sentence? No glitch, neon or stock filler?
5. Pauses over 0.25 s cut, average shot ≈ 3.5 s, something changes every ≤1.5 s?
6. −14 LUFS, ≤ −1 dBTP, music ~10 dB under the voice, whooshes only on layout changes?
7. Would it still be compelling with every effect switched off?

## Bundled files
| Path | What |
|---|---|
| `scripts/words.py` | Transcript (Whisper / ElevenLabs JSON) → timed phrases with pauses |
| `scripts/build_edl.py` | picks.json → frame-exact EDL with pauses cut |
| `scripts/face_track.py` | Face position per piece (YuNet / Haar / hand-set) |
| `scripts/build_base.py` | Layouts A–D, HDR→SDR, grade, voice track |
| `scripts/mix.py` | Voice + music + sfx mixer, two-pass loudness |
| `scripts/finish.py` | Base + alpha overlay + soundtrack → final MP4, with checks |
| `references/style-sheet.md` | The full measured house style (colours, type, geometry, motion, sound) |
| `references/storyboard-example.md` | An approved storyboard to copy the shape of |
| `references/lessons.md` | Bugs found in past edits: read before building captions and cards |
| `references/studio-map.md` | Folder layout, setup scripts, Whisper caveats, Reel-Studio commands |
| `assets/examples/` | The v1 overlay generator, CSS and EDL |
| `assets/fonts/`, `assets/gsap.min.js`, `assets/sfx/` | Fonts, vendored GSAP, 9 sound effects |
