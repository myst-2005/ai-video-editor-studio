# Lessons from past talking-head edits

From `Export/ai-productivity-illusion_v1.mp4` (first edit, Nov 2026), checked frame by frame.

1. **Caption chunks overflowed the frame.** "company's productivity" (22 chars) at 100 px Inter
   Bold is wider than 1080 px and was cut off on both sides. The style sheet's "22 chars max" is too
   loose. Cap a chunk at **~16 characters** at 100 px, or measure the text width in the page
   (`el.scrollWidth <= 960`) and shrink that chunk's font, never the whole track.
2. **Chart labels clipped at the card edge.** The "Month 6" axis label sat at x=700 in a 780-wide
   SVG viewBox and was cut off. Keep text at least 60 viewBox units from the edges, or use
   `text-anchor="end"` on the last label.
3. **Translated captions can't be word-timed exactly.** With Malayalam speech and English captions,
   gen.py spread each English sentence across its beat by word length. Say so in the storyboard.
   It reads fine as long as the chunk boundaries fall on phrase boundaries.
4. **The face panel and the punch-in need real face positions.** The centred guess put the face too
   low in the split-screen panel. Hand-set `cx/cy/fh` (in a 1080×1920 frame) or the YuNet detector
   fixes it. Nazil's desk setup sits around cx 530–640, cy 960–1030, fh 330–510.
   When he leans in (fh ~500), a full frame with no zoom can't lift his face to the eye line,
   so punch-ins always zoom in at least 15%.
5. **Test overlays need a real alpha channel.** ffmpeg `drawbox` on a yuva frame does not write
   alpha, so a "test overlay" made that way is invisible. HyperFrames `--format webm` output is
   fine. `finish.py` forces the libvpx-vp9 decoder so the alpha survives.
6. **Iterate on meaning before pixels.** The storyboard's ⚠️ questions (Did he mean *up* or
   *down*? Which research? Which CTA keyword?) saved a re-render. Always ask them before building.
