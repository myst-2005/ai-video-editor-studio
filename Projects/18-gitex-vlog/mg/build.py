"""Motion graphics for the GITEX vlog: one HyperFrames scene per face-filling 'explaining' shot.
Scenes are laid back to back on one transparent timeline (mg/index.html) and rendered once to WebM
with alpha; mg/segments.json maps each scene's slot in that render to its time in the vlog.
All times below are the vlog's own (record) times, from the ElevenLabs word timings."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)

CSS = """
#root{position:absolute;inset:0;font-family:'Inter',sans-serif;color:#1A191A}
.card{position:absolute;top:290px;background:#fff;border:3px solid #2C6CC5;border-radius:24px;
 box-shadow:0 0 0 7px rgba(5,130,249,.16),0 26px 70px rgba(0,0,0,.38);padding:30px 38px 34px;opacity:0}
.L{left:96px}.R{right:96px}
.k{font-weight:700;font-size:28px;letter-spacing:.14em;color:#0582F9;text-transform:uppercase;margin-bottom:10px}
.t{font-weight:900;font-size:58px;line-height:1.04;letter-spacing:-.01em}
.s{font-weight:700;font-size:30px;color:#55555c}
.chip{display:inline-block;font-weight:700;font-size:28px;padding:10px 20px;border-radius:999px;background:#EEF4FD;
 color:#1A191A;margin:0 10px 12px 0;opacity:0}
.blue{background:#0582F9!important;color:#fff!important}
.stamp{position:absolute;font-weight:900;font-size:30px;letter-spacing:.06em;color:#fff;background:#E5484D;
 padding:8px 18px;border-radius:12px;opacity:0}
.ok{background:#1DB954}
.row{display:flex;align-items:center;gap:18px;margin-top:16px;opacity:0}
.bar{position:relative;height:18px;border-radius:9px;background:#E6EAF0;overflow:hidden}
.fill{position:absolute;left:0;top:0;bottom:0;width:100%;background:#0582F9;border-radius:9px;transform-origin:0 50%}
.ml{font-family:'Nirmala UI','Inter',sans-serif}
"""
FONTS = "@font-face{font-family:'Nirmala UI';src:local('Nirmala UI'),local('NirmalaUI');}"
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

G = []   # (id, start, end, html, js) — js uses rel(t) via {T:abs} placeholders resolved below
def add(gid, start, end, html, js):
    G.append(dict(id=gid, start=start, end=end, html=html, js=js))

# 1 Today -> GITEX (22.63-27.83, face right -> card left)
add("g01", 22.63, 27.83, """
<div class="card L c1" style="width:620px">
 <div class="k">Today's destination</div>
 <svg width="540" height="70" style="display:block;margin:6px 0 4px">
  <circle cx="14" cy="40" r="10" fill="#0582F9"/>
  <path class="route" d="M28 40 C 160 -4, 330 84, 500 34" fill="none" stroke="#0582F9" stroke-width="5" stroke-dasharray="14 10" stroke-linecap="round"/>
 </svg>
 <svg class="pin" width="46" height="60" viewBox="0 0 46 60" style="position:absolute;right:34px;top:42px;opacity:0">
  <path d="M23 2C11 2 3 11 3 22c0 15 20 34 20 34s20-19 20-34C43 11 35 2 23 2z" fill="#E5484D"/><circle cx="23" cy="22" r="8" fill="#fff"/></svg>
 <div class="t tt">GITEX GLOBAL <span style="color:#0582F9">2026</span></div>
 <div class="s ss" style="margin-top:6px">Dubai</div>
</div>""", """
cardIn(".c1", {25.70});
tl.fromTo(R(".route"), {strokeDashoffset:600, opacity:0}, {strokeDashoffset:0, opacity:1, duration:1.0, ease:"power2.inOut"}, {25.80});
tl.fromTo(R(".pin"), {opacity:0, y:-30}, {opacity:1, y:0, duration:.4, ease:"bounce.out"}, {26.70});
rise(".tt", {26.10}); rise(".ss", {26.75});
cardOut(".c1", {27.45});
""")

# 2 Step one: getting there (40.33-42.97)
add("g02", 40.33, 44.10, """
<div class="card L c2" style="width:560px">
 <div class="k">Step 1</div>
 <div class="t">Get there</div>
 <div class="bar" style="width:480px;margin-top:22px"><div class="fill f2"></div></div>
 <div class="s" style="margin-top:10px;font-size:28px">loading…</div>
 <div class="stamp st2" style="right:-26px;top:-22px;transform:rotate(-6deg)">IT'S A TASK</div>
</div>""", """
cardIn(".c2", {40.40});
fill(".f2", {40.70}, 0, .22, 1.6);
pop(".st2", {42.45});
cardOut(".c2", {43.70});
""")

# 3 You are here: inside GITEX (50.20-54.43)
add("g03", 50.20, 54.43, """
<div class="card L c3" style="width:560px;top:330px">
 <div style="display:flex;align-items:center;gap:26px">
  <div style="position:relative;width:90px;height:90px">
   <div class="ring r1" style="position:absolute;inset:0;border-radius:50%;border:4px solid #0582F9;opacity:0"></div>
   <div class="ring r2" style="position:absolute;inset:0;border-radius:50%;border:4px solid #0582F9;opacity:0"></div>
   <div style="position:absolute;left:29px;top:29px;width:32px;height:32px;border-radius:50%;background:#0582F9"></div>
  </div>
  <div><div class="k">You are here</div><div class="t">Inside GITEX</div></div>
 </div>
</div>""", """
cardIn(".c3", {50.90});
[0,1,2].forEach(i => { tl.fromTo(R(".r1"), {scale:.4, opacity:.9}, {scale:1.5, opacity:0, duration:1.1, ease:"power1.out"}, {51.2} + i*1.0);
                       tl.fromTo(R(".r2"), {scale:.4, opacity:.9}, {scale:1.5, opacity:0, duration:1.1, ease:"power1.out"}, {51.7} + i*1.0); });
cardOut(".c3", {54.05});
""")

# 4 a whole cinema -> cool things ahead (64.83-70.43)
frames = "".join(f'<div style="flex:0 0 120px;height:76px;border-radius:8px;background:linear-gradient(135deg,#2C6CC5,#0582F9 {30+i*7}%,#9CC8FF)"></div>' for i in range(12))
holes = "".join('<div style="flex:0 0 18px;height:12px;border-radius:3px;background:#fff"></div>' for _ in range(40))
add("g04", 64.83, 70.43, f"""
<div class="card L c4a" style="width:640px">
 <div class="k">Show you everything?</div>
 <div style="position:relative;width:564px;height:128px;background:#1A191A;border-radius:12px;overflow:hidden;margin:8px 0 14px">
  <div class="strip" style="position:absolute;left:0;top:8px;display:flex;gap:14px">{holes}</div>
  <div class="strip" style="position:absolute;left:0;top:26px;display:flex;gap:12px">{frames}</div>
  <div class="strip" style="position:absolute;left:0;bottom:8px;display:flex;gap:14px">{holes}</div>
 </div>
 <div class="t ct" style="font-size:52px">= a whole cinema</div>
</div>
<div class="card L c4b" style="width:640px">
 <div class="k">Cool things ahead</div>
 <div class="row q1"><span class="chip blue" style="opacity:1">#1</span><span class="s" style="color:#1A191A">AI paper tablet</span></div>
 <div class="row q2"><span class="chip blue" style="opacity:1">#2</span><span class="s" style="color:#1A191A">Translator earbuds</span></div>
 <div class="row q3"><span class="chip blue" style="opacity:1">#3</span><span class="s" style="color:#1A191A">Robots everywhere</span></div>
 <div class="row q4"><span class="chip blue" style="opacity:1">#4</span><span class="s" style="color:#1A191A">Dubai Government</span></div>
</div>""", """
cardIn(".c4a", {64.95});
tl.fromTo(R(".strip"), {x:0}, {x:-420, duration:2.7, ease:"none"}, {64.95});
rise(".ct", {67.25});
hide(".c4a", {67.80});
cardIn(".c4b", {67.95});
slide(".q1", {68.50}); slide(".q2", {68.78}); slide(".q3", {69.06}); slide(".q4", {69.34});
cardOut(".c4b", {70.05});
""")

# 5 then vs now: it's all AI (70.43-79.37)
then = ["Phones", "Gadgets", "Telecom", "Gaming", "Cloud", "Security"]
chips = "".join(f'<span class="chip w{i}" style="position:relative"><span class="a">{w}</span><span class="b" style="position:absolute;left:0;right:0;text-align:center;opacity:0">AI</span></span>' for i, w in enumerate(then))
add("g05", 70.43, 79.37, f"""
<div class="card L c5" style="width:600px">
 <div style="position:relative;height:30px"><div class="k kt" style="position:absolute">GITEX before</div><div class="k kn" style="position:absolute;opacity:0">GITEX now</div></div>
 <div style="position:relative;height:66px;margin-bottom:18px"><div class="t ta" style="position:absolute;font-size:46px">Lots of technologies</div>
 <div class="t tb" style="position:absolute;font-size:46px;color:#0582F9;opacity:0">It's all AI</div></div>
 <div style="width:540px">{chips}</div>
</div>""", """
cardIn(".c5", {71.30});
[0,1,2,3,4,5].forEach(i => pop(".w"+i, {73.95} + i*0.16));
hide(".kt", {77.20}, .15); rise(".kn", {77.30}); hide(".ta", {78.05}, .12); pop(".tb", {78.15}, .3);
[0,1,2,3,4,5].forEach(i => {
  const t = {77.45} + i*0.12;
  tl.fromTo(R(".w"+i+" .a"), {opacity:1}, {opacity:0, duration:.12, immediateRender:false}, t);
  tl.fromTo(R(".w"+i+" .b"), {opacity:0}, {opacity:1, duration:.12}, t);
  tl.fromTo(R(".w"+i), {backgroundColor:"#EEF4FD", color:"#1A191A", scale:1}, {backgroundColor:"#0582F9", color:"#ffffff", scale:1.08, duration:.18, ease:"back.out(3)"}, t);
});
cardOut(".c5", {78.98});
""")

# 6 translator earbuds: same language (105.03-108.17)
add("g06", 105.03, 108.17, """
<div class="card L c6" style="width:640px">
 <div class="k">Translator earbuds</div>
 <div style="display:flex;align-items:center;gap:20px;margin-top:10px">
  <div class="bub b1" style="opacity:0;background:#EEF4FD;border-radius:22px 22px 22px 6px;padding:16px 24px;font-weight:900;font-size:40px">Hello!</div>
  <svg class="arr" width="70" height="40" style="opacity:0"><path d="M6 14h52l-10-9M64 28H12l10 9" stroke="#0582F9" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
  <div class="bub b2 ml" style="opacity:0;background:#0582F9;color:#fff;border-radius:22px 22px 6px 22px;padding:16px 24px;font-weight:700;font-size:38px">നമസ്കാരം!</div>
 </div>
 <div class="s s6" style="margin-top:18px;opacity:0">You both hear your own language</div>
</div>""", """
cardIn(".c6", {105.10});
pop(".b1", {105.35}); rise(".arr", {105.80}); pop(".b2", {106.10});
rise(".s6", {106.60});
cardOut(".c6", {107.80});
""")

# 7 not even one pavilion -> shock meter (145.93-157.90, face left -> card right)
ticks = "".join(f'<line x1="200" y1="30" x2="200" y2="44" stroke="#C5CCD8" stroke-width="4" transform="rotate({a} 200 200)"/>' for a in range(-80, 81, 20))
add("g07", 145.93, 157.90, f"""
<div class="card R c7a" style="width:600px">
 <div class="k">Progress so far</div>
 <div class="row p1"><div style="width:190px" class="s">1 pavilion</div><div class="bar" style="width:240px"><div class="fill pf1"></div></div><span class="chip x1" style="background:#FDE8E8;color:#E5484D;margin:0">✗</span></div>
 <div class="row p2"><div style="width:190px" class="s">1 hall</div><div class="bar" style="width:240px"><div class="fill pf2"></div></div><span class="chip x2" style="background:#FDE8E8;color:#E5484D;margin:0">✗</span></div>
 <div class="s" style="margin-top:16px;font-size:28px">not even one finished</div>
</div>
<div class="card R c7b" style="width:600px">
 <div class="k">Shock meter</div>
 <svg width="400" height="215" viewBox="0 0 400 215" style="display:block;margin:0 auto">
  <path d="M40 200 A160 160 0 0 1 360 200" fill="none" stroke="#E6EAF0" stroke-width="26" stroke-linecap="round"/>
  <path class="arc" d="M40 200 A160 160 0 0 1 360 200" fill="none" stroke="#E5484D" stroke-width="26" stroke-linecap="round" stroke-dasharray="503" stroke-dashoffset="503"/>
  {ticks}
  <g class="needle"><line x1="200" y1="200" x2="200" y2="62" stroke="#1A191A" stroke-width="8" stroke-linecap="round"/></g>
  <circle cx="200" cy="200" r="16" fill="#1A191A"/>
 </svg>
 <div class="lv" style="position:relative;height:56px;margin-top:6px;text-align:center">
  <div class="t la" style="position:absolute;left:0;right:0;font-size:44px">literally</div>
  <div class="t lb" style="position:absolute;left:0;right:0;font-size:44px;opacity:0">so, so, so…</div>
  <div class="t lc" style="position:absolute;left:0;right:0;font-size:48px;opacity:0;color:#E5484D">SHOCKING</div></div>
 <div class="stamp st7" style="left:50%;top:-24px;margin-left:-150px;width:300px;text-align:center">OFF THE CHARTS</div>
</div>""", """
cardIn(".c7a", {146.05});
slide(".p1", {146.30}); fill(".pf1", {146.40}, 0, .62, .9); pop(".x1", {147.45});
slide(".p2", {149.10}); fill(".pf2", {149.20}, 0, .35, .7); pop(".x2", {150.10});
hide(".c7a", {151.20});
cardIn(".c7b", {151.40});
const hits = [{152.70}, {153.34}, {153.80}, {154.42}, {154.84}, {155.44}];
const ang  = [-55, -30, -8, 14, 34, 52];
tl.set(R(".needle"), {svgOrigin:"200 200", rotation:-85}, {151.40});
hits.forEach((t, i) => {
  tl.to(R(".needle"), {rotation:ang[i], duration:.28, ease:"back.out(2.4)"}, t);
  tl.to(R(".arc"), {strokeDashoffset:503 - 503*(ang[i]+90)/180, duration:.28, ease:"power2.out"}, t);
  tl.fromTo(R(".lv"), {scale:1.18}, {scale:1, duration:.25, ease:"power2.out"}, t);
});
hide(".la", {154.30}, .12); tl.fromTo(R(".lb"), {opacity:0}, {opacity:1, duration:.12}, {154.42});
tl.to(R(".needle"), {rotation:88, duration:.35, ease:"elastic.out(1.2,.4)"}, {157.20});
tl.to(R(".arc"), {strokeDashoffset:0, duration:.3}, {157.20});
hide(".lb", {157.10}, .1); pop(".lc", {157.22}, .25);
pop(".st7", {157.24}, .25);
cardOut(".c7b", {157.55});
""")

# 8 South hall done -> North (171.33-175.43, face left -> card right)
add("g08", 171.33, 175.43, """
<div class="card R c8" style="width:520px;top:330px">
 <div class="k">Hall by hall</div>
 <div style="display:flex;align-items:center;gap:26px;margin-top:8px">
  <div style="width:96px;height:96px;border-radius:50%;border:4px solid #E6EAF0;position:relative">
   <svg class="arw" width="96" height="96" viewBox="0 0 96 96" style="position:absolute;left:-4px;top:-4px"><path d="M48 14 L64 52 L48 44 L32 52 Z" fill="#0582F9"/></svg>
   <div style="position:absolute;top:-30px;left:36px;font-weight:900;font-size:20px;color:#0582F9">N</div>
  </div>
  <div>
   <div class="row h1" style="margin-top:0"><span class="t" style="font-size:40px">South Hall</span><span class="chip ok cs" style="background:#1DB954;color:#fff;margin:0;padding:6px 14px">✓ done</span></div>
   <div class="row h2"><span class="t" style="font-size:40px;color:#0582F9">North Hall</span><span class="chip nx blue" style="margin:0;padding:6px 14px">next</span></div>
  </div>
 </div>
</div>""", """
cardIn(".c8", {171.95});
tl.set(R(".arw"), {svgOrigin:"48 48", rotation:180}, {171.95});
slide(".h1", {172.05}); pop(".cs", {172.55});
tl.to(R(".arw"), {rotation:0, duration:.7, ease:"back.out(1.6)"}, {173.70});
slide(".h2", {174.05}); pop(".nx", {174.20});
cardOut(".c8", {175.05});
""")

# 9 CRM = lots of competition (181.07-189.10)
tiles = "".join(f'<div class="tile k{i}" style="opacity:0;width:96px;height:58px;border-radius:12px;background:{"#0582F9" if i == 0 else "#EEF4FD"};color:{"#fff" if i == 0 else "#2C6CC5"};font-weight:900;font-size:22px;display:flex;align-items:center;justify-content:center">CRM</div>' for i in range(20))
add("g09", 181.07, 189.10, f"""
<div class="card L c9" style="width:620px">
 <div class="k">If your product is a CRM…</div>
 <div style="display:grid;grid-template-columns:repeat(5,96px);gap:12px;margin-top:12px">{tiles}</div>
 <div class="stamp st9" style="right:-24px;bottom:-22px;transform:rotate(-4deg)">A LOT OF COMPETITION</div>
</div>""", """
cardIn(".c9", {181.30});
tl.fromTo(R(".k0"), {opacity:0, scale:.5}, {opacity:1, scale:1.12, duration:.35, ease:"back.out(2)"}, {183.40});
tl.to(R(".k0"), {scale:1, duration:.2}, {183.80});
const order = [7,3,12,1,18,9,14,5,16,2,11,19,6,13,4,17,8,15,10];
order.forEach((n, i) => pop(".k"+n, {186.45} + i*0.07, .26));
pop(".st9", {188.20});
cardOut(".c9", {188.72});
""")

# 10 what I saw most (189.10-200.93)
add("g10", 189.10, 200.93, """
<div class="card L c10" style="width:600px">
 <div class="k">What I saw most</div>
 <div class="row m1"><span class="t" style="font-size:44px">CRMs</span><span class="chip blue lot1" style="margin:0">loads</span></div>
 <div class="row m2"><span class="t" style="font-size:44px">AI voice agents</span><span class="chip blue lot2" style="margin:0">loads</span></div>
 <div class="row m3"><span class="t" style="font-size:44px">AI agents</span><span class="chip blue lot3" style="margin:0">loads</span></div>
 <div class="dv" style="height:3px;background:#E6EAF0;margin:22px 0 4px;transform-origin:0 50%"></div>
 <div class="row m4"><span class="s" style="font-size:28px">The rest:</span><span class="t" style="font-size:44px">mostly hardware</span></div>
</div>""", """
cardIn(".c10", {189.20});
slide(".m1", {190.20}); pop(".lot1", {191.50});
slide(".m2", {193.15}); pop(".lot2", {194.80});
slide(".m3", {195.45}); pop(".lot3", {196.30});
tl.fromTo(R(".dv"), {scaleX:0}, {scaleX:1, duration:.4, ease:"power2.out"}, {198.80});
slide(".m4", {199.15});
cardOut(".c10", {200.55});
""")

# 11 to AI-creative critics: look at this (214.57-220.30)
add("g11", 214.57, 220.30, """
<div class="card L c11" style="width:560px">
 <div class="k">To everyone still criticising</div>
 <div class="t">AI creatives</div>
 <div class="s s11" style="margin-top:16px;opacity:0">I have one thing to say:</div>
 <div class="t lk" style="margin-top:8px;color:#0582F9;opacity:0">Look at this <span class="ar" style="display:inline-block">→</span></div>
</div>""", """
cardIn(".c11", {215.35});
rise(".s11", {217.75});
pop(".lk", {219.50});
tl.fromTo(R(".ar"), {x:0}, {x:18, duration:.25, ease:"power2.inOut", yoyo:true, repeat:1}, {219.85});
cardOut(".c11", {219.93});
""")

# 12 can't cover it in one day: 2-3 days (231.03-242.50)
def day(i, label):
    return f'<div class="day d{i}" style="opacity:0;position:relative;width:150px;height:150px;border-radius:18px;background:#EEF4FD;display:flex;flex-direction:column;align-items:center;justify-content:center"><div class="k" style="margin:0;font-size:26px;color:inherit;opacity:.75">Day</div><div class="t" style="font-size:70px">{label}</div></div>'
add("g12", 231.03, 242.50, f"""
<div class="card L c12" style="width:600px">
 <div class="k">How long to see GITEX?</div>
 <div style="display:flex;gap:18px;margin-top:10px;position:relative">{day(1,'1')}{day(2,'2')}{day(3,'3')}
  <div class="stamp x12" style="left:20px;top:56px">✗ NOT ENOUGH</div></div>
 <div class="t ans" style="font-size:46px;margin-top:20px;opacity:0">2–3 days, at least</div>
</div>""", """
cardIn(".c12", {234.55});
pop(".d1", {234.90});
pop(".x12", {235.60});
hide(".x12", {236.85});
pop(".d2", {237.85}); pop(".d3", {238.20});
tl.fromTo(R(".d2, .d3"), {backgroundColor:"#EEF4FD", color:"#1A191A"}, {backgroundColor:"#0582F9", color:"#ffffff", duration:.3}, {238.45});
rise(".ans", {239.25});
cardOut(".c12", {242.10});
""")

# 13 Day 2 done; the future is really x3 great (250.93-260.53)
add("g13", 250.93, 260.53, """
<div class="card L c13a" style="width:520px">
 <div class="k">GITEX Global 2026</div>
 <div class="t" style="font-size:96px">Day 2</div>
 <div class="stamp ok st13" style="right:-20px;top:30px;transform:rotate(-8deg);font-size:34px">✓ DONE</div>
</div>
<div class="card L c13b" style="width:520px">
 <div class="k">The future is</div>
 <div class="t r1" style="opacity:0;font-size:40px;color:#9aa3b2">really,</div>
 <div class="t r2" style="opacity:0;font-size:48px;color:#6b7686">really,</div>
 <div class="t r3" style="opacity:0;font-size:56px;color:#2C6CC5">really</div>
 <div class="t gr" style="opacity:0;font-size:84px;color:#0582F9">great.</div>
</div>""", """
cardIn(".c13a", {252.30});
pop(".st13", {254.85});
hide(".c13a", {256.30});
cardIn(".c13b", {257.85});
rise(".r1", {258.95}); rise(".r2", {259.40}); rise(".r3", {259.76}); pop(".gr", {260.08}, .28);
""")

# 14 too many goodies (260.53-261.93) — continues straight on from g13's card
add("g14", 260.53, 261.93, """
<div class="card L c14" style="width:520px;opacity:1">
 <div class="k">Goodies collected</div>
 <div style="display:flex;align-items:flex-end;gap:14px;margin-top:6px">
  <svg width="90" height="96" viewBox="0 0 90 96"><path d="M12 30h66l-6 62H18z" fill="#0582F9"/><path d="M30 30c0-14 6-22 15-22s15 8 15 22" stroke="#2C6CC5" stroke-width="6" fill="none"/></svg>
  <div class="t g1" style="opacity:0;font-size:46px;color:#0582F9">+1</div><div class="t g2" style="opacity:0;font-size:46px;color:#0582F9">+1</div><div class="t g3" style="opacity:0;font-size:46px;color:#0582F9">+1</div>
  <div class="t g4" style="opacity:0;font-size:40px">too many</div>
 </div>
</div>""", """
tl.fromTo(R(".c14"), {opacity:0, y:20}, {opacity:1, y:0, duration:.22, ease:"power2.out"}, {260.53});
pop(".g1", {260.70}, .2); pop(".g2", {260.90}, .2); pop(".g3", {261.10}, .2); rise(".g4", {261.25});
cardOut(".c14", {261.60});
""")

# 15 air taxi: normal taxi -> flying version (261.93-270.33)
taxi = """<svg width="150" height="80" viewBox="0 0 150 80"><path d="M14 52 L28 26 Q32 18 42 18 H100 Q110 18 116 26 L132 52 Z" fill="#F5B700"/>
<rect x="8" y="48" width="134" height="18" rx="8" fill="#F5B700"/><rect x="58" y="8" width="34" height="12" rx="3" fill="#1A191A"/>
<path d="M40 26 H72 V46 H32 Z M78 26 H104 L116 46 H78 Z" fill="#cfe6ff"/><circle cx="38" cy="66" r="11" fill="#1A191A"/><circle cx="112" cy="66" r="11" fill="#1A191A"/></svg>"""
fly = """<svg width="170" height="96" viewBox="0 0 170 96"><rect class="rot" x="10" y="6" width="60" height="6" rx="3" fill="#2C6CC5"/><rect class="rot" x="100" y="6" width="60" height="6" rx="3" fill="#2C6CC5"/>
<line x1="40" y1="12" x2="52" y2="36" stroke="#2C6CC5" stroke-width="5"/><line x1="130" y1="12" x2="118" y2="36" stroke="#2C6CC5" stroke-width="5"/>
<path d="M24 66 L38 40 Q42 32 52 32 H118 Q128 32 134 40 L148 66 Z" fill="#0582F9"/><rect x="18" y="62" width="134" height="14" rx="7" fill="#0582F9"/>
<path d="M50 40 H82 V58 H42 Z M88 40 H120 L130 58 H88 Z" fill="#cfe6ff"/></svg>"""
add("g15", 261.93, 270.33, f"""
<div class="card L c15" style="width:640px">
 <div class="k">Air taxi</div>
 <div style="display:flex;align-items:flex-end;gap:22px;margin-top:4px">
  <div class="tx1" style="opacity:0;text-align:center">{taxi}<div class="s" style="font-size:28px">normal taxi</div></div>
  <div class="t ar15" style="opacity:0;font-size:56px;color:#0582F9;margin-bottom:34px">→</div>
  <div class="tx2" style="opacity:0;text-align:center"><div class="up">{fly}</div><div class="s" style="font-size:28px;color:#0582F9">flying version</div></div>
 </div>
 <div class="stamp big15" style="right:-22px;top:-22px;transform:rotate(-5deg)">IT'S BIG</div>
</div>""", """
cardIn(".c15", {262.00});
rise(".tx1", {264.80});
pop(".ar15", {266.85});
rise(".tx2", {267.25});
tl.fromTo(R(".up"), {y:24}, {y:-10, duration:1.1, ease:"power2.out"}, {267.30});
tl.fromTo(R(".rot"), {scaleX:1}, {scaleX:.25, duration:.08, yoyo:true, repeat:24, ease:"none", transformOrigin:"50% 50%"}, {267.30});
pop(".big15", {269.60});
cardOut(".c15", {269.95});
""")

# 16 very tired: energy low (270.33-274.67)
add("g16", 270.33, 274.67, """
<div class="card L c16" style="width:480px;top:330px">
 <div class="k">Energy level</div>
 <div style="display:flex;align-items:center;gap:22px;margin-top:8px">
  <div style="position:relative;width:210px;height:96px;border:7px solid #1A191A;border-radius:18px;padding:7px">
   <div class="bat" style="position:absolute;left:7px;top:7px;bottom:7px;width:182px;border-radius:9px;background:#1DB954;transform-origin:0 50%"></div>
   <div style="position:absolute;right:-22px;top:26px;width:12px;height:30px;border-radius:0 6px 6px 0;background:#1A191A"></div>
  </div>
  <div style="position:relative;width:150px;height:70px"><div class="t pa" style="position:absolute;font-size:60px">100%</div>
   <div class="t pb" style="position:absolute;font-size:60px;color:#E5484D;opacity:0">3%</div></div>
 </div>
</div>""", """
cardIn(".c16", {272.30});
tl.fromTo(R(".bat"), {scaleX:1, backgroundColor:"#1DB954"}, {scaleX:.04, backgroundColor:"#E5484D", duration:1.1, ease:"power2.in"}, {272.72});
hide(".pa", {273.30}, .15); pop(".pb", {273.42}, .3);
cardOut(".c16", {274.30});
""")

# 17 finally at the metro station (278.07-282.30)
add("g17", 278.07, 282.30, """
<div class="card L c17" style="width:600px">
 <div class="k">Finally</div>
 <svg width="520" height="70" viewBox="0 0 520 70" style="display:block;margin:12px 0 6px">
  <line x1="20" y1="34" x2="500" y2="34" stroke="#E6EAF0" stroke-width="12" stroke-linecap="round"/>
  <line class="trk" x1="20" y1="34" x2="500" y2="34" stroke="#E5484D" stroke-width="12" stroke-linecap="round" stroke-dasharray="480" stroke-dashoffset="480"/>
  <circle cx="20" cy="34" r="14" fill="#fff" stroke="#E5484D" stroke-width="6"/>
  <circle cx="500" cy="34" r="14" fill="#fff" stroke="#E5484D" stroke-width="6"/>
  <circle class="trn" cx="20" cy="34" r="9" fill="#1A191A"/>
 </svg>
 <div style="display:flex;justify-content:space-between"><span class="s">GITEX</span><span class="t" style="font-size:40px">Metro station <span class="ck" style="display:inline-block;color:#1DB954;opacity:0">✓</span></span></div>
</div>""", """
cardIn(".c17", {278.90});
tl.fromTo(R(".trk"), {strokeDashoffset:480}, {strokeDashoffset:0, duration:2.4, ease:"power1.inOut"}, {279.15});
tl.fromTo(R(".trn"), {x:0}, {x:480, duration:2.4, ease:"power1.inOut"}, {279.15});
pop(".ck", {281.80}, .25);
cardOut(".c17", {281.95});
""")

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
