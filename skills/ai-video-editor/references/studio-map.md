# Studio map: what lives where in `D:\AI VIDEO EDTIOR`

| Folder | What it is |
|---|---|
| `Raw footage/` | Nazil's camera clips (iPhone, 4K HEVC, **HLG HDR**, portrait stored as landscape with −90° rotation, 60 fps). `transcripts/` = Whisper small (original language), `transcripts_en/` = Whisper medium translate-to-English. |
| `Reference/` | 5 measured reference reels (`ref_*.mp4` + `.info.json` + Whisper JSON). The style sheet was measured from these. |
| `style-sheet.md` | The house edit style (copy in `references/style-sheet.md`). |
| `storyboard.md` | Storyboard of the first talking-head edit (copy in `references/storyboard-example.md`). |
| `Projects/<nn>-<slug>/` | One HyperFrames project per video (`index.html`, `assets/`, `renders/`, `tools/`, `sources.md`, `instagram-caption.md`). |
| `Export/` and `Export/reels/` | Finished MP4s. Talking-head v1: `Export/ai-productivity-illusion_v1.mp4`. |
| `Motion-Graphics-Kit/` | Damiano Caudullo's starter kit: `prompts.md`, free fonts, 9 code-made sfx, practice clips. |
| `Reel-Studio/` | Remotion app for animated explainers with **no filming** (cloned voice + graphics). See below. |
| `Research/hadibuilds-reels/` | Script-pattern research for Malayalam tech reels (beat sheet, 6 hook types, a script prompt). |
| `skills/` | Skill sources: `nazil-voice-reel/`, `ai-video-editor/` (this one), plus `.skill` zips. |
| `.claude/skills`, `.agents/skills` | Project-installed HyperFrames skills + vox-explainer. |
| `setup/` | Installer and helper `.bat` files (below). |

## Setup scripts (`setup/`)
- `INSTALL.bat` → `install-windows.ps1`: Node LTS, Python 3.12, FFmpeg, yt-dlp, openai-whisper, HyperFrames CLI + skills; writes `versions.txt`.
- `transcribe-raw.bat`: Whisper **small**, word timestamps, every clip in `Raw footage/` → `transcripts/`.
- `transcribe-raw-medium.bat`: Whisper **medium**, `--language ml --task translate` → English words with timings in `transcripts_en/`. Edit its `--initial_prompt` with the topic's key terms before running.
- `download-references.bat`: yt-dlp the reference reels (falls back to Edge/Chrome cookies) and transcribe them.
- `install-blender-mcp.bat`: Blender MCP add-on.

## Transcription caveats
- Whisper is weak on Malayalam/Manglish: small hallucinates ("culinary cooking cooking"), large-v3-turbo detects Tamil and loops. Use `transcribe-raw-medium.bat` (translate) for timings plus an English draft, then **ask Nazil to confirm meaning** wherever the translation is shaky. The ⚠️ marks in the storyboard example show how.
- Better Malayalam text: ElevenLabs Speech to Text in Nazil's Chrome (Claude in Chrome), max 5 files per batch, Export → JSON. `scripts/words.py` reads that JSON too.
- whisper.cpp (`whisper-cli.exe`) lives in `%LOCALAPPDATA%\Programs\whisper-cpp\Release\`; it may not be on PATH. Its `models/ggml-base.bin` is truncated.

## Machine limits
- C: is nearly full (was 0.04 GB free on 3 Dec 2026). Keep work files, renders and pieces on **D:**; `build_base.py` writes `_pieces` next to its `--out`.
- Low free RAM (0.5–1.3 GB): long HyperFrames renders can fail. Close apps, or render the overlay in parts.
- OpenCV is 5.x: no Haar cascade. `face_track.py` uses the bundled YuNet model in `assets/models/`.

## Reel-Studio (Remotion), for faceless explainers
Run in `D:\AI VIDEO EDTIOR\Reel-Studio`, which has its own `CLAUDE.md` (read it first) and `BRAND.md`.
```
npm run new -- 04-topic "Title"   # reels/04-topic/script.json
npm run voice-text -- 04-topic    # text to paste into ElevenLabs (voice "Nazil", v4, stab 50, sim 75)
npm run prep -- 04-topic          # -14 LUFS, trims pauses, aligns captions to pauses
npm run check -- 04-topic         # contact sheet with Instagram safe zones in red
npm run render -- 04-topic        # -> Export\reels\04-topic.mp4
```
Visual types: title, counter, checklist, chat, phone, stamp, icons, bars, cta. Remotion is free only up to 3 employees.
