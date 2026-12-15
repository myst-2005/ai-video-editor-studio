"""Build the v3 minimal Apple-style Spark reel as a HyperFrames project per language.
usage: python -X utf8 -I tools/build3.py ml|en|hi      -> apple/<lang>/ (index.html + compositions/ + assets/)
Every beat is timed from that language's own voice lines (vo/v3/<lang>/lineNN.mp3) and their Scribe word timings.
"""
import json, pathlib, random, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = sys.argv[1]
OUT = ROOT / "apple" / LANG
VO = ROOT / "vo/v3" / LANG
SND = ROOT / "sound/v3"
FONTS = ROOT / "dl/fonts3"
LINES = json.loads((ROOT / "data/v3_lines.json").read_text(encoding="utf-8"))[LANG]
SHOW = [l.replace("എഡ്ജ്", "edge").replace("एज", "edge").replace("Edge", "edge") for l in LINES]

# ---------------------------------------------------------------- palette / type
INK, GREY, GREY2, LINE, CANVAS = "#1D1D1F", "#6E6E73", "#8E8E93", "#D2D2D7", "#F5F5F7"
MINT, MINT_TXT, PEACH, PEACH_TXT = "#A1E6CD", "#24936F", "#F0B58D", "#B4632E"
CAP_FONT = {"ml": "AnekMal", "hi": "AnekDev", "en": "InterV"}[LANG]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode())


# ---------------------------------------------------------------- timing from the voice
VO_DUR = [dur(VO / f"line{i:02d}.mp3") for i in range(1, 11)]
WORDS = [[w for w in json.loads((VO / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if w["type"] == "word"]
         for i in range(1, 11)]
LEAD = [0.45, 0.35, 0.30, 0.45, 0.60, 0.45, 0.45, 0.35, 0.40, 0.60]
TAIL = [0.45, 0.30, 1.10, 0.90, 0.60, 0.45, 0.50, 0.70, 0.70, 3.00]
LEN = [round(max(3.6, LEAD[i] + VO_DUR[i] + TAIL[i]), 3) for i in range(10)]
START = [round(sum(LEN[:i]), 3) for i in range(10)]
TOTAL = round(sum(LEN), 3)
VO_AT = [round(START[i] + LEAD[i], 3) for i in range(10)]


def word_at(beat, pred, frac=0.5, nth=0, after=False):
    """abs time of the nth word in beat (1-based) matching pred; fallback: frac of the line."""
    hits = [w for w in WORDS[beat - 1] if pred(w["text"].strip().lower())]
    if len(hits) > nth:
        w = hits[nth]
        if after:
            ws = WORDS[beat - 1]; k = ws.index(w)
            return round(VO_AT[beat - 1] + (ws[k + 1]["start"] if k + 1 < len(ws) else w["end"]), 3)
        return round(VO_AT[beat - 1] + w["start"], 3)
    return round(VO_AT[beat - 1] + frac * VO_DUR[beat - 1], 3)


def vo_end(beat):
    return round(VO_AT[beat - 1] + VO_DUR[beat - 1], 3)


A = {}  # anchors, absolute seconds
A["camera"] = word_at(2, lambda t: t.startswith("camera"), 0.05)
A["mic"] = word_at(2, lambda t: t.startswith("mic"), 0.35)
A["boxes"] = word_at(2, lambda t: t.startswith("off"), 0.6, nth=1, after=True)
A["replies"] = round(VO_AT[2] + 0.55 * VO_DUR[2], 3)
A["spark"] = word_at(5, lambda t: t.startswith("spark"), 0.35)
A["student"] = word_at(5, lambda t: t.startswith("student"), 0.5)
A["particip"] = word_at(5, lambda t: t.startswith("particip"), 0.6)
A["and"] = word_at(5, lambda t: t.strip(",.") == "and", 0.7)
A["real"] = word_at(5, lambda t: t.startswith("real"), 0.78)
A["know"] = word_at(5, lambda t: t.startswith("know"), 0.88)
A["pin"] = word_at(6, lambda t: t.startswith("pin"), 0.55)
A["account"] = word_at(7, lambda t: t.startswith("account"), 0.6)
A["fix"] = word_at(9, lambda t: t.endswith("?"), 0.5, after=True)
A["close_spark"] = VO_AT[9]
# keep words in order even when Scribe misses one
for a, b in [("student", "particip"), ("particip", "and"), ("and", "real"), ("real", "know")]:
    if A[b] <= A[a] + 0.15:
        A[b] = round(A[a] + 0.35, 3)

SCENES = [("hook", 1, 1), ("grid", 2, 3), ("doubt", 4, 4), ("turn", 5, 5), ("ask", 6, 6),
          ("answer", 7, 7), ("everyone", 8, 8), ("fix", 9, 9), ("close", 10, 10)]
S0 = {sid: START[a - 1] for sid, a, b in SCENES}
SLEN = {sid: round(START[b - 1] + LEN[b - 1] - START[a - 1], 3) for sid, a, b in SCENES}


def L(sid, t):
    """absolute -> scene-local time"""
    return round(t - S0[sid], 3)


# ---------------------------------------------------------------- shared scene parts
FONT_CSS = """
    @font-face { font-family: "InterV"; src: url("assets/fonts/Inter.ttf") format("truetype"); font-weight: 100 900; }""" + {
    "ml": """
    @font-face { font-family: "AnekMal"; src: url("assets/fonts/AnekMalayalam.ttf") format("truetype"); font-weight: 100 800; }""",
    "hi": """
    @font-face { font-family: "AnekDev"; src: url("assets/fonts/AnekDevanagari.ttf") format("truetype"); font-weight: 100 800; }""",
    "en": ""}[LANG]

BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; overflow: hidden; font-family: "InterV", sans-serif; color: {INK};
             -webkit-font-smoothing: antialiased; }}
    #root .abs {{ position: absolute; }}
    #root .h {{ position: absolute; left: 120px; width: 840px; text-align: center; font-weight: 650;
               letter-spacing: -0.035em; line-height: 1.04; font-size: 112px; }}
    #root .sub {{ position: absolute; left: 120px; width: 840px; text-align: center; font-weight: 450;
                 font-size: 40px; letter-spacing: -0.01em; color: {GREY}; }}
    #root .w {{ display: inline-block; }}"""


def scene(sid, css, body, js):
    return f"""<template>
  <style>{FONT_CSS}
{BASE_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def blur_in(sel, t, d=0.9, y=28, blur=10, ease="expo.out", extra=""):
    return (f'    tl.fromTo("{sel}", {{ opacity: 0, y: {y}, filter: "blur({blur}px)" }}, '
            f'{{ opacity: 1, y: 0, filter: "blur(0px)", duration: {d}, ease: "{ease}"{extra} }}, {t});\n')


def blur_out(sel, t, d=0.28):
    return (f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(8px)", duration: {d}, ease: "power2.in" }}, {t});\n')


def words(text, cls="w"):
    return " ".join(f'<span class="{cls}">{w}</span>' for w in text.split(" "))


# laptop with a 32-tile call grid
random.seed(7)
ORDER = list(range(32)); random.shuffle(ORDER)
NAMES = ["Aisha", "Rahul", "Fathima", "Arjun", "Sneha", "Nikhil", "Diya", "Kiran", "Meera", "Adil", "Anu", "Vivek",
         "Riya", "Sanju", "Nihal", "Gopika", "Akash", "Hiba", "Rohan", "Lakshmi", "Farhan", "Devika", "Joel", "Nandana",
         "Irfan", "Sruthi", "Amal", "Neha", "Basil", "Anjali", "Varun", "Zara"]
MIC_OFF = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#FF6961" stroke-width="2.2" '
           'stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 11 5.7"/>'
           '<path d="M12 18v3"/><path d="M3 3l18 18"/></svg>')
CHECK = ('<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="#1D1D1F" stroke-width="2.6" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')

LAP_CSS = f"""
    #root .lap {{ left: 110px; top: 440px; width: 860px; height: 600px; }}
    #root .scr {{ position: absolute; left: 0; top: 0; width: 860px; height: 560px; border-radius: 30px;
                 background: #FFFFFF; border: 10px solid {INK}; overflow: hidden; }}
    #root .base {{ position: absolute; left: -50px; top: 556px; width: 960px; height: 24px; border-radius: 4px 4px 22px 22px;
                  background: linear-gradient(#E3E3E8, #C7C7CC); }}
    #root .notch {{ position: absolute; left: 380px; top: 556px; width: 100px; height: 8px; border-radius: 0 0 8px 8px; background: #B8B8BD; }}
    #root .t {{ position: absolute; width: 90px; height: 116px; border-radius: 14px; background: #ECECF0; overflow: hidden; }}
    #root .t .av {{ position: absolute; left: 23px; top: 22px; width: 44px; height: 44px; border-radius: 50%; background: #C9C9CF; }}
    #root .t .nm {{ position: absolute; left: 0; bottom: 9px; width: 90px; text-align: center; font-size: 14px; color: {GREY}; font-weight: 500; }}
    #root .t .dk {{ position: absolute; inset: 0; background: #2C2C2E; opacity: 0; }}
    #root .t .dk .nm {{ color: #8E8E93; }}
    #root .t .mo {{ position: absolute; left: 34px; top: 34px; opacity: 0; }}
    #root .t .on {{ position: absolute; inset: 0; background: {MINT}; opacity: 0; }}
    #root .t .on svg {{ position: absolute; left: 25px; top: 30px; }}"""


def laptop(lid, dark=False, mint=False):
    tiles = []
    for k in range(32):
        r, c = divmod(k, 8)
        x, y = 15 + c * 100, 13 + r * 126
        dk_op = ' style="opacity:1"' if dark else ""
        tiles.append(
            f'<div class="t" style="left:{x}px;top:{y}px"><div class="av"></div><div class="nm">{NAMES[k]}</div>'
            f'<div class="dk {lid}-dk"{dk_op}><div class="nm">{NAMES[k]}</div></div>'
            f'<div class="mo {lid}-mo"{dk_op}>{MIC_OFF}</div>'
            + (f'<div class="on {lid}-on">{CHECK}</div>' if mint else "") + "</div>")
    return (f'    <div class="lap abs" id="{lid}" data-layout-ignore><div class="scr">' + "".join(tiles) +
            '</div><div class="base"></div><div class="notch"></div></div>\n')


STAGGER = "(i) => ORD[i] * {each}"
ORD_JS = f"    const ORD = {ORDER};\n"

# ---------------------------------------------------------------- scenes
S = {}

# 1 hook — the line is already on screen at frame 0 (thumbnail)
sid = "hook"
S[sid] = scene(sid, """
    #root #k-pre { top: 600px; }
    #root #k-h { top: 670px; font-size: 124px; }""",
               f'    <div class="sub" id="k-pre">Your online class.</div>\n'
               f'    <div class="h" id="k-h"><span class="w">Are</span> <span class="w">they</span> <span class="w">even</span><br>'
               f'<span class="w" id="k-listen">listening?</span></div>\n',
               f'    tl.fromTo("#k-listen", {{ color: "{INK}" }}, {{ color: "{INK}", duration: 0.01 }}, 0);\n'
               + f'    tl.to("#k-listen", {{ color: "{GREY2}", duration: 0.6, ease: "power2.inOut" }}, {L(sid, VO_AT[0] + 0.7 * VO_DUR[0])});\n'
               + blur_out("#k-pre, #k-h", SLEN[sid] - 0.3))

# 2+3 grid — cameras go dark, mics go off, then nobody answers
sid = "grid"
t3 = L(sid, START[2])
S[sid] = scene(sid, LAP_CSS + f"""
    #root #g-stat {{ top: 1040px; color: {INK}; font-weight: 600; font-size: 46px; }}
    #root #g-stat b {{ color: {GREY}; font-weight: 600; }}
    #root #g-any {{ top: 296px; }}
    #root #g-rep {{ left: 390px; top: 1036px; width: 300px; height: 64px; border-radius: 32px; background: #FFFFFF;
                   box-shadow: 0 10px 30px rgba(0,0,0,0.08); font-size: 30px; font-weight: 500; color: {GREY};
                   text-align: center; line-height: 64px; }}""",
               laptop("g")
               + '    <div class="sub" id="g-stat">32 students. <b>0 faces.</b></div>\n'
               + '    <div class="h" id="g-any">Anyone?</div>\n'
               + '    <div class="abs" id="g-rep">0 replies</div>\n',
               ORD_JS
               + blur_in("#g", 0, d=1.0, y=40, blur=12)
               + f'    tl.to(".g-dk", {{ opacity: 1, duration: 0.32, ease: "power2.out", stagger: {STAGGER.format(each=0.03)} }}, {L(sid, A["camera"])});\n'
               + f'    tl.fromTo(".g-mo", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power3.out", stagger: {STAGGER.format(each=0.018)} }}, {L(sid, A["mic"])});\n'
               + blur_in("#g-stat", L(sid, A["boxes"]), d=0.7, y=0, blur=8)
               + blur_out("#g-stat", t3 - 0.05, 0.25)
               + blur_in("#g-any", L(sid, VO_AT[2]), d=0.8, y=0, blur=8)
               + blur_in("#g-rep", L(sid, A["replies"]), d=0.7, y=16, blur=6)
               + blur_out("#g, #g-any, #g-rep", SLEN[sid] - 0.32, 0.3))

# 4 doubt
sid = "doubt"
S[sid] = scene(sid, f"""
    #root #d-h {{ top: 640px; font-size: 136px; }}
    #root #d-h .g {{ color: {GREY2}; }}""",
               f'    <div class="h" id="d-h" data-hold><span class="w">Here.</span><br><span class="w g">But</span> <span class="w g">not</span> <span class="w g">here.</span></div>\n',
               f'    tl.fromTo("#d-h .w", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out", stagger: 0.12 }}, {L(sid, VO_AT[3]) + 0.1});\n'
               + blur_out("#d-h", SLEN[sid] - 0.35, 0.3))

# 5 turn — black, edge introduces Spark, the name builds word by word
sid = "turn"
acr = [("S", "tudent", "student"), ("P", "articipation", "particip"), ("A", "nd", "and"), ("R", "eal-time", "real"), ("K", "nowledge", "know")]
acr_html = ""
for k, (cap, rest, key) in enumerate(acr):
    acr_html += f'<span class="w aw" id="t-a{k}"><b>{cap}</b><span class="rest">{rest}</span></span>' + ("<br>" if k == 1 else " ")
S[sid] = scene(sid, f"""
    #root #t-pre {{ top: 560px; color: #86868B; font-size: 42px; }}
    #root #t-pre b {{ color: #F5F5F7; font-weight: 600; }}
    #root #t-word {{ top: 630px; font-size: 250px; color: #FFFFFF; letter-spacing: -0.05em; }}
    #root #t-word .l {{ display: inline-block; }}
    #root #t-acr {{ position: absolute; left: 120px; top: 935px; width: 840px; text-align: center; font-size: 56px;
                   font-weight: 500; line-height: 1.3; letter-spacing: -0.02em; color: #6E6E73; }}
    #root #t-acr b {{ color: #FFFFFF; font-weight: 700; }}""",
               '    <div class="sub" id="t-pre"><b>edge</b> introduces</div>\n'
               + '    <div class="h" id="t-word">' + "".join(f'<span class="l">{c}</span>' for c in "Spark") + '</div>\n'
               + f'    <div id="t-acr">{acr_html}</div>\n',
               blur_in("#t-pre", L(sid, VO_AT[4]), d=0.8, y=0, blur=8)
               + f'    tl.fromTo("#t-word .l", {{ opacity: 0.0, filter: "blur(14px)", scale: 1.06 }}, {{ opacity: 1, filter: "blur(0px)", scale: 1, duration: 0.55, ease: "expo.out", stagger: 0.07 }}, {L(sid, A["spark"]) - 0.05});\n'
               + "".join(f'    tl.fromTo("#t-a{k}", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out" }}, {L(sid, A[key]) - 0.03});\n'
                         for k, (_, _, key) in enumerate(acr))
               + f'    tl.to("#t-a1 .rest, #t-a1 b", {{ color: "{MINT}", duration: 0.6, ease: "power2.inOut" }}, {L(sid, vo_end(5)) - 0.1});\n'
               + blur_out("#t-pre, #t-word, #t-acr", SLEN[sid] - 0.32, 0.3))

# 6 ask — the question and PIN on the teacher's screen
sid = "ask"
pin = "482 913"
S[sid] = scene(sid, LAP_CSS + f"""
    #root #a-h {{ top: 296px; }}
    #root .scr .q-k {{ position: absolute; left: 0; top: 52px; width: 840px; text-align: center; font-size: 28px; color: {GREY};
                      font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase; }}
    #root .scr .q-t {{ position: absolute; left: 70px; top: 96px; width: 700px; text-align: center; font-size: 46px; font-weight: 650;
                      letter-spacing: -0.02em; line-height: 1.15; }}
    #root .scr .q-pl {{ position: absolute; left: 0; top: 264px; width: 840px; text-align: center; font-size: 28px; color: {GREY};
                       font-weight: 500; letter-spacing: 0.08em; }}
    #root .scr .q-pin {{ position: absolute; left: 0; top: 306px; width: 840px; text-align: center; font-size: 112px; font-weight: 650;
                        letter-spacing: 0.04em; font-variant-numeric: tabular-nums; }}
    #root .scr .q-pin .d {{ display: inline-block; }}
    #root .scr .q-url {{ position: absolute; left: 0; top: 458px; width: 840px; text-align: center; font-size: 28px; color: {GREY2}; }}""",
               '    <div class="h" id="a-h">Ask.</div>\n'
               + '    <div class="lap abs" id="a-lap"><div class="scr">'
               + '<div class="q-k" id="a-k">Live quiz · Question 1</div>'
               + '<div class="q-t" id="a-q">Which part of a plant absorbs light?</div>'
               + '<div class="q-pl" id="a-pl">PIN</div>'
               + '<div class="q-pin">' + "".join(f'<span class="d a-d">{c if c != " " else "&nbsp;"}</span>' for c in pin) + '</div>'
               + '<div class="q-url" id="a-url">spark.myst.international</div>'
               + '</div><div class="base"></div><div class="notch"></div></div>\n',
               blur_in("#a-h", 0.15, d=0.8, y=0, blur=10)
               + blur_in("#a-lap", 0.05, d=1.0, y=40, blur=12)
               + blur_in("#a-k, #a-q", 0.55, d=0.8, y=14, blur=6)
               + blur_in("#a-pl", L(sid, A["pin"]) - 0.15, d=0.5, y=0, blur=4)
               + f'    tl.fromTo(".a-d", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.07 }}, {L(sid, A["pin"])});\n'
               + blur_in("#a-url", 0.9, d=0.6, y=0, blur=4)
               + blur_out("#a-h, #a-lap", SLEN[sid] - 0.3, 0.28))

# 7 answer — the student's phone
sid = "answer"
tap_t = round(VO_AT[6] + 0.42 * VO_DUR[6], 3)
S[sid] = scene(sid, f"""
    #root #n-h {{ top: 280px; }}
    #root #n-sub {{ top: 400px; }}
    #root #n-ph {{ left: 355px; top: 465px; width: 370px; height: 630px; border-radius: 66px; border: 12px solid {INK};
                  background: #FFFFFF; overflow: hidden; }}
    #root #n-ph .isl {{ position: absolute; left: 118px; top: 16px; width: 110px; height: 32px; border-radius: 16px; background: {INK}; }}
    #root #n-ph .lab {{ position: absolute; left: 0; top: 76px; width: 346px; text-align: center; font-size: 28px; color: {GREY};
                       font-weight: 500; letter-spacing: 0.08em; }}
    #root #n-ph .fld {{ position: absolute; left: 33px; top: 118px; width: 280px; height: 84px; border-radius: 22px; background: #F2F2F7;
                       text-align: center; line-height: 84px; font-size: 44px; font-weight: 650; letter-spacing: 0.05em; }}
    #root #n-ph .fld .d {{ display: inline-block; }}
    #root #n-ph .qq {{ position: absolute; left: 30px; top: 232px; width: 286px; text-align: center; font-size: 28px; font-weight: 600;
                      line-height: 1.2; letter-spacing: -0.01em; }}
    #root #n-ph .bt {{ position: absolute; left: 33px; width: 280px; height: 80px; border-radius: 24px; border: 2px solid {LINE};
                      background: #FFFFFF; font-size: 32px; font-weight: 600; line-height: 76px; padding-left: 28px; }}
    #root #n-ph .bt i {{ font-style: normal; color: {GREY}; margin-right: 18px; }}
    #root #n-ph .bt .fill {{ position: absolute; inset: -2px; border-radius: 24px; background: {MINT}; opacity: 0; }}
    #root #n-ph .bt .tx {{ position: relative; }}""",
               '    <div class="h" id="n-h">Answer.</div>\n'
               + '    <div class="sub" id="n-sub">No account needed.</div>\n'
               + '    <div class="abs" id="n-ph"><div class="isl"></div><div class="lab" id="n-lab">ENTER PIN</div>'
               + '<div class="fld">' + "".join(f'<span class="d n-d">{c if c != " " else "&nbsp;"}</span>' for c in pin) + '</div>'
               + '<div class="qq" id="n-q">Which part of a plant absorbs light?</div>'
               + "".join(f'<div class="bt n-bt" id="n-b{k}" style="top:{316 + k * 94}px"><div class="fill"></div><span class="tx"><i>{l}</i>{w}</span></div>'
                         for k, (l, w) in enumerate([("A", "Leaf"), ("B", "Root"), ("C", "Stem")]))
               + '</div>\n',
               blur_in("#n-h", 0.1, d=0.8, y=0, blur=10)
               + blur_in("#n-ph", 0.0, d=1.0, y=60, blur=12)
               + blur_in("#n-lab", 0.35, d=0.5, y=0, blur=4)
               + f'    tl.fromTo(".n-d", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "expo.out", stagger: 0.075 }}, {L(sid, VO_AT[6]) + 0.05});\n'
               + blur_in("#n-q", L(sid, VO_AT[6]) + 0.6, d=0.6, y=10, blur=4)
               + f'    tl.fromTo(".n-bt", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "expo.out", stagger: 0.07 }}, {L(sid, VO_AT[6]) + 0.75});\n'
               + f'    tl.to("#n-b0", {{ scale: 0.96, duration: 0.09, ease: "power2.out" }}, {L(sid, tap_t)});\n'
               + f'    tl.to("#n-b0", {{ scale: 1, duration: 0.35, ease: "power3.out" }}, {L(sid, tap_t) + 0.09});\n'
               + f'    tl.to("#n-b0 .fill", {{ opacity: 1, duration: 0.25, ease: "power2.out" }}, {L(sid, tap_t) + 0.03});\n'
               + f'    tl.to("#n-b1, #n-b2", {{ opacity: 0.4, duration: 0.4, ease: "power2.inOut" }}, {L(sid, tap_t) + 0.1});\n'
               + blur_in("#n-sub", L(sid, A["account"]) - 0.05, d=0.7, y=0, blur=6)
               + blur_out("#n-h, #n-sub, #n-ph", SLEN[sid] - 0.3, 0.28))

# 8 everyone — the dark grid from beat 2 lights up
sid = "everyone"
wave_t = round(L(sid, VO_AT[7]) + 0.1, 3)
wave_each = 0.05
wave_end = round(wave_t + 31 * wave_each + 0.3, 3)
S[sid] = scene(sid, LAP_CSS + f"""
    #root #e-h {{ top: 296px; }}
    #root #e-c {{ top: 1040px; color: {INK}; font-weight: 600; font-size: 46px; font-variant-numeric: tabular-nums; }}
    #root #e-c b {{ color: {GREY}; font-weight: 600; }}""",
               '    <div class="h" id="e-h">Everyone\'s in.</div>\n'
               + laptop("e", dark=True, mint=True)
               + '    <div class="sub" id="e-c"><span id="e-n">0</span> of 32 <b>answered</b></div>\n',
               ORD_JS
               + blur_in("#e", 0, d=0.9, y=40, blur=12)
               + blur_in("#e-c", 0.3, d=0.6, y=0, blur=6)
               + f'    tl.fromTo(".e-on", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.28, ease: "power2.out", stagger: {STAGGER.format(each=wave_each)} }}, {wave_t});\n'
               + f'    tl.to(".e-mo", {{ opacity: 0, duration: 0.2, stagger: {STAGGER.format(each=wave_each)} }}, {wave_t});\n'
               + f'    const cnt = {{ v: 0 }};\n'
               + f'    tl.fromTo(cnt, {{ v: 0 }}, {{ v: 32, duration: {round(wave_end - wave_t - 0.2, 3)}, ease: "none", '
                 f'onUpdate: () => {{ document.querySelector("#e-n").textContent = Math.round(cnt.v); }} }}, {wave_t + 0.1});\n'
               + blur_in("#e-h", wave_end - 0.2, d=0.8, y=0, blur=10)
               + blur_out("#e, #e-h, #e-c", SLEN[sid] - 0.3, 0.28))

# 9 fix — results, the common mistake glows peach
sid = "fix"
rows = [("A", "Leaf", 19), ("B", "Root", 11), ("C", "Stem", 2)]
row_html = "".join(
    f'<div class="row" id="f-r{k}" style="top:{130 + k * 108}px"><div class="lb"><i>{l}</i>{w}</div>'
    f'<div class="tr"><div class="fl" id="f-f{k}" style="width:{round(470 * n / 32)}px;background:{MINT if k == 0 else LINE}"></div></div>'
    f'<div class="ct">{n}</div></div>' for k, (l, w, n) in enumerate(rows))
S[sid] = scene(sid, f"""
    #root #f-see {{ top: 296px; }}
    #root #f-h {{ top: 296px; font-size: 100px; }}
    #root #f-card {{ left: 120px; top: 520px; width: 840px; height: 520px; border-radius: 40px; background: #FFFFFF;
                    box-shadow: 0 24px 70px rgba(0,0,0,0.08), 0 0 0 1px rgba(0,0,0,0.04); }}
    #root #f-card .ti {{ position: absolute; left: 60px; top: 56px; font-size: 34px; font-weight: 650; letter-spacing: -0.02em; }}
    #root #f-card .row {{ position: absolute; left: 56px; width: 728px; height: 80px; }}
    #root #f-card .lb {{ position: absolute; left: 0; top: 0; width: 160px; font-size: 32px; font-weight: 600; line-height: 80px; }}
    #root #f-card .lb i {{ font-style: normal; color: {GREY}; margin-right: 14px; }}
    #root #f-card .tr {{ position: absolute; left: 160px; top: 14px; width: 470px; height: 52px; border-radius: 26px; background: #F2F2F7; overflow: hidden; }}
    #root #f-card .fl {{ position: absolute; left: 0; top: 0; height: 52px; border-radius: 26px; transform-origin: 0 50%; }}
    #root #f-card .ct {{ position: absolute; right: 0; top: 0; width: 70px; text-align: right; font-size: 34px; font-weight: 650;
                        line-height: 80px; font-variant-numeric: tabular-nums; }}
    #root #f-card .tot {{ position: absolute; left: 56px; bottom: 40px; font-size: 28px; color: {GREY}; font-weight: 500; }}
    #root #f-tag {{ top: 1054px; color: {PEACH_TXT}; font-weight: 600; font-size: 40px; }}""",
               '    <div class="h" id="f-see">See.</div>\n'
               + '    <div class="h" id="f-h">Fix it while<br>it\'s fresh.</div>\n'
               + f'    <div class="abs" id="f-card"><div class="ti">Which part of a plant absorbs light?</div>{row_html}'
               + '<div class="tot">32 of 32 answered</div></div>\n'
               + '    <div class="sub" id="f-tag">11 students · same mistake</div>\n',
               blur_in("#f-see", 0.1, d=0.8, y=0, blur=10)
               + blur_in("#f-card", 0.0, d=1.0, y=50, blur=12)
               + f'    tl.fromTo("#f-card .fl", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.0, ease: "expo.out", stagger: 0.12 }}, 0.45);\n'
               + blur_out("#f-see", L(sid, A["fix"]) - 0.4, 0.25)
               + f'    tl.to("#f-f1", {{ backgroundColor: "{PEACH}", duration: 0.5, ease: "power2.inOut" }}, {L(sid, A["fix"]) - 0.6});\n'
               + f'    tl.to("#f-r0, #f-r2", {{ opacity: 0.35, duration: 0.5, ease: "power2.inOut" }}, {L(sid, A["fix"]) - 0.6});\n'
               + blur_in("#f-tag", L(sid, A["fix"]) - 0.45, d=0.6, y=0, blur=6)
               + f'    tl.fromTo("#f-h", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "power2.out" }}, {L(sid, A["fix"]) - 0.1});\n'
               + blur_out("#f-h, #f-card, #f-tag", SLEN[sid] - 0.3, 0.28))

# 10 close
sid = "close"
mark_t = round(L(sid, VO_AT[9]) + 1.25, 3)
S[sid] = scene(sid, f"""
    #root #c-h {{ top: 300px; font-size: 116px; }}
    #root #c-h .m {{ color: {MINT_TXT}; }}
    #root #c-word {{ top: 640px; font-size: 168px; letter-spacing: -0.05em; }}
    #root #c-by {{ top: 830px; font-size: 40px; }}
    #root #c-by b {{ color: {INK}; font-weight: 600; }}
    #root .pill {{ position: absolute; top: 930px; height: 92px; border-radius: 46px; font-size: 34px; font-weight: 600;
                  line-height: 92px; text-align: center; }}
    #root #c-host {{ left: 186px; width: 340px; background: {INK}; color: #FFFFFF; }}
    #root #c-join {{ left: 554px; width: 340px; border: 2px solid {LINE}; line-height: 88px; }}
    #root #c-url {{ top: 1062px; font-size: 36px; }}""",
               '    <div class="h" id="c-h"><span class="w">Every</span> <span class="w">student.</span><br><span class="w m">Engaged.</span></div>\n'
               + '    <div class="h" id="c-word">Spark</div>\n'
               + '    <div class="sub" id="c-by">by <b>edge</b></div>\n'
               + '    <div class="pill" id="c-host">Host a quiz</div>\n'
               + '    <div class="pill" id="c-join">Join with a PIN</div>\n'
               + '    <div class="sub" id="c-url">spark.myst.international</div>\n',
               f'    tl.fromTo("#c-h .w", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.4, ease: "power2.out", stagger: 0.14 }}, 0.15);\n'
               + blur_in("#c-word", mark_t, d=1.0, y=0, blur=16, extra=', scale: 1')
               + blur_in("#c-by", mark_t + 0.35, d=0.7, y=0, blur=6)
               + f'    tl.fromTo("#c-host, #c-join", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.7, ease: "expo.out", stagger: 0.09 }}, {mark_t + 0.6});\n'
               + blur_in("#c-url", mark_t + 0.9, d=0.7, y=0, blur=6))

# captions — one line per beat in the voice's language
cap_items, cap_js = [], ""
for i in range(10):
    a, b = VO_AT[i] - 0.08, min(vo_end(i + 1) + 0.35, START[i] + LEN[i] - 0.05)
    col = "#8E8E93" if i == 4 else GREY
    cap_items.append(f'    <div class="cap" id="cap{i + 1}" style="color:{col}">{SHOW[i]}</div>\n')
    cap_js += (f'    tl.fromTo("#cap{i + 1}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, ease: "power1.out" }}, {round(a, 3)});\n'
               f'    tl.to("#cap{i + 1}", {{ opacity: 0, duration: 0.18, ease: "power1.in" }}, {round(b - 0.18, 3)});\n')
S["captions"] = scene("captions", f"""
    #root .cap {{ position: absolute; left: 130px; bottom: 705px; width: 820px; text-align: center; font-family: "{CAP_FONT}", sans-serif;
                 font-size: {38 if LANG == 'en' else 40}px; font-weight: 500; line-height: 1.35; opacity: 0; }}""",
                      "".join(cap_items), cap_js)

# ---------------------------------------------------------------- sound design (abs time, file, volume)
SFX = []
SFX += [(A["camera"] + 0.02, "off", 0.9), (A["camera"] + 0.42, "off", 0.7), (A["camera"] + 0.8, "off", 0.55)]
SFX += [(A["mic"] + 0.02, "tick", 1.2), (A["mic"] + 0.3, "tick", 0.9)]
SFX += [(A["boxes"] + 0.02, "tick", 1.1)]
SFX += [(A["replies"] + 0.03, "tick", 0.9)]
SFX += [(START[3] + 0.0, "swish", 0.35)]
SFX += [(START[4] - 0.05, "thump", 0.7), (A["spark"] - 0.15, "shimmer", 0.45)]
SFX += [(A["particip"] + 0.02, "tick", 0.8), (vo_end(5) - 0.08, "tick", 0.9)]
SFX += [(START[5] - 0.1, "swish", 0.4), (A["pin"] + 0.02, "type", 0.9), (A["pin"] + 0.3, "type", 0.7)]
SFX += [(START[6] - 0.05, "swish", 0.3), (VO_AT[6] + 0.07, "type", 0.8), (tap_t + 0.02, "tap", 1.2)]
SFX += [(START[7] - 0.05, "swish", 0.35)]
SFX += [(S0["everyone"] + wave_t + k * 0.42, "tick", 1.0 - 0.1 * (k % 2)) for k in range(4)]
SFX += [(S0["everyone"] + wave_end - 0.25, "chime", 0.5)]
SFX += [(START[8] - 0.05, "swish", 0.3), (START[8] + 0.5, "tick", 0.8), (A["fix"] - 0.6, "tap", 0.9)]
SFX += [(START[9] - 0.05, "swish", 0.35), (S0["close"] + mark_t + 0.03, "chime", 0.55)]
SFX = sorted((round(t, 3), f, v) for t, f, v in SFX)
SFX_DUR = {n: dur(SND / f"{n}.mp3") for n in {f for _, f, _ in SFX}}

# music: its natural ending (file ~49 s) lands on the end of the reel
MUSIC_END_IN_FILE = 49.5
m_start = round(TOTAL - MUSIC_END_IN_FILE, 3)
m_media = 0.0
if m_start < 0:
    m_media, m_start = -m_start, 0.0

# ---------------------------------------------------------------- root
bg_js = (f'    tl.fromTo("#bg", {{ backgroundColor: "{CANVAS}" }}, {{ backgroundColor: "{CANVAS}", duration: 0.01 }}, 0);\n'
         f'    tl.to("#bg", {{ backgroundColor: "#000000", duration: 0.45, ease: "power2.inOut" }}, {round(START[4] - 0.3, 3)});\n'
         f'    tl.to("#bg", {{ backgroundColor: "#FFFFFF", duration: 0.5, ease: "power2.inOut" }}, {round(START[5] - 0.3, 3)});\n')
hosts = "".join(
    f'    <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
    f'data-start="{S0[sid]}" data-duration="{SLEN[sid]}" data-track-index="1" data-track-kind="graphics" '
    f'data-width="1080" data-height="1920"></div>\n' for sid, _, _ in SCENES)
hosts += (f'    <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" '
          f'data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" '
          f'data-width="1080" data-height="1920"></div>\n')
audio = "".join(f'    <audio id="vo{i + 1}" class="clip" src="assets/audio/vo{i + 1:02d}.mp3" data-start="{VO_AT[i]}" '
                f'data-duration="{round(VO_DUR[i], 3)}" data-track-index="10" data-volume="1"></audio>\n' for i in range(10))
audio += (f'    <audio id="music" class="clip" src="assets/audio/music.mp3" data-start="{m_start}" data-media-start="{m_media}" '
          f'data-duration="{round(min(54.0 - m_media, TOTAL - m_start), 3)}" data-track-index="11" data-volume="0.16" data-fade-out="1.2"></audio>\n')
audio += "".join(f'    <audio id="sfx{k + 1}-{f}" class="clip" src="assets/audio/{f}.mp3" data-start="{max(0, t)}" '
                 f'data-duration="{SFX_DUR[f]}" data-track-index="{12 + k % 2}" data-volume="{v}"></audio>\n'
                 for k, (t, f, v) in enumerate(SFX))
title = {"ml": "Spark by edge — Malayalam", "en": "Spark by edge — English", "hi": "Spark by edge — Hindi"}[LANG]
index = f"""<!DOCTYPE html>
<html lang="{LANG}">
<head>
  <meta charset="UTF-8" />
  <title>{title}</title>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; background: {CANVAS}; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
    #bg {{ position: absolute; inset: 0; background: {CANVAS}; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
    <div id="bg"></div>
{hosts}{audio}  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{bg_js}    window.__timelines["main"] = tl;
  </script>
</body>
</html>
"""

# ---------------------------------------------------------------- write project
(OUT / "compositions").mkdir(parents=True, exist_ok=True)
(OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
(OUT / "assets/audio").mkdir(parents=True, exist_ok=True)
for f in ["Inter.ttf"] + {"ml": ["AnekMalayalam.ttf"], "hi": ["AnekDevanagari.ttf"], "en": []}[LANG]:
    shutil.copy(FONTS / f, OUT / "assets/fonts" / f)
for i in range(10):
    shutil.copy(VO / f"line{i + 1:02d}.mp3", OUT / f"assets/audio/vo{i + 1:02d}.mp3")
for n in ["music", *SFX_DUR]:
    shutil.copy(SND / f"{n}.mp3", OUT / f"assets/audio/{n}.mp3")
for sid, html in S.items():
    (OUT / "compositions" / f"{sid}.html").write_text(html, encoding="utf-8")
(OUT / "index.html").write_text(index, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": title, "entry": "index.html", "width": 1080, "height": 1920,
                                                  "fps": 30, "duration": TOTAL}, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "timing.json").write_text(json.dumps({"total": TOTAL, "beat_start": START, "beat_len": LEN, "vo_at": VO_AT,
                                             "anchors": A, "music_start": m_start, "music_media_start": m_media},
                                            ensure_ascii=False, indent=1), encoding="utf-8")
print(LANG, "total", TOTAL, "beats", START)
print("anchors", A)
