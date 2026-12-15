# Motion-graphics scenes for the Spark tutorial. Executed by build.py with W, L, LE, SEC, TOTAL, sfx, js, CH, chat_items, CHAT_H in scope.
import html as _h, pathlib as _p, json as _j
_R = _p.Path(__file__).resolve().parent.parent
PIN = (_R / "data/pin.txt").read_text().strip() if (_R / "data/pin.txt").exists() else "455081"
parts = []
def add(s): parts.append(s)
def inout(sel, a, b, dur_in=.45, dur_out=.3, y=0, blur=10, scale=.96):
    js(f'tl.fromTo("{sel}",{{opacity:0,y:{y},scale:{scale},filter:"blur({blur}px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:{dur_in},ease:"expo.out"}},{a:.3f});')
    js(f'tl.to("{sel}",{{opacity:0,scale:.98,filter:"blur(8px)",duration:{dur_out},ease:"power3.in"}},{b - dur_out:.3f});')
def pop(sel, t_, g=.45, s=.6):
    js(f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.8)"}},{t_:.3f});'); sfx(t_ + .02, "pop", g)

# ---------- HOOK ----------
hook_end = LE[2] + .5
add(f'''<div id="hook" class="g">
 <div id="hk-player" class="card"><span class="live">LIVE</span><span class="viewers">● 248 watching</span>
  <div class="q">Which part of a plant mainly makes food?</div><div class="ttl">Class 8 Science · Photosynthesis</div></div>
 <div id="hk-chat" class="card"><div class="hd">Live chat</div><div class="list"><div id="hk-flow" data-layout-ignore>{"".join(chat_items)}</div></div></div>
 <div id="hk-bars" class="card">
  <div class="bar2" style="top:40px"><div class="fill" style="background:#67dcaa"></div><span class="lab">✓ Leaf</span><span class="sub">Correct</span><span class="n">8</span></div>
  <div class="bar2" style="top:170px"><div class="fill" style="background:#ff8884"></div><span class="lab">Root</span><span class="sub">Common mistake</span><span class="n">2</span></div>
  <div class="bar2" style="top:300px"><div class="fill" style="background:#ffd64d"></div><span class="lab">Stem</span><span class="n">1</span></div>
  <div class="bar2" style="top:430px"><div class="fill" style="background:#86abff"></div><span class="lab">Flower</span><span class="n">0</span></div>
 </div>
 <div id="hk-wm" class="abs wm"><span class="sp">S.P.A.R.K.</span><span class="by">BY</span><img src="assets/brand/edge-wordmark.png"></div>
</div>''')
js('tl.set("#hook",{opacity:1},0);')
js('tl.set("#hk-player",{opacity:1},0);')
js('tl.fromTo("#hk-chat",{opacity:0,x:60,filter:"blur(12px)"},{opacity:1,x:0,filter:"blur(0px)",duration:.6,ease:"expo.out"},0.2);')
s_spark = W(2, "Spark")
js(f'tl.fromTo("#hk-flow",{{y:520}},{{y:{-(CHAT_H - 520)},duration:{s_spark - .3:.2f},ease:"power2.in"}},0.3);')
js(f'tl.to("#hk-chat .list",{{filter:"blur(3px)",duration:.6}},{W(1, "Too"):.3f});')
for i in range(14): sfx(0.5 + i * (s_spark - .8) / 14 * (1 - i / 30), "key1" if i % 3 == 0 else ("key2" if i % 3 == 1 else "key3"), .18)
js(f'tl.to("#hk-chat",{{opacity:0,scale:.95,filter:"blur(10px)",duration:.3,ease:"power3.in"}},{s_spark - .25:.3f});')
js(f'tl.fromTo("#hk-bars",{{opacity:0,scale:1.04}},{{opacity:1,scale:1,duration:.4,ease:"expo.out"}},{s_spark:.3f});')
sfx(s_spark - .1, "swish", .5)
for i, w in enumerate([8 / 11, 2 / 11, 1 / 11, 0.0]):
    js(f'tl.fromTo("#hk-bars .bar2:nth-child({i + 1}) .fill",{{width:0}},{{width:"{w * 100:.1f}%",duration:.7,ease:"power3.out"}},{s_spark + .25 + i * .12:.3f});')
    js(f'tl.fromTo("#hk-bars .bar2:nth-child({i + 1})",{{opacity:0,x:30}},{{opacity:1,x:0,duration:.35,ease:"expo.out"}},{s_spark + .1 + i * .1:.3f});')
    sfx(s_spark + .15 + i * .1, "pop", .3)
js(f'tl.fromTo("#hk-bars .bar2:nth-child(2)",{{boxShadow:"0 0 0 0 #ff8884"}},{{boxShadow:"0 0 0 8px #ff8884",duration:.3,yoyo:true,repeat:1}},{W(2, "seconds"):.3f});')
w_here = W(2, "Here")
js(f'tl.fromTo("#hk-wm",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.35,ease:"power3.out"}},{w_here - .5:.3f});')
sfx(w_here - .55, "boom", .25)
js(f'tl.to("#hook",{{opacity:0,filter:"blur(10px)",duration:.3,ease:"power3.in"}},{hook_end - .3:.3f});')

# ---------- INTRO chips ----------
add('<div id="intro" class="g" style="opacity:1"><div class="abs" style="left:120px;top:800px;display:flex;gap:16px">' + "".join(
    f'<span class="chip" id="ic{i}" style="position:relative;opacity:0;background:{c}">{t}</span>' for i, (t, c) in enumerate(
        [("YouTube Live", "#ff8884"), ("Phone or laptop", "#fffdf6"), ("Link", "#86abff"), ("PIN", "#67dcaa"), ("QR code", "#ffd64d"), ("No account needed", "#fffdf6")])) + '</div></div>')
for i, wd in enumerate([("YouTube", 1), ("phone", 1), ("link", 1), ("PIN", 1), ("QR", 1), ("No", 1)]):
    pop(f"#ic{i}", W(3, *wd) - .05, .35)
js(f'tl.to("#intro .chip",{{opacity:0,y:20,duration:.25,stagger:.03,ease:"power3.in"}},{LE[3] + .1:.3f});')

# ---------- CHAPTER CARDS ----------
first = {"ch1": 4, "ch2": 6, "ch3": 8, "ch4": 15, "ch5": 17, "ch6": 20, "ch7": 25}
for name, n, title, col in CH:
    ln = first[name]; a = L[ln] - .55; b = W(ln, "Step") + 1.55
    add(f'<div id="chap{n}" class="chap" style="background:{col}"><div class="num">STEP {n}</div><div class="t">{_h.escape(title)}</div></div>')
    js(f'tl.fromTo("#chap{n}",{{clipPath:"circle(0% at 50% 50%)"}},{{clipPath:"circle(75% at 50% 50%)",duration:.5,ease:"power3.inOut"}},{a:.3f});')
    js(f'tl.fromTo("#chap{n} .t",{{opacity:0,filter:"blur(10px)",scale:1.06}},{{opacity:1,filter:"blur(0px)",scale:1,duration:.45,ease:"expo.out"}},{a + .2:.3f});')
    js(f'tl.fromTo("#chap{n} .num",{{opacity:0}},{{opacity:1,duration:.3}},{a + .15:.3f});')
    js(f'tl.to("#chap{n}",{{clipPath:"circle(0% at 50% 50%)",duration:.4,ease:"power3.in"}},{b:.3f});')
    sfx(a - .02, "whoosh", .55); sfx(a + .3, "pop", .3)

# ---------- SHEET (lines 9-12) ----------
cols = [("question", 440), ("answer_a", 140), ("answer_b", 140), ("answer_c", 160), ("answer_d", 140), ("correct_answer", 200), ("time_seconds", 180), ("explanation", 230)]
rows = [l.split(",") for l in [
    "Which part makes food?,Root,Leaf,Stem,Flower,B,20,Leaves contain chlorophyll…",
    "Which gas do plants take in?,Oxygen,Nitrogen,Carbon dioxide,Hydrogen,C,20,Through their leaves…",
    "Which gas do plants release?,Oxygen,Carbon dioxide,Methane,Helium,A,,A by-product…",
    "Where does its energy come from?,Soil,Sunlight,Wind,Rain,B,30,Sunlight drives it…"]]
xs = [0]
for _, w in cols: xs.append(xs[-1] + w)
g = ['<div id="grid">']
g.append('<div class="row h" data-layout-allow-overlap style="top:0">' + "".join(f'<div class="cell" style="width:{w}px">{c}</div>' for c, w in cols) + '</div>')
for r, cells in enumerate(rows):
    g.append(f'<div class="row" data-layout-allow-overlap id="sr{r}" style="top:{96 * (r + 1)}px">' + "".join(
        f'<div class="cell" style="width:{w}px">{_h.escape(v)}</div>' for v, (_, w) in zip(cells, cols)) + '</div>')
g.append('<div class="hl" id="hlrow" style="left:-4px;top:92px;width:1638px;height:104px"></div>')
g.append('<div class="hl" id="hlhead" style="left:-4px;top:-4px;width:1638px;height:104px"></div>')
g.append(f'<div class="hl" id="hlab" style="left:{xs[1] - 4}px;top:-4px;width:{xs[3] - xs[1] + 8}px;height:{96 * 5 + 8}px"></div>')
g.append(f'<div class="hl" id="hlcor" style="left:{xs[5] - 4}px;top:-4px;width:{xs[6] - xs[5] + 8}px;height:{96 * 5 + 8}px"></div>')
g.append(f'<div class="hl" id="hltime" style="left:{xs[6] - 4}px;top:-4px;width:{xs[7] - xs[6] + 8}px;height:{96 * 5 + 8}px"></div>')
g.append(f'<div class="hl" id="hlblank" style="left:{xs[6] - 4}px;top:{96 * 3 - 4}px;width:{xs[7] - xs[6] + 8}px;height:104px;border-color:#a32f36"></div>')
g.append('</div>')
add(f'''<div id="sheetg" class="g"><div id="sheet" class="card"><div class="tb"><span class="ic"></span>spark-quiz-template.csv<span style="margin-left:auto;font-size:22px;color:var(--muted);font-weight:700">Excel · Google Sheets</span></div>
{"".join(g)}
<div class="pills" id="letters">{"".join(f'<span class="lt" style="background:{c}">{k}</span>' for k, c in zip("ABCD", ["#86abff", "#67dcaa", "#ffd64d", "#ff8884"]))}</div>
<div class="pills" id="times">{"".join(f'<span class="tp">{x}</span>' for x in [10, 20, 30, 45, 60, 90])}<span class="tp" style="background:#fffdf6">blank = 20</span></div>
<span class="chip" id="keephd" style="left:1180px;top:600px;opacity:0;background:#86abff">Keep the headings</span>
<span class="chip" id="onerow" style="left:1180px;top:600px;opacity:0">One question per row</span>
</div>
<div id="savecard" class="card">
 <div class="m" style="top:50px"><small>GOOGLE SHEETS</small>File › Download › Comma-separated values (.csv)</div>
 <div class="m" style="top:190px"><small>EXCEL</small>File › Save As › CSV UTF-8 (Comma delimited)</div>
 <span class="chip" id="utf" style="left:240px;top:330px;opacity:0;background:#67dcaa">spark-quiz.csv · UTF-8</span>
</div></div>''')
a9, b12 = L[9] - .35, LE[12] + .35
js(f'tl.set("#sheetg",{{opacity:1}},{a9:.3f}); tl.set("#sheetg",{{opacity:0}},{b12 + .01:.3f});')
js(f'tl.fromTo("#sheet",{{opacity:0,scale:.3,x:-380,y:-300,filter:"blur(12px)"}},{{opacity:1,scale:1,x:0,y:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},{a9:.3f});')
sfx(a9, "whoosh", .5)
js(f'tl.fromTo("#grid .row",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.35,stagger:.08,ease:"expo.out"}},{a9 + .3:.3f});')
for i in range(5): sfx(a9 + .32 + i * .08, "key2", .25)
t1 = W(9, "one")
js(f'tl.fromTo("#hlrow",{{opacity:0}},{{opacity:1,duration:.2}},{t1 - .1:.3f});')
for r in range(1, 4): js(f'tl.to("#hlrow",{{y:{96 * r},duration:.28,ease:"power2.inOut"}},{t1 + .25 + r * .32:.3f});'); sfx(t1 + .3 + r * .32, "click", .18)
pop("#onerow", t1, .3)
js(f'tl.to("#hlrow,#onerow",{{opacity:0,duration:.2}},{W(9, "keep") - .15:.3f});')
th = W(9, "headings")
js(f'tl.fromTo("#hlhead",{{opacity:0}},{{opacity:1,duration:.25}},{th - .3:.3f});'); pop("#keephd", th - .2, .35)
js(f'tl.to("#hlhead,#keephd",{{opacity:0,duration:.2}},{LE[9] + .3:.3f});')
js(f'tl.fromTo("#hlab",{{opacity:0}},{{opacity:1,duration:.25}},{W(10, "answers") - .1:.3f});'); sfx(W(10, "answers"), "click", .3)
js(f'tl.to("#hlab",{{opacity:0,duration:.2}},{W(10, "correct") - .2:.3f});')
js(f'tl.fromTo("#hlcor",{{opacity:0}},{{opacity:1,duration:.25}},{W(10, "correct") - .1:.3f});'); sfx(W(10, "correct"), "click", .3)
for k, (wd, occ) in enumerate([("A", 2), ("B", 2), ("C", 1), ("D", 1)]):
    pop(f"#letters .lt:nth-child({k + 1})", W(10, wd, occ) - .05, .4)
js(f'tl.to("#letters .lt,#hlcor",{{opacity:0,y:10,duration:.2,stagger:.03}},{LE[10] + .25:.3f});')
js(f'tl.fromTo("#hltime",{{opacity:0}},{{opacity:1,duration:.25}},{W(11, "time") - .1:.3f});'); sfx(W(11, "time"), "click", .3)
for k, wd in enumerate(["ten", "twenty", "thirty", "forty-five", "sixty", "ninety"]):
    pop(f"#times .tp:nth-child({k + 1})", W(11, wd) - .05, .35)
js(f'tl.to("#hltime",{{opacity:0,duration:.2}},{W(11, "blank") - .3:.3f});')
js(f'tl.fromTo("#hlblank",{{opacity:0}},{{opacity:1,duration:.2}},{W(11, "blank") - .2:.3f});')
pop("#times .tp:nth-child(7)", W(11, "twenty", 2) - .1, .4)
js(f'tl.to("#hlblank",{{opacity:0,duration:.2}},{LE[11] + .2:.3f});')
ts = W(12, "save")
js(f'tl.to("#sheet",{{opacity:.25,scale:.97,filter:"blur(4px)",duration:.35,ease:"power2.out"}},{ts - .45:.3f});')
js(f'tl.fromTo("#savecard",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.45,ease:"expo.out"}},{ts - .35:.3f});'); sfx(ts - .4, "swish", .45)
pop("#utf", W(12, "U") - .05, .45)

# ---------- AI FLOW (line 15 'Paste' .. line 16 'paste') ----------
csv_lines = "question,answer_a,answer_b,answer_c,answer_d,correct_answer,time_seconds,explanation\nWhat do leaves mainly make?,Protein,Glucose,Salt,Fat,B,20,Leaves make glucose…\nWhich gas do plants take in?,Oxygen,Nitrogen,Carbon dioxide,Hydrogen,C,20,Through stomata…\nWhat makes leaves green?,Starch,Chlorophyll,Water,Glucose,B,20,Chlorophyll absorbs light…"
add(f'''<div id="aig" class="g"><div id="ai" class="card"><div class="tb">ChatGPT</div>
 <div class="pdf" id="pdfc" style="right:40px;top:110px"><i>PDF</i>Chapter 7 · Photosynthesis.pdf</div>
 <div class="bub" id="ub" style="right:40px;top:210px;width:760px;background:#e9efff">Create 10 multiple-choice questions from the attached PDF. Return only comma-separated CSV. Use this exact header: question, answer_a, answer_b … explanation</div>
 <div class="bub" id="ab" style="left:40px;top:430px;width:1160px;background:var(--cream)"><div class="mono" id="abt">{_h.escape(csv_lines)}</div></div>
 <span class="chip" id="cpy" style="left:960px;top:665px;opacity:0;font-size:26px">Copy</span>
</div></div>''')
a, b = W(15, "Paste") - .05, W(16, "paste") - .6
js(f'tl.set("#aig",{{opacity:1}},{a:.3f}); tl.set("#aig",{{opacity:0}},{b + .01:.3f});')
inout("#ai", a, b, y=30)
sfx(a, "whoosh", .45)
pop("#pdfc", W(15, "P", 2) - .1, .4)
js(f'tl.fromTo("#ub",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4,ease:"expo.out"}},{a + .35:.3f});'); sfx(a + .4, "enter", .35)
tc = W(16, "Copy")
js(f'tl.fromTo("#ab",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4,ease:"expo.out"}},{tc - .9:.3f});')
js(f'tl.fromTo("#abt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:1.0,ease:"none"}},{tc - .7:.3f});')
for i in range(8): sfx(tc - .7 + i * .12, ["key1", "key2", "key3"][i % 3], .2)
pop("#cpy", W(16, "gives") - .1, .3); sfx(W(16, "you") + .05, "click", .4)
# check card (line 16 'Always' ..)
add('''<div id="chk" class="g"><div class="card" style="left:410px;top:250px;width:1100px;height:380px">
 <div class="serif" style="position:absolute;left:70px;top:70px;font-size:92px;line-height:1">Check every answer</div>
 <div style="position:absolute;left:74px;top:190px;font-size:36px;font-weight:700;color:var(--muted)">against your PDF before you save.</div>
 <div style="position:absolute;left:74px;top:268px;font-size:27px;font-weight:600;color:var(--muted)">Use material you're allowed to share. Leave out student records.</div></div></div>''')
a, b = W(16, "Always") - .1, LE[16] + .35
js(f'tl.set("#chk",{{opacity:1}},{a:.3f}); tl.set("#chk",{{opacity:0}},{b + .01:.3f});')
inout("#chk .card", a, b, y=30); sfx(a, "swish", .4)

# ---------- PIN CHAT (line 18 until 'Or') ----------
link = f"Join today's quiz → spark.myst.international/play?pin={PIN}"
msgs = [("Fathima", "good evening sir 👋"), ("Arjun", "ready!"), ("Meera", "is the quiz today?"), ("Joel", "yes pls")]
add(f'''<div id="pcg" class="g"><div id="pin-chat" class="card"><div class="hd">Live chat <span style="float:right;font-size:22px;color:#e33b3b">● LIVE</span></div>
 <div id="pin-list">{"".join(f'<div class="cm"><span class="av" style="background:{c}">{n[0]}</span><b>{n}</b> {_h.escape(m)}</div>' for (n, m), c in zip(msgs, ["#86abff", "#67dcaa", "#ffd64d", "#ff8884"]))}
  <div class="cm" id="mine" style="opacity:0"><span class="av" style="background:#234fc9;color:#fff">A</span><b style="color:#234fc9">Ms. Anu</b> {_h.escape(link)}</div></div>
 <div id="pinbar"><small>📌 PINNED BY MS. ANU</small>{_h.escape(link)}</div>
 <div id="pin-input"><span id="pit">{_h.escape(link)}</span></div>
</div></div>''')
a, b = L[18] - .3, W(18, "Or") - .2
js(f'tl.set("#pcg",{{opacity:1}},{a:.3f}); tl.set("#pcg",{{opacity:0}},{b + .01:.3f});')
inout("#pin-chat", a, b, y=30); sfx(a, "whoosh", .45)
js(f'tl.fromTo("#pit",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.9,ease:"none"}},{a + .3:.3f});')
for i in range(7): sfx(a + .3 + i * .13, ["key1", "key2", "key3"][i % 3], .2)
tp = W(18, "chat")
js(f'tl.to("#pit",{{opacity:0,duration:.1}},{tp:.3f}); tl.fromTo("#mine",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.3,ease:"expo.out"}},{tp:.3f});'); sfx(tp, "enter", .4)
tpin = W(18, "pin")
js(f'tl.fromTo("#pinbar",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:.4,ease:"back.out(1.6)"}},{tpin - .05:.3f});')
js(f'tl.to("#pin-list",{{y:110,duration:.4,ease:"power2.inOut"}},{tpin - .05:.3f});'); sfx(tpin, "pop", .45)

# ---------- PRIVACY (line 26) ----------
add('''<div id="prg" class="g"><div id="priv" class="card">
 <svg class="shield" viewBox="0 0 170 200"><path d="M85 8 L156 36 V96 C156 146 124 178 85 192 C46 178 14 146 14 96 V36 Z" fill="#67dcaa" stroke="#201c31" stroke-width="6" stroke-linejoin="round"/><path d="M52 102 L76 126 L122 78" fill="none" stroke="#201c31" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>
 <h2>Your class sees your screen.</h2>
 <p>Names and answers can appear on your stream. Ask students to keep personal details out of their answers.</p></div></div>''')
a, b = L[26] - .3, LE[26] + .35
js(f'tl.set("#prg",{{opacity:1}},{a:.3f}); tl.set("#prg",{{opacity:0}},{b + .01:.3f});')
inout("#priv", a, b, y=30); sfx(a, "whoosh", .45)
js(f'tl.fromTo("#priv .shield",{{scale:.4,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.7)"}},{a + .2:.3f});'); sfx(a + .25, "pop", .4)

# ---------- OUTRO (line 27) ----------
add('''<div id="outro" class="g"><div class="wm"><span class="sp">S.P.A.R.K.</span><span class="by">BY</span><img src="assets/brand/edge-wordmark.png"></div>
 <div class="url">spark.myst.international</div><div class="qr"><img src="assets/brand/qr-site.svg"></div>
 <div class="feat"><span class="chip" style="background:#86abff">Timed quiz</span><span class="chip" style="background:#67dcaa">Speed quiz</span><span class="chip" style="background:#ffd64d">Word cloud</span><span class="chip" style="background:#ff8884">CSV import</span></div></div>''')
a = L[27] - .4
js(f'tl.set("#outro",{{opacity:1}},{a:.3f});')
js(f'tl.fromTo("#outro .wm",{{opacity:0,scale:1.08,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"expo.out"}},{a:.3f});')
sfx(a - 1.0, "riser", .35); sfx(a + .05, "boom", .5)
tu = W(27, "spark")
js(f'tl.fromTo("#outro .url",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:.35,ease:"power3.out"}},{tu - .1:.3f});')
pop("#outro .qr", tu + .1, .4)
js(f'tl.fromTo("#outro .feat .chip",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4,stagger:.1,ease:"expo.out"}},{LE[27] + .1:.3f});')
for i in range(4): sfx(LE[27] + .12 + i * .1, "pop", .3)

HTML = "\n".join(parts)
