# MYST Edge Reel Studio — instructions for Claude

1-minute animated explainer reels for Instagram, in Nazil's cloned voice. No talking-head filming:
animated graphics + captions + voice. Read `BRAND.md` before writing anything.

## Pipeline (one folder per reel: `reels/<id>/`)

1. **Ideas → research.** Every number, date and name needs 2 independent sources. Log them in
   `reels/<id>/sources.md` as verified / estimate / opinion. Anything unverifiable is left out or
   softened ("according to reports"). Never invent numbers.
2. **Script.** `npm run new -- <id> "<title>"`, then fill `reels/<id>/script.json`
   (schema in `src/types.ts`). 45–70 s spoken. Structure: Hook 0–5 s → Story 15–25 s →
   How it works 10–15 s → What to do 10–15 s (best tip last) → CTA 5 s.
   - Each scene: `label`, one `visual`, 1–4 `lines`. Highlight English words with `*stars*`
     (max 1 per line).
   - Add `"say"` to any line the voice could misread: numbers, years, phone numbers, short forms,
     e.g. text `1930` → say `വൺ നൈൻ ത്രീ സീറോ`, text `2024` → say `ടു തൗസൻഡ് ട്വന്റി ഫോർ`.
   - **Get Nazil's approval of the script before the voice is made.** Changing a word later means
     redoing the audio.
3. **Voice.** `npm run voice-text -- <id>` writes `reels/<id>/voice-text.txt`. Paste it into
   ElevenLabs Text-to-Speech with the cloned voice (Eleven v4, stability 50, similarity 75,
   speed 1.0). Download the better take as MP3 into `reels/<id>/`. With Claude in Chrome connected
   and Nazil's permission, Claude can do this step in his browser.
4. **Sync.** `npm run prep -- <id>` normalises loudness (−14 LUFS), trims long pauses, detects
   pauses and lines each caption up with the pause where it starts. Lines marked
   "no clear pause, estimated" are worth a look.
5. **Check.** `npm run check -- <id>` renders a still per caption line with Instagram's covered
   areas in red → `reels/<id>/check/contact-sheet.png`. Read every frame like a viewer: overlaps,
   text in red zones, misleading wording, empty boxes. Fix, re-prep if lines changed, check again.
6. **Render.** `npm run render -- <id>` → `D:\AI VIDEO EDTIOR\Export\reels\<id>.mp4`
   (`--all` renders every prepared reel without an MP4: the overnight batch).
7. **Hand-off.** Fill `reels/<id>/instagram-caption.md`: Malayalam + English, 3–4 lines, ends with a
   question or CTA, 6–8 hashtags.

## Visual types (`src/visuals/index.tsx`)
`title` (hook headline) · `counter` (animated number) · `checklist` (ticks/numbered steps, items land
with the lines) · `chat` (phone chat bubbles) · `phone` (notification + optional warning) ·
`stamp` (slam-in verdict) · `icons` (2–6 icon tiles) · `bars` (comparison) · `cta` (logo + follow).
Icons are Lucide names (`ShieldCheck`, `Phone`, `IndianRupee`, …). Make each visual explain the line
being spoken, not decorate it. Add new visual types when a story needs one.

## Rules
- Safe zones: nothing important in the top 180 px, bottom 400 px, or right 130 px below y = 980.
  The layout in `src/theme.ts` already respects them; new visuals must stay inside the stage box.
- Real company logos and photos are OK when the reel is about that company or person (editorial use). Take them from Wikimedia Commons (clear licence), never random Google Images (mostly copyrighted). Save in public/images/, log source + licence + credit in the reel's sources.md, and show a photo credit on screen when the licence asks for one. Never imply endorsement.
- No emoji inside videos (they render as empty boxes). Use icons.
- No alarming or misleading on-screen lines ("TARGET COMPROMISED"). Honest wording only.
- Only Nazil's own voice is cloned. Say in the video when it's AI-made, where it matters.
- Remotion licence: free for individuals and companies with up to 3 employees. If MYST grows past
  that, a Remotion company licence is needed.
