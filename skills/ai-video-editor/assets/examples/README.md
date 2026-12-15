# Worked example: "Your AI Productivity Boost Is an Illusion" (v1)

- `edl_example.json`: the real EDL (29 pieces, 4.7 min of raw → 55.6 s). `cx/cy/fh` are face
  positions in a 1080×1920 frame.
- `overlay_gen_example.py`: the generator that wrote the HyperFrames overlay `index.html` (all
  cards, charts, captions and the sfx cue list) from the EDL plus the beat texts. Copy its
  patterns, not its paths: it ran in a cloud sandbox (`$HOME/work/edit/...`), so point it at the
  project folder. Conventions:
  - `*word*` = emphasis word (serif italic, accent), `^word` = accent colour only, `_` joins two
    words into one token ("long_term").
  - `LAY` maps each beat to layout A/B/C/D, which sets the caption y and colour.
  - `wtime(beat, "word")` finds a word's time so animations land on the spoken word.
  - Captions: words blur in at their time (0.10 s, expo-out), chunks ≤3 words, broken at
    punctuation. Use ≤16 chars, not 22 (see `references/lessons.md`).
  - Writes `cues.json` (`[name, time, dBFS]`), which converts to `mix.py` cues.
- `overlay_style.css`: classes for the cards, charts, rows, pills, big numbers, definition card,
  highlighter, two-column card, guardrail lists, captions and CTA. The body background is
  **transparent**, so the overlay renders as alpha and goes over `base.mp4`.

Fonts (`assets/fonts/`) and `assets/gsap.min.js` are the ones this overlay uses. Copy them into
the project's `assets/`. GSAP must be vendored locally, because the CDN is blocked in some sandboxes.
