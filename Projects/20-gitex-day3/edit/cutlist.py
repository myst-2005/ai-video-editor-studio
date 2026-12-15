"""GITEX Day 3 vlog v1 cut list -> timeline.csv, timeline.md, picks.json.

Every row is one piece on V1 (picture + its own sound unless 'audio' says otherwise).
Times are seconds in the 30 fps copies in footage_30fps/. Clip ids: '0891' = IMG_0891, 'P0941' = photo IMG_0941.
'flip' = front-camera clip, mirror it back so signs read correctly.
"""
import json, csv, os
FPS = 30
def snap(t): return round(round(t * FPS) / FPS, 3)

# (section, clip, in, out, audio, caption / what you say (English), picture notes)
CUTS = [
 # ---------------- TRAILER (fast teaser on the music, then title) ----------------
 ("Trailer", "0909", 0.00, 1.95, "sync", "\"Okay, this is so crazy!\"", "du LED light floor"),
 ("Trailer", "0914", 2.10, 5.10, "sync", "\"It's in ice and water.\"", "Rugged phone in a tank of ice"),
 ("Trailer", "0908", 0.00, 1.40, "music", "-", "Speed test on screen: 5049 Mbps"),
 ("Trailer", "0900", 17.60, 19.20, "music", "-", "Hologram man in a glass tube"),
 ("Trailer", "0891", 10.60, 12.60, "sync", "\"We just took the ticket.\"", "Joby boarding pass in hand"),
 ("Trailer", "0916", 0.00, 0.95, "sync", "\"This is a projector.\"", "Phone with a built-in projector"),
 ("Trailer", "0898", 31.10, 36.10, "sync", "\"Data-driven governance at its peak.\"", "Selfie in the hall"),
 ("Trailer", "0907", 0.00, 2.10, "sync", "\"Guys, this could be a very, very wild take.\"", "Selfie"),
 ("Trailer", "P0941", 0, 3.50, "music hit", "TITLE: GITEX GLOBAL 2026 · DAY 3 · The final day", "Photo 0941: Dubai Exhibition Centre sign at sunset, slow push-in"),
 # ---------------- 1. THE FINAL DAY ----------------
 ("The final day", "0892", 0.00, 5.60, "sync", "\"Hello guys, welcome back to the final day of GITEX. Today we came to North Hall to cover the main thing.\"", "Selfie walking in. Lower third 'DAY 3 · THE FINAL DAY'"),
 ("The final day", "0892", 8.15, 13.00, "sync", "\"We didn't cover North Hall yesterday, because it's very, very big.\"", "Selfie, GITEX sign behind"),
 # ---------------- 2. AIR TAXI ----------------
 ("#1 Air taxi", "0889", 0.40, 4.60, "music", "Lower third: Joby · Electric air taxi", "Joby air taxi, people scanning tickets. Tag 'COOL THING #1'"),
 ("#1 Air taxi", "0891", 0.00, 1.40, "sync", "\"So guys, we're at the air taxi.\"", "Selfie outside the hall"),
 ("#1 Air taxi", "0891", 3.10, 8.70, "sync", "\"We get to try it in VR, which is not a big deal.\" ⚠️", "Selfie"),
 ("#1 Air taxi", "0891", 9.10, 17.70, "sync", "\"We just took the ticket, and it's ready. If you look, you can see the name and everything.\"", "Holds the boarding pass up to the lens"),
 ("#1 Air taxi", "0890", 2.40, 5.00, "music", "-", "Air taxi wide, door open"),
 # ---------------- 3. TRANSPARENT SCREENS ----------------
 ("#2 See-through screens", "0893", 0.00, 1.90, "sync", "\"This is the special thing about this display. Look at the background.\"", "Screen with the room visible through it. Tag 'COOL THING #2'"),
 ("#2 See-through screens", "0894", 1.85, 7.00, "sync", "\"Guys, it's a screen you can see right through. Transparent.\" ⚠️", "Hand behind the glass"),
 ("#2 See-through screens", "0895", 0.00, 1.40, "sync", "\"This is a transparent monitor.\"", "Swiping app mockups"),
 ("#2 See-through screens", "0895", 4.20, 10.10, "sync", "\"You can see the background, and at the same time it's a touch screen.\"", "Tap on the glass"),
 ("#2 See-through screens", "0900", 0.00, 3.40, "music", "-", "Hologram man in a glass tube (your 'not perfect' comment left out)"),
 # ---------------- 4. DUBAI IS DATA-DRIVEN ----------------
 ("AI everywhere in Dubai", "0896", 0.00, 5.75, "sync", "\"So guys, literally, from the finance sector to health...\"", "Rotated 90°: booth kiosks 'Every Transaction Matched'"),
 ("AI everywhere in Dubai", "0896", 14.80, 17.90, "sync", "\"they bring AI into everything.\"", "-"),
 ("AI everywhere in Dubai", "0896", 18.00, 22.70, "sync", "\"That's one of the really good things about Dubai.\"", "-"),
 ("AI everywhere in Dubai", "0897", 4.00, 7.60, "nat", "-", "Walk past the astronaut suit and Dubai screens"),
 ("AI everywhere in Dubai", "0898", 0.00, 9.40, "sync", "\"The reason Dubai can do things like this is because they're data-driven.\"", "Selfie in the hall"),
 ("AI everywhere in Dubai", "0898", 10.30, 12.20, "sync", "\"Dubai is basically data-driven.\"", "-"),
 ("AI everywhere in Dubai", "0898", 16.30, 22.80, "sync", "\"They have really good data governance, and the data is all connected.\"", "B-roll on top: 7X logistics dashboard photo", {"cover": [("P0906", 0, 1.0, 5.3)]}),
 ("AI everywhere in Dubai", "0898", 22.90, 29.20, "sync", "\"So they can easily move whatever platform they build, because they have the data.\"", "B-roll on top: tow-dispatch dashboard", {"cover": [("0902", 2.0, 0.5, 5.5)]}),
 ("AI everywhere in Dubai", "0898", 31.10, 36.10, "sync", "\"That's one of the cool things about Dubai: data-driven governance at its peak.\"", "Back to you. Stamp 'DATA-DRIVEN'"),
 # ---------------- 5. VIBE CODING ----------------
 ("Built with AI", "0901", 0.00, 9.40, "sync", "\"Guys, this is a UAE auction, and the interesting thing: I think it's completely AI-generated.\" ⚠️", "Touch table, 'Proud of UAE' marketplace"),
 ("Built with AI", "0901", 15.00, 19.10, "sync", "\"So I think the UAE has started vibe coding.\"", "Hand on the dispatch map"),
 ("Built with AI", "0905", 0.00, 1.95, "sync", "\"Even now, lots of people tell me most companies still haven't accepted vibe coding.\"", "Selfie, Airbus booth behind"),
 ("Built with AI", "0905", 3.75, 7.10, "sync", "\"Here in Dubai, it's gone full stack. You can tell when you see the UI.\" ⚠️", "-"),
 ("Built with AI", "0905", 9.75, 16.20, "sync", "\"It looks like they didn't hand-build the UI. It's made without standard code.\" ⚠️", "B-roll on top: 'AI Field Agent' table", {"cover": [("0910", 0.0, 1.5, 4.3)]}),
 ("Built with AI", "0905", 20.85, 22.80, "sync", "\"So yeah, start using AI, guys.\"", "Back to you"),
 ("Built with AI", "0912", 0.50, 3.60, "nat", "-", "Rotated 180°: compliance dashboard 'Traffic & logistics'"),
 # ---------------- 6. MY WILD TAKE ----------------
 ("My wild take", "0907", 0.00, 2.10, "sync", "\"Guys, this could be a very, very wild take.\"", "Selfie, hand on cheek. Chip 'MY TAKE'"),
 ("My wild take", "0907", 2.30, 14.80, "sync", "\"But the way Dubai is using AI, there's a high chance they're using API models for everything.\" ⚠️", "Selfie"),
 ("My wild take", "0907", 21.80, 29.80, "sync", "\"If AI prices go up, it could affect Dubai's infrastructure.\"", "-"),
 ("My wild take", "0907", 35.50, 41.95, "sync", "\"It's a possibility. God forbid, nothing like that happens, because they're using AI so much.\"", "-"),
 ("My wild take", "0907", 42.70, 49.10, "sync", "\"Unless they move to their own models, I think it's a big risk for them, at least.\"", "-"),
 # ---------------- 7. ROUGH & TOUGH ----------------
 ("#3 Rugged tech", "0914", 0.00, 5.10, "sync", "\"Guys, there's a phone here. It's in ice and water.\"", "Phone in the tank. Tag 'COOL THING #3'"),
 ("#3 Rugged tech", "0914", 6.50, 8.50, "sync", "\"It's been in the water for 100 minutes.\"", "Timer on the phone screen"),
 ("#3 Rugged tech", "0915", 2.00, 6.80, "sync", "\"This one's in ice, and this one's in rocks.\" ⚠️", "Ice, then stones. Lower third 'Ulefone rugged phones'"),
 ("#3 Rugged tech", "0916", 0.00, 0.95, "sync", "\"This is a projector.\"", "Projector ON/OFF toggle on the phone"),
 ("#3 Rugged tech", "0917", 0.90, 5.20, "sync", "\"I don't know if you can see it, but this is the projector.\"", "Projection on the white board"),
 ("#3 Rugged tech", "0918", 4.30, 5.60, "sync", "\"It's very tough.\"", "You tap the phone, projection behind"),
 ("#3 Rugged tech", "0920", 10.40, 13.20, "sync", "\"Multi-display.\"", "Rugged laptop. Lower third 'Durabook rugged laptops'"),
 ("#3 Rugged tech", "0920", 19.40, 21.80, "sync", "\"Super duper.\"", "Hand on the keyboard"),
 # ---------------- 8. SPEED + LIGHTS ----------------
 ("#4 du speed test", "0908", 0.00, 2.20, "music", "Stamp: 5,049 Mbps ↓ (as shown on screen)", "Speed test 'GO' on the du stand. Tag 'COOL THING #4'"),
 ("#4 du speed test", "0909", 0.00, 1.95, "sync", "\"Okay, this is so crazy!\"", "LED light floor"),
 ("#4 du speed test", "0909", 2.00, 6.80, "music", "-", "LED floor, building model"),
 # ---------------- 9. MAIN STAGE ----------------
 ("Main stage", "0923", 0.60, 6.90, "stage sound", "Speaker: \"It's a very grey area. Very, very grey area. But I always urge people...\"", "Talk 'The Global Reset 2027'. Lower third with the talk title"),
 ("Main stage", "P0922", 0, 2.00, "music", "-", "Photo 0922: the same talk"),
 # ---------------- 10. TALK TO YOUR FUTURE ----------------
 ("Talk to your future", "0928", 0.50, 6.50, "sync", "\"You can open your eyes. You can touch the snow.\" ⚠️", "Rotated 90° + flip: you looking up in the cloud room"),
 ("Talk to your future", "0934", 0.20, 5.60, "sync", "\"We got a nice cookie. It was actually very crazy.\"", "Selfie walking out"),
 ("Talk to your future", "0934", 6.40, 11.95, "sync", "\"There was a lot of sound and light therapy inside.\"", "-"),
 ("Talk to your future", "0934", 11.95, 17.05, "sync", "\"You get to talk to the future. It's really crazy. And also very emotional.\"", "-"),
 ("Talk to your future", "P0933", 0, 2.50, "music", "-", "Photo 0933: 'Your future self left you a gift' wall with NAZIL on the letter board"),
 ("Talk to your future", "0934", 17.35, 27.50, "sync", "\"You get a cookie, and inside there are lots of things written. About me, my future, patience, kindness, all those things.\"", "-"),
 # ---------------- 11. WRAP-UP ----------------
 ("Wrap-up", "0935", 0.00, 2.20, "sync", "\"Okay guys, almost everything is covered.\"", "Selfie outside, sun, hand on head"),
 ("Wrap-up", "0936", 2.00, 10.40, "sync", "\"But I might have missed some stalls. It's very, very, very big.\"", "Rotated 180° + flip: selfie, palm trees"),
 ("Wrap-up", "0937", 0.00, 3.40, "sync", "\"So yeah, GITEX is ending. It's really great.\"", "Selfie under the flags"),
 ("Wrap-up", "0937", 3.70, 10.80, "sync", "\"I feel it's very saturated. In a lot of stalls, especially SaaS products, they're all the same.\"", "-"),
 ("Wrap-up", "0937", 11.30, 19.10, "sync", "\"CRM: I've seen maybe 5–10. Lead generation: 5–10. HRM: 5–10.\"", "Chips pop in: CRM ×10 · LEADS ×10 · HRM ×10"),
 ("Wrap-up", "0938", 1.20, 3.00, "sync", "\"The other insight:\" ⚠️", "Selfie walking out (optional block, see questions)"),
 ("Wrap-up", "0938", 8.10, 16.20, "sync", "\"most of the Indian startups here are selling software products.\" ⚠️", "-"),
 ("Wrap-up", "0938", 21.95, 28.40, "sync", "\"There are lots of hardware products from Japan, Korea and other countries.\" ⚠️", "-"),
 ("Wrap-up", "0938", 30.40, 39.40, "sync", "\"I think that's actually really good. That's why the software is so good. Hardware isn't like that.\" ⚠️", "-"),
 ("Wrap-up", "0924", 1.80, 4.00, "music", "-", "Portrait: exit banner 'See you next year · GITEX · 06–09 Dec 2027'"),
 ("Wrap-up", "0939", 0.70, 3.40, "sync", "\"GITEX is done. Expo City is behind me.\" ⚠️", "Rotated + flip: selfie, fist up, Expo City"),
 ("Wrap-up", "P0941", 0, 4.00, "music", "Card: Thanks for watching the GITEX 2026 series · Day 2 + Day 3 recap", "Photo 0941: DEC sign at sunset"),
 ("End screen", "0909", 2.50, 6.10, "music", "End screen: Subscribe + 'Watch Day 2' slot (right half kept empty)", "LED floor, blurred + darkened; holds as freeze to 10 s", {"dim": True}),
]
END_HOLD = 6.4  # freeze-frame extension on the last shot -> 10 s end screen

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from day3_fix import FLIP, PORTRAIT, ROTATE, src

def tc(t):
    m, s = divmod(t, 60); return f"{int(m)}:{s:05.2f}"

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
import subprocess, math
_dur, _words = {}, {}
def clip_dur(p):
    if p not in _dur:
        _dur[p] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(ROOT, p)]))
    return _dur[p]
def words(p):
    if p not in _words:
        f = os.path.join(ROOT, "analysis/stt", os.path.basename(p)[:-4] + ".json")
        _words[p] = [w for w in json.load(open(f, encoding="utf-8"))["words"] if not w["text"].startswith("[")] if os.path.exists(f) else []
    return _words[p]
def safe(p, a, b):
    """Day 3: Whisper 'translate' word times are spread evenly over each sentence, so they can't be trusted
    for word-level snapping. In/out points sit on Whisper's sentence (VAD) boundaries, set by hand;
    here we only keep the cut on the 30 fps grid and inside the clip."""
    last = math.floor(clip_dur(p) * FPS - 1) / FPS
    return snap(a), min(snap(b), last)

rows, rec, picks = [], 0.0, []
for i, (sec, c, a, b, aud, cap, pic, *rest) in enumerate(CUTS, 1):
    fx = rest[0] if rest else {}
    if not c.startswith("P"): a, b = safe(src(c), a, b)
    a, b = snap(a), snap(b); d = snap(b - a)
    if i == len(CUTS): d = snap(d + END_HOLD)
    rows.append(dict(n=i, section=sec, clip=c, src=src(c), src_in=a, src_out=b, rec_in=snap(rec), rec_out=snap(rec + d),
                     dur=d, audio=aud, flip=c in FLIP, portrait=c in PORTRAIT, caption=cap, picture=pic))
    fx = dict(fx)
    if "cover" in fx: fx["cover"] = [dict(clip=cc, src=src(cc), src_in=si, at=s0, to=s1, flip=cc in FLIP, portrait=cc in PORTRAIT) for cc, si, s0, s1 in fx["cover"]]
    picks.append(dict(n=i, section=sec, clip=c, src=src(c), **{"in": a, "out": b}, dur=d, rec_in=snap(rec), flip=c in FLIP,
                      portrait=c in PORTRAIT, audio=aud, caption=cap, fx=fx))
    rec += d

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "timeline.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(picks, open(os.path.join(here, "picks.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

md = ["| # | Time | Source | What you say / on screen | Picture | Sound |", "|---|---|---|---|---|---|"]
chapters, last = [], None
for r in rows:
    if r["section"] != last:
        md.append(f"| | **{tc(r['rec_in'])}** | | **{r['section'].upper()}** | | |"); chapters.append((tc(r['rec_in']), r['section'])); last = r["section"]
    s = r["clip"] if r["clip"].startswith("P") else f"{r['clip']} @ {r['src_in']:.2f}–{r['src_out']:.2f}"
    tags = (" · flip" if r["flip"] else "") + (" · portrait" if r["portrait"] else "")
    md.append(f"| S{r['n']:02d} | {tc(r['rec_in'])}–{tc(r['rec_out'])} | {s} | {r['caption']} | {r['picture'].replace(', flip', '').replace('flip, ', '')}{tags} | {r['audio']} |")
open(os.path.join(here, "timeline.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
def yt(t):
    m, s = t.split(":"); return f"{int(m)}:{int(float(s)):02d}"
open(os.path.join(here, "chapters.txt"), "w", encoding="utf-8").write("\n".join(f"{yt(t)} {n}" for t, n in chapters if n != "End screen") + "\n")
from collections import OrderedDict
secs = OrderedDict()
for r in rows: secs[r["section"]] = secs.get(r["section"], 0) + r["dur"]
print(f"TOTAL {tc(rec)}  ({len(rows)} pieces)")
for k, v in secs.items(): print(f"  {k:24s} {v:5.1f}s")
