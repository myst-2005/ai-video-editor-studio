# Style Sheet — Default Edit Style (MYST Edge / Nazil)

Version 1.0 · 3 Nov 2026 · Applies to every edit in this folder unless a brief says otherwise.

This sheet merges two sources:

1. **Nazil's Personal Style Guard** (taste, voice, restraint). It decides *what* goes on screen and *why*.
2. **Measured reference reels** in `Reference/` (execution). They decide *how* — exact sizes, positions, colours, timings, levels.

When the two conflict, the Style Guard wins. Every conflict is resolved explicitly in §1.

**How the values were measured:** ffmpeg scene detection, full-resolution 1080×1920 frame grabs with pixel sampling (hex values are medians of real pixels), 30 fps frame strips around transitions, EBU R128 loudness, RMS envelopes, spectral analysis of sound effects, and Whisper word timestamps. Font names cannot be read from a video file. They are identified by eye and marked *(ID)*, each with a free Google Font to use.

| Ref | Creator | Length | Notes |
|---|---|---|---|
| `ref_De82EmlP5ow` | Nick Saraev | 38.4 s | Split-screen; **primary template** |
| `ref_DfNH94MuR6D` | Nick Saraev | 34.5 s | Split-screen + full-screen B-roll |
| `ref_DfPuiYyP4Hy` | Nick Saraev | 48.6 s | Split-screen, numbered list (1–5) |
| `ref_DfJ52pVzp67` | Wink Guys | 64.5 s | Orange UI-explainer; Variant B |
| `ref_DfSNyBMzUHs` | Varun Mayya | 64.7 s | Documentary/B-roll; Variant C |

3 of 5 reels share one system (Nick Saraev). **That system is the default**, toned down by the Style Guard. Wink Guys and Varun Mayya are documented as optional variants (§11).

---

## 0. One-line brief

> Intellectual storytelling meets minimalist cinematic editing: a clean split-screen explainer where the visual proves every sentence, with captions that whisper except on the one word that matters.

---

## 1. Conflict rules (Style Guard vs references)

| Topic | References do | We do |
|---|---|---|
| Caption emphasis | Blue italic word in ~1 of every 2 chunks | **Max 1 emphasis word per sentence**, and only on the idea word (noun/verb carrying the insight). Never on filler. |
| Captions on screen | Every spoken word | Keep word-by-word captions (retention), but in the **quiet** white/near-black style. Emphasis is the exception, not the rule. |
| Glitch / RGB-split on words | Occasional 2-frame RGB split (`re-rolling`) | **Banned.** |
| Yellow glowing CTA | `#FEFA62` + glow | Keep the colour, **halve the glow** (see §7). |
| Accent colour | Saturated blue `#0582F9` | Same blue by default. On MYST Edge brand videos, swap to the brand purple variant (§3). Never use both in one video. |
| Whooshes | On many transitions in the first 5 s | Only on **layout changes** (split ↔ full-screen), max 1 per 3 s, −6 dB softer than references. |
| Stock footage | Some generic stock (Varun) | Only footage that *proves* the sentence (screen recordings, documents, real UI, data). No generic stock. |
| Neon/AI clichés | None in Nick; light in Varun | No glowing brains, robots, cyberpunk neon, hologram grids. |

---

## 2. Canvas & export

| Setting | Value |
|---|---|
| Resolution | 1080 × 1920 (9:16) |
| Frame rate | 30 fps (4 of 5 refs; Varun is 23.976) |
| Codec | H.264 High, yuv420p, CRF 18, AAC 48 kHz 320 kbps |
| Length | 34–65 s (refs). Target **35–50 s**. |
| Safe area | Keep text inside x 80–1000, y 200–1640 (Instagram UI covers the bottom ~280 px and the right rail) |

---

## 3. Colour palette (measured hex)

### Default (Split-screen light)
| Role | Hex | Where measured |
|---|---|---|
| Light background (top) | `#EBEBEE` | `ref_De82` frame bg, y 0–150 |
| Light background (cool, mid) | `#DFEAF0` | side margin, y 1100–1300 |
| Pure white (card / white bg) | `#FFFFFF` | card fill, full-white frames |
| Headline / dark caption text | `#121214` | title line "Clone Any App With" |
| Dark caption text (on white) | `#1A191A` | "for a" caption |
| **Accent blue** (box, emphasis word, numbers) | `#0582F9` (box measured `#0082FD`) | emphasis word core / title box |
| Card border | `#2C6CC5` 3 px (+ blue glow) | card outline |
| Text-highlight (on documents) | `#B3D4FC` behind `#0B57D0` text | GitHub README highlight |
| Dark B-roll background | `#2A2C2D` → `#3A3A3A` | blurred backdrop behind cards |
| Dark navy B-roll background | `#06121A` → `#0B1E24` (blurred source) | `ref_DfNH` B-roll |
| Light caption text on dark | `#EEF5FC` (near-white, slight cool) | "you're paying" |
| CTA keyword yellow | `#FEFA62` | "Clone" / "Open" / "Claude" CTA |
| Total bar / dark UI pill | `#0E0F12` | subscriptions "Total" row |

### MYST Edge brand variant (swap the accent only)
| Role | Hex |
|---|---|
| Accent (replaces `#0582F9`) | `#7B5CFF` (purple) |
| Accent glow | `rgba(123,92,255,0.35)` |
| Dark backgrounds | `#0B1026` deep navy instead of `#2A2C2D` |

Everything else stays identical.

---

## 4. Typography

| Role | Reference font *(ID)* | Use (free) | Weight | Size | Tracking | Colour |
|---|---|---|---|---|---|---|
| Caption (spoken words) | SF Pro Display / Inter Display Bold *(ID)* | **Inter Display** (or Inter) | 700 | **100 px** (glyph span y-ascender→descender measured 92–102 px) | −0.02 em | `#1A191A` on light · `#EEF5FC` on dark |
| Caption emphasis word | Italic transitional serif *(ID)* | **Instrument Serif Italic** | 400 | **104 px** (measured ascender→descender span 85 px on "subscription") | 0 | `#0582F9` |
| Hook title line 1 | Inter Display Bold *(ID)* | **Inter Display** | 700 | **84 px** (cap+desc span 79 px) | −0.025 em | `#121214` |
| Hook title line 2 (in blue box) | Bold italic serif *(ID)* | **Source Serif 4** SemiBold Italic | 600 | **110 px** | −0.01 em | `#FFFFFF` on `#0082FD` box |
| "comment" (CTA kicker) | Italic serif *(ID)* | **Instrument Serif Italic** | 400 | 96 px | 0 | `#FFFFFF`, 85% opacity |
| CTA keyword | Inter Display Bold | **Inter Display** | 800 | 120 px (cap height ≈ 95 px measured) with curly quotes "" | −0.02 em | `#FEFA62` |
| Section number ("Plugin Number **One**") | Inter Display Bold + serif italic in blue box | same pairing as hook title | 700 / 600 | 64 px / 72 px | | `#121214` / white on blue |
| Big stat on card ("7.4B", "635", "66") | Inter Display Bold | **Inter Display** | 800 | 160–200 px | −0.03 em | `#FFFFFF` on frosted dark pill `rgba(20,22,26,0.85)` |
| Small label under stat | Inter | 500 | 36 px | 0 | `#FFFFFF` 80% |

**Rule:** only two families per video: Inter Display + one italic serif. The italic serif appears **only** on the emphasis word, the hook box and "comment".

---

## 5. Layouts (exact geometry, 1080 × 1920)

### Layout A — Split-screen (default, ~55% of runtime)
```
y   0 ┌──────────────────────────┐  light bg #EBEBEE→#DFEAF0, subtle leaf-shadow texture 6–8% opacity
y 228 │   Title line (84 px)     │  only during hook (0–4 s) and section headers
y 328 │ ███ blue box 705×151 ███ │  x 136–841, radius 6 px, #0082FD
y 478 ┌─ CARD x117–963 (846 w) ──┐  white, 3 px #2C6CC5 border, radius 24 px,
      │   screen recording / UI  │  glow 0 0 24px rgba(5,130,249,.30)
y 938 └──────────────────────────┘
y 976   caption (100 px) centre y ≈ 1009
y1340 ╭─ FACE CAM x78–1002 ──────╮  radius 60 px top corners, bleeds off bottom edge
      │   head-and-shoulders      │  face centred x 540, eyes at y ≈ 1390–1420
y1920 ╰───────────────────────────
```
- When there's no title (after the hook), the card moves up: **card y 256–1276**, x 94–986 (892 w); caption centre **y ≈ 1398**; face cam is hidden (Layout C) or starts at y ≈ 1500.
- Card content changes every **1.0–2.0 s** while the face stays.

### Layout B — Full-face punch-in (pattern interrupt, ~25% of runtime)
- Talking head fills the frame, cropped to forehead-top at y ≈ 0–40, eyes at y ≈ 560–700.
- Caption centre **y ≈ 1325** (over chest), white `#EEF5FC`, no box, soft shadow `0 4px 24px rgba(0,0,0,.35)`.
- Hold **2.0–5.0 s** (measured: 15.0→17.5 s in `ref_DfNH`, 35.0→38.4 s in `ref_De82`).
- Use it for: an opinion, a punchline, or the takeaway. That's when Nazil's face matters more than the visual.

### Layout C — Full-screen card on blurred backdrop (~20% of runtime)
- Card x 94–986, y 256–1276 (892 × 1020), radius 24 px, 3 px blue border + glow.
- Backdrop = the same footage scaled to 300%, Gaussian blur 60 px, darkened to `#2A2C2D` average (brightness −45%).
- Caption centre **y ≈ 1398** in `#EEF5FC`.
- Inside cards: zoom on the key line, plus a highlighter sweep (`#B3D4FC`) across the exact sentence being spoken.

### Layout D — CTA (last 2.5–3.5 s)
- Layout B framing. "comment" at y 1316–1394 (x-centre 540), keyword at **y 1435–1491**, centred.
- Keyword in curly quotes "Word", `#FEFA62`, glow (see §7).

---

## 6. Captions

| Rule | Value |
|---|---|
| Unit | Chunk of **1–3 words**, **1 line**, centred. Never 2 lines. |
| Build | Words **accumulate** inside a chunk ("have" → "have to" → "have to pay"), then the chunk clears at a phrase boundary. |
| Word entrance | Opacity 0→1 + Gaussian blur 12 px→0 + translateY 8 px→0 over **0.10 s (3 frames)**, ease-out (`cubic-bezier(.22,1,.36,1)`), starting **0.03 s before** the Whisper word start. |
| Chunk clear | Hard cut (0 frames), on the first frame of the next chunk. |
| Max chars per chunk | 22 |
| Emphasis | Exactly one word, Instrument Serif Italic 104 px, `#0582F9`, same entrance + a 1.00→1.06→1.00 scale over 0.25 s. **≤ 1 per sentence** (Style Guard). |
| Numbers and product names | May use the accent colour in Inter Display (e.g. "LTX 2.5", "50%") without italics. Counts toward the 1-per-sentence limit. |
| Never | Background boxes behind captions (Variant C only), stroke outlines, all-caps captions, emoji, karaoke colour fill. |

---

## 7. Motion

| Element | Timing | Easing | Details |
|---|---|---|---|
| Hook title build | Words appear at **0.20 s intervals**; full title by **0.40–0.60 s** | ease-out | Line 1 word-by-word; blue box grows horizontally 0→705 px over 0.20 s, then the serif text blurs in. |
| Card entrance (new card) | **0.30 s** | `cubic-bezier(.16,1,.3,1)` (expo-out) | Hard cut to the new card at 100% opacity, offset +24 px Y → 0. The blue border glow ramps 0→100% over the same 0.30 s. |
| Card content swap (same card) | **0.10–0.15 s** | ease-out | Cross-fade + 6 px blur. Rows "fill in" top-to-bottom at 0.067 s (2-frame) stagger. |
| Value change ($69.99 → $0) | **0.10 s per row**, 0.067 s stagger | ease-in-out | Old value blurs out upward 10 px, new value blurs in from below in accent blue. |
| Big-stat pop ("7.4B") | 0.25 s in, hold ≥ 1.0 s | back-out (overshoot 1.04) | Frosted dark pill fades in under it at 0.15 s. |
| Highlighter sweep on document | **0.20–0.30 s** left→right | linear | `#B3D4FC`, behind the text, timed to the spoken phrase. |
| Card zoom-in on detail | 1.00→1.15 scale over 0.6–1.0 s | ease-in-out | Max 1 per card. No continuous Ken Burns. |
| Split → full-face | Hard cut | — | No zoom transition. The cut *is* the transition. |
| Full-face push-in | 1.00→1.04 over the whole hold | linear | Barely perceptible. Never faster. |
| CTA keyword | 0.15 s blur-in, then glow | ease-out | Glow `0 0 28px rgba(254,250,98,.45)` (refs ~.9; halved per Style Guard). |
| Banned | — | — | Spins, swipes, zoom-blur transitions, shake, RGB glitch, light leaks, 3D flips. |

**Change frequency:** something meaningful changes on screen every **≤ 1.5 s** (new card, card content, or value), and a new caption word lands every **0.22–0.30 s** (speech rate 3.4–4.6 words/s). The face is the anchor that does *not* change.

---

## 8. Colour grading (talking head)

Measured from Nick's full-face shots (`ref_DfNH` 16.8 s):

| Metric | Target |
|---|---|
| Mean RGB | 0.40 / 0.33 / 0.35 (slightly warm-magenta, natural) |
| Luma p5 / p50 / p95 | **0.01 / 0.35 / 0.79**. Deep blacks (black hoodie), no clipped highlights. |
| Mean saturation | **0.34** (natural; Style Guard says muted, so cap at 0.32) |
| Skin reference | `#BC8787` → `#B07C7D` |
| Wall / background | Warm grey `#B2A6A7`, plain, 1–1.5 m behind the subject, soft key light 45° |

**FFmpeg grade (starting point):**
```
eq=contrast=1.06:saturation=0.90:gamma=0.98,
colorbalance=rs=-0.02:bs=0.02:rh=0.01,
noise=alls=4:allf=t   # subtle grain, Style Guard "texture"
```
- Never use teal-orange LUTs, crushed fades, or vignettes stronger than 10%.
- Screen recordings are **not** graded. Keep UI colours true.

---

## 9. Sound design

| Item | Value (measured) |
|---|---|
| Integrated loudness | **−14.0 LUFS** (all 5 refs: −14.1 to −14.2) |
| True peak | **−1.0 dBTP** max (refs hit −0.3 to +0.6, too hot; we stay safe) |
| Voice level | Median **−20 dBFS RMS** while speaking (refs −18.3 to −20.8) |
| Music bed | **~10 dB under voice** (≈ −30 dBFS RMS), measured in the post-speech tail of Nick reels (−29 to −31.5 dBFS). Tonal, low-key, minimal-electronic or soft piano/ambient. No vocals, no drops. Fades out over the last 0.5 s. |
| Silence | All pauses removed: mean word gap **0.012–0.021 s**, max **0.40 s**. Rule: cut every pause > **0.25 s**, leaving 0.06 s tails. |
| Whoosh (transition) | Broadband noise, spectral centroid **3.8–5 kHz**, ≈ **−15 dBFS** in refs. **We use −21 dBFS.** Length 0.25–0.4 s, peaking **on the cut frame**. Only on layout changes (A↔B↔C). Max 1 per 3 s. |
| Soft hit / thump | Centroid ~1.3–1.7 kHz, low-share 10–20%, ≈ −14 dBFS in refs, **we use −20 dBFS**. On section starts ("Plugin Number Two") and on big-stat pops. |
| UI tick / pop | Short (< 0.08 s) click at −24 dBFS on value changes ($ → $0) and checkmarks. Optional; max 4 per video. |
| Hook (0–0.3 s) | Refs open loud (first 0.3 s at −9 to −14 dB): a hit or whoosh **on frame 0** under the first word. We use one soft hit at −18 dBFS. |
| Outro | A soft whoosh on the CTA keyword reveal, then the music tail. |
| Banned | Bass drops, risers longer than 1 s, cartoon boings, record scratches, "vine boom", laugh tracks. |

**FFmpeg final loudness pass:** `loudnorm=I=-14:TP=-1.0:LRA=7`

---

## 10. Pacing & structure

| Metric | Measured | Target |
|---|---|---|
| Hard cuts (scene-detect) per video | 8–14 | 10–14 |
| Average shot length (layout-level) | **3.2–5.4 s** (median 2.7–4.2 s) | **3.5 s** |
| Visual content change inside a shot | every 1.0–2.0 s | every ≤ 1.5 s |
| Speech rate | 3.4–4.6 words/s | 3.6–4.2 (Nazil should sound conversational, not rushed) |
| First cut | 1.04–5.3 s (Nick: **1.7 s**) | **1.5–2.0 s** |
| CTA | last 2.5–3.5 s | last 3.0 s |

### Hook: the first 3 seconds (how the references do it)
1. **Frame 0 is already busy.** No black frame, no logo, no fade-in. The first word is spoken at **0.00 s** in all 5 refs.
2. **The claim is on screen as text by 0.4–0.6 s**: a two-line title (sans line + serif-italic blue box) that *states the promise* ("Clone Any App With **Claude Code**", "The AI Video Model **You Fully Own**", "5 Plugins Your **Claude Code Needs**").
3. **A visual proof is on screen by 1.0 s.** The card shows the thing working (app icons mapping to free clones; subscription total → **$0** by 3.0 s).
4. **First cut at 1.7 s** (Nick) to a second proof card; a second change at ~3.7 s.
5. Face is visible the whole hook (bottom split), so it reads as a person, not an ad.

### Our hook formula (Style Guard + refs)
- 0.0 s: Nazil says an **assumption-challenging statement** (Style Guard "Hook"). Title appears 0.2–0.6 s.
- 1.0 s: Proof visual.
- 1.5–2.0 s: first cut / card change.
- 3.0 s: the tension is clear ("…but that's not the real problem").

### Story arc (Style Guard, mapped to the timeline for a 45 s video)
| Beat | Time | Layout |
|---|---|---|
| Hook: challenge an assumption | 0–3 s | A with title |
| Context: observation / research / real-world problem | 3–12 s | A / C |
| Tension: why the usual view is incomplete | 12–24 s | C → B (one punch-in) |
| Insight: Nazil's mental model | 24–38 s | A / C, one emphasis word per sentence |
| Takeaway + CTA | 38–45 s | B → D |

---

## 11. Variants (use only when the brief asks)

### Variant B: "Warm UI explainer" (Wink Guys, `ref_DfJ52`)
- Background: orange vertical gradient `#F88837` (top) → `#F06C19` (bottom), faint 1 px grid at 6% white plus soft vertical light streaks.
- Eyebrow: "01 // SETUP", Inter 28 px, letter-spacing 0.35 em, `#FFE5CC`, y ≈ 130.
- Headline: Inter Display 64 px white, mixed with a serif italic word, plus big numerals in Inter 800 (~96 px), y ≈ 222–283.
- Cards: white `#FFFFFF`, title bar `#F5F3EF`, radius 32 px, x 92–988.
- Hook: hand-drawn marker caps (≈ *Permanent Marker*) over a photographed desk scene, built word by word at 0.20 s; scene change at 2.0 s.
- Step chips "Step 01 / 02 / 03" over a dark talking head (pill, accent orange).
- Music bed louder (≈ 2–3 dB under voice). Avoid this for intellectual content.

### Variant C: "Documentary / research" (Varun Mayya, `ref_DfSNy`)
- Captions in a **black box** `#000000`, radius 10 px, padding 16 × 8 px, white text ≈ 48 px, 3–5 words, centre y ≈ 1410.
- Black marker-highlight bars sweeping across paper/blog text in sync with speech.
- Full-bleed papers, tweets, charts on white. Bar-chart reveals (black base vs blue result, e.g. 7.9 → 48.1).
- Face appears only at the start inset and at the end (~ last 2 s).
- Best fit for the Style Guard's "research" beats. Can be used inside a default video for 3–6 s.

---

## 12. HyperFrames implementation notes

- Composition 1080×1920 @ 30 fps. One sub-composition per layout (A, B, C, D) plus `captions.html` driven by Whisper word JSON.
- **Vendor GSAP locally** (`vendor/gsap.min.js`). The CDN is blocked in Claude's sandbox.
- Caption track: build from Whisper `--word_timestamps True`. Chunk rule = break at punctuation, or after 3 words, or at 22 chars.
- Emphasis words: listed per script in `emphasis.json` (max 1 per sentence), chosen by Claude and approved in the storyboard.
- Render, then run an ffmpeg pass: grade (§8) → `loudnorm` (§9) → export to `Export/`.

---

## 13. Final quality gate (run before every export)

1. Does it sound like Nazil (curious, direct, a little provocative), not a motivational ad?
2. Is the hook claim on screen by 0.6 s and a proof visual by 1.0 s?
3. Is every visual *proving* the sentence it sits under? Delete anything decorative.
4. Max one emphasis word per sentence? No glitch, no neon, no stock filler?
5. Pauses > 0.25 s removed; average shot ≈ 3.5 s; something changes every ≤ 1.5 s?
6. −14 LUFS, ≤ −1 dBTP, music ~10 dB under voice, whooshes only on layout changes?
7. Would it still be compelling with every effect switched off?

When in doubt: clarity, restraint, authenticity, intellectual depth.
