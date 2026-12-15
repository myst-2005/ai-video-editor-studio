# Storyboard: GITEX Global 2026 · Day 3 (final day) vlog (YouTube)

Draft 1 · for approval · **1920×1080 · 16:9 · 30 fps · {TOTAL}** (incl. 10 s end screen) · {PIECES} pieces, 12 chapters

**Source:** `D:/vlogfinal`: 48 videos (11.4 min) + 5 photos, all converted to constant 30 fps in `footage_30fps/`. Thirteen of them were variable or 29.97 fps.
**Transcript:** Whisper large-v3, run locally and translated to English, because ElevenLabs only had 946 credits left. It's in `analysis/transcript_by_clip.md`. Whisper is weaker than ElevenLabs on Manglish, so **⚠️ marks every line where I'm guessing the meaning**. Please check those.

- **Kept:** your best line from each talking clip, plus the strongest B-roll:
  - Joby air taxi and boarding pass
  - transparent touch screens
  - Dubai government AI booths
  - phone in ice and water, projector phone, Durabook laptops
  - du speed test and LED floor
  - "Global Reset 2027" talk
  - future-self cookie room
- **Cut:**
  - "1.5 hours" after "100 minutes": 100 min is 1 h 40 min, so it's dropped.
  - "Lexi projector" (unclear name), "can be used in World War 3", "hacking equipment".
  - Repeats ("very, very, very, very big"), and "When I say test, it reminds me of something".
  - Unusable clips: 0930 (94 s in your pocket), 0929 and 0926 (tumbling, floor), 0888 (0.5 s).
  - 0899 (people resting/praying on the floor).
- **Softened or cut under the Day 2 content rules:**
  - "Hologram, but not perfect… nothing more interesting" (0900): the shot stays as B-roll, the comment is out.
  - "I don't know who the UI developer is… no UX, only features" (0902, 0903): sounds like mocking a named stand. Out.
  - "Because they're using AI in wanted and unwanted things" (0907): out. The rest of your wild take stays, framed as your opinion with a "MY TAKE" chip.
  - "…especially Indian startups" (0937): out.
- **Fixes in the edit:**
  - 14 selfie clips and selfie photo 0904 are **mirrored** on your phone ("UX LAB", "PADEL", "EXPO" and your boarding pass read backwards), so they're flipped back. They're marked *flip* in the timeline.
  - 0896, 0919, 0927, 0928 and 0939 were shot sideways, and 0912 and 0936 upside down, so they get rotated.
  - Portrait clips (0924, 0925) sit on a blurred fill.
- **Captions:** your words translated to English and burned in at the bottom, plus an `.srt`. Same as Day 2.

---

## Story

- **Cold open:** "Okay, this is so crazy!" (LED floor) → phone in ice → 5,049 Mbps → hologram → boarding pass → projector phone → "data-driven governance at its peak" → "this could be a very, very wild take" → title over the DEC sign at sunset.
- **The final day:** "welcome back to the final day of GITEX… North Hall… we didn't cover it yesterday, it's very big". This ties back to Day 2's "Subscribe for Day 3".
- **Cool thing #1, Joby air taxi:** "we're at the air taxi… we just took the ticket… you can see the name and everything".
- **Cool thing #2, see-through screens:** "look at the background… transparent… and it's a touch screen".
- **AI everywhere in Dubai:** "from finance to health, they bring AI into everything" → "the reason: they're data-driven… good data governance… data-driven governance at its peak".
- **Built with AI:** "I think it's completely AI-generated… the UAE has started vibe coding… start using AI, guys".
- **My wild take:** "if AI prices go up, it could affect Dubai's infrastructure… God forbid… unless they move to their own models, it's a big risk".
- **Cool thing #3, rugged tech:** phone in ice and water for 100 minutes, ice and rocks, the projector phone, "very tough", Durabook "multi-display… super duper".
- **Cool thing #4, du speed test:** 5,049 Mbps on screen → "this is so crazy" on the LED floor.
- **Main stage:** "The Global Reset 2027", "a very grey area".
- **Talk to your future:** cloud room, "touch the snow" → "we got a nice cookie… sound and light therapy… you talk to the future… very emotional" → the NAZIL letter-board wall → "patience, kindness".
- **Wrap-up:** "almost everything is covered… I might have missed some" → "GITEX is ending, it's really great… very saturated, CRM 5–10, leads 5–10, HRM 5–10" → *(optional)* Indian startups sell software, Japan and Korea bring hardware → "See you next year, 06–09 Dec 2027" → "Expo City is behind me" → thanks card for the series → end screen with Day 2.

---

## Timeline (V1, film order)

Source times are seconds in `footage_30fps/`. Full data is in `edit/timeline.csv`, the cut list for the build is `edit/picks.json`, and frames of every shot are in `edit/storyboard_frames_1.jpg` and `_2.jpg`.

{TIMELINE}

---

## YouTube chapters (paste into the description)

```
{CHAPTERS}```

## Look & sound (same as Day 2)

- **Picture:** 720p iPhone clips upscaled to 1080p with a mild sharpen, graded gently (contrast 1.05, saturation 0.95). Selfies get a slow 1.00→1.04 push. No glitch, shake or neon.
- **Graphics (HyperFrames overlay):**
  - White cards with the brand blue `#0582F9` and Inter type.
  - Title card, "DAY 3 · THE FINAL DAY" lower third, chapter tags "COOL THING #1–#4".
  - Product lower thirds using the names on the labels in shot: **Joby** (on the aircraft), **Ulefone** (on the stand), **Durabook** (on the laptop).
  - A "5,049 Mbps" stamp copied from the screen, a "DATA-DRIVEN" stamp, a "MY TAKE" chip, CRM/LEADS/HRM chips, and a series thank-you card.
  - Cards sit on every face-filling explaining shot.
- **Captions:** English, Segoe UI, bottom, burned in, plus `captions_en.srt`.
- **Sound:** original numpy music and SFX (whooshes, hits, a riser into the title). Music ducks under your voice. Mixed to −14 LUFS / −1.5 dBTP.

---

## ⚠️ Questions before I build

1. **Whisper guesses.** Please check every ⚠️ line in the timeline. The biggest ones:
   - 0891: "we get to try it in **VR**" (Whisper wrote "set the VRL").
   - 0894: "a screen you can see through" (Whisper: "a person without a screen").
   - 0907: "**API models** for everything" (Whisper: "IAN model").
   - 0939: "GITEX is **done**" (Whisper: "in the car").
2. **Your wild take on Dubai and AI (0907)** is a strong hook, but it's a claim about a government. I kept it as your opinion with "God forbid" left in. Keep it, soften it more, or cut it?
3. **Indian startups vs Japan/Korea hardware (0938, ~17 s):** it's an observation, not mocking, and it ends positive ("that's why the software is so good"). But Day 2 cut country comparisons. Keep it or cut it?
4. **"Completely AI-generated / vibe coding" (0901, 0905)** is a claim about a UAE platform you can't prove. I added "I think" / "it looks like". OK?
5. **Series recap:** was there a Day 1 video? If yes, the thank-you card and end screen can link both Day 1 and Day 2.
6. **Length:** {TOTAL} vs Day 2's 4:59. If you want it shorter, the easiest cuts are the wrap-up's Indian-startup block (~17 s) and the main stage chapter (~8 s).
