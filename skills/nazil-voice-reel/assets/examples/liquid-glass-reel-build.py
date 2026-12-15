"""Kochi reel v2 (54 s): main prompt + add-on (sound design, rules first, client reference).

  python -I tools/build.py V   -> index.html 1080x1920 + data/sfx.json
  python -I tools/build.py H   -> index.html 1920x1080 + data/sfx.json
All times come from the VO word timings in data/timing.json.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
T = json.load(open("data/timing.json", encoding="utf-8"))
W = T["words"]
FILM = float(T["film"])


def S(i): return W[i]["start"]
def E(i): return W[i]["end"]
def r(x): return round(x, 3)


# ---------------------------------------------------------------- scene cuts (on the VO)
b1 = r(S(23) - 0.08)    # S2  "യാത്രയിൽ ഇഷ്ടപ്പെട്ട ഒരു വീട്..."
b2 = r(S(48) - 0.08)    # S3a "Design തുടങ്ങുന്നതിന്..."  (rules first)
b3 = r(S(64) - 0.10)    # S3b "specialist roles വഴി..."  (montage)
b4 = r(S(85) - 0.08)    # S4  "അതുകൊണ്ട് മാത്രം..."
b5 = r(S(105) - 0.08)   # S5  "ഒരു single message..."
b6 = r(S(122) - 0.08)   # S6  "ഇത് AI..."

c_e1 = r(S(69) - 0.06); c_p1 = r(S(70)); c_r01 = r(S(71) - 0.06); c_r02 = r(S(72))
c_v2a = r(S(73) - 0.06); c_v2b = r(S(75) - 0.04); c_boq = r(S(77) - 0.06)
c_va = r(b4 + 2.9); c_vb = r(c_va + 3.0)

MEDIA = {
    "plotV": ("assets/img/plot_9x16.jpg", 941, 1672), "plotH": ("assets/img/plot_16x9.jpg", 1672, 941),
    "ext": ("assets/video/exterior.mp4", 1920, 1080), "va": ("assets/video/drone_a.mp4", 1920, 1080),
    "vb": ("assets/video/drone_b.mp4", 1920, 1080), "r01": ("assets/img/Interior_01_Living.png", 1600, 1000),
    "r02": ("assets/img/Interior_02_Gaming-Room.png", 1600, 1000), "s05": ("assets/img/f_0790.jpg", 1920, 1080),
}

SFX = {"pop": "assets/audio/pop.mp3", "impact": "assets/audio/riser_impact.mp3", "whoosh": "assets/audio/whoosh.mp3",
       "shutter": "assets/sfx/shutter.mp3", "tick": "assets/sfx/tick.mp3", "glass": "assets/sfx/glass.mp3",
       "check": "assets/sfx/check.mp3", "type": "assets/sfx/type.mp3", "paper": "assets/sfx/paper.mp3",
       "dawn": "assets/sfx/dawn.mp3", "night": "assets/sfx/night.mp3", "riser": "assets/sfx/riser.mp3"}
# per-kind defaults: peak dBFS target (VO peaks ~ -1 dBFS before mastering), trims
KIND = {
    "tick": dict(peak=-22), "glass": dict(peak=-24, trim=[0, 1.6], fade_out=0.6, dur=1.6),
    "check": dict(peak=-26, trim=[0, 1.0], fade_out=0.4, dur=1.0), "shutter": dict(peak=-17, trim=[0.62, 0.92], dur=0.3, fade_out=0.08),
    "paper": dict(peak=-22), "pop": dict(peak=-21), "whoosh": dict(peak=-27),
    "type": dict(peak=-30, trim=[0.1, 1.2], dur=1.1, fade_in=0.1, fade_out=0.3),
    "impact": dict(peak=-14), "vron": dict(peak=-19, trim=[8.43, 10.03], dur=1.6, fade_in=0.4, fade_out=0.15),
}
cues = []


def cue(kind, t, **kw):
    spec = dict(KIND.get(kind, {}))
    spec.update(kw)
    f = SFX["riser" if kind == "vron" else kind]
    cues.append({"kind": kind, "file": f, "t": r(max(0, t)), **spec})


def build(orient):
    V = orient == "V"
    CW, CH = (1080, 1920) if V else (1920, 1080)
    els, js, z = [], [], [10]
    cues.clear()

    def nz():
        z[0] += 1
        return z[0]

    def shot(id, key, start, dur, crop=0.5, crop_to=None, media_start=None, push=None, rate=None, snap=None):
        src, sw, sh = MEDIA[key]
        sc = max(CW / sw, CH / sh)
        dw, dh = sw * sc, sh * sc
        xfor = lambda c: r(min(0, max(CW - dw, CW / 2 - c * dw)))
        attrs = f'id="{id}" class="clip" data-start="{r(start)}" data-duration="{r(dur)}" data-track-index="1"'
        if src.endswith(".mp4"):
            ms = f' data-media-start="{media_start}"' if media_start is not None else ""
            pr = f' data-playback-rate="{rate}"' if rate else ""
            tag = f'<video {attrs}{ms}{pr} src="{src}" muted playsinline style="width:100%;height:100%;display:block"></video>'
        else:
            tag = f'<img {attrs} src="{src}" alt="" style="width:100%;height:100%;display:block">'
        els.append(f'<div class="stage" id="{id}-stage" data-layout-allow-overflow style="z-index:{nz()}"><div class="cam" id="{id}-cam" data-layout-allow-overflow style="width:{r(dw)}px;height:{r(dh)}px">{tag}</div></div>')
        js.append(f'tl.set("#{id}-cam",{{x:{xfor(crop)},y:{r((CH-dh)/2)}}},0);')
        if crop_to is not None:
            js.append(f'tl.fromTo("#{id}-cam",{{x:{xfor(crop)}}},{{x:{xfor(crop_to)},duration:{r(dur)},ease:"sine.inOut"}},{r(start)});')
        if push and snap:
            s0, sd = snap
            js.append(f'tl.fromTo("#{id}-stage",{{scale:{s0}}},{{scale:{push[0]},duration:{sd},ease:"expo.out"}},{r(start)});')
            js.append(f'tl.fromTo("#{id}-stage",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r(dur-sd)},ease:"none",immediateRender:false}},{r(start+sd)});')
        elif push:
            js.append(f'tl.fromTo("#{id}-stage",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r(dur)},ease:"none"}},{r(start)});')
        return dw, dh

    def host(id, start, end, inner, z_=None):
        els.append(f'<div id="{id}" class="clip host" data-start="{r(start)}" data-duration="{r(end-start)}" data-track-index="2" style="z-index:{z_ or nz()}">{inner}</div>')

    def card_in(sel, t, dy=28, dur=0.6):
        js.append(f'tl.fromTo("{sel}",{{opacity:0,y:{dy},scale:0.96}},{{opacity:1,y:0,scale:1,duration:{dur},ease:"power3.out"}},{r(t)});')

    def card_out(sel, t, dur=0.28):
        js.append(f'tl.to("{sel}",{{opacity:0,y:-10,scale:0.98,duration:{dur},ease:"power2.in"}},{r(t)});')

    def fade_in(sel, t, dy=12, dur=0.45):
        js.append(f'tl.fromTo("{sel}",{{opacity:0,y:{dy}}},{{opacity:1,y:0,duration:{dur},ease:"power3.out"}},{r(t)});')

    def words_in(sel, t, stagger=0.08):
        js.append(f'tl.fromTo("{sel}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.45,ease:"power3.out",stagger:{stagger}}},{r(t)});')

    UP = "padding-bottom:300px" if V else ""
    hero_fs = 118 if V else 104

    # background for graphic scenes
    els.append('<div class="bg" id="bg" data-layout-allow-overflow><div class="blob" id="blob1" data-layout-allow-overflow></div><div class="blob" id="blob2" data-layout-allow-overflow></div><div class="blob" id="blob3" data-layout-allow-overflow></div></div>')
    for k, (dx, dy) in enumerate([(160, 220) if V else (260, 120), (-140, -260) if V else (-240, -140), (120, -160) if V else (180, 90)]):
        js.append(f'tl.fromTo("#blob{k+1}",{{x:0,y:0}},{{x:{dx},y:{dy},duration:{FILM},ease:"sine.inOut"}},0);')

    # ============================================================ S1  0 -> b1  (unchanged)
    site = r(b1 - 1.5)
    t_days, t_weeks, t_exp = S(10) - 0.06, S(11) - 0.06, S(18) - 0.1
    pdw, pdh = shot("plot", "plotV" if V else "plotH", 0, site, push=(1.0, 1.08), snap=(1.16, 0.55))
    # --- HOOK (0 - ~4.3 s): AI site scan drawn on the plot itself (moves with the push) ---
    quad = [(0.430, 0.408), (0.750, 0.408), (0.840, 0.725), (0.190, 0.665)] if V else [(0.458, 0.398), (0.696, 0.398), (0.719, 0.824), (0.3125, 0.713)]
    qp = [(r(x * pdw), r(y * pdh)) for x, y in quad]
    pts = " ".join(f"{x},{y}" for x, y in qp)
    ys = [y for _, y in qp]
    ymin, ymax = min(ys), max(ys)
    dots = "".join(f'<circle class="s1-dot" cx="{x}" cy="{y}" r="9" fill="#FFFFFF" stroke="#6C4CF2" stroke-width="4"/>' for x, y in qp)
    tagx, tagy = r((qp[0][0] + qp[1][0]) / 2), r(qp[0][1] - 70)
    scan = (f'<svg class="scan" viewBox="0 0 {r(pdw)} {r(pdh)}" width="{r(pdw)}" height="{r(pdh)}" data-layout-allow-overflow>'
            f'<defs><clipPath id="s1-clip"><polygon points="{pts}"/></clipPath>'
            f'<linearGradient id="s1-grad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9A4FF" stop-opacity="0"/>'
            f'<stop offset="0.85" stop-color="#B9A4FF" stop-opacity="0.55"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.9"/></linearGradient></defs>'
            f'<polygon id="s1-fill" points="{pts}" fill="rgba(185,164,255,0.20)" opacity="0"/>'
            f'<g clip-path="url(#s1-clip)"><rect id="s1-band" x="0" y="{r(ymin-90)}" width="{r(pdw)}" height="90" fill="url(#s1-grad)" opacity="0"/></g>'
            f'<polygon id="s1-outline" points="{pts}" fill="none" stroke="#B9A4FF" stroke-width="5" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
            f'{dots}</svg>'
            f'<div class="sitetag" id="s1-tag" style="left:{tagx}px;top:{tagy}px">THIS PLOT · KOCHI · 40 × 60 FT</div>')
    els[-1] = els[-1].replace("</div></div>", scan + "</div></div>", 1)
    t_scan, t_plot = S(13) - 0.05, S(15) - 0.05          # "കൊച്ചിയിലെ", "പ്ലോട്ടിൽ"
    js.append(f'tl.fromTo("#s1-outline",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:{r(t_plot-t_scan)},ease:"power2.inOut"}},{r(t_scan)});')
    js.append(f'tl.fromTo(".s1-dot",{{opacity:0,scale:0.4,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)",stagger:0.06}},{r(t_plot-0.15)});')
    js.append(f'tl.fromTo("#s1-fill",{{opacity:0}},{{opacity:1,duration:0.4,ease:"power2.out"}},{r(t_plot)});')
    js.append(f'tl.fromTo("#s1-band",{{opacity:1,y:0}},{{opacity:1,y:{r(ymax-ymin+90)},duration:0.9,ease:"power1.inOut"}},{r(t_plot)});')
    js.append(f'tl.to("#s1-band",{{opacity:0,duration:0.2}},{r(t_plot+0.9)});')
    js.append(f'tl.fromTo("#s1-tag",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{r(t_plot)});')
    js.append(f'tl.to(["#s1-outline","#s1-fill",".s1-dot","#s1-tag"],{{opacity:0,duration:0.3,ease:"power2.in"}},{r(site-0.3)});')
    cue("tick", t_plot - 0.1, peak=-24); cue("tick", t_plot + 0.05, peak=-23)
    # headline on screen from frame 0 (also the thumbnail)
    hk = "left:50%;top:292px;width:900px;margin-left:-450px" if V else "left:110px;top:80px;width:820px"
    t_firm, t_days_q = S(5) - 0.06, S(7) - 0.06          # "നിങ്ങളുടെ firm", "എത്ര ദിവസം"
    host("s1-hook", 0, S(13),
         f'<div class="glass dark hook" id="s1-hook-g" style="{hk}">'
         f'<div class="hq1">ONE ARCHITECTURAL PROJECT,</div>'
         f'<div class="hq2" id="s1-hq2">COMPLETED BY YOUR FIRM.</div>'
         f'<div class="hookh" id="s1-hq3" style="font-size:{112 if V else 96}px">HOW MANY <span class="accent2">DAYS?</span></div></div>', z_=64)
    js.append('tl.fromTo("#s1-hook-g",{scale:1.06},{scale:1,duration:0.5,ease:"expo.out"},0);')
    js.append(f'tl.fromTo("#s1-hq2",{{opacity:0.28}},{{opacity:1,duration:0.25,ease:"power2.out"}},{r(t_firm)});')
    js.append(f'tl.fromTo("#s1-hq3",{{opacity:0.28,scale:1}},{{opacity:1,scale:1.04,duration:0.3,ease:"power2.out"}},{r(t_days_q)});')
    js.append(f'tl.to("#s1-hq3",{{scale:1,duration:0.3,ease:"power2.out"}},{r(t_days_q+0.3)});')
    card_out("#s1-hook-g", S(13) - 0.3, 0.25)
    cue("glass", 0.0, peak=-21); cue("tick", t_firm, peak=-23); cue("tick", t_days_q, peak=-21)
    shot("lines", "ext", site, b1 - site, crop=0.50, media_start=5.5)
    host("s1-chip", 0, site, f'<div class="pill dark chip" id="s1-chip-g" style="top:{1190 if V else 960}px">AI-generated site visual · Kochi</div>')
    js.append('tl.fromTo("#s1-chip-g",{opacity:0},{opacity:1,duration:0.4,ease:"power2.out"},0.9);')
    card_out("#s1-chip-g", site - 0.3, 0.25)
    pos_days, pos_weeks = ("left:170px;top:730px", "right:200px;top:900px") if V else ("left:1000px;top:120px", "right:150px;top:270px")
    host("s1-days", t_days, S(13), f'<div class="glass q" id="s1-days-g" style="{pos_days};font-size:{92 if V else 80}px">DAYS?</div>')
    host("s1-weeks", t_weeks, S(13), f'<div class="glass q" id="s1-weeks-g" style="{pos_weeks};font-size:{92 if V else 80}px">WEEKS?</div>')
    card_in("#s1-days-g", t_days); cue("tick", t_days)
    card_in("#s1-weeks-g", t_weeks); cue("tick", t_weeks)
    card_out("#s1-days-g", S(13) - 0.3); card_out("#s1-weeks-g", S(13) - 0.3)
    host("s1-exp", t_exp, b1, f'<div class="center"><div class="glass hero" id="s1-exp-g"><div class="label">MYST EDGE · KOCHI</div>'
         f'<div class="h" style="font-size:{hero_fs}px"><span class="w">ONE</span> <span class="w">AI</span><br><span class="w accent">EXPERIMENT</span></div></div></div>')
    card_in("#s1-exp-g", t_exp, dur=0.7); cue("glass", t_exp)
    words_in("#s1-exp-g .w", t_exp + 0.12)
    card_out("#s1-exp-g", b1 - 0.3)
    cue("dawn", 0.0, rel_lufs=-26, trim=[0.3, 0.3 + b1], dur=b1, fade_in=0.6, fade_out=1.4)

    # ============================================================ S2  b1 -> b2  (a photo is enough)
    t_saw = b1 + 0.1
    t_snap = S(30) - 0.05          # "എടുത്ത്"
    t_share = S(31) - 0.05         # "share"
    t_photo = S(33) - 0.05         # "മതി"
    t_chips = [S(35) - 0.2, S(36) - 0.25, S(37) - 0.35]  # simple / client / brief
    t_claude = S(39) - 0.15
    pw = 520 if V else 470
    ph = r(pw * 335 / 596)
    host("s2-brief", b1, t_claude + 0.5,
         f'<div class="center" style="{UP}"><div class="glass brief" id="s2-brief-g" style="width:{880 if V else 1180}px">'
         f'<div class="label">THE BRIEF</div>'
         f'<div class="bl" id="s2-l1">SAW A HOUSE YOU LIKE?</div>'
         f'<div class="bl accentline"><span id="s2-snap">SNAP IT.</span> <span id="s2-share">SHARE IT.</span></div>'
         f'<div class="slot" style="width:{pw+24}px;height:{ph+70}px"><div class="slothint">+ PHOTO</div><div class="photo" id="s2-photo" style="width:{pw+24}px"><img src="assets/img/reference_02.jpg" alt="" style="width:{pw}px;height:{ph}px"><div class="cap">CLIENT REFERENCE</div></div></div>'
         f'<div class="chips"><span class="bchip" id="s2-c0">FAMILY OF 5</span><span class="bchip" id="s2-c1">40 × 60 FT PLOT</span><span class="bchip" id="s2-c2">₹15 LAKH INTERIORS</span></div>'
         f'</div></div>')
    card_in("#s2-brief-g", b1 + 0.02, dur=0.55)
    words_in("#s2-l1", t_saw)
    cue("type", b1 + 0.05)
    words_in("#s2-snap", t_snap); words_in("#s2-share", t_share)
    host("s2-flash", t_snap, t_snap + 0.3, '<div class="flash" id="s2-flash-g"></div>', z_=80)
    js.append(f'tl.fromTo("#s2-flash-g",{{opacity:0}},{{opacity:0.85,duration:0.05,ease:"none"}},{r(t_snap)});')
    js.append(f'tl.to("#s2-flash-g",{{opacity:0,duration:0.12,ease:"power2.out"}},{r(t_snap+0.06)});')
    cue("shutter", t_snap - 0.02)
    js.append(f'tl.fromTo("#s2-photo",{{opacity:0,y:-40,rotation:-3,scale:0.94}},{{opacity:1,y:0,rotation:0,scale:1,duration:0.7,ease:"power3.out"}},{r(t_photo)});')
    cue("paper", t_photo + 0.05)
    for k, t in enumerate(t_chips):
        fade_in(f"#s2-c{k}", t, 10, 0.4); cue("tick", t)
    # the brief card shrinks into the first workflow panel
    js.append(f'tl.to("#s2-brief-g",{{scale:0.42,y:{-330 if V else -60},x:{0 if V else -560},opacity:0,duration:0.42,ease:"power3.in"}},{r(t_claude+0.05)});')
    steps = ["CLIENT BRIEF", "CLAUDE", "14 SPECIALIST ROLES", "COMPLETE WORKFLOW"]
    t_steps = [t_claude + 0.3, t_claude + 0.5, t_claude + 0.75, t_claude + 1.0]
    roles_in = r(b2 - 1.65)
    flow = []
    for k, s_ in enumerate(steps):
        flow.append(f'<div class="glass step{" violet" if s_ == "CLAUDE" else ""}" id="s2-step{k}"><span class="num">0{k+1}</span>{s_}</div>')
        if k < 3:
            flow.append(f'<div class="arrow" id="s2-arr{k}">{"↓" if V else "→"}</div>')
    host("s2-flow", t_claude, roles_in, f'<div class="flow {"col" if V else "row"}" id="s2-flow-g">{"".join(flow)}</div>')
    for k, t in enumerate(t_steps):
        card_in(f"#s2-step{k}", t, dur=0.5); cue("tick", t)
        if k < 3:
            js.append(f'tl.fromTo("#s2-arr{k}",{{opacity:0,y:-8}},{{opacity:0.9,y:0,duration:0.3,ease:"power2.out"}},{r(t+0.2)});')
    js.append(f'tl.to("#s2-flow-g",{{opacity:0,scale:0.97,filter:"blur(8px)",duration:0.25,ease:"power2.in"}},{r(roles_in-0.27)});')
    rw = 960 if V else 1500
    host("s2-roles", roles_in, b2, f'<div class="center" style="{UP}"><div class="glass roles" id="s2-roles-g" style="width:{rw}px">'
         f'<div class="label">ONE AI · 14 SPECIALIST ROLES</div><img id="s2-roles-img" src="assets/img/roles_slide.png" alt="" style="width:{rw-40}px"></div></div>')
    card_in("#s2-roles-g", roles_in, dur=0.55); cue("glass", roles_in, peak=-27)
    card_out("#s2-roles-g", b2 - 0.25, 0.22)

    # ============================================================ S3a  b2 -> b3  (rules first)
    lab_y = 296 if V else 64
    host("s3-step1", b2, b3, f'<div class="pill" id="s3-step1-g" style="top:{lab_y}px">STEP 1 · RULES BEFORE DESIGN</div>', z_=60)
    fade_in("#s3-step1-g", b2 + 0.05, -10, 0.35); cue("tick", b2 + 0.05)
    t_k = S(54) + 0.12             # after "Municipal"
    host("s3-line", b2, t_k + 0.3, f'<div class="center" style="{UP}"><div class="glass hero" id="s3-line-g" style="max-width:{860 if V else 1300}px">'
         f'<div class="h" style="font-size:{78 if V else 76}px;line-height:1.08"><span class="w">IT CHECKED</span> <span class="w">THE RULES</span><br><span class="w accent">BEFORE IT DREW</span> <span class="w accent">A LINE.</span></div></div></div>')
    card_in("#s3-line-g", b2 + 0.15, dur=0.6)
    words_in("#s3-line-g .w", b2 + 0.25, 0.12)
    card_out("#s3-line-g", t_k - 0.05, 0.28)
    # KMBR sheet on white glass, push toward SETBACKS
    kw = 860 if V else 700           # image display width
    kh = r(kw * 1650 / 1406)
    vh = 440 if V else 720           # viewport height
    kbox = "left:50%;top:380px;margin-left:-450px;width:900px" if V else "left:150px;top:150px;width:740px"
    y1 = r(-(0.535 * kh - vh / 2))  # centre the AREAS/SETBACKS area
    hl = lambda id, x0, y0_, x1, y1_: f'<div class="khl" id="{id}" style="left:{x0*100:.1f}%;top:{y0_*100:.1f}%;width:{(x1-x0)*100:.1f}%;height:{(y1_-y0_)*100:.1f}%"></div>'
    host("s3-kmbr", t_k, b3,
         f'<div class="glass kcard" id="s3-kmbr-g" style="{kbox}"><div class="kview" data-layout-allow-overflow style="height:{vh}px">'
         f'<div class="kimg" id="s3-kimg" data-layout-allow-overflow style="width:{kw}px;height:{kh}px"><img src="assets/img/kmbr_notes.jpg" alt="" style="width:{kw}px;height:{kh}px">'
         + hl("s3-hl-set", 0.0, 0.562, 0.79, 0.593) + hl("s3-hl-cov1", 0.855, 0.455, 1.0, 0.484) + hl("s3-hl-cov2", 0.0, 0.487, 0.37, 0.511) +
         '</div></div></div>')
    card_in("#s3-kmbr-g", t_k, dur=0.6); cue("glass", t_k)
    js.append(f'tl.fromTo("#s3-kimg",{{y:0,scale:1}},{{y:{y1},scale:1.03,duration:{r(b3-t_k)},ease:"power2.inOut"}},{r(t_k)});')
    t_set, t_cov = S(59) - 0.05, S(60) - 0.05
    js.append(f'tl.fromTo("#s3-hl-set",{{scaleX:0}},{{scaleX:1,duration:0.55,ease:"power2.out"}},{r(t_set)});')
    js.append(f'tl.fromTo("#s3-hl-cov1",{{scaleX:0}},{{scaleX:1,duration:0.2,ease:"none"}},{r(t_cov)});')
    js.append(f'tl.fromTo("#s3-hl-cov2",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power2.out"}},{r(t_cov+0.2)});')
    # checklist
    tick_svg = '<svg viewBox="0 0 24 24" width="30" height="30"><circle cx="12" cy="12" r="12" fill="#6C4CF2"/><path d="M6.5 12.5l3.5 3.5 7.5-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    items = [("KMBR SETBACKS", "FRONT 3.0 M · REAR 1.5 M · SIDES 1.2 / 1.0 M"),
             ("GROUND COVERAGE", "62% OF PLOT"),
             ("CHANGES FROM THE BRIEF", "FLAGGED")]
    rows = "".join(f'<div class="ck" id="s3-ck{k}">{tick_svg}<div><div class="ckt">{a}</div><div class="ckd">{b}</div></div></div>' for k, (a, b) in enumerate(items))
    cbox = "left:50%;top:880px;margin-left:-450px;width:900px" if V else "left:960px;top:240px;width:820px"
    t_items = [t_set + 0.05, t_cov + 0.05, t_cov + 0.5]
    host("s3-check", t_items[0] - 0.25, b3,
         f'<div class="glass checklist" id="s3-check-g" style="{cbox}">{rows}<div class="status" id="s3-status">ASSUMED · TO VERIFY WITH THE LOCAL BODY</div></div>')
    card_in("#s3-check-g", t_items[0] - 0.25, dur=0.45)
    for k, t in enumerate(t_items):
        js.append(f'tl.fromTo("#s3-ck{k}",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{r(t)});')
        cue("check", t)
    fade_in("#s3-status", t_items[2] + 0.25, 8, 0.35)
    card_out("#s3-kmbr-g", b3 - 0.25, 0.22); card_out("#s3-check-g", b3 - 0.25, 0.22)

    # ============================================================ S3b  b3 -> b4  (montage)
    DOCBOX = "top:380px;bottom:660px" if V else "top:120px;bottom:40px"

    def doc(id, src, sw, sh, start, end, maxw, maxh, push_to=1.04, origin="50% 50%", extra=""):
        sc = min(maxw / sw, maxh / sh)
        w_, h_ = r(sw * sc), r(sh * sc)
        host(id, start, end, f'<div class="center" style="{DOCBOX}"><div class="glass doc" id="{id}-g"><div class="docimg" data-layout-allow-overflow style="width:{w_}px;height:{h_}px">'
             f'{extra}<img id="{id}-img" src="{src}" alt="" style="width:{w_}px;height:{h_}px;transform-origin:{origin}"></div></div></div>')
        js.append(f'tl.fromTo("#{id}-img",{{scale:1}},{{scale:{push_to},duration:{r(end-start)},ease:"none"}},{r(start)});')
        cue("paper", start, peak=-25)
        return w_, h_

    dmw, dmh = (940, 800) if V else (1500, 700)
    doc("s3-plan", "assets/img/plan_crop.jpg", 2400, 2129, b3, c_e1, dmw, dmh)
    card_in("#s3-plan-g", b3, dur=0.5)
    doc("s3-e1", "assets/img/e1_crop.jpg", 2400, 2570, c_e1, c_p1, dmw, dmh)
    doc("s3-p1", "assets/img/p1_crop.jpg", 2400, 2570, c_p1, c_r01, dmw, dmh)
    shot("s3-r01", "r01", c_r01, c_r02 - c_r01, crop=0.55, push=(1.0, 1.03))
    shot("s3-r02", "r02", c_r02, c_v2a - c_r02, crop=0.70, push=(1.0, 1.03))
    shot("s3-v2a", "ext", c_v2a, c_v2b - c_v2a, crop=0.58, media_start=11.3, rate=r(min(2.0, 1.2 / (c_v2b - c_v2a))))
    shot("s3-v2b", "ext", c_v2b, c_boq - c_v2b, crop=0.45, media_start=15.1, rate=r(min(2.0, 1.2 / (c_boq - c_v2b))))
    bmw, bmh = (980, 800) if V else (1300, 600)
    bsc = min(bmw / 2400, bmh / 1108); bh = 1108 * bsc
    doc("s3-boq", "assets/img/boq_crop.jpg", 2400, 1108, c_boq, b4, bmw, bmh, push_to=1.06, origin="50% 94%",
        extra=f'<div class="hl" id="s3-boq-hl" style="height:{r(bh*0.075)}px"></div>')
    card_in("#s3-boq-g", c_boq, dur=0.5)
    t_total = S(78) + 0.2
    js.append(f'tl.fromTo("#s3-boq-hl",{{opacity:0,scaleX:0.6}},{{opacity:1,scaleX:1,duration:0.45,ease:"power3.out"}},{r(t_total)});')
    cue("pop", t_total)
    host("s3-boqcap", c_boq, b4, f'<div class="pill dark" id="s3-boqcap-g" style="top:{1150 if V else 928}px">₹15 LAKH INTERIOR BUDGET</div>', z_=61)
    fade_in("#s3-boqcap-g", c_boq + 0.3)
    card_out("#s3-boq-g", b4 - 0.25, 0.22); card_out("#s3-boqcap-g", b4 - 0.25, 0.22)
    # info card over the PLAN cut ("14 specialist roles വഴി")
    t_arch = S(67) - 0.1
    ibox = "top:950px;bottom:620px" if V else "top:640px;bottom:70px;left:1080px;right:60px"
    host("s3-info", b3, c_e1, f'<div class="center" style="{ibox}"><div class="glass hero infocard" id="s3-info-g"><div class="label">COORDINATED BY</div>'
         f'<div class="h" style="font-size:{72 if V else 64}px"><span class="w">ONE</span> <span class="w accent">AI</span></div>'
         f'<div class="sub" style="font-size:{38 if V else 34}px"><span class="w">14 SPECIALIST ROLES</span></div></div></div>', z_=70)
    card_in("#s3-info-g", b3 + 0.1, dur=0.55)
    words_in("#s3-info-g .w", b3 + 0.15, 0.06)
    card_out("#s3-info-g", c_e1 - 0.25, 0.22)
    for id, txt, a, b in [("s3-lab-plans", "ARCHITECTURAL PLANS", t_arch, c_e1), ("s3-lab-eng", "ENGINEERING LAYOUTS", c_e1, c_r01),
                          ("s3-lab-int", "INTERIOR DESIGN", c_r01, c_v2a), ("s3-lab-3d", "3D VISUALISATION", c_v2a, c_boq),
                          ("s3-lab-cost", "COST ESTIMATION", c_boq, b4)]:
        host(id, a, b, f'<div class="pill" id="{id}-g" style="top:{lab_y}px">{txt}</div>', z_=60)
        fade_in(f"#{id}-g", a, -10, 0.3); cue("tick", a, peak=-25)

    # ============================================================ S4  b4 -> b5  (VR reveal, reference -> design)
    shot("s4-ext", "ext", b4, c_va - b4, crop=0.52, media_start=16.5)
    shot("s4-va", "va", c_va, c_vb - c_va, crop=0.55, crop_to=0.50, media_start=0.0)
    shot("s4-vb", "vb", c_vb, b5 - c_vb, crop=0.45, media_start=1.8)
    cue("vron", b4 - 0.2)
    t_ref = b4 + 0.25
    t_ref_out = c_va - 0.35
    rcw = 432 if V else 520
    rch = r((rcw - 24) * 335 / 596)
    rbox = f"left:120px;top:300px;width:{rcw}px" if V else f"left:130px;top:110px;width:{rcw}px"
    host("s4-ref", t_ref, c_va, f'<div class="glass refcard" id="s4-ref-g" style="{rbox}"><div class="label">CLIENT\'S REFERENCE</div>'
         f'<img src="assets/img/reference_02.jpg" alt="" style="width:{rcw-24}px;height:{rch}px"></div>', z_=62)
    card_in("#s4-ref-g", t_ref, dur=0.6); cue("glass", t_ref)
    if V:
        path, ai_left, ai_top = "M 336 640 C 360 800, 520 860, 690 900", 600, 920
    else:
        path, ai_left, ai_top = "M 400 520 C 560 640, 860 660, 1120 600", 1040, 620
    host("s4-arrow", t_ref + 0.35, c_va,
         f'<svg class="arrowsvg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}"><defs><marker id="ah" markerWidth="10" markerHeight="10" refX="6" refY="5" orient="auto">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="rgba(255,255,255,0.95)"/></marker></defs>'
         f'<path id="s4-path" d="{path}" fill="none" stroke="rgba(255,255,255,0.92)" stroke-width="5" stroke-linecap="butt" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
         f'<div class="pill aipill" id="s4-ai" style="left:{ai_left}px;top:{ai_top}px">AI DESIGN</div>', z_=63)
    import math
    pts = [float(v) for v in path.replace("M", "").replace("C", "").replace(",", " ").split()]
    ex, ey, cx2, cy2 = pts[-2], pts[-1], pts[-4], pts[-3]
    ang = math.atan2(ey - cy2, ex - cx2)
    hx = lambda d, o: (ex - d * math.cos(ang) - o * math.sin(ang), ey - d * math.sin(ang) + o * math.cos(ang))
    p1, p2 = hx(22, 11), hx(22, -11)
    els[-1] = els[-1].replace("</svg>", f'<polygon id="s4-head" points="{ex:.0f},{ey:.0f} {p1[0]:.0f},{p1[1]:.0f} {p2[0]:.0f},{p2[1]:.0f}" fill="rgba(255,255,255,0.95)" opacity="0"/></svg>')
    js.append(f'tl.fromTo("#s4-head",{{opacity:0}},{{opacity:1,duration:0.15,ease:"none"}},{r(t_ref+0.95)});')
    js.append(f'tl.fromTo("#s4-path",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.6,ease:"power2.inOut"}},{r(t_ref+0.4)});')
    fade_in("#s4-ai", t_ref + 0.85, 10, 0.4)
    js.append(f'tl.to(["#s4-ref-g","#s4-ai","#s4-path","#s4-head"],{{opacity:0,x:-40,duration:0.35,ease:"power2.in"}},{r(t_ref_out)});')
    cue("whoosh", c_va - 0.35)
    # Blender -> Unity -> Meta Quest card, lower part, no sound over the VR footage
    t_wf, t_wf_out = S(88) - 0.25, S(96) - 0.1
    chain = []
    for k, s_ in enumerate(["BLENDER", "UNITY", "META QUEST 3S"]):
        chain.append(f'<div class="wfstep" id="s4-w{k}">{s_}</div>')
        if k < 2:
            chain.append(f'<div class="wfarr" id="s4-wa{k}">→</div>')
    host("s4-wf", t_wf, t_wf_out, f'<div class="glass wf" id="s4-wf-g" style="top:{1090 if V else 850}px"><div class="label">FROM 3D MODEL TO VR</div><div class="wfrow">{"".join(chain)}</div></div>')
    card_in("#s4-wf-g", t_wf, dur=0.65)
    for k, wi in enumerate([88, 90, 92]):
        t = S(wi) - 0.04
        js.append(f'tl.fromTo("#s4-w{k}",{{backgroundColor:"rgba(108,76,242,0)",color:"#1D1D1F",scale:0.96}},{{backgroundColor:"rgba(108,76,242,1)",color:"#FFFFFF",scale:1,duration:0.4,ease:"power3.out"}},{r(t)});')
        if k < 2:
            js.append(f'tl.fromTo("#s4-wa{k}",{{opacity:0.25,x:-6}},{{opacity:1,x:0,duration:0.35,ease:"power2.out"}},{r(t+0.2)});')
    card_out("#s4-wf-g", t_wf_out - 0.3)
    t_vr = S(100) - 0.1
    host("s4-vr", t_vr, b5, f'<div class="glass vrlab" id="s4-vr-g" style="top:{1120 if V else 820}px"><span class="dot"></span>PLAYABLE VR EXPERIENCE</div>')
    card_in("#s4-vr-g", t_vr, dur=0.6)
    card_out("#s4-vr-g", b5 - 0.28, 0.25)

    # ============================================================ S5  b5 -> b6  (result)
    shot("s5-ext", "ext", b5, b6 - b5, crop=0.48, crop_to=0.50, media_start=21.0)
    t_tl, t_row2, t_big = S(106) - 0.1, S(113) - 0.08, S(118) - 0.12
    tl_style = "left:50%;top:296px;width:820px;margin-left:-410px" if V else "left:140px;top:300px;width:760px"
    host("s5-tl", t_tl, b6, f'<div class="glass tlpanel" id="s5-tl-g" style="{tl_style}"><div class="label">11 NOVEMBER 2026</div>'
         f'<div class="tlrow" id="s5-r1"><span class="time">14:15</span><span class="what">FIRST CLIENT BRIEF</span></div>'
         f'<div class="tlline"><div class="tlfill" id="s5-line"></div></div>'
         f'<div class="tlrow" id="s5-r2"><span class="time">20:56</span><span class="what">PLAYABLE VR EXPERIENCE</span></div></div>')
    card_in("#s5-tl-g", t_tl, dur=0.6)
    js.append(f'tl.fromTo("#s5-r1",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:0.45,ease:"power3.out"}},{r(t_tl+0.2)});')
    js.append(f'tl.fromTo("#s5-line",{{scaleY:0}},{{scaleY:1,duration:{r(t_row2-t_tl-0.5)},ease:"power1.inOut"}},{r(t_tl+0.5)});')
    js.append(f'tl.fromTo("#s5-r2",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:0.45,ease:"power3.out"}},{r(t_row2)});')
    cue("tick", t_tl + 0.2); cue("tick", t_row2)
    big_style = "left:50%;top:690px;width:820px;margin-left:-410px" if V else "left:930px;top:300px;width:840px"
    host("s5-big", t_big, b6, f'<div class="glass bigcard" id="s5-big-g" style="{big_style}"><div class="label">FIRST BRIEF → PLAYABLE VR</div>'
         f'<div class="bignum"><span id="s5-h">0</span><span class="u">H</span> <span id="s5-m">00</span><span class="u">M</span></div></div>')
    card_in("#s5-big-g", t_big, dur=0.6)
    js.append(f'(function(){{const o={{h:0,m:0}};tl.to(o,{{h:6,m:40,duration:1.0,ease:"power2.out",onUpdate:function(){{'
              f'document.getElementById("s5-h").textContent=Math.round(o.h);document.getElementById("s5-m").textContent=String(Math.round(o.m)).padStart(2,"0");}}}},{r(t_big+0.1)});}})();')
    cue("impact", t_big + 1.05 - 2.6)          # hit lands as the count settles
    card_out("#s5-tl-g", b6 - 0.28, 0.25); card_out("#s5-big-g", b6 - 0.28, 0.25)
    t_night = b5 + 2.6
    cue("night", t_night, rel_lufs=-26, trim=[0.2, 0.2 + (FILM - t_night)], dur=FILM - t_night, fade_in=1.5, fade_out=1.8)

    # ============================================================ S6  b6 -> FILM  (CTA)
    shot("s6-night", "s05", b6, FILM - b6, crop=0.50, push=(1.0, 1.08))
    t_logo, t_stats, t_tag, t_cta = b6 + 0.15, b6 + 0.75, b6 + 1.9, S(131) - 0.1
    if V:
        host("s6-logo", t_logo, FILM, '<div class="glass dark logopanel" id="s6-logo-g" style="left:50%;top:292px;width:620px;margin-left:-310px"><img src="assets/img/logo.png" alt="MYST Edge" style="width:420px"><div class="label light">MYST EDGE</div></div>')
        host("s6-stats", t_stats, FILM, '<div class="statcol" style="left:50%;top:620px;width:820px;margin-left:-410px"><div class="glass dark stat" id="s6-st0">ONE MESSAGE.</div><div class="glass dark stat" id="s6-st1">14 SPECIALIST ROLES.</div><div class="glass dark stat" id="s6-st2">6H 40M.</div></div>')
        host("s6-tag", t_tag, FILM, '<div class="tag" id="s6-tag-g" style="top:952px">AI drafts. Architects decide.</div>')
        host("s6-cta", t_cta, FILM, '<div class="glass cta" id="s6-cta-g" style="left:50%;top:1070px;width:820px;margin-left:-410px">FOLLOW FOR MORE<br>REAL-WORLD AI EXPERIMENTS</div>')
    else:
        host("s6-logo", t_logo, FILM, '<div class="glass dark logopanel" id="s6-logo-g" style="left:50%;top:110px;width:560px;margin-left:-280px"><img src="assets/img/logo.png" alt="MYST Edge" style="width:380px"><div class="label light">MYST EDGE</div></div>')
        host("s6-stats", t_stats, FILM, '<div class="statrow" style="left:50%;top:490px;width:1400px;margin-left:-700px"><div class="glass dark stat" id="s6-st0">ONE MESSAGE.</div><div class="glass dark stat" id="s6-st1">14 SPECIALIST ROLES.</div><div class="glass dark stat" id="s6-st2">6H 40M.</div></div>')
        host("s6-tag", t_tag, FILM, '<div class="tag" id="s6-tag-g" style="top:640px">AI drafts. Architects decide.</div>')
        host("s6-cta", t_cta, FILM, '<div class="glass cta" id="s6-cta-g" style="left:50%;top:760px;width:1320px;margin-left:-660px">FOLLOW FOR MORE REAL-WORLD AI EXPERIMENTS</div>')
    card_in("#s6-logo-g", t_logo, dur=0.7); cue("glass", t_logo, peak=-27)
    for k in range(3):
        card_in(f"#s6-st{k}", t_stats + k * 0.22, dur=0.55)
    cue("glass", t_stats, peak=-30)
    words_in("#s6-tag-g", t_tag); cue("glass", t_tag, peak=-30)
    card_in("#s6-cta-g", t_cta, dur=0.6); cue("glass", t_cta - 0.05, peak=-29)

    css = open("tools/style.css", encoding="utf-8").read().replace("__W__", str(CW)).replace("__H__", str(CH))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width={CW}, height={CH}">
<title>MYST Edge · Kochi House AI Experiment</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body class="{'v' if V else 'h'}">
<div id="root" data-composition-id="main" data-start="0" data-duration="{FILM}" data-width="{CW}" data-height="{CH}" data-fps="30">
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


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "V"
    open("index.html", "w", encoding="utf-8").write(build(o))
    # music offsets (dB) relative to "18 dB under the VO": builds, +8 in the VR reveal (-10 dB), resolves
    music = [(0.0, 0.0), (b2, 0.5), (b4 - 0.6, 2.0), (b4 + 0.4, 8.0), (b5 - 0.6, 8.0), (b5 + 0.5, 3.0), (b6, 3.0), (FILM - 2.0, 5.0)]
    json.dump({"cues": cues, "music": [[r(a), b] for a, b in music]}, open("data/sfx.json", "w", encoding="utf-8"), indent=1)
    print(o, "cuts", dict(b1=b1, b2=b2, b3=b3, b4=b4, b5=b5, b6=b6, film=FILM), len(cues), "cues")
