import json,os,re,html
H=os.environ["HOME"]; E=json.load(open(H+"/work/edit/edl.json"))
TOTAL=round(E[-1]["rec_out"]+1.0,3)
beats={}
for p in E: beats.setdefault(p["beat"],[p["rec_in"],p["rec_out"]]); beats[p["beat"]][1]=p["rec_out"]
LAY={"B1":"A","B2":"A","B3":"B","B4":"A","B5":"A","B6a":"B","B6b":"C","B7":"C","B8":"A","B9":"A","B10":"B","B11":"D"}
TXT={
"B1":"When you use AI, you think your company's productivity goes up.",
"B2":"Even if it feels higher in the short term, that's an *illusion*.",
"B3":"I recently consulted for a company. Let me tell you the problem.",
"B4":"They gave every employee the ^maximum AI tool subscriptions.",
"B5":"But after a few months, the employees were completely *dependent* on these tools.",
"B6a":"They *outsourced* their thinking.",
"B6b":"And the company's productivity went way down, off the chart.",
"B7":"Look at the research: it's a real problem. It's called employee *de-skilling*.",
"B8":"You won't feel it in the short term, but in the *long_term* it hits your people and your company.",
"B9":"So set *guardrails*: decide when, and for which tasks, you use AI.",
"B10":"Before you adopt AI, really think about *where* you should use it.",
"B11":"If you want that insight, I can help you with it.",
}
CAPY={"A":1100,"B":1325,"C":1398,"D":1120}
words=[]  # (beat, word, kind, start)
chunks=[]
for b,(s,e) in beats.items():
    toks=TXT[b].split()
    w=[len(re.sub(r"[^\w]","",t))+2 for t in toks]; tot=sum(w); span=e-s-0.15
    t=s; seq=[]
    for tok,wt in zip(toks,w):
        kind="emph" if tok.startswith("*") else ("acc" if tok.startswith("^") else "n")
        clean=tok.strip("*^").replace("_"," ").replace("*","")
        seq.append([clean,kind,round(max(s,t-0.03),3)]); t+=span*wt/tot
    # chunking
    cur=[]
    for i,(wd,k,st) in enumerate(seq):
        cur.append((wd,k,st))
        txt=" ".join(x[0] for x in cur)
        nxt=seq[i+1][0] if i+1<len(seq) else None
        brk = wd[-1] in ",.:;?" or len(cur)>=3 or (nxt and len(txt+" "+nxt)>22) or nxt is None
        if brk:
            cend = seq[i+1][2] if nxt else e
            chunks.append(dict(beat=b,lay=LAY[b],words=cur,start=cur[0][2],end=round(cend,3))); cur=[]
# B11 captions stop when CTA appears
CTA_T=round(beats["B11"][0]+0.75,3)
for c in chunks:
    if c["beat"]=="B11": c["end"]=min(c["end"],TOTAL)
def esc(x): return html.escape(x)
def wtime(b,needle):
    for c in chunks:
        if c["beat"]!=b: continue
        for wd,k,st in c["words"]:
            if wd.lower().strip(",.:")==needle: return st
    raise Exception(needle)
T=lambda b:beats[b]
cap_html=[]; cap_js=[]
for i,c in enumerate(chunks):
    dark = c["lay"]=="A"
    spans=[]
    for j,(wd,k,st) in enumerate(c["words"]):
        cls={"emph":"w em","acc":"w acc","n":"w"}[k]
        spans.append(f'<span id="c{i}w{j}" class="{cls}">{esc(wd)}</span>')
        cap_js.append(f'tl.fromTo("#c{i}w{j}",{{opacity:0,filter:"blur(12px)",y:8}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.10,ease:"expo.out"}},{st});')
        if k=="emph": cap_js.append(f'tl.fromTo("#c{i}w{j}",{{scale:1}},{{scale:1.06,duration:0.12,ease:"power2.out",yoyo:true,repeat:1}},{st+0.02});')
    y=CAPY[c["lay"]]
    if c["beat"]=="B11": y=1120
    dur=round(c["end"]-c["start"],3)
    cap_html.append(f'<div id="cap{i}" class="clip cap {"dark" if dark else "light"}" data-start="{c["start"]}" data-duration="{dur}" data-track-index="9"><div class="capline" style="top:{y-60}px">{" ".join(spans)}</div></div>')

# --- graphics
g=[]; js=[]
b1s,b2e=T("B1")[0],T("B2")[1]
illu=wtime("B2","illusion"); tht=wtime("B2","that's")-0.4
g.append(f'''<div id="hook" class="clip" data-start="0" data-duration="{b2e}" data-track-index="2">
 <div id="t1" class="title1">Your AI Productivity Boost</div>
 <div id="tbox" class="tbox"><span id="tboxt">Is an Illusion</span></div>
 <div id="chart1" class="card" style="top:450px;height:560px">
  <div class="ch-h"><span>Team productivity</span><span class="muted">first 6 months</span></div>
  <svg viewBox="0 0 780 400" class="chart"><g class="grid"><line x1="40" y1="350" x2="760" y2="350"/><line x1="40" y1="250" x2="760" y2="250"/><line x1="40" y1="150" x2="760" y2="150"/><line x1="40" y1="50" x2="760" y2="50"/></g>
   <path id="c1real" d="M40 330 C160 300 220 240 300 200 S440 190 520 215 S680 270 760 300" pathLength="1" class="ln ghost"/>
   <path id="c1line" d="M40 330 C160 300 220 200 300 140 S460 70 560 50" pathLength="1" class="ln main"/>
   <text x="40" y="390" class="ax">Month 0</text><text x="380" y="390" class="ax">Month 3</text><text x="700" y="390" class="ax">Month 6</text>
   <g id="lbl1" class="tag"><rect x="440" y="70" width="170" height="44" rx="22"/><text x="525" y="99">short term</text></g>
   <g id="lbl2" class="tag dk"><rect x="600" y="230" width="140" height="44" rx="22"/><text x="670" y="259">reality</text></g>
  </svg></div></div>''')
js+=[f'tl.fromTo("#t1",{{opacity:0,y:10,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.2,ease:"expo.out"}},0.05);',
 f'tl.fromTo("#tbox",{{scaleX:0}},{{scaleX:1,duration:0.2,ease:"expo.out"}},0.25);',
 f'tl.fromTo("#tboxt",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:0.15}},0.42);',
 f'tl.fromTo("#chart1",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},0.7);',
 f'tl.fromTo("#c1line",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},1.0);',
 f'tl.fromTo("#lbl1",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.2}},2.4);',
 f'tl.to("#c1line",{{opacity:0.35,duration:0.15}},{illu});',
 f'tl.set("#c1line",{{attr:{{"stroke-dasharray":"0.018 0.014"}}}},{illu});',
 f'tl.fromTo("#c1real",{{strokeDashoffset:1,opacity:1}},{{strokeDashoffset:0,duration:0.8,ease:"power2.out"}},{tht});',
 f'tl.fromTo("#lbl2",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.2}},{tht+0.6});']
# B4 stack
s,e=T("B4")
rows=[("Chat assistant","Writing & answers"),("Code assistant","Engineering"),("Image generator","Design"),("Meeting notetaker","Every call")]
rh="".join(f'<div id="r{i}" class="row"><div class="ic">{"✦◆▲●"[i]}</div><div class="rt"><b>{a}</b><span>{b}</span></div><div class="pill">MAX PLAN</div></div>' for i,(a,b) in enumerate(rows))
g.append(f'<div id="stack" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2"><div id="stackc" class="card" style="top:170px;height:840px"><div class="ch-h"><span>Company AI stack</span><span class="muted">per employee</span></div>{rh}<div id="sfoot" class="footbar"><span>Every employee</span><b>Unlimited AI</b></div></div></div>')
js+=[f'tl.fromTo("#stackc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{s});']+[f'tl.fromTo("#r{i}",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.15}},{s+0.35+i*0.3});' for i in range(4)]+[f'tl.fromTo("#sfoot",{{opacity:0}},{{opacity:1,duration:0.15}},{wtime("B4","maximum")+0.3});']
# B5 reliance
s,e=T("B5"); dep=wtime("B5","dependent")
g.append(f'''<div id="rel" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2"><div id="relc" class="card" style="top:170px;height:840px">
<div class="ch-h"><span>Reliance on AI</span><span id="mon" class="muted">Month 1</span></div>
<div class="bignum"><span id="pct">20</span><small>%</small></div>
<div class="bar"><div id="barf" class="barf"></div></div>
<div class="months">{"".join(f'<span id="m{i}">M{i}</span>' for i in range(1,7))}</div>
<div class="note">of daily work handed to AI tools</div></div></div>''')
js+=[f'tl.fromTo("#relc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{s});',
 f'var pc={{v:20}}; tl.to(pc,{{v:96,duration:{round(dep-s-0.3,2)},ease:"power1.in",onUpdate:function(){{document.getElementById("pct").textContent=Math.round(pc.v);}}}},{s+0.3});',
 f'tl.fromTo("#barf",{{scaleX:0.2}},{{scaleX:0.96,duration:{round(dep-s-0.3,2)},ease:"power1.in"}},{s+0.3});',
 f'var mc={{v:1}}; tl.to(mc,{{v:6,duration:{round(dep-s-0.3,2)},ease:"none",onUpdate:function(){{document.getElementById("mon").textContent="Month "+Math.round(mc.v);}}}},{s+0.3});']+[f'tl.fromTo("#m{i}",{{color:"#9AA0A6"}},{{color:"#0582F9",duration:0.1}},{round(s+0.3+(dep-s-0.3)*(i-1)/5,2)});' for i in range(1,7)]
# B6b crash chart (C)
s,e=T("B6b")
g.append(f'''<div id="crash" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2" data-layout-allow-overflow><div id="crashc" class="card" style="top:256px;height:1020px;overflow:visible">
<div class="ch-h"><span>Team productivity</span><span class="muted">after 6 months</span></div>
<svg viewBox="0 0 780 760" class="chart" style="overflow:visible;height:820px"><g class="grid"><line x1="40" y1="700" x2="760" y2="700"/><line x1="40" y1="500" x2="760" y2="500"/><line x1="40" y1="300" x2="760" y2="300"/><line x1="40" y1="100" x2="760" y2="100"/></g>
<path id="c2" d="M40 520 C140 420 220 260 320 200 S440 190 500 300 S600 760 700 960" pathLength="1" class="ln main"/>
<g id="otc" class="tag red"><rect x="430" y="120" width="250" height="52" rx="26"/><text x="555" y="155">off the chart</text></g></svg></div></div>''')
js+=[f'tl.fromTo("#crashc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{s});',
 f'tl.fromTo("#c2",{{strokeDashoffset:1,stroke:"#121214"}},{{strokeDashoffset:0,duration:2.0,ease:"power2.in"}},{s+0.3});',
 f'tl.to("#c2",{{stroke:"#C2410C",duration:0.3}},{s+1.3});',
 f'tl.fromTo("#otc",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.2}},{wtime("B6b","off")});']
# B7 definition (C)
s,e=T("B7"); ds=wtime("B7","de-skilling")
g.append(f'''<div id="defn" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2"><div id="defc" class="card" style="top:256px;height:1020px">
<div class="eyebrow">RESEARCH TERM</div><div id="dtitle" class="dtitle">Employee<br>de-skilling</div><div class="rule"></div>
<p class="dtext">When people hand their tasks to AI, <span class="hl"><span id="hlbg" class="hlbg"></span><span class="hlt">the skills they stop using fade.</span></span></p></div></div>''')
js+=[f'tl.fromTo("#defc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{s});',
 f'tl.fromTo("#dtitle",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:0.25}},{s+0.35});',
 f'tl.fromTo("#hlbg",{{scaleX:0}},{{scaleX:1,duration:0.3,ease:"none"}},{ds+0.45});']
# B8 short vs long
s,e=T("B8"); lt=wtime("B8","long term")
g.append(f'''<div id="sl" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2"><div id="slc" class="card" style="top:170px;height:840px">
<div class="cols"><div id="col1" class="col"><div class="colh">Short term</div><div class="mark ok">✓</div><div class="colt">Feels faster</div></div>
<div class="vsep"></div><div id="col2" class="col"><div class="colh">Long term</div><div class="mark no">✕</div><div class="colt">Skills fade<br>Output drops</div></div></div></div></div>''')
js+=[f'tl.fromTo("#slc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{s});',
 f'tl.fromTo("#col1",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.2}},{s+0.5});',
 f'tl.fromTo("#col2",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.2}},{lt});']
# B9 guardrails
s,e=T("B9"); gr=wtime("B9","guardrails")
L1=["First drafts","Summaries","Repetitive tasks"]; L2=["Decisions","Strategy","Core skills"]
li=lambda pre,L,cls:"".join(f'<div id="{pre}{i}" class="li"><span class="dot {cls}">{"✓" if cls=="ok" else "●"}</span>{x}</div>' for i,x in enumerate(L))
g.append(f'''<div id="gr" class="clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="2"><div id="grc" class="card" style="top:170px;height:840px">
<div class="ch-h"><span>AI guardrails</span><span class="muted">decide first</span></div>
<div class="sec">Use AI for</div>{li("ga",L1,"ok")}<div class="sec" style="margin-top:34px">Keep it human</div>{li("gb",L2,"hu")}</div></div>''')
js+=[f'tl.fromTo("#grc",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{gr-0.2});']+[f'tl.fromTo("#ga{i}",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.15}},{round(gr+1.2+i*0.6,2)});' for i in range(3)]+[f'tl.fromTo("#gb{i}",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.15}},{round(gr+3.6+i*0.6,2)});' for i in range(3)]
# B11 CTA
s,e=T("B11")
g.append(f'''<div id="cta" class="clip" data-start="{CTA_T}" data-duration="{round(TOTAL-CTA_T,3)}" data-track-index="3"><div id="ctak" class="ctak">comment</div><div id="ctaw" class="ctaw">&ldquo;INSIGHT&rdquo;</div></div>''')
js+=[f'tl.fromTo("#ctak",{{opacity:0,filter:"blur(10px)"}},{{opacity:0.9,filter:"blur(0px)",duration:0.15}},{CTA_T});',
 f'tl.fromTo("#ctaw",{{opacity:0,filter:"blur(12px)",y:8}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.15,ease:"expo.out"}},{CTA_T+0.15});']

CSS=open(H+"/work/edit/style.css").read()
doc=f'''<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8"><title>AI Illusion Reel</title>
<script src="assets/vendor/gsap.min.js"></script><style>{CSS}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{"".join(g)}
{"".join(cap_html)}
</div>
<script>(function(){{const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
{chr(10).join(cap_js)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;}})();</script></body></html>'''
open(H+"/work/hf/index.html","w").write(doc)
# sfx cue list
cues=[("hit",0.0,-18)]
cues+=[("tick",round(illu,3),-24)]
for b in ["B3","B6a","B10"]: cues.append(("whoosh",T(b)[0],-21))
cues+=[("tick",T("B4")[0]+0.35,-24),("tick",T("B4")[0]+0.65,-24),("hit",T("B6b")[0]+1.3,-20),("tick",ds+0.45,-24),("hit",gr-0.2,-20),("tick",gr+1.2,-24),("tick",gr+3.6,-24),("whoosh",CTA_T+0.15,-21)]
json.dump(dict(total=TOTAL,cues=cues,chunks=chunks),open(H+"/work/edit/cues.json","w"),indent=1)
print("TOTAL",TOTAL,"chunks",len(chunks),"cues",len(cues))
