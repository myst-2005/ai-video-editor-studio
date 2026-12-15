# GITEX 2026 vlog: context for the Day 3 (final day) edit

## Paste this into a new Claude session
```
Edit my GITEX Global 2026 Day 3 (final day) vlog. Raw footage is in <PUT FOLDER HERE>.
Read D:\AI VIDEO EDTIOR\Projects\18-gitex-vlog\DAY3-CONTEXT.md first and follow it:
same look, same pipeline and same deliverables as the Day 2 vlog in Projects\18-gitex-vlog.
Make a new project folder Projects\20-gitex-day3, copy the Day 2 scripts into it, and start
with the 30 fps conversion, transcript and storyboard for my approval.
```

## What Day 2 was
- **YouTube vlog, 16:9, 1920×1080, 30 fps, 4:59.** Spoken in Malayalam/Manglish, with English captions burned in plus a separate `.srt`.
- **Structure:** a 22 s hook trailer (fast shots + best lines on the music) → title card (photo at the GITEX sign) → chapters → wrap-up → end screen (4:50–5:00, right half kept empty for YouTube's end-screen buttons).
- **Day 2 chapters:** Trailer · Getting there · What is GITEX · #1 Paper tablet · #2 Translator earbuds · #3 Robots · #4 Dubai Government · CRMs & AI agents · Main stage & AI creatives · Wrap-up.
- **Day 2 ended with "Subscribe for Day 3"**, so Day 3 should open by tying back to it ("Day 3, the final day...") and close the series (thanks, recap of all days, link to Day 2 on the end screen).
- **Look:** a light grade (`eq=contrast=1.05:saturation=0.95` + mild unsharp) and the 720p iPhone footage upscaled to 1080p. Brand blue `#0582F9` (outline `#2C6CC5`), white cards, Inter font in graphics, Segoe UI in captions.
- **Motion graphics:** 17 white HyperFrames cards placed on every face-filling "explaining" shot (chapter tag "COOL THING #n", lower thirds, chips, stamps).
- **Sound:** original music and SFX composed in numpy (no stock tracks): whooshes, hits and a riser into the title. The music ducks under the voice, and the mix is two-pass loudnorm to **-14 LUFS / -1.5 dBTP**.

## Pipeline (scripts in `Projects/18-gitex-vlog/`, run in this order)
1. **Convert to constant 30 fps** into `footage_30fps/` (iPhone clips are variable frame rate). Photos go in `photos/`.
2. **Transcribe with ElevenLabs Speech-to-Text, not Whisper** (Whisper was useless on Manglish). Join all clips' audio into one MP3 (`analysis/audio/gitex_all_audio.mp3`, with `offsets.json` recording where each clip starts), run STT once on the ElevenLabs website, save the JSON, then `analysis/split_stt.py` → `analysis/stt/<clip>.json` + `transcript_by_clip.md`.
   - On the ElevenLabs page the upload can sit at "Uploading 100%" forever while the job has actually finished. Open the transcripts list in a fresh tab.
3. **`edit/cutlist.py`** is the source of truth. Each row is (section, clip, in, out, audio mode, caption, notes), with optional `cover` B-roll, `freeze_at` and `label`. It writes `timeline.csv`, `timeline.md`, `picks.json` and `chapters.txt`, and `storyboard.md` is built from `edit/storyboard_template.md`. **Send the storyboard for approval before rendering.**
4. `edit/render_base.py`: grades, flips, rotates and upscales each piece in parallel → `edit/base.mp4` + `voice_raw.wav`. Audio modes: sync 1.0, stage sound 0.8, nat 0.35, music 0.15, music hit 0.
5. `edit/make_captions.py` → `graphics.ass` (captions + chapter tags) and `captions_en.srt`.
6. `mg/build.py` (HyperFrames cards → `mg/renders/graphics.webm` + `mg/segments.json`) → `edit/mg_track.py` (full-length transparent `track.mov`).
7. `edit/make_music.py` → `music.wav` + `sfx.wav`, then `edit/mix.py` → `soundtrack.wav` at -14 LUFS.
8. `edit/final.py` → `Export/youtube/..._1080p.mp4`. Use `--preview=T1,T2` to check single frames first.
9. Extras: `edit/make_reels.py` (3 Instagram trailers, 9:16), `thumb/make_thumbs.py` (3 thumbnails, 1280×720), and the upload pack `youtube-description.md` + `Export/instagram/instagram-caption.md`.

## Things that went wrong on Day 2 (don't repeat)
- **Front-camera selfies and photos are mirrored**, so signs read backwards. Flip them back (the flip list is in cutlist.py). Check for sideways clips too: Day 2's clip 36 needed a 90° rotation.
- **Snap every in/out point to the 30 fps grid** and seek half a frame early, or a shot ends on the next shot's first frame.
- **Motion graphics:** ffmpeg split+trim+overlay of one alpha WebM drops the later pieces, and 17 `-itsoffset` inputs deadlocked. Build one full-length alpha track instead (mg_track.py). GSAP counters (textContent/onUpdate) don't render, so swap stacked elements instead.
- **libass can't read the .woff2 fonts**, so captions use Segoe UI.
- **Portrait clips** go on a blurred fill in the 16:9 frame.

## Content rules the user cares about
- **The user's "check for errors" means wording**: political, factual and technical claims, not just timing. Read every caption for content.
- On Day 2 these were cut or softened: "India is nowhere" (the India pavilion was on screen, which contradicted it), "AI slop" said over a named booth, and anything that sounds like mocking a company or a country. The robot "he's very rude" joke was kept as a freeze-frame + label.
- Blur or avoid one company's branding being the main thing in thumbnails.
- Product names in lower thirds must match the label visible in the footage (e.g. "AINOTE Air 2").
- **Instagram trailers:** no photos, hook first, at least 3 versions, fast, each with its own caption.

## Deliverables to make again for Day 3
| File | Spec |
|---|---|
| YouTube vlog | 1920×1080, 30 fps, H.264 CRF 18, AAC 320k, -14 LUFS, `Export/youtube/` |
| English `.srt` | for YouTube captions |
| 540p preview | for a quick review on the phone |
| 3 thumbnails | 1280×720 JPG, shocked-face cutout + 3–4 word hook + "GITEX 2026 · DUBAI" badge |
| 3 Instagram trailers | 1080×1920, square-over-blur (footage is 720p), `Export/instagram/` |
| Upload pack | title options, description with chapters, tags, pinned comment, Instagram captions |

## Before you start: check these
- **ElevenLabs credits:** about 949 left after Day 2, which used 3,058. That is probably **not enough** to transcribe a full day of footage. Top up first, or transcribe only the clips with speech.
- **Disk space:** C: has only 1.8 GB free; D: has 15 GB. Keep all work on D:. Day 2's `edit/_pieces`, `edit/_reels`, `analysis/frames` and `footage_30fps` can be deleted once Day 2 is uploaded, if space runs out.
- **Day 2 source footage:** `D:\NAZIL VLOG`. Put Day 3 in its own folder (e.g. `D:\NAZIL VLOG DAY3`) so the two days don't mix.
