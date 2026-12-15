"""Jan 7 architects AI workshop promo (MYST Edge liquid glass), timed on Nazil's VO words.
   python -X utf8 tools/build.py  ->  index.html + data/mix.json (+ assets/audio/vo_fit.wav)

Word times: assets/vo-takes/take_a.words.json (ElevenLabs alignment). The VO sits O s into the film.
Reviews: put real attendee screenshots (png/jpg) in reviews/. If any are there, a short
"what architects said" section is inserted after line 2 and the rest of the VO moves later by GAP.
"""
import glob, json, os, subprocess

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORDS = [w["start"] for w in json.load(open("assets/vo-takes/take_a.words.json", encoding="utf-8"))["words"]]
VO_END = 30.72
O = 0.15
SPLIT_WORD, SPLIT_T = 16, 7.34           # gap goes between line 2 and line 3
REVIEWS = sorted(glob.glob("reviews/*.png") + glob.glob("reviews/*.jpg") + glob.glob("reviews/*.jpeg"))[:4]
GAP = round(1.4 + 1.1 * len(REVIEWS), 2) if REVIEWS else 0.0
FILM = round(VO_END + O + GAP + 1.6, 2)
I = "assets/img/"


def W(i):
    """film time of word i"""
    return round(WORDS[i] + O + (GAP if i >= SPLIT_WORD else 0), 3)


r = lambda x: round(x, 3)
els, js, cues = [], [], []
z = [10]


def nz():
    z[0] += 1
    return z[0]


def cue(kind, t, peak, **kw):
    f = {"tick": "tick.wav", "glass": "glass.mp3", "paper": "paper.mp3", "whoosh": "whoosh.wav",
         "thump": "thump.wav", "impact": "riser_impact.mp3"}[kind]
    c = {"file": "assets/sfx/" + f, "t": r(max(0, t)), "peak": peak}
    if kind == "glass":
        c.update(trim=[0, 1.6], fade_out=0.6)
    c.update(kw)
    cues.append(c)


def bg_img(id, src, t0, t1, pos="50% 50%", push=(1.0, 1.08)):
    end = FILM if t1 >= FILM else t1 + 0.35
    els.append(f'<div id="{id}" class="clip host bgl" data-start="{r(t0)}" data-duration="{r(end - t0)}" data-track-index="1" style="z-index:{nz()}">'
               f'<div class="bgi" id="{id}-i"><img src="{src}" alt="" style="object-position:{pos}"></div><div class="tint"></div></div>')
    if t0 > 0:
        js.append(f'tl.fromTo("#{id}",{{opacity:0}},{{opacity:1,duration:0.5,ease:"sine.inOut"}},{r(t0)});')
    if t1 < FILM:
        js.append(f'tl.to("#{id}",{{opacity:0,duration:0.5,ease:"sine.inOut"}},{r(t1 - 0.15)});')
    js.append(f'tl.fromTo("#{id}-i",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r(end - t0)},ease:"none"}},{r(t0)});')


def bg_vid(id, src, t0, t1, ms, pos="50% 50%"):
    end = t1 + 0.35
    els.append(f'<div class="bgl" id="{id}-vw" style="z-index:{nz()}" data-layout-allow-overflow>'
               f'<video id="{id}-v" class="clip" data-start="{r(t0)}" data-duration="{r(end - t0)}" data-media-start="{ms}" '
               f'src="{src}" muted playsinline style="object-position:{pos}"></video><div class="tint"></div></div>')
    js.append(f'tl.set("#{id}-vw",{{opacity:0}},0);')
    js.append(f'tl.fromTo("#{id}-vw",{{opacity:0}},{{opacity:1,duration:0.5,ease:"sine.inOut"}},{r(t0)});')
    js.append(f'tl.to("#{id}-vw",{{opacity:0,duration:0.5,ease:"sine.inOut"}},{r(t1 - 0.15)});')
    js.append(f'tl.fromTo("#{id}-vw",{{scale:1.0}},{{scale:1.06,duration:{r(end - t0)},ease:"none"}},{r(t0)});')


def host(id, t0, t1, inner):
    els.append(f'<div id="{id}" class="clip host" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" data-track-index="2" style="z-index:{500 + nz()}">{inner}</div>')


def card_in(sel, t, dy=40, dur=0.6):
    js.append(f'tl.fromTo("{sel}",{{opacity:0,y:{dy},scale:0.95,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:{dur},ease:"power3.out"}},{r(t)});')


def card_out(sel, t, dur=0.35):
    js.append(f'tl.to("{sel}",{{opacity:0,y:-24,scale:0.97,filter:"blur(8px)",duration:{dur},ease:"power2.in"}},{r(t)});')


def light(sel, t, dur=0.35):
    js.append(f'tl.fromTo("{sel}",{{opacity:0.28}},{{opacity:1,duration:{dur},ease:"power2.out"}},{r(t)});')


def dim(sel, t=0):
    js.append(f'tl.set("{sel}",{{opacity:0.28}},{r(t)});')


def pop(sel, t):
    js.append(f'tl.fromTo("{sel}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"}},{r(t)});')


TICK = '<svg viewBox="0 0 24 24" width="40" height="40"><circle cx="12" cy="12" r="12" fill="#6C4CF2"/><path d="M6.5 12.5l3.5 3.5 7.5-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# base gradient with drifting light
els.append('<div class="bg" id="bg"><div class="blob" id="blob1"></div><div class="blob" id="blob2"></div><div class="blob" id="blob3"></div></div>')
for k, (dx, dy) in enumerate([(180, 260), (-160, -280), (140, -180)]):
    js.append(f'tl.fromTo("#blob{k+1}",{{x:0,y:0}},{{x:{dx},y:{dy},duration:{FILM},ease:"sine.inOut"}},0);')

# ================================================= S1 hook: last week we ran an AI workshop for architects
L2 = W(9)
bg_img("b-dusk", I + "f_0790.jpg", 0, L2, "50% 50%", (1.12, 1.0))
host("s1", 0, L2, '<div class="glass dark hook" id="s1-g"><div class="label light" id="s1-lw">LAST WEEK</div>'
     '<div class="hq"><span class="hw" id="s1-a">AN</span> <span class="hw acc2" id="s1-b">AI WORKSHOP</span><br>'
     '<span class="hw" id="s1-c">FOR</span> <span class="hw" id="s1-d">ARCHITECTS</span></div></div>'
     '<div class="stamp" id="s1-done">DONE ✓</div>')
js.append('tl.fromTo("#s1-g",{scale:1.08},{scale:1,duration:0.5,ease:"expo.out"},0);')
for sel, t in (("#s1-c", W(2)), ("#s1-d", W(2)), ("#s1-a", W(5)), ("#s1-b", W(6))):
    js.append(f'tl.set("{sel}",{{opacity:0.55}},0);'); light(sel, t - 0.04)
pop("#s1-done", W(8))
js.append(f'tl.set("#s1-done",{{opacity:0}},0);')
cue("glass", 0.0, -22); cue("tick", W(2) - 0.04, -24); cue("tick", W(6) - 0.04, -24); cue("thump", W(8), -18)
card_out("#s1-g", L2 - 0.32); card_out("#s1-done", L2 - 0.32)

# ================================================= S2 it went really well, so we're back
L3 = W(16)
bg_img("b-liv", I + "Interior_01_Living.png", L2, L3 if not REVIEWS else W(16) - GAP + 0.0, "55% 50%")
host("s2", L2, W(12) + 0.1, '<div class="glass hero" id="s2-g" style="left:90px;width:900px;top:520px"><div class="label">THE WORKSHOP</div>'
     '<div class="h" style="font-size:108px">WENT <span class="accent" id="s2-w">REALLY WELL</span></div></div>')
card_in("#s2-g", L2 - 0.05); dim("#s2-w", L2); light("#s2-w", W(10) - 0.04)
cue("glass", L2 - 0.05, -24)
card_out("#s2-g", W(12) - 0.2)
back_end = W(15) + 0.7 if not REVIEWS else W(15) + 0.7
host("s2b", W(12), back_end, '<div class="glass violet hero" id="s2b-g" style="left:90px;width:900px;top:560px">'
     '<div class="label light">SO</div><div class="h" style="font-size:130px;color:#fff">WE\'RE <span id="s2b-w">BACK</span></div></div>')
card_in("#s2b-g", W(12) - 0.05); dim("#s2b-w", W(12)); light("#s2b-w", W(14) - 0.04)
cue("whoosh", W(12) - 0.25, -28); cue("thump", W(14) - 0.04, -18)
card_out("#s2b-g", back_end - 0.32)

# ------------------------------------------------- optional: real reviews (screenshots in reviews/)
if REVIEWS:
    t0, t1 = back_end - 0.1, L3
    bg_img("b-rev", I + "Interior_04_Living-Dining.png", t0, t1, "50% 50%")
    host("rv-l", t0, t1, '<div class="pill" id="rv-l-g" style="top:300px">WHAT ARCHITECTS SAID</div>')
    card_in("#rv-l-g", t0, -12, 0.4); card_out("#rv-l-g", t1 - 0.32)
    n = len(REVIEWS)
    for k, src in enumerate(REVIEWS):
        rot = [-4, 3, -2, 4][k]
        top = 420 + k * 90
        host(f"rv{k}", t0, t1, f'<div class="glass shot" id="rv{k}-g" style="top:{top}px;transform:rotate({rot}deg)"><img src="{src}" alt=""></div>')
        tk = t0 + 0.4 + k * (t1 - t0 - 1.2) / max(n, 1)
        card_in(f"#rv{k}-g", tk, 60, 0.55)
        cue("tick", tk, -23)
        card_out(f"#rv{k}-g", t1 - 0.32)

# ================================================= S3 client brief -> Claude -> plans, interior, exterior, VR
host("s3", L3, W(23) + 0.05, '<div class="glass flowcard" id="s3-g" style="left:90px;width:900px;top:470px">'
     '<div class="fstep" id="s3-f0"><span class="fl">ONE</span>CLIENT BRIEF</div><div class="fline"><div class="ffill" id="s3-ff"></div></div>'
     '<div class="fstep" id="s3-f1"><span class="fl">INTO</span><span class="accent">CLAUDE</span></div></div>')
card_in("#s3-g", L3 - 0.05)
dim("#s3-f0", L3); dim("#s3-f1", L3); light("#s3-f0", W(17) - 0.04); light("#s3-f1", W(19) - 0.04)
js.append(f'tl.fromTo("#s3-ff",{{scaleY:0}},{{scaleY:1,duration:{r(W(19) - W(17) - 0.1)},ease:"power1.inOut"}},{r(W(17))});')
cue("glass", L3 - 0.05, -24); cue("tick", W(17) - 0.04, -23); cue("tick", W(19) - 0.04, -22)
card_out("#s3-g", W(23) - 0.3)
bg_img("b-int", I + "Interior_04_Living-Dining.png", L3, W(30), "50% 50%")
L4 = W(32)
host("s3-out", W(23) - 0.1, L4, '<div class="pill" id="s3-out-l" style="top:300px">OUT CAME</div>'
     '<div class="grid">'
     f'<div class="glass tile2" id="s3-t0"><div class="ti"><img src="{I}plan_crop.jpg" alt="" style="object-position:50% 40%"></div><div class="tl">FLOOR PLANS</div></div>'
     f'<div class="glass tile2" id="s3-t1"><div class="ti"><img src="{I}Interior_01_Living.png" alt=""></div><div class="tl">INTERIOR</div></div>'
     f'<div class="glass tile2" id="s3-t2"><div class="ti"><img src="{I}Exterior_01_Front-Corner.png" alt=""></div><div class="tl">EXTERIOR</div></div>'
     f'<div class="glass tile2" id="s3-t3"><div class="ti"><img src="{I}vr_still.jpg" alt=""></div><div class="tl"><span class="accent">VR</span> WALKTHROUGH</div></div>'
     '</div>')
card_in("#s3-out-l", W(23) - 0.1, -12, 0.4)
for k, wi in enumerate((23, 25, 26, 30)):
    js.append(f'tl.fromTo("#s3-t{k}",{{opacity:0,y:40,scale:0.9,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.6)"}},{r(W(wi) - 0.06)});')
    cue("tick" if k < 3 else "glass", W(wi) - 0.06, -22 if k < 3 else -23)
bg_vid("b-vr", "assets/video/drone_b.mp4", W(30) - 0.1, L4, 1.0)
for s in ("#s3-out-l", "#s3-t0", "#s3-t1", "#s3-t2", "#s3-t3"):
    card_out(s, L4 - 0.3)

# ================================================= S4 we'll show how we did it, and how you can do it too
L5 = W(47)
bg_vid("b-ext", "assets/video/exterior.mp4", L4, L5, 11.0, "56% 50%")
host("s4a", L4, W(42) + 0.05, '<div class="pill" id="s4a-n" style="top:300px"><span class="num">01</span>STEP BY STEP</div>'
     '<div class="glass hero" id="s4a-g" style="left:90px;width:900px;top:560px"><div class="label">WE\'LL SHOW YOU</div>'
     '<div class="h" style="font-size:112px">HOW <span class="accent">WE</span><br>DID IT</div></div>')
card_in("#s4a-g", L4 - 0.05); dim("#s4a-n", L4); light("#s4a-n", W(37) - 0.04)
cue("whoosh", L4 - 0.25, -28); cue("glass", L4 - 0.05, -24); cue("tick", W(37) - 0.04, -23)
card_out("#s4a-g", W(42) - 0.28); card_out("#s4a-n", W(42) - 0.28)
host("s4b", W(42) - 0.05, L5, '<div class="pill" id="s4b-n" style="top:300px"><span class="num">02</span>YOUR TURN</div>'
     '<div class="glass violet hero" id="s4b-g" style="left:90px;width:900px;top:520px"><div class="label light">AND</div>'
     '<div class="h" style="font-size:112px;color:#fff">HOW <span class="acc2">YOU</span> CAN<br>DO IT TOO</div></div>')
card_in("#s4b-g", W(42) - 0.05); card_in("#s4b-n", W(42) + 0.05, -12, 0.4)
cue("glass", W(42) - 0.05, -23); cue("thump", W(45) - 0.04, -19)
card_out("#s4b-g", L5 - 0.3); card_out("#s4b-n", L5 - 0.3)

# ================================================= S5 Jan 7, 8 PM, 2 hours live, only Rs 299
L6 = W(61)
bg_img("b-game", I + "Interior_02_Gaming-Room.png", L5, L6, "60% 50%")
host("s5-live", L5, L6, '<div class="pill dark" id="s5-live-g" style="top:300px"><span class="rec"></span>LIVE WORKSHOP</div>')
card_in("#s5-live-g", L5 - 0.05, -12, 0.4)
js.append(f'tl.fromTo(".rec",{{opacity:1}},{{opacity:0.25,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:9}},{r(L5)});')
rows = [("DATE", "JAN 7", 47), ("TIME", "8:00 PM", 50), ("LENGTH", "2 HOURS", 52)]
th = "".join(f'<div class="trow" id="s5-r{k}"><span class="tk">{a}</span><span class="tv">{b}</span></div>' for k, (a, b, _) in enumerate(rows))
host("s5-t", L5, L6, f'<div class="glass ticket" id="s5-t-g" style="left:90px;width:900px;top:420px">{th}</div>')
card_in("#s5-t-g", L5 - 0.05, 40, 0.55)
for k, (_, _, wi) in enumerate(rows):
    dim(f"#s5-r{k}", L5 - 0.15); light(f"#s5-r{k}", W(wi) - 0.04); cue("tick", W(wi) - 0.04, -22)
host("s5-p", W(56) - 0.1, L6, '<div class="glass violet price" id="s5-p-g" style="left:90px;width:900px;top:930px">'
     '<div class="label light">ONLY</div><div class="pv" id="s5-pv">₹299</div></div>')
card_in("#s5-p-g", W(56) - 0.1)
js.append(f'tl.fromTo("#s5-pv",{{opacity:0.3,scale:1.25,filter:"blur(6px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{r(W(57) - 0.04)});')
cue("impact", W(57) - 2.6, -15); cue("glass", W(56) - 0.1, -25)
for s in ("#s5-live-g", "#s5-t-g", "#s5-p-g"):
    card_out(s, L6 - 0.3)

# ================================================= S6 CTA: comment WORKSHOP
bg_img("b-end", I + "OptionB_Exterior_01_Front-Corner.png", L6, FILM, "50% 50%")
host("s6-logo", L6, FILM, '<div class="glass dark logopanel" id="s6-logo-g" style="left:240px;width:600px;top:300px">'
     f'<img src="{I}logo.png" alt="MYST Edge" style="width:320px"><div class="when">JAN 7 · 8 PM · ₹299</div></div>')
card_in("#s6-logo-g", L6 - 0.05, 30, 0.6)
host("s6-c", L6, FILM, '<div class="glass cta" id="s6-c-g" style="left:90px;width:900px;top:640px">'
     '<div class="ctal">COMMENT</div><div class="chip" id="s6-chip">“WORKSHOP”</div></div>')
card_in("#s6-c-g", L6 + 0.08)
js.append(f'tl.fromTo("#s6-chip",{{opacity:0,scale:1.5,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{r(W(61) + 0.05)});')
cue("glass", L6 - 0.05, -23); cue("thump", W(61) + 0.05, -17)
crow = [("REGISTRATION DETAILS IN YOUR DM", 65), ("SEND IT TO AN ARCHITECT FRIEND", 71)]
ch = "".join(f'<div class="ck light2" id="s6-r{k}">{TICK}<span>{a}</span></div>' for k, (a, _) in enumerate(crow))
host("s6-l", W(65) - 0.15, FILM, f'<div class="glass dark checklist" id="s6-l-g" style="left:90px;width:900px;top:1010px">{ch}</div>')
card_in("#s6-l-g", W(65) - 0.15, 30, 0.5)
for k, (_, wi) in enumerate(crow):
    dim(f"#s6-r{k}", W(65) - 0.15); light(f"#s6-r{k}", W(wi) - 0.04); cue("tick", W(wi) - 0.04, -22)

CSS = open("tools/style.css", encoding="utf-8").read()
html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Architects AI Workshop · Jan 7 · MYST Edge</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{FILM}" data-width="1080" data-height="1920" data-fps="30">
{chr(10).join(els)}
<audio id="soundtrack" class="clip" data-start="0" data-duration="{FILM}" data-track-index="9" data-volume="1" src="assets/audio/soundtrack.wav"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)

# VO track: open a gap after line 2 when there are reviews
vo = "assets/vo-takes/take_a.mp3"
if GAP:
    vo = "assets/audio/vo_fit.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "assets/vo-takes/take_a.mp3", "-filter_complex",
                    f"[0]atrim=0:{SPLIT_T},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[a];[0]atrim={SPLIT_T},asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "48000", vo], check=True)
mix = {"film": FILM, "vo": vo, "vo_offset": O,
       "music": {"file": "assets/audio/music_glass.wav", "under_db": 16,
                 "env": [[0, 0], [W(56) - 0.5, 0], [W(57), 4], [W(61), 2], [FILM, 3]]},
       "cues": sorted(cues, key=lambda c: c["t"]), "out": "assets/audio/soundtrack.wav", "lufs": -14, "tp": -1.0}
json.dump(mix, open("mix.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"film {FILM} s, {len(REVIEWS)} reviews (gap {GAP} s), {len(els)} elements, {len(cues)} sound cues")
