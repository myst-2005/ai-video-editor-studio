# Builds index.html + data/mix.json for the BRICK architects reel (MYST Edge, 1080x1920, multi-voice).
# Every time comes from data/timing.json (word timings of the three voices on the film timeline).
import json, os, random, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TM = json.load(open(os.path.join(ROOT, "data", "timing.json"), encoding="utf-8"))
LINES = {l["id"]: l for l in TM["lines"]}
FILM = round(TM["total"] + 2.6, 1)
END_CARD = round(LINES["l10"]["end"] - 0.07, 2)

def W(lid, prefix, k=0):
    """time of the k-th word in line lid starting with prefix"""
    hits = [w["t0"] for w in LINES[lid]["words"] if w["w"].strip('"').startswith(prefix)]
    return round(hits[k], 3)
def LS(lid): return LINES[lid]["start"]
def LE(lid): return LINES[lid]["end"]

H, JS, CUES = [], [], []
def js(s): JS.append(s)
def J(o): return json.dumps(o)
def ft(sel, frm, to, t): js(f'tl.fromTo("{sel}",{J(frm)},{J(to)},{t:.3f});')
def to(sel, v, t): js(f'tl.to("{sel}",{J(v)},{t:.3f});')
def cue(f, t, peak, **kw):
    c = {"file": f"assets/sfx/{f}", "t": round(t, 3), "peak": peak}; c.update(kw); CUES.append(c)

EXPO = "expo.out"; INOUT = "power2.inOut"; SINE = "sine.inOut"
def rise(sel, t, d=0.8, y=34, s=0.96):
    ft(sel, {"opacity": 0, "y": y, "scale": s, "filter": "blur(8px)"},
       {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": d, "ease": EXPO}, t)
def out(sel, t, d=0.3):
    to(sel, {"opacity": 0, "filter": "blur(10px)", "duration": d, "ease": "power2.in"}, t)
def kb(sel, t0, t1, s0=1.04, s1=1.13, x0=0, x1=0, y0=0, y1=0):
    ft(sel, {"scale": s0, "x": x0, "y": y0}, {"scale": s1, "x": x1, "y": y1, "duration": round(t1 - t0, 3), "ease": SINE}, t0)

def clip(cid, t0, t1, inner, z=2, extra=""):
    H.append(f'<div id="{cid}" class="clip" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{z}" style="z-index:{z}" {extra}><div class="sc" id="{cid}_in">{inner}</div></div>')

# ---------- headlines: each word lands on its spoken moment ----------
def head(hid, rows, top, size=96, align="center"):
    """rows: list of lists of (text, t, cls)"""
    out_rows = []
    for r, row in enumerate(rows):
        ws = []
        for k, (txt, t, cls) in enumerate(row):
            wid = f"{hid}_{r}_{k}"
            ws.append(f'<span class="w {cls}" id="{wid}">{txt}</span>')
            ft(f"#{wid}", {"opacity": 0, "y": 18, "filter": "blur(12px)"},
               {"opacity": 1, "y": 0, "filter": "blur(0px)", "duration": 0.6, "ease": EXPO}, t)
        out_rows.append(f'<div class="hrow">{" ".join(ws)}</div>')
    return f'<div class="head" id="{hid}" style="top:{top}px;font-size:{size}px;text-align:{align}">{"".join(out_rows)}</div>'

def bubble(bid, who, ml, en, top, side="l"):
    return (f'<div class="bubble {side} {who}" id="{bid}" style="top:{top}px">'
            f'<div class="who">{ {"client": "Client", "architect": "Architect"}[who] }</div>'
            f'<div class="ml">{ml}</div><div class="en">{en}</div></div>')

def frame(fid, img, w, h, label="", pos="50% 50%", left=None, top=0):
    lft = (1080 - w) // 2 if left is None else left
    lab = f'<div class="flabel">{label}</div>' if label else ""
    return (f'<div class="frame" id="{fid}" style="left:{lft}px;top:{top}px;width:{w}px;height:{h}px">'
            f'<div class="fimg"><div class="kbw" id="{fid}_kb"><img src="assets/img/{img}" style="object-position:{pos}"/></div></div>{lab}</div>')

# ===================== SPEAKER PILL (who is talking) =====================
SPK = {"client": ("C", "Client", "#E0663F"), "architect": ("A", "Architect", "#2F9A8C"), "nazil": ("N", "Nazil", "#3A78B8")}
pills = []
for key, (ini, name, col) in SPK.items():
    bars = "".join(f'<i id="bar_{key}_{b}" style="background:{col}"></i>' for b in range(5))
    pills.append(f'<div class="pill glass dark" id="pill_{key}"><span class="av" style="background:{col}">{ini}</span>'
                 f'<span class="pn">{name}</span><span class="bars">{bars}</span></div>')
clip("spk", LINES["l01"]["start"] - 0.3, END_CARD, "".join(pills), z=9)
rng = random.Random(7)
prev = None
seen = set()
for l in [x for x in TM["lines"] if x["id"] != "l00"]:
    k, t0, t1 = l["speaker"], l["start"], l["end"]
    if prev and prev != k:
        to(f"#pill_{prev}", {"opacity": 0, "y": -10, "filter": "blur(8px)", "duration": 0.22, "ease": "power2.in"}, t0 - 0.2)
    if prev != k:
        if k not in seen:
            js(f'tl.set("#pill_{k}",{{opacity:0,y:12,filter:"blur(8px)"}},0);')
            for b in range(5): js(f'tl.set("#bar_{k}_{b}",{{scaleY:0.25}},0);')
        to(f"#pill_{k}", {"opacity": 1, "y": 0, "filter": "blur(0px)", "duration": 0.55, "ease": EXPO}, max(0, t0 - 0.12))
    seen.add(k)
    for b in range(5):
        d = round(rng.uniform(0.11, 0.2), 3)
        n = max(1, int((t1 - t0 - 0.2) / d) - 1)
        if n % 2 == 0: n -= 1
        to(f"#bar_{k}_{b}", {"scaleY": round(rng.uniform(0.75, 1.0), 2), "duration": d, "repeat": n,
           "yoyo": True, "ease": SINE}, t0 + b * 0.03)
        to(f"#bar_{k}_{b}", {"scaleY": 0.25, "duration": 0.15}, round(t0 + b * 0.03 + d * (n + 1) + 0.02, 3))
    prev = k
to(f"#pill_{prev}", {"opacity": 0, "duration": 0.3}, END_CARD - 0.35)

# ===================== S0 HOOK: "AI for Architects" (0 - 3.3 s) =====================
H_END = LS("l01") - 0.02
t_ai, t_for, t_arch = W("l00", "AI"), W("l00", "for"), W("l00", "Arch")
t_w1, t_w2, t_watch = 0.95, 1.9, W("l00", "ഇതൊന്ന്")
H0 = ('<div class="hkl" id="hk1"><div class="kbw" id="hk1_kb"><img src="assets/img/plan.jpg" style="object-position:28% 50%"/></div></div>'
      '<div class="hkl" id="hk2"><div class="kbw" id="hk2_kb"><img src="assets/img/ext_day.jpg" style="object-position:52% 50%"/></div></div>'
      '<div class="hkl" id="hk3"><div class="kbw" id="hk3_kb"><img src="assets/img/vr_living.jpg" style="object-position:46% 50%"/></div></div>'
      '<div class="hshade"></div>'
      '<div class="hcard" id="hcard"><div class="hai" id="hai">AI</div><div class="hfor" id="hfor">for Architects</div>'
      '<div class="dim"><i class="dl" id="dl"></i><span id="dimt">Brief · Plan · 3D · VR</span></div></div>'
      '<div class="hchips"><span class="hc" id="hc0">Plan</span><span class="harr">→</span><span class="hc" id="hc1">3D</span>'
      '<span class="harr">→</span><span class="hc" id="hc2">VR</span></div>'
      '<div class="hml" id="hml">ഇതൊന്ന് കണ്ടു നോക്ക്!</div>')
clip("s0", 0, H_END, H0, z=6)
# frame 0: the title is already readable, the plan is already moving
ft("#hcard", {"opacity": 1, "y": 0, "scale": 1.05}, {"scale": 1, "duration": 0.9, "ease": EXPO}, 0)
ft("#hai", {"opacity": 1, "scale": 1.1}, {"scale": 1, "duration": 0.6, "ease": EXPO}, 0)
ft("#hfor", {"opacity": 1, "y": 8}, {"y": 0, "duration": 0.6, "ease": EXPO}, 0)
ft("#dl", {"scaleX": 0}, {"scaleX": 1, "duration": 0.85, "ease": INOUT}, 0.1)
ft("#dimt", {"opacity": 0}, {"opacity": 1, "duration": 0.5}, 0.5)
kb("#hk1_kb", 0, t_w1 + 0.5, 1.22, 1.06)
ft("#hk2", {"clipPath": "inset(100% 0% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": 0.5, "ease": "power3.inOut"}, t_w1)
kb("#hk2_kb", t_w1, t_w2 + 0.5, 1.18, 1.05)
ft("#hk3", {"clipPath": "inset(100% 0% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": 0.5, "ease": "power3.inOut"}, t_w2)
kb("#hk3_kb", t_w2, H_END, 1.15, 1.0, 0, 0, 0, 30)
js('tl.set("#hc0",{opacity:1,backgroundColor:"#C4512B",scale:1},0);')
for i, t in [(1, t_w1 + 0.15), (2, t_w2 + 0.15)]:
    ft(f"#hc{i}", {"opacity": 0.5, "backgroundColor": "rgba(35,32,32,0.78)", "scale": 0.94},
       {"opacity": 1, "backgroundColor": "#C4512B", "scale": 1, "duration": 0.45, "ease": EXPO}, t)
ft("#hml", {"opacity": 0, "y": 20, "filter": "blur(8px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)", "duration": 0.55, "ease": EXPO}, t_watch - 0.05)
to("#s0_in", {"scale": 1.07, "opacity": 0, "filter": "blur(14px)", "duration": 0.3, "ease": "power3.in"}, H_END - 0.3)
cue("el_pencil.wav", 0.0, -24, trim=[0, 0.95], fade_out=0.3)
cue("el_whoosh_soft.wav", t_w1 - 0.15, -21); cue("el_whoosh_soft.wav", t_w2 - 0.15, -21)
cue("el_vr_on.wav", t_w2, -24)
cue("tick.wav", t_w1 + 0.15, -21); cue("tick.wav", t_w2 + 0.15, -21)
cue("el_whoosh_soft.wav", H_END - 0.35, -24)

# ===================== S1 client brief =====================
S1_0 = LS("l01") - 0.12
s1_end = LS("l02") + 0.05
t_b2 = W("l01", "പ്ലാ")
H1 = ('<div class="kicker" id="s1k" style="top:360px">When the client says…</div>'
      '<div class="photo glass" id="s1ph"><div class="fimg"><div class="kbw" id="s1ph_kb"><img src="assets/img/reference_02.jpg"/></div></div></div>'
      + bubble("s1b1", "client", "സാർ, ഇതുപോലത്തെ ഒരു വീട് വേണം.", "Sir, I want a house just like this.", 790)
      + bubble("s1b2", "client", "Plan-ഉം Three D-യും നാളെ കാണിക്കാമോ?", 'Plan and 3D… by <b class="hot">tomorrow?</b>', 1074))
clip("s1", S1_0, s1_end, H1, z=3)
rise("#s1k", S1_0, 0.7, 20)
rise("#s1ph", S1_0 + 0.05, 0.9, 50, 0.94)
kb("#s1ph_kb", S1_0, s1_end, 1.02, 1.12, 0, -18)
rise("#s1b1", W("l01", "Sir") - 0.05)
rise("#s1b2", t_b2 - 0.12)
cue("el_pop.wav", W("l01", "Sir") - 0.05, -22); cue("el_pop.wav", t_b2 - 0.12, -22)
to("#s1_in", {"scale": 1.08, "opacity": 0, "filter": "blur(12px)", "duration": 0.28, "ease": "power3.in"}, s1_end - 0.28)

# ===================== S2 architect panic (L02) =====================
s2_0, s2_1 = LS("l02") - 0.1, LS("l03") - 0.02
tasks = [("Sort references", W("l02", "references")), ("Draw layouts", W("l02", "layout")), ("Render visuals", W("l02", "renders"))]
ICO = {
 "Sort references": '<path d="M4 6h16M4 12h10M4 18h6"/>',
 "Draw layouts": '<path d="M3 21h18M5 21V5h9l5 5v11"/><path d="M14 5v5h5"/>',
 "Render visuals": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 16 5-5 4 4 3-3 6 6"/>',
}
def svg(p, s=40, c="#C4512B"):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
tk = "".join(f'<div class="task glass" id="task{i}" style="top:{700 + i * 132}px">{svg(ICO[n])}<span>{n}</span></div>' for i, (n, _) in enumerate(tasks))
t_week = W("l02", "ഒരാഴ്ച")
dots = "".join(f'<i id="dot{i}"></i>' for i in range(7))
H2 = (f'<div class="bubble r architect big" id="s2b" style="top:362px"><div class="who">Architect</div>'
      f'<div class="ml"><span id="s2m1">നാളെയോ?!</span> <span id="s2m2" class="mlsm">ഒരാഴ്ച എങ്കിലും വേണം ചേച്ചീ…</span></div>'
      f'<div class="en"><span id="s2e1">Tomorrow?!</span> <span id="s2e2">I need at least a week.</span></div></div>'
      + tk + f'<div class="week glass dark" id="week"><div class="wk">1 week. <b class="hot">Minimum.</b></div><div class="dots">{dots}</div></div>')
clip("s2", s2_0, s2_1, H2, z=3)
rise("#s2b", W("l02", "നാളെ") - 0.05, 0.7, 40, 0.9)
ft("#s2m2", {"opacity": 0}, {"opacity": 1, "duration": 0.5}, t_week)
ft("#s2e2", {"opacity": 0}, {"opacity": 1, "duration": 0.5}, t_week)
cue("el_scratch.wav", W("l02", "നാളെ") - 0.08, -17)
for i, (n, t) in enumerate(tasks):
    ft(f"#task{i}", {"opacity": 0, "x": 120, "filter": "blur(10px)"}, {"opacity": 1, "x": 0, "filter": "blur(0px)", "duration": 0.75, "ease": EXPO}, t - 0.08)
    cue("tick.wav", t - 0.05, -21)
rise("#week", t_week - 0.05, 0.8, 30)
for i in range(7):
    ft(f"#dot{i}", {"backgroundColor": "rgba(255,255,255,0.18)", "scale": 0.7}, {"backgroundColor": "#DD7550", "scale": 1, "duration": 0.3, "ease": EXPO}, t_week + 0.25 + i * 0.13)
    cue("tick.wav", t_week + 0.25 + i * 0.13, -28)
to("#s2_in", {"opacity": 0, "filter": "blur(12px)", "scale": 0.97, "duration": 0.3, "ease": "power2.in"}, s2_1 - 0.3)

# ===================== S3 Nazil hook (L03) =====================
s3_0, s3_1 = LS("l03") - 0.05, LS("l04") - 0.02
hA = head("hA", [[("Architects,", W("l03", "Architects"), "acc")],
                 [("this", W("l03", "ഈ"), ""), ("reel", W("l03", "reel"), ""), ("is", W("l03", "നിങ്ങൾ"), ""), ("a", W("l03", "നിങ്ങൾ"), "")],
                 [("headache.", W("l03", "headache"), "hot")]], 560, 118)
t_because = W("l03", "കാരണം")
hB = head("hB", [[("Another", W("l03", "വേറൊരു"), ""), ("architect", W("l03", "architect"), "")],
                 [("is", W("l03", "ഇതേ"), ""), ("already", W("l03", "ഇപ്പൊ"), ""), ("doing", W("l03", "പണി"), ""), ("it", W("l03", "പണി"), "")],
                 [("with", W("l03", "Claude"), ""), ("Claude.", W("l03", "Claude"), "acc")]], 500, 96)
t_claude = W("l03", "Claude")
H3 = hA + hB + ('<div class="prompt glass" id="pbox"><div class="pk"><span class="spark">✳</span> Claude</div>'
                '<div class="ptxt"><span id="ptype">Ask anything…</span><span class="caret" id="caret"></span></div>'
                '<div class="chip glass" id="pchip">client-brief.pdf</div><div class="send" id="psend">↑</div></div>')
clip("s3", s3_0, LE("l04") + 0.2, H3, z=4)
out("#hA", t_because - 0.15)
ft("#pbox", {"opacity": 0, "y": 60, "scale": 0.94, "filter": "blur(10px)"},
   {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.9, "ease": EXPO}, t_claude - 0.05)
cue("el_whoosh_soft.wav", s3_0 + 0.05, -24); cue("glass.mp3", t_claude - 0.05, -25, trim=[0, 1.6], fade_out=0.6)

# ===================== S4 brief -> plans / interior / exterior (L04) =====================
t_brief, t_send = W("l04", "client"), W("l04", "കൊടുത്തു")
out("#hB", W("l04", "ഞങ്ങള") - 0.1)
to("#pbox", {"y": -470, "scale": 0.86, "duration": 0.9, "ease": INOUT}, W("l04", "ഞങ്ങള") - 0.1)
ft("#pchip", {"opacity": 0, "y": -40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.7, "ease": EXPO}, t_brief - 0.05)
cue("paper.mp3", t_brief - 0.08, -22)
js(f'tl.set("#ptype",{{textContent:"Ask anything…"}},0);')
msg = "Turn this brief into plans, interiors & exteriors"
step = (t_send - 0.1 - (t_brief + 0.35)) / len(msg)
for i in range(4, len(msg) + 1, 4):
    js(f'tl.set("#ptype",{{textContent:{J(msg[:i])}}},{t_brief + 0.35 + i * step:.3f});')
js(f'tl.set("#ptype",{{textContent:{J(msg)}}},{t_send - 0.08:.3f});')
cue("el_typing.wav", t_brief + 0.3, -23)
ft("#psend", {"scale": 1, "backgroundColor": "#C4512B"}, {"scale": 0.86, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power2.out"}, t_send)
cue("tick.wav", t_send, -19)

s4_0, s4_1 = W("l04", "ഒന്ന") - 0.25, LS("l06") + 0.6
t1_, t2_, t3_ = W("l04", "ഒന്ന"), W("l04", "രണ്ട"), W("l04", "മൂന്ന")
cards = [("c1", "plan.jpg", "01 · Floor plans", "50% 40%", t1_), ("c2", "int_living.jpg", "02 · Interior", "50% 50%", t2_),
         ("c3", "ext_day.jpg", "03 · Exterior", "55% 50%", t3_)]
H4 = "".join(frame(cid, img, 900, 640, lab, pos, top=640) for cid, img, lab, pos, _ in cards)
H4 += '<div class="scan" id="scan"></div>'
H4 += bubble("s5b", "architect", "ഇത്ര പെട്ടെന്നോ?!", "That fast?!", 1110, "r")
clip("s4", s4_0, s4_1, H4, z=3)
for i, (cid, img, lab, pos, t) in enumerate(cards):
    ft(f"#{cid}", {"opacity": 0, "y": 120, "scale": 0.92, "rotation": 0, "filter": "blur(10px)"},
       {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.95, "ease": EXPO}, t - 0.1)
    kb(f"#{cid}_kb", t - 0.1, s4_1, 1.03, 1.14, 0, -10 if i else 0)
    if i: cue("paper.mp3", t - 0.12, -23)
    for j in range(i):  # older cards step back like a deck
        depth = i - j
        to(f"#{cards[j][0]}", {"y": -70 * depth, "scale": 1 - 0.07 * depth, "opacity": 1 - 0.28 * depth, "duration": 0.9, "ease": INOUT}, t - 0.1)
        if depth == 1: to(f"#{cards[j][0]} .flabel", {"opacity": 0, "duration": 0.3}, t - 0.1)
# floor plan draws itself: a soft scan reveals the sheet
ft("#c1 .fimg", {"clipPath": "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": 1.35, "ease": INOUT}, t1_)
ft("#scan", {"opacity": 0, "x": 0}, {"opacity": 1, "duration": 0.2}, t1_)
to("#scan", {"x": 860, "duration": 1.35, "ease": INOUT}, t1_)
to("#scan", {"opacity": 0, "duration": 0.25}, t1_ + 1.3)
out("#pbox", t1_ - 0.35, 0.35)
cue("el_pencil.wav", t1_ - 0.05, -21, fade_out=0.5)
# "that fast?!" -> the deck fans out
t_fast = W("l05", "ഇത്ര")
rise("#s5b", t_fast - 0.1); cue("el_pop.wav", t_fast - 0.1, -22)
for j, (rot, x) in enumerate([(-9, -150), (0, 0), (9, 150)]):
    to(f"#{cards[j][0]}", {"rotation": rot, "x": x, "y": -40 + abs(rot) * 6, "scale": 0.78, "opacity": 1, "duration": 0.9, "ease": INOUT}, t_fast - 0.05)
out("#s5b", LS("l06") + 0.05, 0.3)

# ===================== S6 the 4th = VR walkthrough (L06) =====================
t_but, t_best, t_4th, t_vr = W("l06", "പക്ഷേ"), W("l06", "best"), W("l06", "നാലാ"), W("l06", "ഒരു")
for cid, *_ in cards:
    to(f"#{cid}", {"opacity": 0.0, "scale": 0.6, "filter": "blur(14px)", "duration": 0.8, "ease": INOUT}, t_but + 0.05)
hC = head("hC", [[("But", t_but, ""), ("the", W("l06", "ഇതിന"), ""), ("best", t_best, "acc"), ("part…", W("l06", "part"), "acc")]], 410, 92)
H6 = hC + '<div class="four" id="four">4</div>'
clip("s6", t_but - 0.1, t_vr + 0.45, H6, z=5)
ft("#four", {"opacity": 0, "y": 140, "scale": 0.6, "filter": "blur(20px)"},
   {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.85, "ease": EXPO}, t_4th - 0.1)
to("#four", {"scale": 9, "opacity": 0, "duration": 0.5, "ease": "power3.in"}, t_vr - 0.2)
to("#hC", {"opacity": 0, "filter": "blur(10px)", "duration": 0.3}, t_vr - 0.25)
cue("el_whoosh_soft.wav", t_but - 0.05, -25)
cue("riser_impact.mp3", 0.0, -14, align_peak=t_vr + 0.05)   # impact peak lands on "VR"
cue("el_vr_on.wav", t_vr - 0.05, -19)

# ===================== S7 walkthrough (VR + client) =====================
s7_0, s7_1 = t_vr + 0.2, LS("l08") - 0.02
t_cut = W("l07", "എൻറെ") + 0.15
H7 = (f'<div class="vr" id="vr1"><div class="kbw" id="vr1_kb"><img src="assets/img/vr_living.jpg" style="object-position:46% 50%"/></div></div>'
      f'<div class="vr" id="vr2"><div class="kbw" id="vr2_kb"><img src="assets/img/int_master.jpg" style="object-position:40% 50%"/></div></div>'
      '<div class="shade"></div><div class="lens"></div>'
      '<div class="hud glass dark" id="hud"><span class="rec"></span><span id="hudt">VR · Living room</span></div>'
      + head("hD", [[("VR", W("l06", "VR"), "acc"), ("walkthrough", W("l06", "walk"), "")]], 470, 104)
      + bubble("s7b", "client", "അയ്യോ! ഞാൻ എന്റെ വീടിന്റെ അകത്തുകൂടി നടക്കുവാണല്ലോ!", "Wow! I'm walking inside my own house!", 1010))
clip("s7", s7_0, s7_1, H7, z=4)
ft("#vr1", {"opacity": 0, "scale": 1.25}, {"opacity": 1, "scale": 1, "duration": 0.6, "ease": EXPO}, s7_0)
kb("#vr1_kb", s7_0, t_cut, 1.0, 1.22, 0, 0, 0, 20)          # walking forward
js(f'tl.set("#vr2",{{opacity:0}},0);')
ft("#vr2", {"opacity": 1, "scale": 1.18}, {"opacity": 1, "scale": 1, "duration": 0.9, "ease": "power3.out"}, t_cut)
js(f'tl.set("#vr1",{{opacity:0}},{t_cut + 0.02:.3f});')
kb("#vr2_kb", t_cut, s7_1, 1.02, 1.16, 0, -30)
js(f'tl.set("#hudt",{{textContent:"VR · Master bedroom"}},{t_cut:.3f});')
ft("#hud", {"opacity": 0, "y": -10}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": EXPO}, s7_0 + 0.3)
js(f'tl.fromTo(".rec",{{opacity:1}},{{opacity:0.25,duration:0.6,repeat:{int((s7_1 - s7_0) / 0.6)},yoyo:true,ease:"sine.inOut"}},{s7_0:.3f});')
out("#hD", W("l07", "അയ്യോ") - 0.1)
rise("#s7b", W("l07", "അയ്യോ") - 0.1); cue("el_pop.wav", W("l07", "അയ്യോ") - 0.1, -22)
cue("el_whoosh_soft.wav", t_cut - 0.25, -24)

# ===================== S8a before a single brick (drone footage) =====================
s8a_0, s8a_1 = LS("l08") - 0.02, W("l08", "ഇതെങ്ങനെ") - 0.12
t_brick = W("l08", "brick")
H.append(f'<video id="drone" class="clip" src="assets/img/drone_a.mp4" muted playsinline data-start="{s8a_0:.3f}" '
         f'data-duration="{s8a_1 - s8a_0:.3f}" data-media-start="0.6" data-track-index="3" style="z-index:3"></video>')
H8a = ('<div class="shade"></div>'
       + head("hE", [[("Before", W("l08", "അതും"), ""), ("a", W("l08", "ഒരു"), ""), ("single", W("l08", "ഒരു"), "")],
                     [("brick", t_brick, "hot"), ("is", W("l08", "പോലും"), ""), ("laid.", W("l08", "വെക്കുന്ന"), "")]], 410, 104)
       + '<div class="brick" id="brk"><i></i><i></i></div><div class="dust" id="dust">'
       + "".join(f'<b id="du{i}"></b>' for i in range(10)) + '</div>')
clip("s8a", s8a_0, s8a_1, H8a, z=4)
ft("#brk", {"opacity": 1, "y": -900, "rotation": -18}, {"y": 0, "rotation": 0, "duration": 0.55, "ease": "power3.in"}, t_brick - 0.55)
to("#brk", {"y": -14, "duration": 0.18, "ease": "power2.out", "yoyo": True, "repeat": 1}, t_brick)
for i in range(10):
    ang = (i / 10) * 3.14159
    import math
    dx, dy = math.cos(ang) * rng.uniform(120, 230), -abs(math.sin(ang)) * rng.uniform(40, 120)
    ft(f"#du{i}", {"opacity": 0.9, "x": 0, "y": 0, "scale": 1}, {"opacity": 0, "x": round(dx), "y": round(dy), "scale": 0.3, "duration": 0.9, "ease": "power2.out"}, t_brick)
cue("el_brick.wav", t_brick - 0.04, -13)

# ===================== S8b lots of you asked =====================
s8b_0, s8b_1 = s8a_1, W("l08", "അതുകൊണ്ട്") - 0.1
asks = [("How did you do this?", W("l08", "ഇതെങ്ങനെ")), ("Tutorial please!", W("l08", "ചെയ്തു")), ("Which AI is this?", W("l08", "എന്ന്"))]
H8b = head("hF", [[("So", W("l08", "ഇതെങ്ങനെ"), ""), ("many", W("l08", "ഒരുപാട്"), ""), ("of", W("l08", "ഒരുപാട്"), ""), ("you", W("l08", "പേര്"), "")],
                  [("asked", W("l08", "ചോദിച്ചു"), "acc"), ("how.", W("l08", "ചോദിച്ചു"), "acc")]], 410, 100)
H8b += "".join(f'<div class="cmt glass" id="cm{i}" style="top:{830 + i * 150}px;{"left:110px" if i % 2 == 0 else "right:110px"}"><span class="cav"></span>{txt}</div>' for i, (txt, _) in enumerate(asks))
clip("s8b", s8b_0, s8b_1, H8b, z=4)
for i, (_, t) in enumerate(asks):
    rise(f"#cm{i}", t - 0.05, 0.7, 40); cue("el_pop.wav", t - 0.05, -24)

# ===================== S8c PDF guide =====================
s8c_0, s8c_1 = s8b_1, W("l08", "പിന്നെ") - 0.1
t_pdf = W("l08", "PDF")
H8c = head("hG", [[("So", W("l08", "അതുകൊണ്ട്"), ""), ("we", W("l08", "അതുകൊണ്ട്"), ""), ("made", W("l08", "മുഴുവൻ"), ""), ("a", W("l08", "workflow"), "")],
                  [("step-by-step", W("l08", "step"), ""), ("PDF", t_pdf, "acc"), ("guide.", W("l08", "guide"), "acc")]], 400, 84)
H8c += ('<div class="pdf" id="pdf"><div class="pg p3"></div><div class="pg p2"></div>'
        '<div class="pg p1 glass" id="pg1"><div class="kicker dk">Step-by-step guide</div>'
        '<div class="pt">Client brief <span class="acc2">→</span> VR walkthrough</div><div class="ps">Plans · Interiors · Exteriors · VR, with Claude</div>'
        '<div class="thumbs"><img src="assets/img/plan.jpg"/><img src="assets/img/int_living.jpg"/><img src="assets/img/ext_day.jpg"/></div>'
        '<div class="pf">MYST Edge</div></div>'
        '<div class="pg flip glass" id="fl1"></div><div class="pg flip glass" id="fl2"></div></div>')
clip("s8c", s8c_0, s8c_1, H8c, z=4)
rise("#pdf", W("l08", "മുഴുവൻ") - 0.1, 1.0, 80, 0.9)
to("#pdf", {"scale": 1.04, "duration": round(s8c_1 - W("l08", "മുഴുവൻ") - 0.9, 3), "ease": SINE}, W("l08", "മുഴുവൻ") + 0.9)
for k, fl in enumerate(["#fl1", "#fl2"]):
    ft(fl, {"rotationY": 0, "opacity": 0}, {"opacity": 1, "duration": 0.01}, t_pdf + k * 0.22)
    to(fl, {"rotationY": -165, "opacity": 0, "duration": 0.75, "ease": INOUT}, t_pdf + k * 0.22 + 0.01)
cue("el_pages.wav", t_pdf - 0.05, -20)

# ===================== S8d live workshop =====================
s8d_0, s8d_1 = s8c_1, W("l08", "വെറും") - 0.08
H8d = head("hH", [[("For", W("l08", "പിന്നെ"), ""), ("architects:", W("l08", "architects"), "acc")]], 410, 92)
H8d += ('<div class="ticket glass dark" id="tix"><div class="tk1"><span class="live" id="live"></span>LIVE</div>'
        '<div class="tk2" id="tk2">AI Workshop</div><div class="tk3"><span id="tk3a">2 hours</span><span class="sep">·</span><span id="tk3b">Online</span></div>'
        '<div class="tk4" id="tk4">Using the real Kochi house project</div></div>')
clip("s8d", s8d_0, s8d_1, H8d, z=4)
rise("#tix", W("l08", "architects") + 0.1, 0.95, 60, 0.92)
ft("#tk3a", {"opacity": 0.25}, {"opacity": 1, "duration": 0.4}, W("l08", "രണ്ട"))
ft("#tk2", {"opacity": 0.25, "scale": 0.96}, {"opacity": 1, "scale": 1, "duration": 0.8, "ease": EXPO}, W("l08", "live"))
js(f'tl.fromTo("#live",{{scale:1,opacity:1}},{{scale:1.5,opacity:0.35,duration:0.5,repeat:5,yoyo:true,ease:"sine.inOut"}},{W("l08", "architects"):.3f});')
cue("glass.mp3", W("l08", "live") - 0.05, -25, trim=[0, 1.6], fade_out=0.6)
# "Online" is not in the script: keep it out
H[-1] = H[-1].replace('<span class="sep">·</span><span id="tk3b">Online</span>', "")

# ===================== S8e just Rs 299 =====================
s8e_0, s8e_1 = s8d_1, W("l08", "ഈ") - 0.08
dig_t = [W("l08", "ഇരുന്നൂ"), W("l08", "തൊണ്ണൂ"), W("l08", "ഒമ്പത")]
cols = ""
for i, d in enumerate([2, 9, 9]):
    seq = [(d + 1 + k) % 10 for k in range(9)] + [d]
    cols += f'<span class="dcol"><span class="dstrip" id="ds{i}">' + "".join(f"<b>{n}</b>" for n in seq) + "</span></span>"
H8e = head("hI", [[("Just", W("l08", "വെറും"), "")]], 540, 92)
H8e += f'<div class="price" id="price"><span class="rs">₹</span>{cols}</div><div class="glow" id="glow"></div>'
clip("s8e", s8e_0, s8e_1, H8e, z=4)
ft("#price", {"opacity": 0, "scale": 0.9}, {"opacity": 1, "scale": 1, "duration": 0.6, "ease": EXPO}, W("l08", "വെറും"))
for i, t in enumerate(dig_t):
    ft(f"#ds{i}", {"y": 0}, {"y": -9 * 300, "duration": 0.75, "ease": "power4.out"}, t - 0.45)
    cue("tick.wav", t + 0.28, -20)
ft("#glow", {"opacity": 0, "x": -700}, {"opacity": 0.85, "x": 700, "duration": 1.0, "ease": INOUT}, W("l08", "രൂപ") - 0.1)
cue("el_chime.wav", W("l08", "രൂപ") - 0.02, -21)

# ===================== S8f every step, same project =====================
s8f_0, s8f_1 = s8e_1, LE("l09") + 0.15
steps = [("plan.jpg", "Brief → Plan", W("l08", "project")), ("int_living.jpg", "Interiors", W("l08", "വെച്ച")),
         ("ext_day.jpg", "Exteriors", W("l08", "ഓരോ")), ("vr_living.jpg", "VR walkthrough", W("l08", "step"))]
H8f = head("hJ", [[("Same", W("l08", "അതേ"), ""), ("project.", W("l08", "project"), "acc")], [("Every", W("l08", "ഓരോ"), ""), ("step.", W("l08", "step"), "acc")]], 400, 90)
for i, (img, lab, t) in enumerate(steps):
    x, y = 90 + (i % 2) * 460, 650 + (i // 2) * 330
    H8f += (f'<div class="tile glass" id="ti{i}" style="left:{x}px;top:{y}px"><div class="timg"><img src="assets/img/{img}"/></div>'
            f'<div class="tlab"><span class="tn">{i + 1}</span>{lab}</div></div>')
H8f += bubble("s9b", "architect", "Bro, എനിക്കിത് വേണം!", "Bro, I need this!", 380, "r")
clip("s8f", s8f_0, s8f_1, H8f, z=4)
for i, (img, lab, t) in enumerate(steps):
    rise(f"#ti{i}", t - 0.1, 0.8, 50, 0.9); cue("tick.wav", t - 0.05, -22)
t_bro = W("l09", "bro")
for i in range(4):
    to(f"#ti{i}", {"y": 40, "duration": 0.6, "ease": INOUT}, t_bro - 0.1)
out("#hJ", t_bro - 0.3)
rise("#s9b", t_bro - 0.1); cue("el_pop.wav", t_bro - 0.1, -22)

# ===================== S10 CTA =====================
s10_0 = LS("l10") - 0.1
t_bw = W("l10", "Brick")
H10 = head("hK", [[("Comment", W("l10", "comment"), "")]], 400, 96)
H10 += ('<div class="cbox glass" id="cbox"><span class="cav2"></span><span class="ctxt" id="ctxt"></span><span class="caret2"></span>'
        '<span class="cpost" id="cpost">Post</span></div>'
        '<div class="get" id="get"><div class="gchip glass dark" id="g1">PDF guide</div><span class="plus">+</span>'
        '<div class="gchip glass dark" id="g2">Registration link</div></div>'
        '<div class="dm glass" id="dm">Straight to your <b class="acc2">DM</b></div>'
        '<div class="share" id="share"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#1E1C1A" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/></svg>'
        '<span>Send this to your <b class="acc">architect friend</b></span></div>')
clip("s10", s10_0, END_CARD + 0.4, H10, z=4)
rise("#cbox", s10_0, 0.8, 50)
word = "BRICK"
for i in range(1, 6):
    js(f'tl.set("#ctxt",{{textContent:"{word[:i]}"}},{t_bw + 0.05 + i * 0.09:.3f});')
    cue("tick.wav", t_bw + 0.05 + i * 0.09, -22)
js('tl.set("#ctxt",{textContent:""},0);')
ft("#cpost", {"color": "rgba(196,81,43,0.35)"}, {"color": "#C4512B", "duration": 0.3}, t_bw + 0.55)
to("#cpost", {"scale": 0.85, "duration": 0.1, "yoyo": True, "repeat": 1}, W("l10", "ചെയ്യുക"))
cue("el_brick.wav", W("l10", "ചെയ്യുക") - 0.02, -19)
rise("#g1", W("l10", "PDF") - 0.05, 0.75, 40); rise("#g2", W("l10", "registration") - 0.05, 0.75, 40)
ft(".plus", {"opacity": 0}, {"opacity": 1, "duration": 0.4}, W("l10", "registration"))
cue("el_pop.wav", W("l10", "PDF") - 0.05, -24); cue("el_pop.wav", W("l10", "registration") - 0.05, -24)
rise("#dm", W("l10", "DM") - 0.05, 0.75, 30); cue("el_chime.wav", W("l10", "DM"), -25)
rise("#share", W("l10", "നിങ്ങളുടെ") - 0.05, 0.85, 40); cue("el_whoosh_soft.wav", W("l10", "നിങ്ങളുടെ") - 0.2, -25)
to("#s10_in", {"opacity": 0, "filter": "blur(12px)", "scale": 0.97, "duration": 0.35, "ease": "power2.in"}, END_CARD - 0.3)

# ===================== End card =====================
H.append(f'<div id="endc" class="clip" data-start="{END_CARD - 0.05:.3f}" data-duration="{FILM - END_CARD + 0.05:.3f}" data-track-index="8" style="z-index:8">'
         '<div class="sc" id="endc_in"><div class="endg glass dark" id="endg"><img src="assets/img/myst-edge-logo.png" class="logo"/>'
         '<div class="endt">Follow MYST Edge for more<br/>real-world AI experiments</div><div class="endk">Comment <b class="hot">BRICK</b> for the guide</div></div></div></div>')
rise("#endg", END_CARD, 1.0, 50, 0.92)
cue("glass.mp3", END_CARD, -23, trim=[0, 1.8], fade_out=0.8)

# background drift (slow, continuous)
js(f'tl.fromTo("#blob1",{{x:-60,y:0}},{{x:80,y:140,duration:{FILM / 2:.1f},repeat:1,yoyo:true,ease:"sine.inOut"}},0);')
js(f'tl.fromTo("#blob2",{{x:40,y:0}},{{x:-90,y:-160,duration:{FILM / 3:.1f},repeat:2,yoyo:true,ease:"sine.inOut"}},0);')
js(f'tl.fromTo("#blob3",{{x:0,y:-40}},{{x:-120,y:90,duration:{FILM / 2:.1f},repeat:1,yoyo:true,ease:"sine.inOut"}},0);')

# ===================== write =====================
CSS = open(os.path.join(ROOT, "tools", "style.css"), encoding="utf-8").read()
html = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<title>BRICK v2 - AI for Architects</title>
<script src="assets/lib/gsap.min.js"></script>
<style>
{CSS}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{FILM}" data-width="1080" data-height="1920">
<div id="bg"><div class="blob" id="blob1"></div><div class="blob" id="blob2"></div><div class="blob" id="blob3"></div><div class="grid"></div></div>
{chr(10).join(H)}
<audio id="soundtrack" src="assets/audio/soundtrack.wav" data-start="0" data-duration="{FILM}" data-track-index="20" data-volume="1"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
tl.set({{}}, {{}}, {FILM});
window.__timelines["main"] = tl;
</script>
</body></html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)

# riser alignment: put the riser so its loudest moment lands on the reveal
for c in CUES:
    if "align_peak" in c:
        c["t"] = round(max(0.0, c.pop("align_peak") - 2.644), 3)
mix = {"film": FILM, "vo": "assets/audio/vo_full.wav", "vo_offset": 0,
       "music": {"file": "assets/music/bed_calm.mp3", "under_db": 19,
                 "env": [[0, 4], [H_END, 4], [H_END + 0.6, 0], [LS("l06") - 1.0, 0], [W("l06", "VR"), 7], [W("l06", "VR") + 4.5, 2], [END_CARD, 2], [END_CARD + 0.4, 8], [FILM, 8]]},
       "cues": sorted(CUES, key=lambda c: c["t"]), "out": "assets/audio/soundtrack.wav", "lufs": -14, "tp": -1.0}
json.dump(mix, open(os.path.join(ROOT, "mix.json"), "w", encoding="utf-8"), indent=1)
print("index.html written:", len(JS), "tweens,", len(CUES), "sound cues")
