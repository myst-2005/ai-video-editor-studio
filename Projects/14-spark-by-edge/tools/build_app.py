"""A 14.5 s 'screen recording' of the Spark app flow (1080x2340, Spark's own look) for the 3D phone shots.
usage: python -X utf8 -I tools/build_app.py   -> app/rec/ (HyperFrames)  then render to app/app.mp4
Segments (s): host PIN 0-3 | join + type PIN 3-5.4 | question + tap 5.4-8.2 | live answers 8.2-11.2 | reveal 11.2-14.5 | leaderboard 14.5-18.5
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "app/rec"; (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
for f in ["InstrumentSerif-Regular.ttf", "SourceSans3.ttf"]:
    shutil.copy(ROOT / "dl/fonts" / f, OUT / "assets/fonts" / f)
DUR = 18.5
SEG = {"host": (0, 3.0), "join": (3.0, 5.4), "quiz": (5.4, 8.2), "live": (8.2, 11.2), "reveal": (11.2, 14.5), "board": (14.5, DUR)}

CSS = """
@font-face { font-family: "SparkSerif"; src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype"); }
@font-face { font-family: "SparkSans"; src: url("assets/fonts/SourceSans3.ttf") format("truetype"); font-weight: 200 900; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 2340px; background: #171D1E; }
#root { position: relative; width: 1080px; height: 2340px; overflow: hidden; background: #171D1E; color: #EBF0EC; font-family: "SparkSans", sans-serif; }
.seg { position: absolute; inset: 0; }
.abs { position: absolute; }
.hdr { position: absolute; left: 66px; top: 170px; font-family: "SparkSerif"; font-size: 74px; letter-spacing: 0.01em; }
.hdr small { font-family: "SparkSans"; font-size: 30px; letter-spacing: 0.22em; color: #A9BDB7; margin: 0 14px 0 20px; vertical-align: middle; }
.hdr b { font-family: "SparkSans"; font-size: 54px; font-weight: 700; color: #C9D6D1; vertical-align: middle; }
.title { position: absolute; left: 66px; width: 948px; font-family: "SparkSerif"; font-size: 132px; line-height: 0.98; letter-spacing: -0.02em; }
.muted { color: #A9BDB7; }
.card { position: absolute; left: 66px; width: 948px; border-radius: 48px; background: #1E2729; border: 3px solid #34413F; }
.lab { font-size: 40px; color: #A9BDB7; font-weight: 600; letter-spacing: 0.04em; }
.btn { position: absolute; border-radius: 34px; font-size: 54px; font-weight: 700; text-align: center; }
.mint { background: #A1E6CD; color: #102426; }
.ghost { border: 3px solid #5A6A68; color: #EBF0EC; }
.pin { display: inline-block; width: 104px; text-align: center; }
.opt { position: absolute; left: 66px; width: 948px; height: 210px; border-radius: 40px; background: #1E2729; border: 3px solid #34413F;
       font-size: 64px; font-weight: 700; line-height: 204px; padding-left: 64px; }
.opt i { font-style: normal; color: #A9BDB7; margin-right: 36px; }
.opt .fill { position: absolute; inset: -3px; border-radius: 40px; background: #A1E6CD; opacity: 0; }
.opt .tx { position: relative; }
.dot { position: absolute; width: 92px; height: 92px; border-radius: 50%; background: #2A3436; }
.dot .on { position: absolute; inset: 0; border-radius: 50%; background: #A1E6CD; opacity: 0; }
.row { position: absolute; left: 70px; width: 808px; }
.row .nm { font-size: 58px; font-weight: 700; }
.row .tr { position: absolute; left: 0; top: 100px; width: 690px; height: 22px; border-radius: 11px; background: #2F3B3C; overflow: hidden; }
.row .fl { position: absolute; left: 0; top: 0; height: 22px; border-radius: 11px; background: #79B98A; transform-origin: 0 50%; }
.row .ct { position: absolute; right: 0; top: 72px; font-size: 56px; font-weight: 600; }
.rk { position: absolute; left: 66px; width: 80px; height: 170px; line-height: 170px; text-align: center; font-family: "SparkSerif"; font-size: 84px; color: #5A6A68; }
.lb { position: absolute; left: 160px; width: 854px; height: 170px; border-radius: 40px; background: #1E2729; border: 3px solid #34413F; }
.lb .av { position: absolute; left: 30px; top: 30px; width: 104px; height: 104px; border-radius: 50%; text-align: center; line-height: 104px; font-size: 50px; font-weight: 700; color: #102426; }
.lb .nm { position: absolute; left: 164px; top: 0; line-height: 164px; font-size: 60px; font-weight: 700; }
.lb .pt { position: absolute; right: 44px; top: 0; line-height: 164px; font-size: 60px; font-weight: 700; color: #C9D6D1; }
.lb .up { position: absolute; left: 470px; top: 52px; height: 62px; line-height: 62px; padding: 0 22px; border-radius: 31px; background: #A1E6CD; color: #102426; font-size: 40px; font-weight: 800; opacity: 0; }
.lb .plus { position: absolute; right: 44px; top: -70px; font-size: 54px; font-weight: 800; color: #A1E6CD; opacity: 0; }
"""

HDR = '<div class="hdr">S.P.A.R.K.<small>BY</small><b>edge</b></div>'
pin = "482913"
dots = "".join(f'<div class="dot" style="left:{86 + (k % 8) * 116}px;top:{1150 + (k // 8) * 150}px"><div class="on"></div></div>' for k in range(32))
rows = [("A · Leaf", 19, True), ("B · Root", 11, False), ("C · Stem", 2, False)]
TICK = ' <span style="color:#A1E6CD">✓</span>'
LB = [("Rahul", 840, "#F0B58D"), ("Aisha", 810, "#A1E6CD"), ("Arjun", 790, "#9FC3E6"), ("Fathima", 760, "#E6B7D9"),
      ("Neha", 720, "#E6DA9F"), ("Hamdan", 690, "#B7E6A1")]
lb_html = "".join(f'<div class="rk" id="rk{k}" style="top:{640 + k * 200}px;{"color:#A1E6CD" if k < 3 else ""}">{k + 1}</div>' for k in range(6))
lb_html += "".join(f'<div class="lb" id="lb{k}" style="top:{640 + k * 200}px;z-index:{3 if n == "Fathima" else 1}"><div class="av" style="background:{c}">{n[0]}</div>'
                   f'<div class="nm">{n}</div><div class="pt" id="lp{k}">{p}</div>'
                   + ('<div class="up">▲ 3</div><div class="plus">+140</div>' if n == "Fathima" else "") + '</div>'
                   for k, (n, p, c) in enumerate(LB))
row_html = "".join(f'<div class="row" id="rr{k}" style="top:{430 + k * 250}px"><div class="nm">{n}{TICK if ok else ""}</div>'
                   f'<div class="tr"><div class="fl" id="rf{k}" style="width:{round(690 * c / 32)}px"></div></div><div class="ct">{c}</div></div>'
                   for k, (n, c, ok) in enumerate(rows))

BODY = f"""
<div class="seg" id="s-host">{HDR}
  <div class="title" style="top:420px;font-size:150px">Live quiz</div>
  <div class="abs muted" style="left:66px;top:600px;font-size:52px">Class 8 · Science · Photosynthesis</div>
  <div class="card" style="top:780px;height:900px">
    <div class="abs lab" style="left:70px;top:70px">SHARE THIS PIN WITH YOUR CLASS</div>
    <div class="abs" style="left:0;top:200px;width:942px;text-align:center;font-family:'SparkSerif';font-size:270px;white-space:nowrap;letter-spacing:0.04em">482 913</div>
    <div class="abs muted" style="left:0;top:560px;width:942px;text-align:center;font-size:48px">spark.myst.international</div>
    <div class="abs" style="left:70px;top:760px;font-size:50px;font-weight:600"><span id="h-n">4</span> <span class="muted">students joined</span></div>
  </div>
  <div class="btn mint" style="left:66px;top:1820px;width:948px;height:180px;line-height:180px">Start quiz →</div>
</div>
<div class="seg" id="s-join">{HDR}
  <div class="title" style="top:420px;font-size:150px">Joining a class?</div>
  <div class="abs muted" style="left:66px;top:620px;width:900px;font-size:56px;line-height:1.35">Enter the PIN from your teacher's screen or class chat.</div>
  <div class="card" style="top:900px;height:760px">
    <div class="abs lab" style="left:70px;top:70px">6-digit game PIN</div>
    <div class="abs" style="left:70px;top:150px;width:808px;height:200px;border-radius:30px;border:3px solid #5A6A68;text-align:center;line-height:194px;font-size:108px;font-weight:700;letter-spacing:0.02em">
      {''.join(f'<span class="pin"><span class="pz" style="color:#5A6A68">0</span><span class="pd" style="position:absolute;margin-left:-104px;width:104px;opacity:0">{c}</span></span>' for c in pin)}</div>
    <div class="btn mint" id="j-btn" style="left:70px;top:470px;width:808px;height:190px;line-height:190px">Join quiz →</div>
  </div>
  <div class="abs muted" style="left:66px;top:1760px;font-size:56px">No account needed.</div>
</div>
<div class="seg" id="s-quiz">{HDR}
  <div class="abs lab" style="left:66px;top:400px">QUESTION 1 OF 5</div>
  <div class="abs" style="left:66px;top:470px;width:948px;height:14px;border-radius:7px;background:#2F3B3C"><div id="q-bar" style="width:948px;height:14px;border-radius:7px;background:#F0B58D;transform-origin:0 50%"></div></div>
  <div class="title" style="top:560px;font-size:120px">Which part of a plant absorbs light?</div>
  <div class="opt" id="o0" style="top:1060px"><div class="fill"></div><span class="tx"><i>A</i>Leaf</span></div>
  <div class="opt" id="o1" style="top:1320px"><div class="fill"></div><span class="tx"><i>B</i>Root</span></div>
  <div class="opt" id="o2" style="top:1580px"><div class="fill"></div><span class="tx"><i>C</i>Stem</span></div>
  <div class="abs" id="q-ok" style="left:0;top:1890px;width:1080px;text-align:center;font-size:54px;font-weight:700;color:#A1E6CD">Answer locked in ✓</div>
</div>
<div class="seg" id="s-live">{HDR}
  <div class="title" style="top:420px;font-size:150px">Live answers</div>
  <div class="abs" style="left:66px;top:620px;font-family:'SparkSerif';font-size:380px;line-height:1"><span id="l-n">0</span><span class="muted" style="font-size:130px"> / 32</span></div>
  <div class="abs muted" style="left:66px;top:1010px;font-size:54px">students answered</div>
  {dots}
  <div class="btn mint" id="l-chip" style="left:66px;top:1830px;width:948px;height:180px;line-height:180px">Everyone answered · Reveal →</div>
</div>
<div class="seg" id="s-reveal">{HDR}
  <div class="title" style="top:420px;font-size:150px">Results</div>
  <div class="card" style="top:640px;height:1220px">
    <div class="abs muted" style="left:70px;top:70px;font-size:46px">Question 1 · 32 answers</div>
    <div class="abs" style="left:70px;top:150px;width:820px;font-family:'SparkSerif';font-size:84px;line-height:1.02;letter-spacing:-0.02em">Which part of a plant absorbs light?</div>
    {row_html}
  </div>
  <div class="abs" id="r-tag" style="left:66px;top:1950px;width:948px;height:150px;border-radius:34px;background:rgba(240,181,141,0.14);border:3px solid #F0B58D;
       color:#F0B58D;font-size:52px;font-weight:700;text-align:center;line-height:144px">Common mistake · 11 students</div>
</div>
<div class="seg" id="s-board">{HDR}
  <div class="title" style="top:400px;font-size:150px">Leaderboard</div>
  <div class="abs muted" style="left:66px;top:560px;font-size:50px">After question 3 · Class 8</div>
  {lb_html}
  <div class="btn ghost" id="b-next" style="left:66px;top:1930px;width:948px;height:170px;line-height:164px">Next question in 5 s</div>
</div>
"""


def show(seg):
    a, b = SEG[seg]
    return (f'tl.set("#s-{seg}", {{ opacity: 1 }}, {a});\n' + (f'tl.set("#s-{seg}", {{ opacity: 0 }}, {b});\n' if b < DUR else ""))


JS = "tl.set('.seg', { opacity: 0 }, 0);\n" + "".join(show(s) for s in SEG)
JS += """
const hn = { v: 4 }; tl.fromTo(hn, { v: 4 }, { v: 27, duration: 2.4, ease: "none", onUpdate: () => { document.querySelector("#h-n").textContent = Math.round(hn.v); } }, 0.5);
tl.fromTo(".pd", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.14, stagger: 0.2, ease: "power2.out" }, 3.5);
tl.to(".pz", { opacity: 0, duration: 0.05, stagger: 0.2 }, 3.5);
tl.to("#j-btn", { scale: 0.96, duration: 0.08 }, 4.85); tl.to("#j-btn", { scale: 1, duration: 0.25, ease: "power3.out" }, 4.93);
tl.fromTo("#q-bar", { scaleX: 1 }, { scaleX: 0.25, duration: 2.8, ease: "none" }, 5.4);
tl.fromTo(".opt", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, stagger: 0.08, ease: "expo.out" }, 5.5);
tl.to("#o0", { scale: 0.97, duration: 0.08 }, 6.8); tl.to("#o0", { scale: 1, duration: 0.3, ease: "power3.out" }, 6.88);
tl.to("#o0 .fill", { opacity: 1, duration: 0.2 }, 6.83);
tl.to("#o0 .tx, #o0 i", { color: "#102426", duration: 0.2 }, 6.83);
tl.to("#o1, #o2", { opacity: 0.4, duration: 0.3 }, 6.9);
tl.fromTo("#q-ok", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 7.2);
const ln = { v: 0 }; tl.fromTo(ln, { v: 0 }, { v: 32, duration: 2.1, ease: "power1.inOut", onUpdate: () => { document.querySelector("#l-n").textContent = Math.round(ln.v); } }, 8.4);
tl.to(".dot .on", { opacity: 1, duration: 0.15, stagger: { each: 2.0 / 32, from: "start" } }, 8.45);
tl.fromTo("#l-chip", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 10.6);
tl.fromTo(".row .fl", { scaleX: 0 }, { scaleX: 1, duration: 0.8, stagger: 0.1, ease: "expo.out" }, 11.4);
tl.to("#rf1", { backgroundColor: "#F0B58D", duration: 0.4 }, 12.7);
tl.to("#rr0, #rr2", { opacity: 0.4, duration: 0.4 }, 12.7);
tl.to("#rr1 .nm, #rr1 .ct", { color: "#F0B58D", duration: 0.4 }, 12.7);
tl.fromTo("#r-tag", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }, 12.9);
tl.fromTo(".rk", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 14.5);
tl.fromTo(".lb", { opacity: 0, x: 60 }, { opacity: 1, x: 0, duration: 0.45, stagger: 0.05, ease: "expo.out" }, 14.5);
tl.to("#lb3", { borderColor: "#A1E6CD", duration: 0.25 }, 15.4);
tl.fromTo("#lb3 .plus", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 15.4);
tl.to("#lb3 .plus", { opacity: 0, y: -20, duration: 0.2 }, 15.9);
const fp = { v: 760 }; tl.fromTo(fp, { v: 760 }, { v: 900, duration: 0.6, ease: "power2.out", onUpdate: () => { document.querySelector("#lp3").textContent = Math.round(fp.v); } }, 15.5);
tl.to("#lb3", { top: 640, scale: 1.03, duration: 0.7, ease: "power3.inOut" }, 16.1);
tl.to("#lb3", { scale: 1, duration: 0.3, ease: "power2.out" }, 16.8);
[0, 1, 2].forEach(k => tl.to("#lb" + k, { top: 640 + (k + 1) * 200, duration: 0.7, ease: "power3.inOut" }, 16.1));
tl.to("#lb3", { backgroundColor: "#24433D", duration: 0.4 }, 16.6);
tl.to("#lb3 .pt", { color: "#A1E6CD", duration: 0.4 }, 16.6);
tl.fromTo("#lb3 .up", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)" }, 16.85);
tl.fromTo("#b-next", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 17.3);
"""
html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Spark app flow</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="2340" data-fps="30">
{BODY}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{JS}
window.__timelines["main"] = tl;
</script></body></html>"""
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / "hyperframes.json").write_text(json.dumps({"name": "spark-app-flow", "entry": "index.html", "width": 1080, "height": 2340, "fps": 30, "duration": DUR}), encoding="utf-8")
json.dump(SEG, open(ROOT / "app/segments.json", "w"))
print("app flow ->", OUT)
