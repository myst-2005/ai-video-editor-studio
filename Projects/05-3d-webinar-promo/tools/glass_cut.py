"""Liquid-glass edit of the webinar promo (MYST Edge): soft crossfades, glass cards on the words.
   python tools/glass_cut.py  ->  index.html + data/mix_glass.json
Times are VO word starts (data/words.txt) + O (the VO sits 0.15 s into the film)."""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
O, FILM = 0.15, 46.6
I = "assets/img/"
G = lambda n: f"{I}guide_p{n:02d}.jpg"
SP = lambda n: f"{I}start_p{n:02d}.jpg"


def v(x):
    return round(x + O, 3)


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


# ------------------------------------------------------------------ backgrounds (crossfade, slow push)
def bg_img(id, src, t0, t1, pos="50% 50%", push=(1.0, 1.08)):
    end = FILM if t1 >= FILM else t1 + 0.35
    els.append(f'<div id="{id}" class="clip host bgl" data-start="{r(t0)}" data-duration="{r(end - t0)}" data-track-index="1" style="z-index:{nz()}">'
               f'<div class="bgi" id="{id}-i"><img src="{src}" alt="" style="object-position:{pos}"></div><div class="tint"></div></div>')
    if t0 > 0:
        js.append(f'tl.fromTo("#{id}",{{opacity:0}},{{opacity:1,duration:0.5,ease:"sine.inOut"}},{r(t0)});')
    if t1 < FILM:
        js.append(f'tl.to("#{id}",{{opacity:0,duration:0.5,ease:"sine.inOut"}},{r(t1 - 0.15)});')
    js.append(f'tl.fromTo("#{id}-i",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r(end - t0)},ease:"none"}},{r(t0)});')


def bg_vid(id, src, t0, t1, ms, rate=1.0, pos="50% 50%"):
    end = t1 + 0.35
    els.append(f'<div class="bgl" id="{id}-vw" style="z-index:{nz()}" data-layout-allow-overflow>'
               f'<video id="{id}-v" class="clip" data-start="{r(t0)}" data-duration="{r(end - t0)}" data-media-start="{ms}" data-playback-rate="{rate}" '
               f'src="{src}" muted playsinline style="object-position:{pos}"></video><div class="tint"></div></div>')
    js.append(f'tl.set("#{id}-vw",{{opacity:0}},0);')
    js.append(f'tl.fromTo("#{id}-vw",{{opacity:0}},{{opacity:1,duration:0.5,ease:"sine.inOut"}},{r(t0)});')
    js.append(f'tl.to("#{id}-vw",{{opacity:0,duration:0.5,ease:"sine.inOut"}},{r(t1 - 0.15)});')
    js.append(f'tl.fromTo("#{id}-vw",{{scale:1.0}},{{scale:1.06,duration:{r(end - t0)},ease:"none"}},{r(t0)});')


# ------------------------------------------------------------------ glass cards
def host(id, t0, t1, inner):
    els.append(f'<div id="{id}" class="clip host" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" data-track-index="2" style="z-index:{500 + nz()}">{inner}</div>')


def card_in(sel, t, dy=40, dur=0.6):
    js.append(f'tl.fromTo("{sel}",{{opacity:0,y:{dy},scale:0.95,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:{dur},ease:"power3.out"}},{r(t)});')


def card_out(sel, t, dur=0.35):
    js.append(f'tl.to("{sel}",{{opacity:0,y:-24,scale:0.97,filter:"blur(8px)",duration:{dur},ease:"power2.in"}},{r(t)});')


def light(sel, t, dur=0.35):
    js.append(f'tl.fromTo("{sel}",{{opacity:0.28}},{{opacity:1,duration:{dur},ease:"power2.out"}},{r(t)});')


def pop(sel, t):
    js.append(f'tl.fromTo("{sel}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"}},{r(t)});')


TICK = '<svg viewBox="0 0 24 24" width="40" height="40"><circle cx="12" cy="12" r="12" fill="#6C4CF2"/><path d="M6.5 12.5l3.5 3.5 7.5-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" width="40" height="40"><circle cx="12" cy="12" r="12" fill="#E5484D"/><path d="M8 8l8 8M16 8l-8 8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></svg>'

# base: navy -> violet gradient with drifting light (always under everything)
els.append('<div class="bg" id="bg"><div class="blob" id="blob1"></div><div class="blob" id="blob2"></div><div class="blob" id="blob3"></div></div>')
for k, (dx, dy) in enumerate([(180, 260), (-160, -280), (140, -180)]):
    js.append(f'tl.fromTo("#blob{k+1}",{{x:0,y:0}},{{x:{dx},y:{dy},duration:{FILM},ease:"sine.inOut"}},0);')

# =========================================================== S1 hook  0 -> 7.24
bg_img("b-dusk", I + "f_0790.jpg", 0, v(4.68), "50% 50%", (1.12, 1.0))
bg_img("b-house", I + "OptionB_Exterior_01_Front-Corner.png", v(4.68), v(5.92), "55% 50%")
bg_vid("b-ext1", "assets/video/exterior.mp4", v(5.92), v(7.24), 11.0, 1.0, "56% 50%")
q = [("HOW", 5.92), ("DID YOU", None), ("BUILD", 6.26), ("THAT", 4.68), ("HOUSE", 4.84), ("IN", None), ("3D", 5.18), ("WITH", None), ("AI?", 2.98)]
qhtml = " ".join(f'<span class="hw" id="h-w{k}">{w}</span>' for k, (w, _) in enumerate(q))
host("s1-hook", 0, v(7.24), f'<div class="glass dark hook" id="s1-hook-g"><div class="label light">EVERY DM AFTER MY LAST REEL</div><div class="hq">{qhtml}</div></div>')
js.append('tl.fromTo("#s1-hook-g",{scale:1.05},{scale:1,duration:0.6,ease:"expo.out"},0);')
for k, (w, t) in enumerate(q):
    if t is not None:
        js.append(f'tl.to("#h-w{k}",{{color:"#B9A4FF",duration:0.25,ease:"power2.out"}},{v(t) - 0.04});')
        js.append(f'tl.fromTo("#h-w{k}",{{scale:1}},{{scale:1.05,duration:0.18,ease:"power2.out",yoyo:true,repeat:1}},{v(t) - 0.04});')
card_out("#s1-hook-g", v(7.24) - 0.32)
cue("glass", 0.0, -22)
cmts = [("@ron••••", "Can you dm with the details ?", "left:60px;top:840px"),
        ("@sam••••", "Send WhatsApp link", "right:60px;top:985px"),
        ("@akh••••", "How can i join watsapp", "left:100px;top:1130px")]
cm_html = "".join(f'<div class="glass cmt" id="s1-c{k}" style="{pos}"><b>{h}</b>{t}</div>' for k, (h, t, pos) in enumerate(cmts))
host("s1-cmts", v(1.60) - 0.05, v(4.68), cm_html)
for k in range(3):
    t = v(1.60) - 0.05 + k * 0.28
    js.append(f'tl.fromTo("#s1-c{k}",{{opacity:0,y:30,scale:0.9,filter:"blur(8px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.6)"}},{r(t)});')
    cue("tick", t, -24)
    card_out(f"#s1-c{k}", v(4.68) - 0.4 + k * 0.05, 0.3)
cue("tick", v(2.98), -22)
cue("whoosh", v(4.68) - 0.2, -29)
cue("whoosh", v(5.92) - 0.2, -29)

# =========================================================== S2 the answer  7.24 -> 10.50
host("s2-ans", v(7.24), v(8.46), '<div class="glass hero" id="s2-ans-g" style="left:90px;width:900px;top:600px"><div class="label">SO HERE IS</div><div class="h" style="font-size:120px">THE <span class="accent">ANSWER</span></div></div>')
card_in("#s2-ans-g", v(7.24)); card_out("#s2-ans-g", v(8.46) - 0.3)
cue("glass", v(7.24), -24)
host("s2-pill", v(8.46), v(10.50), '<div class="pill" id="s2-pill-g" style="top:300px">11-PAGE BUILD GUIDE</div>')
pages = "".join(f'<img class="pg" id="s2-p{i}" src="{G(i)}" alt="">' for i in range(1, 12))
host("s2-stack", v(8.46), v(10.50),
     f'<div class="ghost" id="s2-g1" style="left:262px;top:425px;transform-origin:50% 100%"><img src="{G(4)}" alt=""></div>'
     f'<div class="ghost" id="s2-g2" style="left:262px;top:425px;transform-origin:50% 100%"><img src="{G(9)}" alt=""></div>'
     f'<div class="glass pagecard" id="s2-card" style="left:252px;top:410px"><div class="pgwin">{pages}</div>'
     f'<div class="count" id="s2-n">1 / 11</div></div>')
card_in("#s2-pill-g", v(8.46), -12, 0.4)
card_in("#s2-card", v(8.46) + 0.05)
js.append(f'tl.fromTo("#s2-g1",{{rotation:0,opacity:0}},{{rotation:-7,x:-40,opacity:0.7,duration:0.6,ease:"power3.out"}},{v(8.46) + 0.25});')
js.append(f'tl.fromTo("#s2-g2",{{rotation:0,opacity:0}},{{rotation:7,x:40,opacity:0.7,duration:0.6,ease:"power3.out"}},{v(8.46) + 0.3});')
step = (v(10.50) - 0.6 - (v(8.46) + 0.35)) / 10
for i in range(2, 12):
    t = r(v(8.46) + 0.35 + (i - 2) * step)
    js.append(f'tl.fromTo("#s2-p{i}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.14,ease:"power2.out"}},{t});')
    js.append(f'tl.set("#s2-n",{{textContent:"{i} / 11"}},{t});')
    if i in (2, 5, 8, 11):
        cue("paper", t, -27)
cue("glass", v(8.46), -25)
for s in ("#s2-pill-g", "#s2-card", "#s2-g1", "#s2-g2"):
    card_out(s, v(10.50) - 0.32)

# =========================================================== S3 inside the guide  10.50 -> 16.92
T3 = [10.50, 11.32, 12.26, 14.10, 15.04]
pimgs = [G(3), G(6), G(7), G(10)]
win = "".join(f'<img class="pg" id="s3-p{k}" src="{s}" alt="">' for k, s in enumerate(pimgs))
host("s3-page", v(10.50), v(17.50), f'<div class="glass pagecard small" id="s3-card" style="left:60px;top:330px"><div class="pgwin">{win}</div></div>')
card_in("#s3-card", v(10.50))
for k in range(1, 4):
    js.append(f'tl.fromTo("#s3-p{k}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{v(T3[k]) - 0.05});')
    cue("paper", v(T3[k]) - 0.05, -27)
js.append(f'tl.fromTo("#s3-p3",{{scale:1}},{{scale:1.7,duration:0.7,ease:"power2.inOut"}},{v(15.04) - 0.05});')
items = [(TICK, "TOOL SETUP"), (TICK, "9 STEPS"), (TICK, "EXAMPLE PROMPTS"), (CROSS, "OUR MISTAKES"), (TICK, "+ THE FIXES")]
rows = "".join(f'<div class="ck" id="s3-r{k}">{ic}<span>{tx}</span></div>' for k, (ic, tx) in enumerate(items))
host("s3-list", v(10.50), v(17.50), f'<div class="glass checklist" id="s3-list-g" style="left:520px;top:330px;width:500px"><div class="label">INSIDE THE GUIDE</div>{rows}</div>')
card_in("#s3-list-g", v(10.50) + 0.08)
for k, t in enumerate(T3):
    js.append(f'tl.fromTo("#s3-r{k}",{{opacity:0.22,x:-10}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{v(t) - 0.04});')
    cue("tick", v(t) - 0.04, -23)
host("s3-all", v(15.72), v(17.50), '<div class="glass dark banner" id="s3-all-g" style="left:60px;width:960px;top:990px">ALL IN <span class="accent2">ONE GUIDE</span></div>')
card_in("#s3-all-g", v(15.72), 30, 0.5)
cue("glass", v(15.72), -24)
for s in ("#s3-card", "#s3-list-g", "#s3-all-g"):
    card_out(s, v(17.50) - 0.32)

# =========================================================== S4 live webinar  16.92 -> 24.40
bg_img("b-game", I + "Interior_02_Gaming-Room.png", v(16.92), v(21.80), "60% 50%")
bg_img("b-dine", I + "Interior_04_Living-Dining.png", v(21.80), v(24.40), "60% 50%")
host("s4-live", v(18.24) - 0.1, v(24.40), '<div class="pill dark" id="s4-live-g" style="top:300px"><span class="rec"></span>LIVE WEBINAR</div>')
card_in("#s4-live-g", v(18.24) - 0.1, -12, 0.4)
js.append(f'tl.fromTo(".rec",{{opacity:1}},{{opacity:0.25,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:11}},{v(18.24)});')
cue("tick", v(18.24) - 0.1, -22)
host("s4-ex", v(17.50), v(19.26), '<div class="glass hero" id="s4-ex-g" style="left:90px;width:900px;top:480px"><div class="label">EXCLUSIVE</div><div class="h" style="font-size:112px">LIVE <span class="accent">WEBINAR</span></div></div>')
card_in("#s4-ex-g", v(17.50) + 0.05); card_out("#s4-ex-g", v(19.26) - 0.32)
cue("glass", v(17.50), -24)
trows = [("WHEN", "THIS TUESDAY", 19.26), ("TIME", "8:00 PM", 20.10), ("LENGTH", "2 HOURS", 20.88)]
th = "".join(f'<div class="trow" id="s4-t{k}"><span class="tk">{a}</span><span class="tv">{b}</span></div>' for k, (a, b, _) in enumerate(trows))
host("s4-ticket", v(19.26) - 0.1, v(24.40), f'<div class="glass ticket" id="s4-ticket-g" style="left:90px;width:900px;top:400px">{th}</div>')
card_in("#s4-ticket-g", v(19.26) - 0.1, 40, 0.55)
for k, (_, _, t) in enumerate(trows):
    js.append(f'tl.fromTo("#s4-t{k}",{{opacity:0.22,x:-12}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{v(t) - 0.04});')
    cue("tick", v(t) - 0.04, -22)
host("s4-price", v(21.80), v(24.40), '<div class="glass violet price" id="s4-price-g" style="left:90px;width:900px;top:880px">'
     '<div class="label light"><span id="s4-pp">PER PERSON</span> · <span id="s4-only">ONLY</span></div><div class="pv" id="s4-pv">₹299</div></div>')
card_in("#s4-price-g", v(21.80))
light("#s4-only", v(22.38))
js.append(f'tl.fromTo("#s4-pv",{{opacity:0,scale:1.5,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{v(22.86) - 0.04});')
cue("glass", v(21.80), -25)
cue("impact", v(22.86) - 2.6, -15)
for s in ("#s4-live-g", "#s4-ticket-g", "#s4-price-g"):
    card_out(s, v(24.40) - 0.32)

# =========================================================== S5 part 1: the breakdown  24.40 -> 31.66
host("s5-pill", v(24.40), v(31.66), '<div class="pill" id="s5-pill-g" style="top:300px"><span class="num">01</span>COMPLETE BREAKDOWN</div>')
card_in("#s5-pill-g", v(24.40), -12, 0.4)
cue("whoosh", v(24.40) - 0.2, -28)
docs = [("s5-plan", I + "plan_crop.jpg", 2400, 2129, 24.40, 25.60, "FLOOR PLANS", 820),
        ("s5-boq", I + "boq_crop.jpg", 2400, 1108, 25.60, 26.72, "PLANS → COST ESTIMATE", 900)]
for id, src, sw, sh, a, b, lab, w in docs:
    h = round(w * sh / sw)
    top = round(780 - (h + 90) / 2) if h < 700 else 400
    host(id, v(a), v(b) + 0.1, f'<div class="glass doc" id="{id}-g" style="left:{(1080 - w - 32) // 2}px;top:{top}px"><div class="label">{lab}</div>'
         f'<img id="{id}-img" src="{src}" alt="" style="width:{w}px;height:{h}px"></div>')
    card_in(f"#{id}-g", v(a) - (0 if a == 24.40 else 0.05), 30, 0.45)
    card_out(f"#{id}-g", v(b) - 0.2, 0.25)
    js.append(f'tl.fromTo("#{id}-img",{{scale:1}},{{scale:1.04,duration:{r(v(b) - v(a))},ease:"none"}},{v(a)});')
    cue("paper", v(a), -25)
bg_vid("b-ext2", "assets/video/exterior.mp4", v(26.72), v(27.68), 11.0, 1.0, "52% 50%")
bg_vid("b-vra", "assets/video/drone_a.mp4", v(27.68), v(28.82), 0.3, 1.0, "55% 50%")
bg_vid("b-vrb", "assets/video/drone_b.mp4", v(28.82), v(30.16), 2.4, 1.0, "45% 50%")
bg_vid("b-ext3", "assets/video/exterior.mp4", v(30.16), v(31.66), 17.0, 1.0, "52% 50%")
host("s5-flow", v(26.72), v(28.82), '<div class="glass flowcard" id="s5-flow-g" style="left:90px;width:900px;top:480px">'
     '<div class="fstep" id="s5-f0"><span class="fl">FROM</span>FIRST PROMPT</div><div class="fline"><div class="ffill" id="s5-ff"></div></div>'
     '<div class="fstep" id="s5-f1"><span class="fl">TO</span>VR WALKTHROUGH</div></div>')
card_in("#s5-flow-g", v(26.72))
light("#s5-f0", v(26.72)); light("#s5-f1", v(27.68))
js.append(f'tl.fromTo("#s5-ff",{{scaleY:0}},{{scaleY:1,duration:{r(v(27.68) - v(26.72) - 0.1)},ease:"power1.inOut"}},{v(26.72) + 0.1});')
card_out("#s5-flow-g", v(28.82) - 0.3)
cue("tick", v(26.72), -23); cue("tick", v(27.68), -23)
host("s5-tools", v(28.82), v(31.66), '<div class="tiles" style="top:480px">'
     '<div class="glass tile" id="s5-claude"><div class="label">THE AI</div><div class="tt">CLAUDE</div></div>'
     '<div class="glass tile" id="s5-blender"><div class="label">THE 3D</div><div class="tt">BLENDER</div></div></div>'
     '<div class="pill dark" id="s5-how" style="top:800px">HOW WE USED THEM</div>')
card_in("#s5-claude", v(28.82)); card_in("#s5-blender", v(29.28)); card_in("#s5-how", v(30.16), 20, 0.45)
cue("glass", v(28.82), -25); cue("tick", v(29.28), -22); cue("tick", v(30.16), -24)
for s in ("#s5-pill-g", "#s5-claude", "#s5-blender", "#s5-how"):
    card_out(s, v(31.66) - 0.32)

# =========================================================== S6 part 2: live setup  31.66 -> 36.78
host("s6-pill", v(31.66), v(36.78), '<div class="pill" id="s6-pill-g" style="top:300px"><span class="num">02</span>LIVE SETUP</div>')
card_in("#s6-pill-g", v(31.66), -12, 0.4)
cue("whoosh", v(31.66) - 0.2, -28)
spimgs = [SP(1), SP(3), SP(4)]
win = "".join(f'<img class="pg" id="s6-p{k}" src="{s}" alt="">' for k, s in enumerate(spimgs))
host("s6-page", v(32.46) - 0.1, v(36.78), f'<div class="glass pagecard mid" id="s6-card" style="left:274px;top:400px"><div class="pgwin">{win}</div></div>')
card_in("#s6-card", v(32.46) - 0.1)
for k, t in ((1, 33.56), (2, 36.12)):
    js.append(f'tl.fromTo("#s6-p{k}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{v(t) - 0.05});')
    cue("paper", v(t) - 0.05, -26)
cue("glass", v(32.46) - 0.1, -25)
tags = [("FREE <b>VR HOUSE SKILL</b>", 32.06, 33.56), ("ON <b>YOUR OWN COMPUTER</b>", 33.56, 35.68), ('<span class="rec"></span>LIVE · <b>I\'LL HELP YOU SET UP</b>', 35.68, 37.90)]
for k, (tx, a, b) in enumerate(tags):
    host(f"s6-t{k}", v(a), v(b), f'<div class="pill dark tagp" id="s6-t{k}-g" style="top:1150px">{tx}</div>')
    card_in(f"#s6-t{k}-g", v(a), 20, 0.4)
    card_out(f"#s6-t{k}-g", v(b) - 0.28, 0.25)
cue("tick", v(35.68), -22)
js.append(f'tl.fromTo("#s6-t2-g .rec",{{opacity:1}},{{opacity:0.25,duration:0.4,ease:"sine.inOut",yoyo:true,repeat:1}},{v(35.68)});')
for s in ("#s6-pill-g", "#s6-card"):
    card_out(s, v(36.78) - 0.32)

# =========================================================== S7 your next project  36.78 -> 40.06
bg_img("b-next", I + "Exterior_01_Front-Corner.png", v(36.78), v(38.70), "50% 50%")
bg_vid("b-ext4", "assets/video/exterior.mp4", v(38.70), v(40.06), 11.5, 1.0, "56% 50%")
host("s7-next", v(36.78), v(40.06), '<div class="glass hero" id="s7-g" style="left:90px;width:900px;top:420px"><div class="label">NOW IT\'S YOUR TURN</div>'
     '<div class="h l2" id="s7-l1" style="font-size:96px">YOUR NEXT PROJECT</div><div class="h l2 accent" id="s7-l2" style="font-size:96px">SAME WORKFLOW</div></div>')
card_in("#s7-g", v(36.78))
light("#s7-l1", v(37.56)); light("#s7-l2", v(38.94))
js.append(f'tl.set("#s7-l1",{{opacity:0.28}},{v(36.78)}); tl.set("#s7-l2",{{opacity:0.28}},{v(36.78)});')
card_out("#s7-g", v(40.06) - 0.32)
cue("whoosh", v(36.78) - 0.2, -29); cue("tick", v(37.56), -23); cue("glass", v(38.94), -25)

# =========================================================== S8 CTA  40.06 -> end
host("s8-logo", v(40.06), FILM, '<div class="glass dark logopanel" id="s8-logo-g" style="left:260px;width:560px;top:300px">'
     '<img src="assets/img/logo.png" alt="MYST Edge" style="width:340px"><div class="when">TUE · 8 PM · ₹299</div></div>')
card_in("#s8-logo-g", v(40.06), 30, 0.6)
host("s8-cmt", v(40.06), FILM, '<div class="glass cta" id="s8-cmt-g" style="left:90px;width:900px;top:620px">'
     '<div class="ctal">COMMENT</div><div class="chip3d" id="s8-3d">“3D”</div></div>')
card_in("#s8-cmt-g", v(40.06) + 0.12)
js.append(f'tl.fromTo("#s8-3d",{{opacity:0,scale:1.6,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{v(40.60) - 0.04});')
cue("glass", v(40.06), -23); cue("thump", v(40.60) - 0.04, -17)
crows = [("BUILD GUIDE", 42.10), ("WEBINAR REGISTRATION", 43.12)]
ch = "".join(f'<div class="ck light2" id="s8-r{k}">{TICK}<span>{a}</span></div>' for k, (a, _) in enumerate(crows))
host("s8-list", v(42.10) - 0.1, FILM, f'<div class="glass dark checklist" id="s8-list-g" style="left:90px;width:900px;top:1020px">{ch}'
     '<div class="dm" id="s8-dm">→ STRAIGHT TO YOUR DM</div></div>')
card_in("#s8-list-g", v(42.10) - 0.1, 30, 0.5)
for k, (_, t) in enumerate(crows):
    js.append(f'tl.fromTo("#s8-r{k}",{{opacity:0.22,x:-10}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{v(t) - 0.04});')
    cue("tick", v(t) - 0.04, -22)
light("#s8-dm", v(44.20) - 0.1)
js.append(f'tl.set("#s8-dm",{{opacity:0.28}},{v(42.10) - 0.1});')
cue("glass", v(44.20) - 0.1, -25)

# ------------------------------------------------------------------ page
CSS = r"""
@font-face { font-family:"Inter"; src:url("assets/fonts/Inter-400.woff2") format("woff2"); font-weight:400; }
@font-face { font-family:"Inter"; src:url("assets/fonts/Inter-700.woff2") format("woff2"); font-weight:700; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#0F1442; }
#root { position:relative; width:100%; height:100%; overflow:hidden; font-family:"Inter",sans-serif; color:#1D1D1F; }
.bg { position:absolute; inset:0; z-index:1; overflow:hidden; background:linear-gradient(160deg,#0F1442 0%,#1B1A5E 48%,#3B2A9E 100%); }
.blob { position:absolute; border-radius:50%; filter:blur(140px); opacity:.55; }
#blob1 { width:900px; height:900px; background:#6C4CF2; left:-260px; top:8%; }
#blob2 { width:760px; height:760px; background:#B9A4FF; right:-240px; bottom:6%; opacity:.35; }
#blob3 { width:620px; height:620px; background:#3a6cf2; left:30%; top:45%; opacity:.30; }
.host { position:absolute; inset:0; }
.bgl { position:absolute; inset:0; overflow:hidden; transform-origin:50% 50%; }
.bgi { position:absolute; inset:0; transform-origin:50% 50%; }
.bgi img, .bgl video { width:100%; height:100%; object-fit:cover; display:block; }
.tint { position:absolute; inset:0; background:linear-gradient(180deg,rgba(15,20,66,.38),rgba(15,20,66,.18) 45%,rgba(15,20,66,.55)); }
.glass { position:absolute; background:rgba(255,255,255,.78); -webkit-backdrop-filter:blur(28px) saturate(160%); backdrop-filter:blur(28px) saturate(160%);
  border:1.5px solid rgba(255,255,255,.72); border-radius:32px;
  box-shadow:0 30px 80px rgba(15,20,66,.30), inset 0 1px 0 rgba(255,255,255,.95), inset 0 -1px 0 rgba(15,20,66,.06); color:#1D1D1F; }
.glass.dark { background:rgba(15,20,66,.56); border-color:rgba(255,255,255,.22); box-shadow:0 30px 80px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.22); color:#fff; }
.glass.violet { background:rgba(108,76,242,.72); border-color:rgba(185,164,255,.75); box-shadow:0 30px 80px rgba(40,20,140,.45), inset 0 1px 0 rgba(255,255,255,.35); color:#fff; }
.label { font-size:30px; font-weight:700; letter-spacing:.16em; color:#4A4A55; text-transform:uppercase; }
.label.light { color:rgba(255,255,255,.86); }
.accent { color:#6C4CF2; }
.accent2 { color:#B9A4FF; }
.pill { position:absolute; left:0; right:0; margin:0 auto; width:max-content; padding:16px 34px; font-size:32px; font-weight:700; letter-spacing:.14em;
  border-radius:999px; background:rgba(255,255,255,.80); -webkit-backdrop-filter:blur(24px) saturate(160%); backdrop-filter:blur(24px) saturate(160%);
  border:1.5px solid rgba(255,255,255,.75); box-shadow:0 16px 40px rgba(15,20,66,.28), inset 0 1px 0 #fff; color:#0F1442; display:flex; align-items:center; gap:16px; }
.pill.dark { background:rgba(15,20,66,.62); color:#fff; border-color:rgba(255,255,255,.24); }
.pill .num { color:#fff; background:#6C4CF2; border-radius:999px; padding:4px 16px; letter-spacing:.06em; }
.pill.tagp { font-size:36px; letter-spacing:.06em; font-weight:400; }
.pill.tagp b { font-weight:700; color:#B9A4FF; }
.rec { width:22px; height:22px; border-radius:50%; background:#FF4D5E; box-shadow:0 0 0 7px rgba(255,77,94,.25); display:inline-block; }
/* hook */
.hook { left:60px; width:960px; top:300px; padding:40px 48px 46px; text-align:center; }
.hook .label { margin-bottom:22px; }
.hq { font-size:88px; font-weight:700; line-height:1.06; letter-spacing:-.03em; color:#fff; }
.hw { display:inline-block; transform-origin:50% 60%; margin:0 .05em; }
.cmt { padding:18px 30px 20px; border-radius:28px; font-size:40px; font-weight:700; max-width:800px; background:rgba(255,255,255,.86); }
.cmt b { display:block; font-size:28px; color:#6B6E8E; font-weight:700; margin-bottom:2px; }
/* hero */
.hero { padding:46px 60px 54px; text-align:center; }
.hero .label { margin-bottom:16px; }
.hero .h { font-weight:700; line-height:1.02; letter-spacing:-.035em; }
.hero .l2 { margin-top:8px; }
/* page cards */
.pagecard { padding:16px; border-radius:30px; }
.pgwin { position:relative; width:540px; height:765px; overflow:hidden; border-radius:16px; background:#fff; }
.pagecard.small .pgwin { width:410px; height:580px; }
.pagecard.mid .pgwin { width:500px; height:708px; }
.pg { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 0; transform-origin:50% 85%; }
.ghost { position:absolute; padding:16px; border-radius:30px; background:rgba(255,255,255,.45); border:1.5px solid rgba(255,255,255,.6); }
.ghost img { display:block; width:540px; height:765px; object-fit:cover; border-radius:16px; }
.count { position:absolute; right:-18px; top:-22px; padding:10px 22px; border-radius:999px; background:#6C4CF2; color:#fff; font-size:32px; font-weight:700;
  box-shadow:0 12px 30px rgba(108,76,242,.45); font-variant-numeric:tabular-nums; }
/* checklists */
.checklist { padding:30px 34px 22px; }
.checklist .label { margin-bottom:18px; }
.ck { display:flex; align-items:center; gap:18px; margin-bottom:22px; font-size:36px; font-weight:700; letter-spacing:.02em; color:#1D1D1F; }
.ck svg { flex:none; }
.ck.light2 { color:#fff; font-size:42px; margin-bottom:18px; }
.dm { margin:6px 0 10px 58px; font-size:36px; font-weight:700; color:#B9A4FF; letter-spacing:.04em; }
.banner { padding:34px 40px; text-align:center; font-size:76px; font-weight:700; letter-spacing:-.02em; }
/* ticket + price */
.ticket { padding:22px 46px; }
.trow { display:flex; align-items:baseline; justify-content:space-between; padding:20px 0; border-bottom:2px solid rgba(15,20,66,.10); }
.trow:last-child { border-bottom:none; }
.tk { font-size:30px; font-weight:700; letter-spacing:.16em; color:#4A4A55; }
.tv { font-size:74px; font-weight:700; letter-spacing:-.02em; color:#0F1442; }
.price { padding:36px 40px 30px; text-align:center; }
.pv { font-size:210px; font-weight:700; letter-spacing:-.05em; line-height:1; margin-top:8px; color:#fff; }
/* docs */
.doc { padding:22px 16px 16px; border-radius:30px; text-align:center; background:rgba(255,255,255,.86); }
.doc .label { margin-bottom:14px; }
.doc img { display:block; border-radius:14px; background:#fff; transform-origin:50% 50%; }
/* flow */
.flowcard { padding:40px 50px; display:flex; flex-direction:column; align-items:flex-start; }
.fstep { display:flex; align-items:baseline; gap:24px; font-size:70px; font-weight:700; letter-spacing:-.02em; color:#0F1442; }
.fl { font-size:30px; letter-spacing:.16em; color:#6C4CF2; width:90px; }
.fline { width:6px; height:90px; margin:10px 0 10px 40px; background:rgba(15,20,66,.12); border-radius:3px; overflow:hidden; }
.ffill { width:100%; height:100%; background:#6C4CF2; transform-origin:50% 0; }
.tiles { position:absolute; left:0; right:0; display:flex; justify-content:center; gap:28px; }
.tile { position:relative; width:440px; padding:34px 30px 40px; text-align:center; }
.tile .tt { font-size:84px; font-weight:700; letter-spacing:-.03em; color:#0F1442; margin-top:10px; }
#s5-claude .tt { color:#6C4CF2; }
/* CTA */
.logopanel { padding:34px 40px 30px; text-align:center; }
.logopanel img { display:block; margin:0 auto 14px; }
.when { font-size:40px; font-weight:700; letter-spacing:.08em; color:#fff; }
.cta { padding:34px 40px 40px; text-align:center; }
.ctal { font-size:84px; font-weight:700; letter-spacing:.04em; color:#0F1442; }
.chip3d { display:inline-block; margin-top:14px; padding:6px 60px 22px; border-radius:36px; background:#6C4CF2; color:#fff; font-size:150px; font-weight:700;
  letter-spacing:-.04em; line-height:1.05; box-shadow:0 20px 50px rgba(108,76,242,.5); }
"""

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Webinar Promo · MYST Edge Liquid Glass</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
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
mix = {"film": FILM, "vo": "assets/vo-takes/take_a.mp3", "vo_offset": O,
       "music": {"file": "assets/audio/music_glass.wav", "under_db": 15,
                 "env": [[0, 0], [16.9, 0], [17.4, 2], [24.2, 2], [24.8, 0], [39.8, 0], [40.4, 3], [46.6, 3]]},
       "cues": sorted(cues, key=lambda c: c["t"]), "out": "assets/audio/soundtrack.wav", "lufs": -14, "tp": -1.0}
json.dump(mix, open("data/mix_glass.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(els), "elements,", len(cues), "sound cues")
