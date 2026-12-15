"""Fast-cut edit of the webinar promo: hard cuts on the words, punch-ins, whips, flashes, kinetic type.
   python tools/fast_cut.py  ->  index.html + data/cuts.json (for the sound mix)
Times are VO word starts (data/words.txt) + O."""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
O, FILM = 0.15, 46.0
v = lambda x: round(x + O, 3)
I = "assets/img/"
G = lambda n: f"{I}guide_p{n:02d}.jpg"
S = lambda n: f"{I}start_p{n:02d}.jpg"

# (start VO time, background, motion, text lines, extras)
#  background: ("img", src, pos) | ("vid", src, media_start, rate, pos) | ("col", css) | ("pages",) | ("cmts",) | ("grid",)
#  text: list of (text, cls)  cls in: big, mega, small, acc, red
SHOTS = [
    (0.0,  ("img", I + "f_0790.jpg", "50% 50%"), "pin", [("AFTER OUR", "small"), ("LAST REEL", "big")], {}),
    (1.60, ("cmts",), "none", [("MY DMs:", "small")], {"whip": 1}),
    (2.68, ("col", "#6C4CF2"), "none", [("ONE", "mega"), ("QUESTION", "big")], {"flash": 1}),
    (2.98, ("img", I + "Interior_01_Living.png", "55% 50%"), "pout", [("WITH", "small"), ("AI?", "mega acc")], {}),
    (4.68, ("img", I + "OptionB_Exterior_01_Front-Corner.png", "55% 50%"), "left", [("THAT", "small"), ("HOUSE", "big")], {"whip": 1}),
    (5.18, ("img", I + "OptionB_Exterior_03_Rear-Terrace-Aerial.png", "50% 50%"), "pin", [("IN", "small"), ("3D", "mega acc")], {}),
    (5.92, ("vid", "assets/video/exterior.mp4", 11.0, 2.0, "56% 50%"), "pin", [("HOW?!", "mega")], {"flash": 1}),
    (7.24, ("img", G(1), "50% 30%"), "pout", [("THE", "small"), ("ANSWER", "big")], {"whip": 1}),
    (8.46, ("pages",), "none", [("11-PAGE", "big acc"), ("BUILD GUIDE", "big")], {}),
    (10.50, ("img", G(3), "50% 20%"), "pin", [("TOOL SETUP", "big")], {"flash": 1}),
    (11.32, ("img", G(6), "50% 25%"), "left", [("9 STEPS", "mega")], {"whip": 1}),
    (12.26, ("img", G(7), "50% 45%"), "pin", [("EXAMPLE", "small"), ("PROMPTS", "big")], {}),
    (13.26, ("img", G(8), "50% 30%"), "right", [("+", "small"), ("EVERY", "big")], {"whip": 1}),
    (14.10, ("img", G(10), "50% 30%"), "pin", [("MISTAKE", "big red")], {"flash": 1}),
    (15.04, ("img", G(10), "50% 70%"), "pout", [("& THE FIX", "big acc")], {}),
    (15.72, ("grid",), "pin", [("ALL IN", "small"), ("ONE GUIDE", "big")], {}),
    (16.92, ("col", "#0B0E33"), "none", [("● LIVE", "mega red")], {"flash": 1, "whip": 1}),
    (17.50, ("img", I + "Interior_02_Gaming-Room.png", "60% 50%"), "pin", [("EXCLUSIVE", "small"), ("LIVE WEBINAR", "big")], {}),
    (19.26, ("col", "#6C4CF2"), "none", [("THIS", "small"), ("TUESDAY", "mega")], {"whip": 1}),
    (20.10, ("col", "#0F1442"), "none", [("8 PM", "mega")], {}),
    (20.88, ("col", "#FFFFFF"), "none", [("2 HOURS", "mega ink")], {"whip": 1}),
    (21.80, ("img", I + "Interior_04_Living-Dining.png", "60% 50%"), "pout", [("PER PERSON", "small"), ("ONLY", "big")], {}),
    (22.86, ("col", "#6C4CF2"), "shake", [("₹299", "giga")], {"flash": 1}),
    (24.40, ("img", I + "plan_crop.jpg", "50% 50%"), "pin", [("01", "mega acc"), ("FULL BREAKDOWN", "big")], {"whip": 1}),
    (25.60, ("img", I + "boq_crop.jpg", "50% 50%"), "left", [("PLANS · COST", "big")], {}),
    (26.08, ("img", I + "roles_slide.png", "50% 50%"), "pout", [("14 ROLES", "big")], {"flash": 1}),
    (26.72, ("img", G(7), "50% 45%"), "pin", [("FIRST PROMPT", "big")], {"whip": 1}),
    (27.68, ("vid", "assets/video/drone_a.mp4", 0.3, 1.3, "55% 50%"), "pin", [("→ VR", "mega acc"), ("WALKTHROUGH", "big")], {}),
    (28.82, ("vid", "assets/video/exterior.mp4", 15.0, 1.8, "45% 50%"), "pout", [("CLAUDE", "mega acc")], {"flash": 1}),
    (29.28, ("vid", "assets/video/drone_b.mp4", 2.4, 1.2, "45% 50%"), "pin", [("+ BLENDER", "mega")], {"whip": 1}),
    (30.16, ("vid", "assets/video/exterior.mp4", 17.0, 1.5, "52% 50%"), "left", [("HOW WE USED THEM", "big")], {}),
    (31.66, ("col", "#0B0E33"), "none", [("02", "mega acc"), ("LIVE SETUP", "big")], {"whip": 1, "flash": 1}),
    (32.46, ("img", S(1), "50% 20%"), "pin", [("FREE", "mega acc"), ("VR HOUSE SKILL", "big")], {}),
    (33.56, ("img", S(3), "50% 35%"), "left", [("ON YOUR OWN", "small"), ("COMPUTER", "big")], {"whip": 1}),
    (35.68, ("col", "#0B0E33"), "none", [("● LIVE", "mega red")], {"flash": 1}),
    (36.12, ("img", S(4), "50% 30%"), "pout", [("I'LL HELP YOU", "big")], {}),
    (36.78, ("img", I + "Exterior_01_Front-Corner.png", "50% 50%"), "pin", [("YOUR NEXT", "small"), ("PROJECT", "big")], {"whip": 1}),
    (38.70, ("vid", "assets/video/exterior.mp4", 11.5, 2.2, "56% 50%"), "pin", [("SAME", "small"), ("WORKFLOW", "big acc")], {}),
    (40.06, ("col", "#6C4CF2"), "none", [("COMMENT", "big")], {"flash": 1, "whip": 1}),
    (40.60, ("col", "#FFFFFF"), "shake", [("“3D”", "giga ink")], {"flash": 1}),
    (42.10, ("img", G(1), "50% 30%"), "pin", [("✓ BUILD GUIDE", "big")], {"whip": 1}),
    (42.76, ("img", I + "OptionB_Exterior_01_Front-Corner.png", "55% 50%"), "left", [("✓ WEBINAR", "big"), ("REGISTRATION", "big")], {}),
    (44.20, ("end",), "none", [], {"flash": 1}),
]

els, js, cuts = [], [], []
z = [10]


def nz():
    z[0] += 1
    return z[0]


for k, (t0v, bg, motion, text, ex) in enumerate(SHOTS):
    t0 = v(t0v) if k else 0.0
    t1 = v(SHOTS[k + 1][0]) if k + 1 < len(SHOTS) else FILM
    d = round(t1 - t0, 3)
    sid = f"s{k:02d}"
    cuts.append({"t": t0, "whip": bool(ex.get("whip")), "flash": bool(ex.get("flash")), "shake": motion == "shake", "slam": bool(text)})
    kind = bg[0]
    inner = ""
    if kind == "img":
        inner = f'<div class="bgw" id="{sid}-w"><img src="{bg[1]}" alt="" style="object-position:{bg[2]}"></div>'
    elif kind == "col":
        inner = f'<div class="bgw" id="{sid}-w" style="background:{bg[1]}"></div>'
    elif kind == "pages":
        imgs = "".join(f'<img class="pg" id="{sid}-p{i}" src="{G(i)}" alt="">' for i in range(1, 12))
        inner = f'<div class="bgw" id="{sid}-w" style="background:#0B0E33">{imgs}<div class="pgcount" id="{sid}-n">1/11</div></div>'
        step = (d - 0.15) / 11
        for i in range(1, 12):
            js.append(f'tl.fromTo("#{sid}-p{i}",{{opacity:0,scale:1.08,rotation:{(i % 3 - 1) * 3}}},{{opacity:1,scale:1,duration:0.08,ease:"none"}},{round(t0 + (i - 1) * step, 3)});')
            js.append(f'tl.set("#{sid}-n",{{textContent:"{i}/11"}},{round(t0 + (i - 1) * step, 3)});')
    elif kind == "grid":
        cells = "".join(f'<img src="{G(i)}" alt="">' for i in (1, 3, 6, 7, 8, 10, 2, 4, 9))
        inner = f'<div class="bgw grid" id="{sid}-w">{cells}</div>'
    elif kind == "cmts":
        inner = (f'<div class="bgw" id="{sid}-w"><img src="{I}f_0790.jpg" alt="" style="object-position:50% 50%;filter:none;opacity:0.35"></div>'
                 f'<div class="cmt" id="{sid}-c1" style="left:80px;top:560px"><b>@ron••••</b>Can you dm with the details ?</div>'
                 f'<div class="cmt" id="{sid}-c2" style="right:80px;top:730px"><b>@sam••••</b>Send WhatsApp link</div>'
                 f'<div class="cmt" id="{sid}-c3" style="left:120px;top:900px"><b>@akh••••</b>How can i join watsapp</div>')
        for j in range(3):
            js.append(f'tl.fromTo("#{sid}-c{j+1}",{{opacity:0,scale:0.6,y:30}},{{opacity:1,scale:1,y:0,duration:0.22,ease:"back.out(2.2)"}},{round(t0 + 0.05 + j * 0.28, 3)});')
    elif kind == "end":
        inner = ('<div class="bgw" style="background:#0F1442"></div>'
                 f'<div class="endcard" id="{sid}-e"><img src="{I}logo.png" alt="MYST Edge"><div class="endk">MYST EDGE</div>'
                 '<div class="endc">COMMENT <span>“3D”</span></div><div class="endw">TUE · 8 PM · ₹299</div></div>')
        js.append(f'tl.fromTo("#{sid}-e",{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.35,ease:"power4.out"}},{t0});')
    if kind == "vid":
        # timed video in its own untimed wrapper; text host is timed separately
        els.append(f'<div class="vw" id="{sid}-vw" style="z-index:{nz()}" data-layout-allow-overflow><video id="{sid}-v" class="clip" data-start="{t0}" data-duration="{d}" data-media-start="{bg[2]}" data-playback-rate="{bg[3]}" src="{bg[1]}" muted playsinline style="object-position:{bg[4]}"></video></div>')
        tgt = f"#{sid}-vw"
    else:
        tgt = f"#{sid}-w"
    # text
    lines = "".join(f'<span class="ln {c}" id="{sid}-t{j}">{tx}</span>' for j, (tx, c) in enumerate(text))
    scrim = '<div class="scrim"></div>' if kind in ('img','vid','grid','cmts') else ''
    kcls = 'kin topk' if kind == 'cmts' else 'kin'
    tx_html = scrim + (f'<div class="{kcls}" id="{sid}-k">{lines}</div>' if text else "")
    els.append(f'<div id="{sid}" class="clip host" data-start="{t0}" data-duration="{d}" data-track-index="1" style="z-index:{nz()}" data-layout-allow-overflow>{inner if kind != "vid" else ""}{tx_html}</div>')
    # motion on the background
    if motion == "pin":
        js.append(f'tl.fromTo("{tgt}",{{scale:1.0}},{{scale:1.14,duration:{d},ease:"power1.in"}},{t0});')
    elif motion == "pout":
        js.append(f'tl.fromTo("{tgt}",{{scale:1.18}},{{scale:1.02,duration:{d},ease:"power3.out"}},{t0});')
    elif motion == "left":
        js.append(f'tl.fromTo("{tgt}",{{scale:1.12,x:60}},{{scale:1.12,x:-60,duration:{d},ease:"none"}},{t0});')
    elif motion == "right":
        js.append(f'tl.fromTo("{tgt}",{{scale:1.12,x:-60}},{{scale:1.12,x:60,duration:{d},ease:"none"}},{t0});')
    elif motion == "shake":
        js.append(f'tl.fromTo("{tgt}",{{scale:1.12}},{{scale:1.0,duration:0.35,ease:"power4.out"}},{t0});')
        js.append(f'tl.fromTo("#{sid}-k",{{x:-14,y:8}},{{x:0,y:0,duration:0.3,ease:"elastic.out(1,0.3)"}},{t0});')
    if ex.get("whip"):
        js.append(f'tl.fromTo("{tgt}",{{xPercent:18}},{{xPercent:0,duration:0.16,ease:"power3.out"}},{t0});')
    # text slam
    for j in range(len(text)):
        js.append(f'tl.fromTo("#{sid}-t{j}",{{opacity:0,scale:1.7,y:-10}},{{opacity:1,scale:1,y:0,duration:0.16,ease:"power4.out"}},{round(t0 + j * 0.09, 3)});')
    if ex.get("flash"):
        els.append(f'<div id="{sid}-f" class="clip host flash" data-start="{t0}" data-duration="0.12" data-track-index="5" style="z-index:900"><div class="fl" id="{sid}-fl"></div></div>')
        js.append(f'tl.fromTo("#{sid}-fl",{{opacity:0.9}},{{opacity:0,duration:0.11,ease:"power2.out"}},{t0});')

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Webinar Promo Fast Cut · MYST Edge</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0B0E33; }}
  #root {{ position:relative; width:100%; height:100%; overflow:hidden; font-family:"Inter",sans-serif; }}
  .host {{ position:absolute; inset:0; overflow:hidden; }}
  .bgw, .vw {{ position:absolute; inset:0; overflow:hidden; transform-origin:50% 50%; }}
  .bgw img, .vw video {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .vw {{ z-index:1; }}
  .grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; padding:10px; background:#0B0E33; }}
  .grid img {{ width:100%; height:100%; object-fit:cover; object-position:50% 20%; border-radius:10px; }}
  .pg {{ position:absolute; left:50%; top:50%; width:820px; margin-left:-410px; margin-top:-580px; border-radius:16px; box-shadow:0 30px 80px rgba(0,0,0,.6); opacity:0; }}
  .pgcount {{ position:absolute; right:110px; top:330px; font-size:44px; font-weight:900; color:#B9A4FF; z-index:5; }}
  .kin {{ position:absolute; inset:0; padding:0 70px 140px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; z-index:50; }}
  .scrim {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,51,.30), rgba(11,14,51,.62) 45%, rgba(11,14,51,.62) 60%, rgba(11,14,51,.25)); z-index:20; }}
  .kin.topk {{ justify-content:flex-start; padding-top:330px; }}
  .ln {{ display:block; color:#fff; font-weight:900; text-transform:uppercase; line-height:1.02; letter-spacing:-0.02em;
         text-shadow:0 6px 30px rgba(0,0,0,.55), 0 2px 6px rgba(0,0,0,.6); }}
  .ln.small {{ font-size:56px; letter-spacing:0.08em; }}
  .ln.big {{ font-size:112px; }}
  .ln.mega {{ font-size:190px; }}
  .ln.giga {{ font-size:300px; letter-spacing:-0.05em; }}
  .ln.acc {{ color:#fff; background:#6C4CF2; display:inline-block; padding:0 26px 8px; border-radius:18px; text-shadow:none; margin:8px 0; }}
  .ln.red {{ color:#FF4D5E; }}
  .ln.ink {{ color:#0F1442; text-shadow:none; }}
  .cmt {{ position:absolute; padding:16px 26px 18px; border-radius:26px; font-size:40px; font-weight:700; color:#1D1D1F;
          background:rgba(255,255,255,.95); box-shadow:0 20px 50px rgba(0,0,0,.45); max-width:820px; z-index:40; }}
  .cmt b {{ display:block; font-size:30px; color:#6B6E8E; font-weight:700; }}
  .flash .fl {{ position:absolute; inset:0; background:#fff; }}
  .endcard {{ position:absolute; left:60px; right:60px; top:430px; text-align:center; z-index:50; }}
  .endcard img {{ width:520px; display:block; margin:0 auto; }}
  .endk {{ font-size:40px; font-weight:800; letter-spacing:0.2em; color:#B9A4FF; margin-top:6px; }}
  .endc {{ margin-top:90px; font-size:96px; font-weight:900; color:#fff; }}
  .endc span {{ display:inline-block; background:#6C4CF2; padding:0 28px 10px; border-radius:22px; }}
  .endw {{ margin-top:50px; display:inline-block; padding:18px 40px; border-radius:999px; background:#fff; color:#0F1442; font-size:52px; font-weight:900; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{FILM}" data-width="1080" data-height="1920" data-fps="30" data-motion-blur="on">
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
json.dump(cuts, open("data/cuts.json", "w"), indent=1)
print(len(SHOTS), "shots;", "avg", round(FILM / len(SHOTS), 2), "s per shot")
