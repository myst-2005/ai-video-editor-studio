"""GITEX vlog v1 cut list -> timeline.csv, timeline.md, picks.json.

Every row is one piece on V1 (picture + its own sound unless 'audio' says otherwise).
Times are seconds in the 30 fps copies in footage_30fps/. Clip ids: '25' = Nazilvlog_25_video.
'flip' = front-camera clip, mirror it back so signs read correctly.
"""
import json, csv, os
FPS = 30
def snap(t): return round(round(t * FPS) / FPS, 3)

# (section, clip, in, out, audio, caption / what you say (English), picture notes)
CUTS = [
 # ---------------- TRAILER (fast teaser on the music, then title) ----------------
 ("Trailer", "25", 0.15, 2.10, "sync", "\"A robot is playing table tennis here!\"", "Unitree court from the balcony"),
 ("Trailer", "09", 1.00, 2.00, "nat", "-", "Concept car interior"),
 ("Trailer", "16", 18.50, 21.98, "sync", "\"So, so, so shocking.\"", "Selfie"),
 ("Trailer", "31", 2.05, 4.85, "sync", "\"It makes your bed for you.\"", "UniX AI home robot"),
 ("Trailer", "0848", 0.00, 1.00, "nat", "-", "F1 sim"),
 ("Trailer", "45", 1.00, 2.20, "nat", "-", "Humanoid robot"),
 ("Trailer", "19", 29.20, 30.50, "sync", "\"That's an air taxi.\"", "Air taxi behind you"),
 ("Trailer", "37", 0.00, 1.20, "nat", "-", "Main stage"),
 ("Trailer", "16", 5.60, 6.40, "sync", "\"No words.\"", "Selfie"),
 ("Trailer", "08", 0.30, 1.50, "nat", "-", "Hall crowd"),
 ("Trailer", "19", 7.30, 9.90, "sync", "\"The future is really, really, really great.\"", "Selfie at sunset"),
 ("Trailer", "P39", 0, 3.50, "music hit", "TITLE: GITEX GLOBAL 2026 · Dubai vlog", "Photo 39 (you at the GITEX sign), slow push-in"),
 # ---------------- 1. GETTING THERE ----------------
 ("Getting there", "03", 0.15, 5.10, "sync", "\"Hi guys, welcome back to my vlog. Today we're going to GITEX.\"", "Selfie on the metro escalator, flip"),
 ("Getting there", "14", 0.00, 3.00, "music", "-", "Metro carriage"),
 ("Getting there", "43", 0.00, 4.50, "music", "-", "GITEX + North Star tents from the train window"),
 ("Getting there", "47", 4.95, 9.95, "sync", "\"What I'm seeing is the dome, our Expo. And we're gonna reach there.\"", "Window view, trees + skyline"),
 ("Getting there", "46", 0.15, 2.65, "sync", "\"Step one is just getting there. It's a task.\"", "Selfie on escalator, flip"),
 ("Getting there", "22", 0.00, 3.10, "music", "-", "Walkway crowd"),
 ("Getting there", "11", 0.00, 2.20, "music", "-", "Outside the halls, mascot sign"),
 ("Getting there", "P05", 0, 2.00, "music", "-", "Photo 05 selfie at the GITEX sign, flip"),
 # ---------------- 2. WHAT IS GITEX ----------------
 ("What is GITEX", "51", 0.00, 4.10, "sync", "\"So guys, we're inside GITEX. For anyone who doesn't know what GITEX is,\"", "Selfie outside the tents, flip"),
 ("What is GITEX", "51", 4.85, 7.45, "sync", "\"to put it simply, it is\"", "B-roll on top: 08 hall crowd", {"cover": [("08", 1.5, 0.0, 2.6)]}),
 ("What is GITEX", "51", 11.45, 19.30, "sync", "\"the most anticipated tech event of the entire world. One of the biggest events for tech and AI.\"", "Lower third 'GITEX Global · Dubai'; booth B-roll covers the extreme close-up", {"cover": [("20", 1.0, 1.2, 6.2)]}),
 ("What is GITEX", "51", 23.05, 25.95, "sync", "\"I can't show you everything, it would be a whole cinema.\"", "Selfie"),
 ("What is GITEX", "51", 28.25, 31.00, "sync", "\"I'll show you some cool things I find very interesting.\"", "Selfie"),
 ("What is GITEX", "04", 0.00, 8.60, "sync", "\"I don't know why, but GITEX used to be about lots of interesting technologies. Right now it's all AI.\"", "Selfie in hall. B-roll on 'all AI': booth 'AI-First Future'", {"cover": [("01", 0.4, 5.6, 8.6)]}),
 # ---------------- 3. COOL THINGS ----------------
 ("#1 Paper tablet", "13", 0.20, 5.00, "sync", "\"This pad... it feels like paper.\"", "Portrait clip: blurred fill; chapter tag 'COOL THING #1'"),
 ("#1 Paper tablet", "13", 10.95, 13.95, "sync", "\"It's actually very thin.\"", "Pen writing"),
 ("#1 Paper tablet", "P38", 0, 2.00, "music", "Lower third: AINOTE Air 2", "Photo 38, product label visible"),
 ("#2 Translator earbuds", "23", 0.15, 5.40, "sync", "\"Guys, this is an interesting product. You get two of them...\" ⚠️", "Portrait: earbuds + phone, blurred fill; tag 'COOL THING #2'"),
 ("#2 Translator earbuds", "23", 11.00, 21.50, "sync", "\"Say you want to talk with someone: you take one, give the other to a friend who speaks another language, and you just have a conversation.\"", "Hand demo"),
 ("#2 Translator earbuds", "26", 0.00, 2.70, "sync", "\"...and you both talk in the same language.\"", "Selfie, flip"),
 ("#2 Translator earbuds", "26", 3.80, 6.75, "sync", "\"And we also have a friend here.\"", "Robot behind you"),
 ("#2 Translator earbuds", "26", 6.75, 8.10, "sync", "\"Yeah, he's very rude, I guess.\"", "Freeze-frame (from 5.4 s): robot centre-left, label '← the robot' beside its head (covers the passer-by)", {"freeze_at": 5.4, "label": "the robot ↓", "label_pos": (0.235, 0.15)}),
 ("#3 Robots", "31", 0.00, 4.80, "sync", "\"Guys, this is interesting. It makes your bed for you.\"", "UniX AI home robot; tag 'COOL THING #3'"),
 ("#3 Robots", "31", 10.90, 23.30, "sync", "\"Not just the bed: basic household and hotel services. Laundry, making coffee, grabbing snacks...\"", "Robot arm + demo screen"),
 ("#3 Robots", "31", 24.90, 25.70, "sync", "\"...everything.\"", "-"),
 ("#3 Robots", "45", 0.00, 5.30, "sync", "\"Guys, next one: this robot. AI powered.\"", "Humanoid at the Riello stand"),
 ("#3 Robots", "32", 1.20, 5.10, "sync", "\"Literally, look, the robot is playing table tennis.\"", "Unitree court wide"),
 ("#3 Robots", "25", 6.80, 8.00, "sync", "\"Even humans can't do that.\" ⚠️", "Rally close"),
 ("#3 Robots", "25", 27.30, 30.10, "sync", "\"See all the robots? It's a scene.\"", "Robot rows"),
 ("#3 Robots", "16", 0.00, 1.20, "sync", "\"So guys...\"", "Selfie, flip"),
 ("#3 Robots", "16", 5.60, 6.40, "sync", "\"No words.\"", "Selfie"),
 ("#3 Robots", "16", 10.85, 15.40, "sync", "\"I couldn't finish even one pavilion properly...\" ⚠️", "Selfie"),
 ("#3 Robots", "16", 15.62, 21.95, "sync", "\"...and that hall is literally, literally, literally so, so, so shocking.\"", "Selfie"),
 ("#4 Dubai Government", "49", 0.05, 7.10, "sync", "\"In Dubai, if you want to sue someone, you just type: 'I need to sue a client.' Done.\" + small label: Demo: AI assistant that registers a court case ⚠️", "Justice AI assistant screen; tag 'COOL THING #4'", {"label": "Demo: AI assistant that registers a court case"}),
 ("#4 Dubai Government", "49", 8.20, 14.60, "sync", "\"Not just that: UAE Pass, Dubai Build, Dubai Transport... loads of Dubai's own products here.\" ⚠️", "UAE digital ID + Dubai Gov stands"),
 # ---------------- 4. THE SOFTWARE FLOOR ----------------
 ("CRMs & AI agents", "10", 8.95, 12.60, "sync", "\"Okay guys, South Hall's done. Now we're going North.\"", "Walking selfie at DEC entrance, flip, whoosh"),
 ("CRMs & AI agents", "30", 0.05, 5.40, "sync", "\"So guys, there are tons of CRMs here. If you're building a CRM...\"", "Creatio + booths"),
 ("CRMs & AI agents", "19", 10.65, 18.10, "sync", "\"...if CRM is your product, you have a lot of competition.\"", "Selfie outdoors, flip"),
 ("CRMs & AI agents", "33", 0.25, 9.95, "sync", "\"Loads of CRMs, loads of AI voice agents and AI agents, that's most of it...\"", "Walking selfie, flip"),
 ("CRMs & AI agents", "33", 10.95, 13.10, "sync", "\"...and what isn't, is mostly hardware.\" ⚠️", "-"),
 ("CRMs & AI agents", "24", 0.35, 4.75, "sync", "\"JetBrains is here, Lenovo is here. JetBrains makes coding IDEs, if you don't know.\"", "JetBrains stand"),
 ("CRMs & AI agents", "20", 8.40, 10.30, "sync", "\"All IT companies.\"", "Booth rows"),
 # ---------------- 5. MAIN STAGE + AI CREATIVES ----------------
 ("Main stage & AI creatives", "37", 0.00, 2.50, "stage sound", "Speaker on stage (subtitled)", "Keynote close, GITEX Global 2026 backdrop"),
 ("Main stage & AI creatives", "27", 0.00, 4.60, "stage sound", "\"Eye tracking, with your gesture, with your voice...\"", "Keynote wide"),
 ("Main stage & AI creatives", "29", 0.00, 5.50, "sync", "\"To people still criticising AI creatives, I have one thing to say: look at this.\" ⚠️", "Selfie, flip"),
 ("Main stage & AI creatives", "09", 0.50, 7.40, "music", "-", "Concept car interior, purple light"),
 ("Main stage & AI creatives", "0848", 0.00, 1.40, "nat", "-", "F1 sim rig"),
 ("Main stage & AI creatives", "42", 0.00, 2.50, "nat", "-", "HP / Getac stand"),
 # ---------------- 6. WRAP-UP ----------------
 ("Wrap-up", "48", 0.00, 11.60, "sync", "\"One fun thing about GITEX: you can't cover it in one day. You need two or three days at least to really see it all.\"", "Selfie in hall, flip"),
 ("Wrap-up", "36", 0.05, 3.40, "sync", "\"Guys, you can see the crowd here.\"", "Rotate 90°, blurred fill"),
 ("Wrap-up", "35", 0.00, 4.60, "sync", "\"Okay guys, I got an interesting fan!\"", "Portrait, goodie fan"),
 ("Wrap-up", "19", 0.40, 9.90, "sync", "\"So guys, GITEX Day 2 is ending. And the future is really, really, really great.\"", "Selfie at sunset, flip"),
 ("Wrap-up", "19", 21.90, 23.00, "sync", "\"I got too many goodies.\"", "-"),
 ("Wrap-up", "19", 29.20, 37.10, "sync", "\"That's an air taxi. You've seen normal taxis, this is the flying version. It's big.\"", "Air taxi behind you"),
 ("Wrap-up", "19", 45.80, 50.15, "sync", "\"Hopefully see you guys soon. I'm very tired. Need to go.\"", "-"),
 ("Wrap-up", "21", 0.00, 3.40, "music", "-", "Burj Khalifa skyline"),
 ("Wrap-up", "34", 0.00, 4.10, "sync", "\"Hi guys, finally we're at the metro station.\"", "Selfie, flip"),
 ("Wrap-up", "28", 0.70, 6.30, "sync", "\"Okay guys, our trip has come to the end. And yeah.\"", "Cutaway: your metro-seat video from later in the clip over your line (your hand covers the lens here), back to you on 'And yeah'", {"cover": [("28", 11.0, 0.0, 4.6)]}),
 ("Wrap-up", "28", 15.60, 17.60, "music", "-", "Metro seat, looking at camera (was the 2-photo montage)"),
 ("End screen", "12", 0.00, 3.60, "music", "End screen: Subscribe + 2 video slots (YouTube needs 5-20 s)", "Burj through glass, blurred + darkened; holds as freeze to 10 s", {"dim": True}),
]
END_HOLD = 6.4  # freeze-frame extension on the last shot -> 10 s end screen

FLIP = {"03","04","10","15","16","19","26","28","29","33","34","44","46","48","51","P02","P05","P18","P39","P40","P50"}
PORTRAIT = {"13","23","35","36"}

def src(c):
    if c.startswith("P"): return f"photos/Nazilvlog_{c[1:]}_photo.JPG"
    if c in ("0846","0848"): return f"footage_30fps/IMG_{c}.mp4"
    return f"footage_30fps/Nazilvlog_{c}_video.mp4"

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
    """Never start or end inside a word (pad 0.08 s), never run past the clip's last frame."""
    for w in words(p):
        if w["start"] < a < w["end"]: a = max(0.0, w["start"] - 0.08)
        if w["start"] < b < w["end"]: b = w["end"] + 0.12
    last = math.floor(clip_dur(p) * FPS - 1) / FPS
    return snap(a), min(math.floor(b * FPS) / FPS, last)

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
