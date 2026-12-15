"""Motion graphics for the GITEX Day 3 vlog: one HyperFrames scene per face-filling 'explaining' shot.
Scenes are laid back to back on one transparent timeline (mg/index.html) and rendered once to WebM
with alpha; mg/segments.json maps each scene's slot in that render to its time in the vlog.
All times below are the vlog's own (record) times, pinned to shots in edit/timeline.csv."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)

CSS = """
#root{position:absolute;inset:0;font-family:'Inter',sans-serif;color:#1A191A}
.card{position:absolute;top:290px;background:#fff;border:3px solid #2C6CC5;border-radius:24px;
 box-shadow:0 0 0 7px rgba(5,130,249,.16),0 26px 70px rgba(0,0,0,.38);padding:30px 38px 34px;opacity:0}
.L{left:96px}.R{right:96px}
.k{font-weight:700;font-size:28px;letter-spacing:.14em;color:#0582F9;text-transform:uppercase;margin-bottom:10px}
.t{font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.01em}
.s{font-weight:700;font-size:30px;color:#55555c}
.chip{display:inline-block;font-weight:700;font-size:28px;padding:10px 20px;border-radius:999px;background:#EEF4FD;
 color:#1A191A;margin:0 10px 12px 0;opacity:0}
.blue{background:#0582F9!important;color:#fff!important}
.stamp{position:absolute;font-weight:800;font-size:30px;letter-spacing:.06em;color:#fff;background:#E5484D;
 padding:8px 18px;border-radius:12px;opacity:0}
.ok{background:#1DB954}
.row{display:flex;align-items:center;gap:18px;margin-top:16px;opacity:0}
.bar{position:relative;height:18px;border-radius:9px;background:#E6EAF0;overflow:hidden}
.fill{position:absolute;left:0;top:0;bottom:0;width:100%;background:#0582F9;border-radius:9px;transform-origin:0 50%}
"""
FONTS = "".join("@font-face{font-family:'Inter';src:url(assets/fonts/inter-latin-%d-normal.woff2) format('woff2');font-weight:%d;}" % (w, w) for w in (500, 700, 800))
JS = """
const tl = gsap.timeline({ paused: true });
const R = (s) => "#ID " + s;
const cardIn = (s, t) => tl.fromTo(R(s), {opacity:0, y:34, scale:.94}, {opacity:1, y:0, scale:1, duration:.45, ease:"back.out(1.5)"}, t);
const cardOut = (s, t) => tl.fromTo(R(s), {opacity:1}, {opacity:0, y:-14, duration:.32, ease:"power2.in", immediateRender:false}, t);
const pop = (s, t, d=.34) => tl.fromTo(R(s), {opacity:0, scale:.55}, {opacity:1, scale:1, duration:d, ease:"back.out(2.2)"}, t);
const slide = (s, t) => tl.fromTo(R(s), {opacity:0, x:-26}, {opacity:1, x:0, duration:.34, ease:"power3.out"}, t);
const rise = (s, t) => tl.fromTo(R(s), {opacity:0, y:18}, {opacity:1, y:0, duration:.34, ease:"power3.out"}, t);
const fill = (s, t, a, b, d) => tl.fromTo(R(s), {scaleX:a}, {scaleX:b, duration:d, ease:"power1.inOut"}, t);
const hide = (s, t, d=.22) => tl.fromTo(R(s), {opacity:1}, {opacity:0, duration:d, ease:"power2.in", immediateRender:false}, t);
"""


# ======================= Day 3 scenes =======================
# Each scene is pinned to a shot in edit/timeline.csv (S-number), so re-cutting moves the cards with it.
# JS times inside a scene are LOCAL seconds (0 = scene start), written as plain numbers.
import csv
SHOTS = {int(r["n"]): r for r in csv.DictReader(open(os.path.join(HERE, "..", "edit", "timeline.csv"), encoding="utf-8"))}
def rin(n): return float(SHOTS[n]["rec_in"])
def rout(n): return float(SHOTS[n]["rec_out"])

G = []
def add(gid, start, end, html, js):
    G.append(dict(id=gid, start=round(start, 3), end=round(end, 3), html=html, js=js))
def span(n1, n2=None, a=0.15, b=0.10):
    """scene from shot n1 (+a) to the end of shot n2 (-b)"""
    return rin(n1) + a, rout(n2 or n1) - b

LOWER = "top:auto;bottom:150px"   # lower-third position (above the captions)

# 1 Day 3 · the final day (S10)
s, e = span(10); d = e - s
add("g01", s, e, """
<div class="card L c1" style="width:600px">
 <div class="k">GITEX 2026 · my vlog</div>
 <div style="display:flex;gap:14px;margin:6px 0 18px">
  <div class="seg sg1" style="flex:1;height:14px;border-radius:7px;background:#0582F9;opacity:0"></div>
  <div class="seg sg2" style="flex:1;height:14px;border-radius:7px;background:#0582F9;opacity:0"></div>
  <div class="seg sg3" style="flex:1;height:14px;border-radius:7px;background:#0582F9;opacity:0"></div>
 </div>
 <div class="t">Day 3</div>
 <div class="s" style="margin-top:6px">the final day</div>
 <div class="stamp st1" style="right:-26px;top:-24px;transform:rotate(6deg)">FINAL</div>
</div>""", f"""
cardIn(".c1", .1);
pop(".sg1", .55); pop(".sg2", .75); pop(".sg3", .95);
pop(".st1", 1.6);
cardOut(".c1", {d-.4:.2f});
""")

# 2 North Hall: skipped yesterday, today (S11)
s, e = span(11); d = e - s
add("g02", s, e, """
<div class="card L c2" style="width:600px">
 <div class="k">Today's mission</div>
 <div class="t">North Hall</div>
 <div class="row q1"><span class="chip" style="opacity:1">Yesterday</span><span class="s" style="color:#E5484D">skipped</span></div>
 <div class="row q2"><span class="chip blue" style="opacity:1">Today</span><span class="s" style="color:#1A191A">covering it</span></div>
 <div class="stamp st2" style="right:-30px;top:-22px;transform:rotate(-6deg)">VERY, VERY BIG</div>
</div>""", f"""
cardIn(".c2", .05); slide(".q1", 1.3); slide(".q2", 2.2); pop(".st2", 3.0);
cardOut(".c2", {d-.4:.2f});
""")

# 3 Joby lower third (S12, B-roll)
s, e = span(12, a=0.5, b=0.4); d = e - s
add("g03", s, e, f"""
<div class="card L c3" style="width:560px;{LOWER}">
 <div class="k">Electric air taxi</div>
 <div class="t" style="font-size:64px">Joby</div>
</div>""", f"""
cardIn(".c3", 0); cardOut(".c3", {d-.4:.2f});
""")

# 4 Boarding pass (S15): ticket checked
s, e = span(15, a=1.4, b=0.6); d = e - s
add("g04", s, e, """
<div class="card R c4" style="width:440px;top:120px">
 <div class="k">Boarding pass</div>
 <div class="row q1" style="margin-top:4px"><span class="s" style="color:#1A191A;font-size:34px">Name on it</span><span class="chip blue" style="opacity:1;margin:0">✓</span></div>
 <div class="row q2"><span class="s" style="color:#1A191A;font-size:34px">Ready to fly</span><span class="chip blue" style="opacity:1;margin:0">✓</span></div>
</div>""", f"""
cardIn(".c4", 0); slide(".q1", .5); slide(".q2", 1.3); cardOut(".c4", {d-.4:.2f});
""")

# 5 Transparent + touch (S20)
s, e = span(20); d = e - s
add("g05", s, e, """
<div class="card L c5" style="width:600px;top:180px">
 <div class="k">Transparent monitor</div>
 <div class="row q1"><span class="chip blue" style="opacity:1">1</span><span class="s" style="color:#1A191A">See the background</span></div>
 <div class="row q2"><span class="chip blue" style="opacity:1">2</span><span class="s" style="color:#1A191A">…and it's a touch screen</span></div>
</div>""", f"""
cardIn(".c5", .05); slide(".q1", .5); slide(".q2", 2.6); cardOut(".c5", {d-.4:.2f});
""")

# 6 AI in every sector (S22-S23)
secs = ["Finance", "Health", "Disaster", "Workforce", "Analytics", "Diabetes"]
chips = "".join(f'<span class="chip x{i}">{t}</span>' for i, t in enumerate(secs))
s, e = span(22, 23); d = e - s
add("g06", s, e, f"""
<div class="card L c6" style="width:640px;top:170px">
 <div class="k">Dubai booths: AI in…</div>
 <div style="margin-top:8px">{chips}</div>
 <div class="t tt" style="font-size:54px;margin-top:8px;opacity:0">= <span style="color:#0582F9">everything</span></div>
</div>""", "cardIn('.c6', .05);\n" + "".join(f"pop('.x{i}', {0.5 + i*0.62:.2f});\n" for i in range(6)) +
    f"rise('.tt', {rin(23) - s + 0.3:.2f});\ncardOut('.c6', {d-.4:.2f});\n")

# 7 Data-driven: connected data (S26-S27)
nodes = [(70, 60), (230, 30), (390, 70), (130, 160), (310, 170), (470, 140)]
links = [(0, 1), (1, 2), (0, 3), (3, 4), (1, 4), (2, 5), (4, 5)]
svg_l = "".join(f'<line class="ln" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="#0582F9" stroke-width="4" opacity="0"/>' for a, b in links)
svg_n = "".join(f'<circle class="nd" cx="{x}" cy="{y}" r="16" fill="#0582F9" opacity="0"/>' for x, y in nodes)
s, e = span(26, 27); d = e - s
add("g07", s, e, f"""
<div class="card R c7" style="width:620px">
 <div class="k">Why Dubai can do this</div>
 <svg width="540" height="200" style="display:block;margin:4px 0 6px">{svg_l}{svg_n}</svg>
 <div class="t tt" style="opacity:0">Data-driven</div>
</div>""", f"""
cardIn(".c7", .1);
tl.fromTo(R(".nd"), {{opacity:0, scale:.3}}, {{opacity:1, scale:1, duration:.3, stagger:.12, ease:"back.out(2)", transformOrigin:"50% 50%"}}, .5);
tl.fromTo(R(".ln"), {{opacity:0}}, {{opacity:.85, duration:.25, stagger:.1}}, 1.3);
rise(".tt", 3.2);
cardOut(".c7", {d-.4:.2f});
""")

# 8 Governance at its peak (S30)
s, e = span(30); d = e - s
add("g08", s, e, """
<div class="card R c8" style="width:600px">
 <div class="k">Data governance</div>
 <div class="bar" style="width:520px;margin:14px 0 12px"><div class="fill f8"></div></div>
 <div class="t" style="font-size:52px">at its <span style="color:#0582F9">peak</span></div>
 <div class="stamp ok st8" style="right:-24px;top:-22px;transform:rotate(5deg)">100%</div>
</div>""", f"""
cardIn(".c8", .05); fill(".f8", .4, 0, 1, 2.4); pop(".st8", 2.9); cardOut(".c8", {d-.4:.2f});
""")

# 9 Vibe coding (S32): code lines appear (swap stacked rows, no text counters)
code = ["const app = ai.build(", "  'auction platform',", "  { ui: 'auto' }", ");  // ✓ shipped"]
rows = "".join(f'<div class="cl c{i}" style="font-family:Consolas,monospace;font-size:28px;color:#9CDCFE;opacity:0;white-space:pre">{t}</div>' for i, t in enumerate(code))
s, e = span(31, 32, a=rin(32) - rin(31)); d = e - s
add("g09", s, e, f"""
<div class="card L c9" style="width:600px">
 <div class="k">I think… <span style="color:#55555c">(my guess)</span></div>
 <div class="t" style="font-size:56px">Vibe coded?</div>
 <div style="background:#1A191A;border-radius:12px;padding:18px 22px;margin-top:14px">{rows}</div>
</div>""", "cardIn('.c9', .05);\n" + "".join(f"slide('.c{i}', {0.5 + i*0.55:.2f});\n" for i in range(4)) + f"cardOut('.c9', {d-.4:.2f});\n")

# 10 Start using AI (S36)
s, e = span(36, a=0.1, b=0.05); d = e - s
add("g10", s, e, """
<div class="card L c10" style="width:520px">
 <div class="k">The takeaway</div>
 <div class="t" style="font-size:56px">Start using AI</div>
 <div class="chip blue b10" style="margin-top:16px;font-size:30px">Try it today →</div>
</div>""", f"""
cardIn(".c10", 0); pop(".b10", .7); cardOut(".c10", {d-.35:.2f});
""")

# 11 My take: opinion chip (S38)
s, e = span(38, a=0.1, b=0.05); d = e - s
add("g11", s, e, """
<div class="card R c11" style="width:520px">
 <div class="k">Warning: hot take</div>
 <div class="t">My take</div>
 <div class="s" style="margin-top:6px">an opinion, not a fact</div>
 <div class="stamp st11" style="right:-22px;top:-22px;transform:rotate(-6deg)">WILD</div>
</div>""", f"""
cardIn(".c11", 0); pop(".st11", .6); cardOut(".c11", {d-.35:.2f});
""")

# 12 API models (S39)
s, e = span(39, a=3.0); d = e - s
add("g12", s, e, """
<div class="card R c12" style="width:600px">
 <div class="k">My guess</div>
 <div style="display:flex;align-items:center;gap:18px;margin-top:8px">
  <div class="chip blue p1" style="font-size:30px;margin:0">Dubai apps</div>
  <svg class="ar" width="70" height="30" style="opacity:0"><path d="M2 15 H60 M48 4 L64 15 L48 26" fill="none" stroke="#0582F9" stroke-width="5" stroke-linecap="round"/></svg>
  <div class="chip p2" style="font-size:30px;margin:0">AI APIs</div>
 </div>
 <div class="t tt" style="font-size:50px;margin-top:14px;opacity:0">for everything?</div>
</div>""", f"""
cardIn(".c12", .1); pop(".p1", .6); slide(".ar", 1.2); pop(".p2", 1.6); rise(".tt", 2.6); cardOut(".c12", {d-.4:.2f});
""")

# 13 AI prices up -> infrastructure? (S40)
s, e = span(40); d = e - s
add("g13", s, e, """
<div class="card R c13" style="width:600px">
 <div class="k">What if</div>
 <svg width="520" height="150" style="display:block">
  <path d="M10 130 L520 130" stroke="#E6EAF0" stroke-width="4"/>
  <path class="pr" d="M20 120 L140 110 L240 96 L330 70 L420 40 L500 14" fill="none" stroke="#E5484D" stroke-width="7" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560"/>
 </svg>
 <div class="t" style="font-size:48px">AI prices <span style="color:#E5484D">↑</span></div>
 <div class="s qq" style="margin-top:8px;opacity:0">→ Dubai's infrastructure?</div>
</div>""", f"""
cardIn(".c13", .05);
tl.fromTo(R(".pr"), {{strokeDashoffset:560}}, {{strokeDashoffset:0, duration:1.8, ease:"power2.in"}}, .5);
rise(".qq", 3.4); cardOut(".c13", {d-.4:.2f});
""")

# 14 Own models = less risk (S42)
s, e = span(42); d = e - s
add("g14", s, e, """
<div class="card R c14" style="width:620px">
 <div class="k">The fix</div>
 <div class="row q1"><span class="chip" style="opacity:1;background:#FDECEC;color:#E5484D">Rented AI</span><span class="s" style="color:#1A191A">big risk</span></div>
 <div class="row q2"><span class="chip blue" style="opacity:1">Own models</span><span class="s" style="color:#1A191A">safer</span></div>
</div>""", f"""
cardIn(".c14", .05); slide(".q1", .6); slide(".q2", 1.8); cardOut(".c14", {d-.4:.2f});
""")

# 15 Phone in ice and water: 100 min (S43-S44)
s, e = span(43, 44); d = e - s
add("g15", s, e, """
<div class="card L c15" style="width:520px;top:170px">
 <div class="k">Torture test</div>
 <div class="t" style="font-size:54px">Ice + water</div>
 <div class="stamp ok st15" style="position:relative;display:inline-block;margin-top:16px;font-size:44px">100 MIN</div>
</div>""", f"""
cardIn(".c15", .3); pop(".st15", {rin(44) - s + 0.2:.2f}); cardOut(".c15", {d-.35:.2f});
""")

# 16 Ulefone lower third (S45)
s, e = span(45, a=0.3, b=0.3); d = e - s
add("g16", s, e, f"""
<div class="card L c16" style="width:560px;{LOWER}">
 <div class="k">Rugged phones</div>
 <div class="t" style="font-size:60px">Ulefone</div>
</div>""", f"""cardIn(".c16", 0); cardOut(".c16", {d-.35:.2f});""")

# 17 Projector phone lower third (S47)
s, e = span(47, a=0.2, b=0.2); d = e - s
add("g17", s, e, f"""
<div class="card L c17" style="width:620px;{LOWER}">
 <div class="k">Wait, what?</div>
 <div class="t" style="font-size:52px">A phone with a projector</div>
</div>""", f"""cardIn(".c17", 0); cardOut(".c17", {d-.35:.2f});""")

# 18 Durabook lower third + chip (S49-S50)
s, e = span(49, 50, a=0.2, b=0.3); d = e - s
add("g18", s, e, f"""
<div class="card L c18" style="width:600px;{LOWER}">
 <div class="k">Rugged laptops</div>
 <div class="t" style="font-size:60px">Durabook</div>
 <span class="chip blue x18" style="margin-top:12px">Multi-display</span>
</div>""", f"""cardIn(".c18", 0); pop(".x18", .8); cardOut(".c18", {d-.35:.2f});""")

# 19 Speed test numbers, as shown on the screen (S51)
s, e = span(51, a=0.1, b=0.1); d = e - s
add("g19", s, e, """
<div class="card R c19" style="width:520px;top:200px">
 <div class="k">du speed test · on screen</div>
 <div class="row q1" style="margin-top:2px"><span class="t" style="font-size:72px">5,049</span><span class="s">Mbps ↓</span></div>
 <div class="row q2"><span class="t" style="font-size:44px;color:#55555c">212</span><span class="s">Mbps ↑</span></div>
</div>""", f"""cardIn(".c19", 0); rise(".q1", .3); rise(".q2", .8); cardOut(".c19", {d-.35:.2f});""")

# 20 Main stage lower third (S54)
s, e = span(54, a=0.4, b=0.4); d = e - s
add("g20", s, e, f"""
<div class="card L c20" style="width:640px;{LOWER}">
 <div class="k">Main stage talk</div>
 <div class="t" style="font-size:52px">The Global Reset 2027</div>
 <div class="s">through a new lens</div>
</div>""", f"""cardIn(".c20", 0); cardOut(".c20", {d-.35:.2f});""")

# 21 Cookie room (S58-S59)
s, e = span(58, 59); d = e - s
add("g21", s, e, """
<div class="card L c21" style="width:600px">
 <div class="k">Inside the cookie room</div>
 <div class="row q1"><span class="chip blue" style="opacity:1">1</span><span class="s" style="color:#1A191A">Sound + light therapy</span></div>
 <div class="row q2"><span class="chip blue" style="opacity:1">2</span><span class="s" style="color:#1A191A">Talk to your future</span></div>
 <div class="row q3"><span class="chip blue" style="opacity:1">3</span><span class="s" style="color:#1A191A">Very emotional</span></div>
</div>""", f"""
cardIn(".c21", .1); slide(".q1", .5); slide(".q2", {rin(59) - s + 0.2:.2f}); slide(".q3", {rin(59) - s + 3.0:.2f}); cardOut(".c21", {d-.4:.2f});
""")

# 22 What the cookie said (S61)
s, e = span(61, a=2.5); d = e - s
add("g22", s, e, """
<div class="card L c22" style="width:560px">
 <div class="k">Inside my cookie</div>
 <div style="margin-top:8px"><span class="chip x0">My future</span><span class="chip x1">Patience</span><span class="chip blue x2">Kindness</span></div>
</div>""", f"""cardIn(".c22", 0); pop(".x0", 1.2); pop(".x1", 2.6); pop(".x2", 4.0); cardOut(".c22", {d-.4:.2f});""")

# 23 Saturated: the same SaaS again (S65-S66)
s, e = span(65, 66); d = e - s
off = rin(66) - s
add("g23", s, e, """
<div class="card L c23" style="width:600px">
 <div class="k">Very saturated</div>
 <div class="t" style="font-size:52px">Same SaaS, again</div>
 <div class="row q1"><span class="chip" style="opacity:1">CRM</span><span class="t" style="font-size:44px;color:#E5484D">×10</span></div>
 <div class="row q2"><span class="chip" style="opacity:1">Lead gen</span><span class="t" style="font-size:44px;color:#E5484D">×10</span></div>
 <div class="row q3"><span class="chip" style="opacity:1">HRM</span><span class="t" style="font-size:44px;color:#E5484D">×10</span></div>
</div>""", f"""
cardIn(".c23", .2); slide(".q1", {off + 0.3:.2f}); slide(".q2", {off + 2.8:.2f}); slide(".q3", {off + 6.0:.2f}); cardOut(".c23", {d-.4:.2f});
""")

# 24 Software vs hardware (S68-S70)
s, e = span(68, 70, a=1.0); d = e - s
add("g24", s, e, """
<div class="card L c24" style="width:620px">
 <div class="k">What I noticed</div>
 <div class="row q1"><span class="chip blue" style="opacity:1">Software</span><span class="s" style="color:#1A191A">most Indian startups</span></div>
 <div class="row q2"><span class="chip" style="opacity:1">Hardware</span><span class="s" style="color:#1A191A">Japan, Korea & more</span></div>
</div>""", f"""
cardIn(".c24", .2); slide(".q1", .8); slide(".q2", {rin(69) - s + 0.4:.2f}); cardOut(".c24", {d-.4:.2f});
""")

# 25 See you next year (S71, banner in shot)
s, e = span(71, a=0.1, b=0.05); d = e - s
add("g25", s, e, """
<div class="card R c25" style="width:520px;top:auto;bottom:160px">
 <div class="k">See you next year</div>
 <div class="t" style="font-size:56px">06–09 Dec 2027</div>
</div>""", f"""cardIn(".c25", 0); cardOut(".c25", {d-.3:.2f});""")

# ---------------- write the project ----------------
import re
segs, off = [], 0.0
hosts = []
for g in G:
    dur = round(g["end"] - g["start"], 3)
    rel = lambda m: f'{float(m.group(1)) - g["start"]:.3f}'
    js = re.sub(r"\{(\d+\.\d+)\}", rel, g["js"])
    scene = f"""<template>
  <style>{FONTS}{CSS.replace('#root', '#' + g['id'])}</style>
  <div id="{g['id']}" data-composition-id="{g['id']}" data-width="1920" data-height="1080" data-layout-allow-overlap>
{g['html']}
  </div>
  <script>{JS.replace('#ID', '#' + g['id'])}{js}
    window.__timelines["{g['id']}"] = tl;
  </script>
</template>
"""
    open(f"compositions/{g['id']}.html", "w", encoding="utf-8").write(scene)
    hosts.append(f'      <div id="{g["id"]}" data-composition-id="{g["id"]}" data-composition-src="compositions/{g["id"]}.html" '
                 f'data-start="{off:.3f}" data-duration="{dur:.3f}" data-track-index="{len(hosts) % 3 + 1}" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    segs.append(dict(id=g["id"], mg_start=round(off, 3), dur=dur, at=g["start"]))
    off += dur
total = round(off, 3)
index = f"""<!doctype html>
<html>
  <head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><style>html,body{{margin:0;background:transparent}}</style></head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080" data-fps="30">
{chr(10).join(hosts)}
    </div>
    <script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
  </body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(index)
json.dump(segs, open("segments.json", "w"), indent=1)
print(f"{len(G)} scenes, {total:.2f} s of graphics")
