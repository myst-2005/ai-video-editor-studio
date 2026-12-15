# Storyboard: GITEX Global 2026 vlog (YouTube)

Draft 1 · for approval · **1920×1080 · 16:9 · 30 fps · {TOTAL}** (incl. 10 s end screen) · {PIECES} pieces, 10 chapters

**Source:** `D:/NAZIL VLOG`: 45 videos (≈9 min) + 9 photos. All converted to constant 30 fps in `footage_30fps/` (they were a mix of 24 / 29.97 / variable). `IMG_0844` = exact copy of clip 42, dropped.
**Transcript:** ElevenLabs Speech to Text (Malayalam + English), split back per clip in `analysis/transcript_by_clip.md`.

- **Kept:** your best line from each talking clip, plus the strongest B-roll (Unitree table-tennis robots, UniX home robot, AI paper tablet, translator earbuds, Dubai Justice AI, keynote, concept car, F1 sim).
- **Cut:**
  - Repeats: "South Hall is done" ×2, "most anticipated tech event" ×2, "I'll show you cool things" ×2, "So guys, what I see" ×2.
  - Also out: "audio quality isn't good", false starts, "Cut.", and every pause over ~0.3 s.
  - Unusable shots: 06 and 17 (lens on the floor), 15 (upside-down), 44, IMG_0846, and the first 4 s of 28 (hand over the lens). Clip 08 is used only as B-roll.
- **Fixes in the edit:**
  - Every front-camera clip and selfie photo is **mirrored** on your phone (the GITEX sign and lanyard read backwards), so they get flipped back. They're marked *flip* in the timeline.
  - Clip 36 was shot sideways, so it gets rotated.
  - Portrait clips (13, 23, 35, 36) sit on a blurred fill.
- **Captions:** your words translated to English and burned in at the bottom, because most of the vlog is Malayalam/Manglish. ⚠️ marks lines where I'm not sure of the meaning.

---

## Story

- **Cold open:** robots playing table tennis → "India is nowhere. Literally nowhere." → "that hall is so, so, so shocking" → title.
- **Getting there:** welcome back, the metro, the tents from the train, "step one is just getting there".
- **What is GITEX:** "the most anticipated tech event in the world… I can't show you everything, it'd be a cinema" → "it used to be lots of tech, now it's all AI".
- **The cool things,** each with a chapter tag:
  1. AI paper tablet
  2. Translator earbuds (and the "rude" robot)
  3. Robots: bed-making home robot, humanoid, table tennis, "no words"
  4. Dubai Government: sue someone by email, UAE Pass
  - Then CRMs & AI agents everywhere ("if CRM is your product, you have competition") → main stage → "to people criticising AI creatives: look at this".
- **Wrap-up:** you need 2–3 days → crowd and the fan → Day 2 ends, "the future is really great", goodies, the air taxi → metro home, "the trip has come to the end" → photo montage → end screen.

---

## Timeline (V1, film order)

Source times are seconds in `footage_30fps/`. Full data is in `edit/timeline.csv`, the cut list for the build is `edit/picks.json`, and frames of every shot are in `edit/storyboard_frames_1.jpg` and `_2.jpg`.

{TIMELINE}

---

## YouTube chapters (paste into the description)

```
{CHAPTERS}```

## Look & sound

- **Picture:** your iPhone clips are 1280×720 (a few are portrait).
  - They get upscaled to 1080p with a light sharpen, and a gentle grade (contrast 1.05, saturation 0.95) so booth lighting and outdoor sun match.
  - Selfie clips get a slow 1.00→1.04 push so they don't feel static.
  - No glitch, shake or neon effects.
- **Graphics (HyperFrames overlay):**
  - Title card at 0:14, and a lower third "GITEX Global · Dubai" at 0:51.
  - Chapter tags "COOL THING #1–#4", plus section cards for CRMs, main stage and wrap-up.
  - A product lower third "AINOTE Air 2" (the name on the stand's label).
  - Clean white type with one blue accent, matching your house style.
- **Captions:** English, 1–2 lines at the bottom, burned in. I'll also export an `.srt` so YouTube gets proper subtitles.
- **Sound:**
  - Your voice levelled shot to shot, with light noise reduction (expo halls are loud).
  - Under the music-only B-roll, the hall's own sound stays in at a low level.
  - Soft whooshes only on chapter changes.
  - Final mix −14 LUFS, −1 dBTP (the YouTube standard).
- **Music:** you have only ~950 ElevenLabs credits left, which isn't enough for a generated track. Options:
  - (a) a free YouTube Audio Library track you pick
  - (b) one I compose locally (a light upbeat pad + beat, no vocals)
  - (c) your own licensed track

  It sits about 12 dB under your voice and comes up on the B-roll and montages.
- **Thumbnail (bonus):** photo 39 (you at the GITEX sign), or the table-tennis robots. (Not "India is nowhere": see the content check below.)

## Content check: political, legal and technical wording

**Political / reputation risks**

| Shot | Line | Problem | Fix |
|---|---|---|---|
| S02 (cold open) | "India is nowhere. Literally nowhere." | 🔴 **Your own footage contradicts it.** Clip 20 shows a big **India pavilion** (tricolour, Taj Mahal, Indian flag on the desk), and viewers will spot it. Opening on a put-down of India is also risky for an Indian audience and for MYST Edge. | Move it out of the cold open. If you meant robots, say so on screen: "India is nowhere… **in robotics**". If you meant something else, cut it. |
| S19 | "AI designed, you know… AI slop." | 🟠 It plays over a real company's stand with its name readable, so it looks like you're calling *their* work AI slop. | Cut it, or keep the line over a different, unbranded shot. |
| S26 | "He's very rude, I guess." | 🟠 You mean the robot, but a man in a blue shirt walks behind you as you say it. Viewers could think you mean him. | Punch in on the robot's head as you say it and add a small label "(the robot 🤖)". |
| S48 | "To people still criticising AI creatives…" | 🟢 Fine: it's your opinion, said as opinion. | — |
| S41 | "If CRM is your product, you have a lot of competition." | 🟢 Fine: general opinion, no company named. | — |

**Legal / factual wording**

| Shot | Line | Problem | Fix |
|---|---|---|---|
| S37 | "In Dubai, if you want to sue someone, it's just an email… Done." | 🟠 It oversimplifies a legal process. The screen shows an AI assistant that *registers a case*. It doesn't finish a lawsuit. | Keep your line (it's your reaction) and add a small on-screen label: "Demo: AI assistant that registers a court case". |
| S38 | "UAE Pass, Dubai Bill(?), Transport" | 🟠 A wrongly named government service looks careless. The stand reads **Dubai Build**. | Captioned "Dubai Build" unless you say otherwise. |
| S30 | "Next one, *our* robot" | 🟠 "നമ്മുടെ" is casual Malayalam, but in English "our robot" sounds as if MYST made it. | Captioned "this robot". |

**Technical wording**

| Shot | Line | Problem | Fix |
|---|---|---|---|
| S44 | "JetBrains is a coding IDE" | 🟠 Technically wrong: JetBrains is the **company** that makes IDEs (IntelliJ, PyCharm…). | Captioned "JetBrains makes coding IDEs". |
| S20–22 | "AI paper tablet" | 🟢 The stand's own label says **AINOTE Air 2**, used as-is. I don't add specs you didn't say. | — |
| S01, S31 | "Robot playing table tennis" | 🟢 The court is branded **Unitree**, shown on screen, nothing added. | — |
| S57 | "airfly taxi" | 🟢 Captioned "air taxi" ("airfly" was a slip). | — |
| Titles | "GITEX Global 2026 · Dubai" | 🟢 Matches the stage backdrop and signage. | — |
| S14 | "the most anticipated tech event of the entire world" | 🟢 Clearly your opinion (hype), not a statistic. No numbers or rankings are shown on screen. | — |

Every caption is your own words, translated. I haven't added any facts, numbers or company claims you didn't say or that aren't readable on screen.

## To approve or change

1. ⚠️ **S02 "India is nowhere. Literally nowhere."** It's a strong hook, but a big claim to open on. Did you mean India's pavilion/companies were missing, or that India is far behind on robots? I can add a one-line caption like "(in robotics)".
2. ⚠️ **S19 "AI designed, you know… AI slop."** (clip 01, over the "AI-First Future" booth). Were you joking about the booth posters? Keep it or cut it?
3. ⚠️ **S23 "രണ്ട് phone ഉണ്ടാവും"**: I captioned it "You get two of them…" (two earbuds). Is that right?
4. ⚠️ **S32 "Humans തന്നെ അറിയത്തില്ല"**: I read it as "even humans can't do that". Correct?
5. ⚠️ **S36 "ഒറ്റ പവലിയനെ ഫുള്ളും കമ്പ്ലീറ്റ് ആയിട്ടില്ല"**: "I couldn't finish even one pavilion properly"?
6. ⚠️ **S38 "UAE Pass, Dubai Bill(?), Transport"**: is the middle one "Dubai Now" or "Dubai Build"? (The stand says "Dubai Build".)
7. ⚠️ **S43 "what isn't, is mostly hardware"**: is that the right meaning?
8. ⚠️ **S48 "Look at this."** What were you pointing at? I've cut to the concept-car interior (09) and the F1 sim. If it was something else, tell me which clip.
9. **Music:** (a) YouTube Audio Library, (b) I compose one, or (c) your own track?
10. **Length:** {TOTAL} now. For a tighter cut (~3:45) I'd drop the main stage, the JetBrains bit and the metro outro.
