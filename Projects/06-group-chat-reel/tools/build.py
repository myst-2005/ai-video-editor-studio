# Builds index.html for "My Businesses Have a Group Chat" (MYST International, 45.5 s, 1080x1920).
# Every time below comes from the voiceover word timings (data/take_a_eng.json, +2.2 s after the quiet beat).
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import REGIONS, ICONS as RICONS, COL
REG = sys.argv[1] if len(sys.argv) > 1 else "master"
RG = REGIONS[REG]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = 45.5
GAP_AT, GAP = 22.40, 2.2

# ---------- word timings ----------
d = json.load(open(os.path.join(ROOT, "data", "take_a_eng.json"), encoding="utf-8"))
WORDS = [w for s in d["segments"] for w in s["words"] if w["text"].strip()]
LINE_T0, LINE_T1 = 10.70, 16.90   # the "needs you" line in the master take
if RG["vo"]:
    rd = json.load(open(os.path.join(ROOT, "data", "region_a_eng.json"), encoding="utf-8"))
    rw = [w for s_ in rd["segments"] for w in s_["words"] if w["text"].strip() and RG["vo"][0] <= w["start_time"] <= RG["vo"][1]]
    off = 10.82 - rw[0]["start_time"]
    rw = [dict(text=w["text"], start_time=round(w["start_time"] + off, 3), end_time=round(w["end_time"] + off, 3)) for w in rw]
    WORDS = sorted([w for w in WORDS if not (LINE_T0 <= w["start_time"] <= LINE_T1)] + rw, key=lambda w: w["start_time"])
# sentences of the "needs you" line
SENT, cur = [], []
for w in WORDS:
    if LINE_T0 <= w["start_time"] <= LINE_T1:
        txt = w["text"].replace("cafe", "caf\u00e9").rstrip(",.")
        if txt.lower() == "the" and cur: SENT.append(cur); cur = []
        if txt.lower() == "the": txt = "The"
        if txt.lower() == "you": txt = "you."
        cur.append((txt, round(w["start_time"], 2)))
SENT.append(cur)
assert len(SENT) == 4, SENT
def wt(i):
    t = WORDS[i]["start_time"]
    return round(t + (GAP if t > GAP_AT else 0), 2)
def we(i):
    t = WORDS[i]["end_time"]
    return round(t + (GAP if t > GAP_AT else 0), 2)
TXT = [w["text"] for w in WORDS]
def find(word, after=0.0):
    for i, w in enumerate(TXT):
        if w.lower().strip('.,?!"“”').startswith(word.lower()) and wt(i) >= after - 0.001:
            return wt(i)
    raise KeyError(word)

# ---------- shots (cut points on the voice) ----------
CUT = dict(
    s5=find("but"), s6=find("nobody"), s7=find("your"), s8=SENT[0][0][1], s9=SENT[1][0][1],
    s10=SENT[2][0][1], s11=SENT[3][0][1], s12=find("one", 17), s13=find("three"), s14=find("and", 19.3),
    s15=round(we(TXT.index('me?"')), 2), s16=24.50, s17=find("reported"), s18=find("mist"), s19=find("24/7"),
    s20=find("sales"), s21=find("one", 34), s22=find("one", 38.5), s23=find("one", 40.5), s24=find("running"))
C = CUT
print("cuts", C)

# ---------- kinetic text groups ----------
# word: (text, time, accent)
def W(word, t, acc=False): return (word, t, acc)
G = []
def grp(gid, t0, t1, lead, main, band="top", fs=100, big=False):
    G.append(dict(id=gid, t0=t0, t1=t1, lead=lead, main=main, band=band, fs=fs, big=big))
grp("t1", 0, C["s5"] - 4.4, [W("You", 0), W("started", 0)], [W("one", find("one"), True), W("business.", find("business"))])
grp("t2", find("then"), find("everyone"), [W("Then", find("then")), W("two.", find("two"))], [W("Then", find("then", 3)), W("four.", find("four"), True)])
grp("t3", find("everyone"), C["s5"], [W("Everyone", find("everyone")), W("calls", find("calls")), W("it", find("it"))], [W("growing.", find("growing"), True)], fs=120)
grp("t4", C["s5"], C["s7"], [W("But", find("but")), W("here's", find("here")), W("what", find("what"))], [W("nobody", find("nobody"), True), W("tells", find("tells")), W("you.", find("you", 7.8))], fs=92)
grp("t5", C["s7"], C["s8"], [W("Your", find("your")), W("attention", find("attention"))], [W("doesn't", find("doesn")), W("scale.", find("scale"), True)])
ENDS = [C["s9"], C["s10"], C["s11"], C["s12"]]
for k, sent in enumerate(SENT):
    ni = next(i for i, (tx, _) in enumerate(sent) if tx.lower().startswith("need"))
    lead = [W(tx, t) for tx, t in sent[:ni]]
    main = [W(sent[ni][0], sent[ni][1]), W(sent[-1][0], sent[-1][1], True)]
    grp("t%d" % (6 + k), sent[0][1], ENDS[k], lead, main)
WCARD_T = [round(sent[1][1] + 0.1, 2) for sent in SENT]
grp("t10", C["s12"], C["s13"], [], [W("One", C["s12"]), W("meeting.", find("meeting"))], fs=118)
grp("t11", C["s13"], C["s14"], [], [W("Three", C["s13"]), W("fires.", find("fires"), True)], fs=124)
grp("t12", C["s14"], C["s15"] + 0.9, [W("And", find("and", 19)), W("you", find("you", 19.6)), W("still", find("still")), W("ask,", find("ask"))],
    [W("“why", find("why")), W("didn't", find("didn")), W("anyone", find("anyone")), W("tell", find("tell", 21), True), W("me?”", find("me", 21.9))], band="bubble", fs=74)
grp("t13", C["s16"], C["s17"], [W("What", find("what", 24)), W("if", find("if", 24))], [W("every", find("every", 24)), W("business", find("business", 25))])
grp("t14", C["s17"], C["s18"], [W("reported", C["s17"]), W("to", find("to", 26))], [W("one", find("one", 26.4), True), W("place?", find("place"))], fs=110)
grp("t15", C["s18"], C["s19"], [W("MYST", C["s18"]), W("AI", find("ai", 27.9)), W("watches", find("watches"))], [W("all", find("all")), W("of", find("of", 29)), W("them.", find("them"), True)])
grp("t16", C["s19"], C["s20"], [], [W("Twenty-four", C["s19"], True), W("seven.", round(C["s19"] + 0.38, 2), True)], fs=112)
grp("t17", C["s21"], find("before"), [W("One", C["s21"]), W("report,", find("report"))], [W("every", find("every", 35)), W("morning", find("morning"), True)], band="low", fs=96)
grp("t18", find("before"), C["s22"], [W("before", find("before")), W("anything", find("anything"))], [W("becomes", find("becomes")), W("a", find("a", 37.6)), W("fire.", find("fire"), True)], band="low", fs=96)
grp("t19", C["s22"], C["s23"], [W("One", C["s22"]), W("owner.", find("owner"))], [W("Many", find("many"), True), W("businesses.", find("businesses", 39))], band="low", fs=92)
grp("t20", C["s23"], C["s24"], [], [W("One", C["s23"], True), W("AI.", find("ai", 40.9))], band="hero", fs=230)
grp("t21", C["s24"], FILM, [], [W("Running", C["s24"]), W("more", find("more")), W("than", find("than")), W("one", find("one", 42.5), True), W("business?", find("business", 42.6))], band="end", fs=84)
T_DM, T_GROUP = find("dm"), find("group")
T_SALES, T_STAFF, T_STOCK, T_PROB = find("sales"), find("staff"), find("stock"), find("problems")
T_MORNING = find("morning")

# ---------- business data ----------
ICON = dict(RICONS)
ICON.update({
 "rest": '<path d="M7 2v20M4 2v6a3 3 0 0 0 6 0V2M17 22V2c-2.5 1.5-3.5 5-3.5 8.5 0 2 1 3.5 3.5 3.5"/>',
 "home": '<path d="M3 11.5 12 4l9 7.5M5.5 10v10h13V10"/><path d="M10 20v-5.5h4V20"/>',
 "shirt": '<path d="M8.5 3 3 6l2.2 4.6L8 9.6V21h8V9.6l2.8 1L21 6l-5.5-3c-.7 1.8-2 2.8-3.5 2.8S9.2 4.8 8.5 3z"/>',
 "truck": '<path d="M2 5.5h11.5v10H2zM13.5 8.5h4.5l3.5 4v3h-8z"/><circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/>',
})
BIZ = [(k, n, COL[i], ic, m) for i, (k, n, ic, m) in enumerate(RG["biz"])]
def icon(k, size=34, stroke="#fff"):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'
def avatar(b, size=64):
    return f'<span class="av" style="width:{size}px;height:{size}px;background:{b[2]}">{icon(b[3], int(size*0.56))}</span>'

SWARM = [(i, BIZ[i][4]) for i in range(4)] + [(0, RG["extra"][0]), (1, RG["extra"][1]), (2, RG["extra"][2]), (3, RG["extra"][3]), (0, RG["extra"][4]), (2, RG["extra"][5])]
SMOKE = ["Payroll due Friday", "3 missed calls", "Refund request", "Invoice overdue", "Staff off sick", "Stock count wrong",
         "Review: 2 stars", "Late delivery", "Rent due"]

def words_html(ws):
    out = []
    for k, (txt, t, acc) in enumerate(ws):
        cls = "w acc" if acc else "w"
        out.append(f'<span class="{cls}" data-t="{t}">{txt}</span>')
    return " ".join(out)

# ---------- HTML pieces ----------
def text_groups():
    h = []
    for g in G:
        dur = round(g["t1"] - g["t0"], 3)
        lead = f'<div class="lead">{words_html(g["lead"])}</div>' if g["lead"] else ""
        main = f'<div class="main" style="font-size:{g["fs"]}px">{words_html(g["main"])}</div>'
        inner = lead + main
        if g["band"] == "bubble":
            inner = f'<div class="lead">{words_html(g["lead"])}</div><div class="bigbubble"><div class="main" style="font-size:{g["fs"]}px">{words_html(g["main"])}</div></div>'
        h.append(f'<div id="{g["id"]}" class="clip tg band-{g["band"]}" data-start="{g["t0"]}" data-duration="{dur}" data-track-index="20">{inner}</div>')
    return "\n".join(h)

def chips():
    h = []
    for i, b in enumerate(BIZ):
        h.append(f'<div class="chip fbx" id="chip{i}">{avatar(b, 58)}<span class="cn">{b[1]}</span><span class="dot"></span></div>')
    return "\n".join(h)

def swarm_cards():
    h = []
    for i, (bi, msg) in enumerate(SWARM):
        b = BIZ[bi]
        h.append(f'<div class="mcard fbx" id="mc{i}">{avatar(b, 56)}<div class="mt"><span class="mn">{b[1]}</span><span class="mm">{msg}</span></div><span class="badge">!</span></div>')
    return "\n".join(h)

def world_card(i, t_in):
    b = BIZ[i]
    return f'<div class="wcard" id="wc{i}" data-tin="{t_in}">{avatar(b, 84)}<div class="mt"><span class="mn">{b[1]}</span><span class="mm">{b[4]}</span></div></div>'

def smoke_cards():
    pos = [(240, 650), (850, 700), (215, 990), (875, 1070), (230, 1330), (850, 1390), (390, 1490), (720, 1510), (540, 1600)]
    h = []
    for i, (m, (x, y)) in enumerate(zip(SMOKE, pos)):
        h.append(f'<div class="smoke" id="sm{i}" style="left:{x}px;top:{y}px"><span class="sd"></span>{m}</div>')
    return "\n".join(h)

def dashboard():
    tiles = [(n, v, BIZ[i][2]) for i, (n, v) in enumerate(RG["tiles"])]
    h = ['<div id="dash"><div class="dh"><div class="dh1">Good morning, Boss</div><div class="dh2">Monday · 7:00 AM · MYST AI report</div></div><div class="tiles">']
    for i, (n, v, c) in enumerate(tiles):
        h.append(f'<div class="tile" id="tile{i}"><div class="tn"><span class="tc" style="background:{c}"></span>{n}<span class="gd"></span></div><div class="tv">{v}</div></div>')
    h.append('</div><div class="flag" id="flag"><span class="mlogo">M</span>1 item flagged, handled</div></div>')
    return "".join(h)

# figure SVG (drawn from pose in JS)
FIG = """
<svg id="fig" viewBox="0 0 1080 1920" width="1080" height="1920">
 <defs>
  <linearGradient id="gTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26346f"/><stop offset="1" stop-color="#121a40"/></linearGradient>
  <linearGradient id="gSleeve" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#25336d"/><stop offset="1" stop-color="#141c45"/></linearGradient>
  <linearGradient id="gPant" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8c8a3"/><stop offset="1" stop-color="#a39271"/></linearGradient>
  <linearGradient id="gSkin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6a4836"/><stop offset="1" stop-color="#3a271d"/></linearGradient>
  <radialGradient id="gFace" cx="0.42" cy="0.4" r="0.7"><stop offset="0" stop-color="#7a533e"/><stop offset="1" stop-color="#3a261c"/></radialGradient>
  <linearGradient id="gSeat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2d36"/><stop offset="1" stop-color="#07080b"/></linearGradient>
 </defs>
 <ellipse id="shadow" cx="600" cy="1728" rx="300" ry="34" fill="rgba(0,0,0,0.45)"/>
 <g id="stool" stroke-linecap="round">
  <line id="sl1" x1="0" y1="0" x2="0" y2="0" stroke="#0b0c10" stroke-width="16"/>
  <line id="sl3" x1="0" y1="0" x2="0" y2="0" stroke="#0b0c10" stroke-width="13"/>
  <line id="sl2" x1="0" y1="0" x2="0" y2="0" stroke="#0b0c10" stroke-width="16"/>
  <ellipse id="sring" cx="0" cy="0" rx="98" ry="15" fill="none" stroke="#14161c" stroke-width="9"/>
  <ellipse id="sseat" cx="0" cy="0" rx="122" ry="22" fill="url(#gSeat)"/>
 </g>
 <g id="legs" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path id="legR" stroke="url(#gPant)" stroke-width="76"/>
  <path id="shinR" stroke="url(#gPant)" stroke-width="62"/>
  <path id="legL" stroke="url(#gPant)" stroke-width="80"/>
  <path id="shinL" stroke="url(#gPant)" stroke-width="64"/>
  <path id="foldL" stroke="rgba(90,75,50,0.35)" stroke-width="4"/>
 </g>
 <ellipse id="shoeR" fill="#eef0f3"/><ellipse id="soleR" fill="#c9ccd3"/>
 <ellipse id="shoeL" fill="#f5f6f8"/><ellipse id="soleL" fill="#cfd2d8"/>
 <path id="torso" fill="url(#gTop)"/>
 <path id="hem" fill="none" stroke="#0e1433" stroke-width="12" stroke-linecap="round"/>
 <rect id="neck" width="44" height="58" rx="18" fill="url(#gSkin)"/>
 <path id="collar" fill="none" stroke="#0f1638" stroke-width="10" stroke-linecap="round"/>
 <g id="headg">
  <ellipse id="earL" rx="9" ry="15" fill="#4a3226"/>
  <ellipse id="earR" rx="9" ry="15" fill="#4a3226"/>
  <ellipse id="head" rx="49" ry="61" fill="url(#gFace)"/>
  <path id="beard" fill="rgba(20,12,10,0.55)"/>
  <path id="hair" fill="#141012"/>
 </g>
 <g id="arms" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path id="uarmR" stroke="url(#gSleeve)" stroke-width="56"/>
  <path id="farmR" stroke="url(#gSleeve)" stroke-width="46"/>
  <path id="uarmL" stroke="url(#gSleeve)" stroke-width="56"/>
  <path id="farmL" stroke="url(#gSleeve)" stroke-width="46"/>
 </g>
 <g id="mphone"><rect id="mph" width="40" height="70" rx="8" fill="#0b0d14" stroke="#2a3350" stroke-width="3"/><rect id="mphs" width="32" height="58" rx="5" fill="#9fc3ff"/></g>
 <circle id="handR" r="22" fill="url(#gSkin)"/>
 <circle id="handL" r="22" fill="url(#gSkin)"/>
</svg>"""

STYLE = r"""
@font-face{font-family:"Manrope";font-weight:800;src:url("assets/fonts/Manrope-800.woff2") format("woff2");}
@font-face{font-family:"Manrope";font-weight:500;src:url("assets/fonts/Manrope-500.woff2") format("woff2");}
@font-face{font-family:"Instrument Serif";font-style:italic;font-weight:400;src:url("assets/fonts/InstrumentSerif-400-italic.woff2") format("woff2");}
:root{--navy:#0b1a4f;--neon:#5BE36B;--mgreen:#07160C;--white:#ffffff;--rest:#FF8A3D;--estate:#2EC4B6;--cloth:#FF5C8A;--logi:#FFC93C;--red:#d0182a;}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#050814}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Manrope",Inter,sans-serif;color:#fff}
.clip{position:absolute;inset:0}
.layer{position:absolute;inset:0}
/* ---------- studio ---------- */
#studio{z-index:1}
#st-cam{position:absolute;inset:0;transform-origin:600px 700px}
.st-bg{position:absolute;inset:0;background:
  radial-gradient(ellipse 70% 42% at 56% 34%, #2a59d6 0%, #163a9e 32%, #0c2266 62%, #071440 100%);}
.st-floor{position:absolute;left:0;right:0;top:1380px;bottom:0;background:linear-gradient(180deg, rgba(8,20,70,0) 0%, #0d2266 35%, #0a1a52 100%);}
.st-floorglow{position:absolute;left:140px;width:920px;top:1600px;height:240px;border-radius:50%;background:radial-gradient(ellipse at center, rgba(80,130,255,0.35), rgba(80,130,255,0) 70%);}
#st-green{position:absolute;inset:0;opacity:0;background:
  radial-gradient(ellipse 70% 42% at 56% 34%, #1f7a35 0%, #0f4a22 34%, #0a2a15 64%, #07160C 100%);}
#st-green .gfloor{position:absolute;left:0;right:0;top:1380px;bottom:0;background:linear-gradient(180deg, rgba(7,22,12,0), #0b2a16 40%, #07160C)}
#st-green .gglow{position:absolute;left:60px;width:960px;top:1580px;height:260px;border-radius:50%;background:radial-gradient(ellipse at center, rgba(91,227,107,0.32), rgba(91,227,107,0) 70%)}
/* phone */
#phone{position:absolute;left:340px;top:360px;width:520px;height:960px;border-radius:76px;overflow:hidden;
  background:linear-gradient(162deg, rgba(120,170,255,0.62) 0%, rgba(54,108,235,0.5) 38%, rgba(20,52,160,0.55) 72%, rgba(12,30,100,0.6) 100%);
  border:2px solid rgba(255,255,255,0.38);
  box-shadow:0 40px 120px rgba(20,60,200,0.55), inset 0 2px 0 rgba(255,255,255,0.5), inset 0 -30px 60px rgba(0,10,60,0.35);}
#phone .sheen{position:absolute;left:-40%;top:-20%;width:90%;height:70%;transform:rotate(-18deg);background:linear-gradient(90deg, rgba(255,255,255,0.18), rgba(255,255,255,0));}
#phone .island{position:absolute;left:200px;top:22px;width:120px;height:34px;border-radius:20px;background:rgba(5,10,30,0.7)}
#phone-green{position:absolute;inset:0;opacity:0;background:linear-gradient(162deg, rgba(91,227,107,0.38), rgba(20,90,45,0.45) 50%, rgba(7,40,20,0.6))}
#ph-head{position:absolute;left:28px;right:28px;top:168px;height:76px;display:flex;align-items:center;gap:16px;border-bottom:1.5px solid rgba(255,255,255,0.22);padding-bottom:12px}
.gav{width:60px;height:60px;border-radius:50%;background:rgba(255,255,255,0.16);position:relative;flex:none;border:1.5px solid rgba(255,255,255,0.35)}
.gav i{position:absolute;width:20px;height:20px;border-radius:50%}
#ph-head .gn{font-weight:800;font-size:31px;letter-spacing:-0.01em;line-height:1.1}
#ph-head .gs{font-family:Inter;font-size:20px;opacity:0.75}
#ph-unread{position:absolute;right:30px;top:188px;min-width:66px;height:40px;border-radius:20px;background:var(--red);font-family:Inter;font-weight:700;font-size:22px;display:flex;align-items:center;justify-content:center;padding:0 12px;opacity:0}
#ph-in{position:absolute;left:30px;top:272px;display:flex;align-items:center;gap:14px;padding:14px 22px 14px 14px;border-radius:30px;background:rgba(255,255,255,0.2);border:1.5px solid rgba(255,255,255,0.4);transform-origin:20% 50%}
#ph-in .cn{font-weight:800;font-size:26px}
#ph-flood{position:absolute;left:24px;right:24px;top:262px;height:240px;overflow:hidden;opacity:0}
#ph-flood .fr{display:flex;align-items:center;gap:12px;height:60px;background:rgba(4,12,48,0.55);padding:0 10px;border-radius:14px;margin-bottom:2px;font-family:Inter;font-size:21px;border-bottom:1px solid rgba(255,255,255,0.12)}
#ph-flood .fr b{font-weight:700;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#ph-flood .fr .ub{background:var(--red);border-radius:12px;padding:2px 9px;font-weight:700;font-size:17px}
#ph-flood-in{position:absolute;left:0;right:0;top:0}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;flex:none;box-shadow:inset 0 2px 0 rgba(255,255,255,0.45), 0 6px 18px rgba(0,0,0,0.25)}
/* dashboard */
#dash{position:absolute;inset:0;opacity:0}
#dash .dh{position:absolute;left:30px;top:66px}
#dash .dh1{font-weight:800;font-size:36px;letter-spacing:-0.01em}
#dash .dh2{font-family:Inter;font-size:19px;opacity:0.8;margin-top:4px}
#dash .tiles{position:absolute;left:22px;top:150px;width:476px;display:grid;grid-template-columns:1fr 1fr;gap:14px}
#dash .tile{height:132px;border-radius:26px;background:rgba(255,255,255,0.14);border:1.5px solid rgba(255,255,255,0.32);padding:16px 16px;box-shadow:inset 0 2px 0 rgba(255,255,255,0.25)}
#dash .tn{font-family:Inter;font-weight:700;font-size:19px;display:flex;align-items:center;gap:8px;opacity:0.92}
#dash .tc{width:12px;height:12px;border-radius:4px}
#dash .gd{width:14px;height:14px;border-radius:50%;background:var(--neon);margin-left:auto;box-shadow:0 0 12px var(--neon)}
#dash .tv{font-weight:800;font-size:31px;line-height:1.05;margin-top:10px;letter-spacing:-0.01em}
#dash .flag{position:absolute;left:30px;right:30px;top:440px;height:50px;border-radius:26px;background:rgba(7,22,12,0.55);border:1.5px solid rgba(91,227,107,0.7);color:var(--neon);font-family:Inter;font-weight:700;font-size:21px;display:flex;align-items:center;gap:10px;padding:0 14px}
.mlogo{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:9px;background:var(--neon);color:#07160C;font-weight:800;font-size:20px;font-family:Manrope}
/* widgets beside phone */
#pill{position:absolute;left:196px;top:600px;width:150px;height:60px;border-radius:30px;background:rgba(60,110,240,0.55);border:2px solid rgba(255,255,255,0.45);display:flex;align-items:center;justify-content:center;opacity:0}
#badge{position:absolute;left:800px;top:330px;width:92px;height:92px;border-radius:26px;background:rgba(10,20,60,0.75);border:2px solid rgba(255,255,255,0.5);display:flex;align-items:center;justify-content:center;opacity:0;box-shadow:0 12px 30px rgba(0,0,0,0.35)}
/* figure */
#figwrap{position:absolute;inset:0}
#fig{position:absolute;left:0;top:0}
/* flying studio bubbles */
.fbx{position:absolute;left:0;top:0;opacity:0;will-change:transform}
.chip{display:flex;align-items:center;gap:14px;height:88px;padding:0 26px 0 14px;border-radius:44px;background:linear-gradient(150deg, rgba(255,255,255,0.32), rgba(255,255,255,0.12));border:1.5px solid rgba(255,255,255,0.55);box-shadow:0 18px 40px rgba(0,10,50,0.35), inset 0 2px 0 rgba(255,255,255,0.5);white-space:nowrap}
.chip .cn{font-weight:800;font-size:30px;letter-spacing:-0.01em}
.chip .dot{width:14px;height:14px;border-radius:50%;background:var(--red);box-shadow:0 0 10px var(--red)}
.mcard{display:flex;align-items:center;gap:14px;width:400px;height:104px;padding:0 18px 0 14px;border-radius:30px;background:linear-gradient(150deg, rgba(255,255,255,0.3), rgba(255,255,255,0.1));border:1.5px solid rgba(255,255,255,0.5);box-shadow:0 18px 40px rgba(0,10,50,0.4), inset 0 2px 0 rgba(255,255,255,0.45)}
.mcard .mt{display:flex;flex-direction:column;flex:1;min-width:0}
.mcard .mn{font-family:Inter;font-size:19px;opacity:0.8}
.mcard .mm{font-weight:800;font-size:25px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mcard .badge{width:30px;height:30px;border-radius:50%;background:var(--red);font-family:Inter;font-weight:700;font-size:18px;display:flex;align-items:center;justify-content:center;flex:none}
/* mascot in studio */
.mascot{position:absolute;opacity:0;transform-origin:50% 100%}
#mhero{left:42px;top:1150px;width:300px}
#msol{left:-20px;top:1290px;width:470px;-webkit-mask-image:linear-gradient(180deg,#000 82%,transparent 100%);mask-image:linear-gradient(180deg,#000 82%,transparent 100%)}
#mgrowth{left:-40px;top:1270px;width:560px;-webkit-mask-image:linear-gradient(180deg,#000 82%,transparent 100%);mask-image:linear-gradient(180deg,#000 82%,transparent 100%)}
#mhero2{left:42px;top:1150px;width:300px}
#beam{position:absolute;left:120px;top:-40px;width:150px;height:1800px;opacity:0;transform-origin:50% 100%;
  background:linear-gradient(90deg, rgba(91,227,107,0), rgba(160,255,170,0.85) 46%, #fff 50%, rgba(160,255,170,0.85) 54%, rgba(91,227,107,0));}
#landring{position:absolute;left:30px;top:1660px;width:330px;height:90px;border-radius:50%;border:4px solid rgba(140,255,150,0.9);box-shadow:0 0 40px rgba(91,227,107,0.9), inset 0 0 30px rgba(91,227,107,0.6);opacity:0}
#cube{position:absolute;left:0;top:0;width:150px;height:150px;opacity:0}
#flash{position:absolute;left:340px;top:360px;width:520px;height:960px;border-radius:76px;background:radial-gradient(circle at 50% 40%, rgba(200,255,205,0.95), rgba(91,227,107,0.4) 50%, rgba(91,227,107,0) 80%);opacity:0}
#growline{position:absolute;inset:0;opacity:0}
/* ---------- worlds ---------- */
.world{z-index:2}
.wbg{position:absolute;inset:0}
.wshadow{position:absolute;left:290px;top:1290px;width:500px;height:70px;border-radius:50%;background:radial-gradient(ellipse at center, rgba(0,0,0,0.35), rgba(0,0,0,0) 70%)}
.fgw{z-index:4}
.wcard{position:absolute;left:110px;top:1260px;width:860px;height:150px;display:flex;align-items:center;gap:22px;padding:0 30px 0 26px;border-radius:44px;
  background:linear-gradient(150deg, rgba(255,255,255,0.42), rgba(255,255,255,0.16));border:2px solid rgba(255,255,255,0.65);
  box-shadow:0 26px 60px rgba(0,0,0,0.22), inset 0 2px 0 rgba(255,255,255,0.7);opacity:0}
.wcard .mt{display:flex;flex-direction:column}
.wcard .mn{font-family:Inter;font-weight:700;font-size:25px;opacity:0.85}
.wcard .mm{font-weight:800;font-size:44px;letter-spacing:-0.015em;line-height:1.1}
/* arrow world */
#acard{position:absolute;left:340px;top:820px;width:400px;height:400px;border-radius:84px;
  background:linear-gradient(150deg, rgba(64,72,96,0.85), rgba(14,16,26,0.92));border:2.5px solid rgba(170,185,255,0.35);
  box-shadow:0 40px 90px rgba(0,0,0,0.6), inset 0 2px 0 rgba(255,255,255,0.25);display:flex;align-items:center;justify-content:center}
#acard-red{position:absolute;inset:-2.5px;border-radius:84px;background:linear-gradient(150deg, rgba(120,10,20,0.92), rgba(40,0,6,0.95));border:2.5px solid rgba(255,70,80,0.85);box-shadow:0 0 120px rgba(255,30,45,0.55), inset 0 2px 0 rgba(255,140,140,0.45);opacity:0}
#arrow{position:relative;width:200px;height:200px}
#redglow{position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse 60% 40% at 50% 54%, rgba(255,30,45,0.45), rgba(255,30,45,0) 70%)}
#streak{position:absolute;inset:0;opacity:0}
/* grey world */
.smoke{position:absolute;padding:18px 26px;border-radius:28px;background:rgba(28,28,32,0.72);border:1.5px solid rgba(255,255,255,0.22);
  font-family:Inter;font-weight:700;font-size:26px;color:rgba(255,255,255,0.9);white-space:nowrap;box-shadow:0 18px 40px rgba(0,0,0,0.35);opacity:0;display:flex;align-items:center;gap:12px}
.smoke .sd{width:12px;height:12px;border-radius:50%;background:var(--red)}
/* green worlds */
.gbg{position:absolute;inset:0;background:radial-gradient(ellipse 75% 45% at 50% 62%, rgba(91,227,107,0.26), rgba(91,227,107,0) 62%), radial-gradient(ellipse at 50% 30%, #0c2a16, #07160C 70%)}
.bokeh{position:absolute;border-radius:8px;background:rgba(160,255,170,0.25)}
.pose{position:absolute;left:40px;width:1000px;-webkit-mask-image:linear-gradient(180deg,#000 84%,transparent 100%);mask-image:linear-gradient(180deg,#000 84%,transparent 100%)}
.gchip{position:absolute;opacity:0}
#ring24{position:absolute;left:140px;top:620px;width:800px;height:800px;opacity:0}
#check{position:absolute;left:150px;top:560px;width:780px;padding:26px 34px;border-radius:44px;background:linear-gradient(150deg, rgba(91,227,107,0.22), rgba(91,227,107,0.06));border:2px solid rgba(91,227,107,0.6);box-shadow:0 0 60px rgba(91,227,107,0.2), inset 0 2px 0 rgba(200,255,205,0.35)}
#check .row{display:flex;align-items:center;gap:26px;height:104px;opacity:0.25}
#check .bx{width:64px;height:64px;border-radius:18px;border:3px solid rgba(160,255,170,0.8);display:flex;align-items:center;justify-content:center;flex:none}
#check .lab{font-weight:800;font-size:72px;letter-spacing:-0.02em}
#check .lab.acc{font-family:"Instrument Serif";font-style:italic;font-weight:400;color:var(--neon);font-size:88px}
/* end card */
#endlogo{position:absolute;left:310px;top:575px;width:460px;opacity:0}
#dmpill{position:absolute;left:250px;top:820px;width:580px;height:132px;border-radius:66px;display:flex;align-items:center;justify-content:center;gap:24px;
  background:linear-gradient(150deg, rgba(255,255,255,0.22), rgba(255,255,255,0.06));border:2.5px solid rgba(255,255,255,0.55);box-shadow:0 0 60px rgba(91,227,107,0.25), inset 0 2px 0 rgba(255,255,255,0.5);opacity:0}
#dmpill .dm{font-weight:800;font-size:64px}
#dmpill .gr{font-weight:800;font-size:64px;color:var(--neon);letter-spacing:0.02em}
#mglobal{position:absolute;left:30px;top:1010px;width:1020px;-webkit-mask-image:linear-gradient(180deg,#000 84%,transparent 100%);mask-image:linear-gradient(180deg,#000 84%,transparent 100%);opacity:0}
/* ---------- kinetic text ---------- */
.tg{z-index:20;pointer-events:none}
.tg .lead{position:absolute;left:90px;right:90px;text-align:center;font-weight:500;font-size:50px;letter-spacing:-0.01em;color:rgba(255,255,255,0.92)}
.tg .main{position:absolute;left:70px;right:70px;text-align:center;font-weight:800;letter-spacing:-0.035em;line-height:1.02}
.band-top .lead{top:300px}.band-top .main{top:372px}
.band-low .lead{top:1060px}.band-low .main{top:1128px}
.band-hero .main{top:1010px}
.band-end .main{top:330px;line-height:1.05}
.band-bubble .lead{top:300px}
.bigbubble{position:absolute;left:80px;right:80px;top:1060px;padding:34px 36px 40px;border-radius:56px;background:linear-gradient(150deg, rgba(30,60,170,0.88), rgba(8,20,70,0.9));border:2px solid rgba(255,255,255,0.6);box-shadow:0 30px 70px rgba(0,10,50,0.45), inset 0 2px 0 rgba(255,255,255,0.6)}
.bigbubble .main{position:relative;left:auto;right:auto;top:auto}
.tg .w{display:inline-block;opacity:0;will-change:transform}
.tg .w.acc{font-family:"Instrument Serif";font-style:italic;font-weight:400;color:var(--neon);letter-spacing:-0.01em;font-size:1.16em;line-height:0.9;padding:0 0.04em;text-shadow:0 4px 26px rgba(0,20,8,0.55)}
.tg .w{text-shadow:0 4px 22px rgba(0,8,40,0.35)}
.shadowtext .w{text-shadow:0 6px 30px rgba(0,0,0,0.45)}
#vig{z-index:30;position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 85% 70% at 50% 50%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.38) 100%)}
#gl{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:3}
"""

def gchips():
    # four business chips used in green worlds
    out = []
    for i, b in enumerate(BIZ):
        out.append(f'<div class="gchip" id="gc{i}">{avatar(b, 110)}</div>')
    return "".join(out)

def bokeh(seed):
    import random
    r = random.Random(seed); out = []
    for i in range(7):
        s = r.randint(16, 40)
        out.append(f'<div class="bokeh" style="left:{r.randint(40,1000)}px;top:{r.randint(260,1700)}px;width:{s}px;height:{s}px;opacity:{r.uniform(0.25,0.8):.2f}"></div>')
    return "".join(out)

CUBE_SVG = """<svg viewBox="0 0 150 150" width="150" height="150"><defs><filter id="cg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<g filter="url(#cg)"><polygon points="75,12 135,45 75,78 15,45" fill="rgba(140,255,150,0.55)" stroke="#bfffc6" stroke-width="3"/>
<polygon points="15,45 75,78 75,142 15,108" fill="rgba(60,200,80,0.55)" stroke="#9dff9f" stroke-width="3"/>
<polygon points="135,45 75,78 75,142 135,108" fill="rgba(40,160,60,0.55)" stroke="#9dff9f" stroke-width="3"/>
<text x="45" y="122" font-family="Manrope" font-weight="800" font-size="40" fill="#eaffea" transform="skewY(28) translate(0,-26)">M</text></g></svg>"""

ARROW_SVG = '<svg id="arrow" viewBox="0 0 200 200"><g id="arrowg" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"><path d="M40 100H160M110 50l50 50-50 50"/></g></svg>'
STREAK_SVG = '<svg id="streak" viewBox="0 0 1080 1920"><defs><filter id="rg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter></defs><path id="streakp" d="M-60 520 C 260 560, 380 900, 560 1020 S 900 1500, 1160 1560" fill="none" stroke="#ff1f33" stroke-width="70" filter="url(#rg)" stroke-dasharray="2200" stroke-dashoffset="2200"/><path id="streakc" d="M-60 520 C 260 560, 380 900, 560 1020 S 900 1500, 1160 1560" fill="none" stroke="#ff6a74" stroke-width="10" stroke-dasharray="2200" stroke-dashoffset="2200"/></svg>'
RING_SVG = '<svg id="ring24" viewBox="0 0 800 800"><circle cx="400" cy="400" r="380" fill="none" stroke="rgba(91,227,107,0.35)" stroke-width="3"/>' + "".join(
    f'<line x1="400" y1="{30 if k%6==0 else 42}" x2="400" y2="70" stroke="{"#9dff9f" if k%6==0 else "rgba(91,227,107,0.55)"}" stroke-width="{6 if k%6==0 else 3}" transform="rotate({k*15} 400 400)"/>' for k in range(24)) + \
    '<g id="sweep"><path d="M400 400 L400 26 A374 374 0 0 1 664 136 Z" fill="rgba(91,227,107,0.16)"/><line x1="400" y1="400" x2="400" y2="26" stroke="#bfffc6" stroke-width="6" stroke-linecap="round"/></g><text x="400" y="440" text-anchor="middle" font-family="Manrope" font-weight="800" font-size="120" fill="rgba(200,255,205,0.16)">24h</text></svg>'
GROW_SVG = '<svg id="growline" viewBox="0 0 1080 1920"><defs><filter id="gg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter></defs><g id="growbars" fill="rgba(91,227,107,0.22)" stroke="rgba(150,255,160,0.6)" stroke-width="3"><rect x="770" y="1200" width="70" height="200" rx="12"/><rect x="860" y="1080" width="70" height="320" rx="12"/><rect x="950" y="930" width="70" height="470" rx="12"/></g><path id="growp" d="M120 1300 L 380 1120 L 560 1180 L 960 760" fill="none" stroke="#5BE36B" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" filter="url(#gg)" stroke-dasharray="1300" stroke-dashoffset="1300"/><path id="growc" d="M120 1300 L 380 1120 L 560 1180 L 960 760" fill="none" stroke="#d9ffdc" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1300" stroke-dashoffset="1300"/><path id="growhead" d="M900 748 L 968 752 L 958 818" fill="none" stroke="#d9ffdc" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0"/></svg>'

def gav():
    cols = [b[2] for b in BIZ]; pos = [(8, 8), (32, 8), (8, 32), (32, 32)]
    return '<span class="gav">' + "".join(f'<i style="left:{x}px;top:{y}px;background:{c}"></i>' for (x, y), c in zip(pos, cols)) + "</span>"

def flood_rows():
    rows = []
    msgs = SWARM * 2
    for k, (bi, m) in enumerate(msgs):
        b = BIZ[bi]
        rows.append(f'<div class="fr">{avatar(b, 40)}<b>{m}</b><span class="ub">{(k*7)%9+1}</span></div>')
    return "".join(rows)

SOUND = "soundtrack.wav" if REG == "master" else f"soundtrack_{REG}.wav"
HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<title>My Businesses Have a Group Chat</title>
<script src="assets/lib/gsap.min.js"></script>
<script src="assets/lib/three.min.js"></script>
<style>{STYLE}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{FILM}" data-width="1080" data-height="1920" data-fps="30">

<!-- ===== STUDIO (presenter, glass phone, mascot) ===== -->
<div id="studio" class="clip" data-start="0" data-duration="{C['s24']}" data-track-index="1" data-track-kind="graphics" data-layout-allow-overlap data-layout-allow-overflow>
 <div id="st-cam">
  <div class="st-bg"></div><div class="st-floor"></div><div class="st-floorglow"></div>
  <div id="st-green"><div class="gfloor"></div><div class="gglow"></div></div>
  <div id="phone"><div class="sheen"></div><div id="phone-green"></div><div class="island"></div>
    <div id="ph-head">{gav()}<div><div class="gn">Boss's Businesses</div><div class="gs">4 businesses · all need you</div></div></div>
    <div id="ph-unread">99+</div>
    <div id="ph-in">{avatar(BIZ[0], 52)}<span class="cn">{BIZ[0][1]}</span></div>
    <div id="ph-flood"><div id="ph-flood-in">{flood_rows()}</div></div>
    {dashboard()}
  </div>
  <div id="flash"></div>
  <div id="pill"><svg width="56" height="40" viewBox="0 0 56 40" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 30 L44 8M24 8h20v20"/></svg></div>
  <div id="badge"><svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M7.5 12.5l3 3 6-6.5"/></svg></div>
  {GROW_SVG}
  <div id="beam"></div><div id="landring"></div>
  <div id="figwrap">{FIG}</div>
  <img class="mascot" id="mhero" src="assets/img/mascot_hero.png" alt=""/>
  <div id="cube">{CUBE_SVG}</div>
  {chips()}
  {swarm_cards()}
 </div>
</div>

<!-- ===== WORLDS (background layer, under the 3D canvas) ===== -->
<div id="w-arrow" class="clip world" data-start="{C['s5']}" data-duration="{round(C['s8']-C['s5'],3)}" data-track-index="2" data-track-kind="graphics" data-layout-allow-overlap>
 <div class="wbg" style="background:radial-gradient(ellipse at 50% 50%, #12141c, #030306 75%)"></div>
 <div id="redglow"></div>{STREAK_SVG}
 <div id="acard"><div id="acard-red"></div>{ARROW_SVG}</div>
</div>
<div id="w-rest" class="clip world" data-start="{C['s8']}" data-duration="{round(C['s9']-C['s8'],3)}" data-track-index="2" data-track-kind="graphics">
 <div class="wbg" style="background:radial-gradient(ellipse 80% 55% at 50% 50%, #ffb27a, #FF8A3D 45%, #e0601c)"></div><div class="wshadow"></div></div>
<div id="w-estate" class="clip world" data-start="{C['s9']}" data-duration="{round(C['s10']-C['s9'],3)}" data-track-index="2" data-track-kind="graphics">
 <div class="wbg" style="background:radial-gradient(ellipse 80% 55% at 50% 50%, #7fe6db, #2EC4B6 45%, #14958a)"></div><div class="wshadow"></div></div>
<div id="w-cloth" class="clip world" data-start="{C['s10']}" data-duration="{round(C['s11']-C['s10'],3)}" data-track-index="2" data-track-kind="graphics">
 <div class="wbg" style="background:radial-gradient(ellipse 80% 55% at 50% 50%, #ff9ab6, #FF5C8A 45%, #d93366)"></div><div class="wshadow"></div></div>
<div id="w-logi" class="clip world" data-start="{C['s11']}" data-duration="{round(C['s12']-C['s11'],3)}" data-track-index="2" data-track-kind="graphics">
 <div class="wbg" style="background:radial-gradient(ellipse 80% 55% at 50% 50%, #ffe08a, #FFC93C 45%, #e0a40e)"></div><div class="wshadow"></div></div>
<div id="w-grey" class="clip world" data-start="{C['s13']}" data-duration="{round(C['s14']-C['s13'],3)}" data-track-index="2" data-track-kind="graphics">
 <div class="wbg" style="background:radial-gradient(ellipse 80% 60% at 50% 45%, #b9b9bb, #8c8c90 45%, #5a5a5e)"></div><div class="wshadow" style="top:1340px"></div></div>
<div id="w-green" class="clip world" data-start="{C['s17']}" data-duration="{round(C['s21']-C['s17'],3)}" data-track-index="2" data-track-kind="graphics" data-layout-allow-overlap data-layout-allow-overflow>
 <div class="gbg"></div>{bokeh(3)}
 {RING_SVG}
 <img class="pose" id="p-analysis" src="assets/img/cut_analysis.png" style="top:800px;opacity:0" alt=""/>
 <img class="pose" id="p-auto" src="assets/img/cut_automation.png" style="top:840px;opacity:0" alt=""/>
 <img class="pose" id="p-exec" src="assets/img/cut_execution.png" style="top:860px;opacity:0" alt=""/>
 <img class="pose" id="p-plan" src="assets/img/cut_planning.png" style="top:1020px;opacity:0;left:120px;width:840px" alt=""/>
 <svg id="links" viewBox="0 0 1080 1920" style="position:absolute;inset:0;opacity:0"><g fill="none" stroke="#5BE36B" stroke-width="5" stroke-linecap="round">
  <path id="lk0" d="M180 760 C 260 900, 420 960, 560 1010" stroke-dasharray="520" stroke-dashoffset="520"/>
  <path id="lk1" d="M420 700 C 470 840, 520 920, 560 1010" stroke-dasharray="340" stroke-dashoffset="340"/>
  <path id="lk2" d="M660 700 C 620 840, 590 920, 560 1010" stroke-dasharray="340" stroke-dashoffset="340"/>
  <path id="lk3" d="M900 760 C 820 900, 700 960, 560 1010" stroke-dasharray="520" stroke-dashoffset="520"/></g>
  <circle id="hub" cx="560" cy="1010" r="26" fill="#5BE36B" opacity="0"/></svg>
 {gchips()}
 <div id="check">
  <div class="row" id="ck0"><span class="bx"><svg width="48" height="48" viewBox="0 0 64 64" fill="none" stroke="#d9ffdc" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path class="ckp" d="M14 34l12 12 24-26" stroke-dasharray="60" stroke-dashoffset="60"/></svg></span><span class="lab">Sales.</span></div>
  <div class="row" id="ck1"><span class="bx"><svg width="48" height="48" viewBox="0 0 64 64" fill="none" stroke="#d9ffdc" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path class="ckp" d="M14 34l12 12 24-26" stroke-dasharray="60" stroke-dashoffset="60"/></svg></span><span class="lab">Staff.</span></div>
  <div class="row" id="ck2"><span class="bx"><svg width="48" height="48" viewBox="0 0 64 64" fill="none" stroke="#d9ffdc" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path class="ckp" d="M14 34l12 12 24-26" stroke-dasharray="60" stroke-dashoffset="60"/></svg></span><span class="lab">Stock.</span></div>
  <div class="row" id="ck3"><span class="bx"><svg width="48" height="48" viewBox="0 0 64 64" fill="none" stroke="#d9ffdc" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path class="ckp" d="M14 34l12 12 24-26" stroke-dasharray="60" stroke-dashoffset="60"/></svg></span><span class="lab acc">Problems.</span></div>
 </div>
</div>
<div id="w-end" class="clip world" data-start="{C['s24']}" data-duration="{round(FILM-C['s24'],3)}" data-track-index="2" data-track-kind="graphics" data-layout-allow-overlap data-layout-allow-overflow>
 <div class="gbg" style="background:radial-gradient(ellipse 80% 45% at 40% 72%, rgba(91,227,107,0.3), rgba(91,227,107,0) 62%), radial-gradient(ellipse at 50% 30%, #0c2a16, #07160C 70%)"></div>{bokeh(9)}
 <img id="endlogo" src="assets/img/myst_logo_light.png" alt="MYST International"/>
 <div id="dmpill"><span class="dm">DM</span><span class="gr">GROUP</span></div>
 <img id="mglobal" src="assets/img/cut_global.png" alt=""/>
</div>

<canvas id="gl" class="clip" data-start="0" data-duration="{FILM}" data-track-index="3" width="1080" height="1920"></canvas>

<!-- ===== WORLD FOREGROUND (above the 3D canvas) ===== -->
<div id="f-objects" class="clip fgw" data-start="{C['s8']}" data-duration="{round(C['s12']-C['s8'],3)}" data-track-index="4" data-track-kind="graphics">
 {world_card(0, WCARD_T[0])}{world_card(1, WCARD_T[1])}{world_card(2, WCARD_T[2])}{world_card(3, WCARD_T[3])}
</div>
<div id="f-grey" class="clip fgw" data-start="{C['s13']}" data-duration="{round(C['s14']-C['s13'],3)}" data-track-index="4" data-track-kind="graphics" data-layout-allow-overlap data-layout-allow-overflow>
 {smoke_cards()}
</div>

<!-- ===== KINETIC TEXT ===== -->
{text_groups()}
<div id="vig" class="clip" data-start="0" data-duration="{FILM}" data-track-index="30"></div>

<audio id="soundtrack" class="clip" data-start="0" data-duration="{FILM}" data-track-index="9" data-volume="1" src="assets/audio/{SOUND}"></audio>
</div>
<script>
%%JS%%
</script>
</body></html>"""

JS = open(os.path.join(ROOT, "tools", "film.js"), encoding="utf-8").read()
consts = dict(C=C, FILM=FILM, T_DM=T_DM, T_GROUP=T_GROUP, T_SALES=T_SALES, T_STAFF=T_STAFF, T_STOCK=T_STOCK, T_PROB=T_PROB,
              T_MORNING=T_MORNING, T_EVERY=find("every", 24), T_REPORTED=find("reported"), T_ONEP=find("one", 26.4), T_PLACE=find("place"),
              T_MYST=C["s18"], T_AI=find("ai", 27.9), T_WATCHES=find("watches"), T_ALL=find("all"),
              CHIP_T=[find("business"), find("two"), find("then", 3), find("four")], WCARD_T=WCARD_T, OBJS=RG["objs"], REG=REG)
JS = "const K = " + json.dumps(consts) + ";\n" + JS
html = HTML.replace("%%JS%%", JS)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
json.dump(dict(consts, groups=[dict(id=g["id"], t0=g["t0"], t1=g["t1"]) for g in G]), open(os.path.join(ROOT, "data", "timeline.json" if REG == "master" else f"timeline_{REG}.json"), "w"), indent=1)
print("written", len(html))
