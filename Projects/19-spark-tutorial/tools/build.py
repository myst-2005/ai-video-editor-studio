"""Builds the Spark tutorial film (HyperFrames, 1920x1080) from vo/*.json word timings and rec/*.json click marks.
usage: python -X utf8 tools/build.py   -> film/index.html, film/assets/rec/*.mp4 (copied), data/timeline.json (for the mix)"""
import json, pathlib, re, shutil, random, html

R = pathlib.Path(__file__).resolve().parent.parent
F = R / "film"; (F / "assets/rec").mkdir(parents=True, exist_ok=True)
LINES = json.loads((R / "data/lines.json").read_text(encoding="utf-8"))
VO = {i: json.loads((R / f"vo/line{i:02d}.json").read_text(encoding="utf-8")) for i in range(1, len(LINES) + 1)}
REC = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (R / "rec").glob("s*.json")}

# ---------------- voice timeline ----------------
SECTIONS = [("hook", [1, 2]), ("intro", [3]), ("ch1", [4, 5]), ("ch2", [6, 7]), ("ch3", list(range(8, 15))),
            ("ch4", [15, 16]), ("ch5", [17, 18, 19]), ("ch6", list(range(20, 25))), ("ch7", [25, 26]), ("outro", [27])]
GAP_IN, GAP_SEC = 0.42, 0.95
LS, LE, AUD = {}, {}, {}          # speech start/end (abs), audio file start (abs)
t = 0.9
for si, (name, lines) in enumerate(SECTIONS):
    if si: t += GAP_SEC - GAP_IN
    for n in lines:
        w = VO[n]["words"]; s0 = w[0]["start"]
        AUD[n] = t - s0; LS[n] = t; LE[n] = t - s0 + w[-1]["end"]
        t = LE[n] + GAP_IN
TOTAL = round(LE[27] + 3.2, 2)
SEC = {name: (LS[lines[0]], LE[lines[-1]]) for name, lines in SECTIONS}

def norm(s): return re.sub(r"[^a-z0-9\-]", "", s.lower())
def W(n, word, occ=1, end=False):
    k = 0
    for x in VO[n]["words"]:
        if norm(x["text"]) == norm(word) or (len(norm(word)) > 3 and norm(x["text"]).startswith(norm(word))):
            k += 1
            if k == occ: return round(AUD[n] + (x["end"] if end else x["start"]), 3)
    raise KeyError(f"line {n}: no '{word}' #{occ} in {[x['text'] for x in VO[n]['words']]}")

# ---------------- recordings ----------------
KT, KP = 1440 / 1536, 392 / 504                     # display scale: teacher window, phone
VW, VH = 1440, 810
def M(scene, label, phone=False):
    for m in REC[scene]["phoneMarks" if phone else "marks"]:
        if m["label"] == label: return m
    raise KeyError(f"{scene}: no mark {label}")
def mt(scene, label, phone=False): return M(scene, label, phone)["t"]
def recdur(scene, side): return REC[scene][side]["dur"]

videos = {"t": [], "p": []}        # html for teacher / phone videos
used_files = set(); clicks = []
vid_n = 0
def rec(scene, pts, side="teacher", tail=None, end=None, clicks_at=()):
    """pts: [(rec_time, abs_time)...] ascending; plays piecewise so each rec_time lands on its abs_time.
    end: abs end time; tail rate after the last point is 1.0 (or slower if the recording runs out)."""
    global vid_n
    src = f"{scene}_{side}"; used_files.add(src)
    dur = recdur(scene, side)
    pts = list(pts)
    if end is not None and end > pts[-1][1] + 0.02:
        r_last, a_last = pts[-1]; need = end - a_last
        pts.append((min(dur - 0.05, r_last + need * (tail or 1.0)), end))
    for (r0, a0), (r1, a1) in zip(pts, pts[1:]):
        if a1 - a0 < 0.03: continue
        rate = max(0.25, min(4.0, (r1 - r0) / (a1 - a0)))
        vid_n += 1
        videos["t" if side == "teacher" else "p"].append(
            f'<video id="v{vid_n}" class="clip rv" src="assets/rec/{src}.mp4" muted playsinline data-start="{a0:.3f}" '
            f'data-duration="{a1 - a0:.3f}" data-media-start="{max(0, r0):.3f}" data-playback-rate="{rate:.3f}" data-track-index="{2 if side == "teacher" else 3}"></video>')
    for c in clicks_at: clicks.append(c)

cam = []        # (abs t, x, y, scale, dur)
def focus(at, box=None, z=1.0, phone=False, dur=0.8):
    z = min(z, 1.6)
    if box is None or z <= 1.001: cam.append((at, 0, 0, 1, dur)); return
    k = KT; cx = (box["x"] + box["w"] / 2) * k; cy = (box["y"] + box["h"] / 2) * k
    tx = min(0, max(VW - VW * z, VW / 2 - cx * z)); ty = min(0, max(VH - VH * z, VH / 2 - cy * z))
    cam.append((at, round(tx, 1), round(ty, 1), z, dur))
def union(*bs):
    x0 = min(b["x"] for b in bs); y0 = min(b["y"] for b in bs); x1 = max(b["x"] + b["w"] for b in bs); y1 = max(b["y"] + b["h"] for b in bs)
    return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}
def box(scene, label, phone=False): return M(scene, label, phone)["box"]
def at_click(scene, label, a, lead=0.0):
    """sync point so the click on `label` lands at abs time a; also logs a click sound."""
    clicks.append(a + lead); return (mt(scene, label), a)

# ---------------- graphics timeline (GSAP lines) ----------------
G = []      # js statements
def js(s): G.append(s)
SFX = []    # (abs t, name, gain)
def sfx(t_, name, g=1.0): SFX.append((round(t_, 3), name, g))

win_on, phone_on = [], []   # visibility intervals
def show_win(a, b): win_on.append((a, b))
def show_phone(a, b): phone_on.append((a, b))

# ============ SCENES ============
L = LS
# --- hook: live chat flood -> answer breakdown -> wordmark
hook_end = LE[2] + 0.5
random.seed(7)
NAMES = ["Ananya", "Rahul", "Fathima", "Arjun", "Meera", "Joel", "Sana", "Kiran", "Devika", "Nihal", "Aisha", "Vishnu", "Riya", "Adil", "Neha", "Hari", "Zoya", "Abel"]
MSGS = ["B", "leaf?", "A", "root i think", "sir is it B", "C", "hello from Kochi", "B!!", "stem?", "can't hear sir", "leaf", "A", "root", "which one?", "B", "repeat pls", "D?", "leaf 100%", "B", "root", "good evening sir", "C", "B", "answer??", "A or B", "leaf", "root!", "B", "hi", "stem", "B"]
chat_items = []
for i, m in enumerate(MSGS):
    nm = NAMES[i % len(NAMES)]; col = ["#86abff", "#67dcaa", "#ffd64d", "#ff8884"][i % 4]
    chat_items.append(f'<div class="cm" data-layout-ignore><span class="av" style="background:{col}">{nm[0]}</span><b>{nm}</b> {html.escape(m)}</div>')
CHAT_H = len(MSGS) * 58

# --- intro
intro_a, intro_b = SEC["intro"]
# --- chapter cards
CH = [("ch1", 1, "Choose an activity", "#86abff"), ("ch2", 2, "Write questions", "#67dcaa"), ("ch3", 3, "Import from a spreadsheet", "#ffd64d"),
      ("ch4", 4, "Turn a PDF into questions", "#ff8884"), ("ch5", 5, "Invite students", "#86abff"), ("ch6", 6, "Run it and discuss", "#67dcaa"),
      ("ch7", 7, "Results and privacy", "#ffd64d")]

# ---------------- recordings per beat ----------------
def sec_rec():
    # INTRO (line 3): lobby + phone join
    a, b = L[3] - 0.3, LE[3] + GAP_SEC * 0.5
    r_pin = mt("s06_lobby", "pin")
    rec("s06_lobby", [(r_pin, a)], end=b, tail=0.55)
    focus(a, box("s06_lobby", "pin") and union(box("s06_lobby", "pin"), box("s06_lobby", "qr")), 1.35, dur=0.01)
    rp = mt("s06_lobby", "phone-open", True)
    rec("s06_lobby", [(rp - 0.2, W(3, "Students")), (mt("s06_lobby", "phone-join", True) + 0.15, W(3, "QR"))], side="phone", end=b)
    show_win(a, b); show_phone(W(3, "Students") - 0.4, b)

    # CH1: sign in, library
    a = L[4]; s = "s01_signup"
    rec(s, [(0.4, a), at_click(s, "signup-link", W(4, "New")), at_click(s, "create-account", W(4, "seconds"))], end=LE[4] + 0.2)
    form = union(box(s, "name"), box(s, "password"), box(s, "create-account"))
    focus(a + 0.2, None); focus(W(4, "New") - 0.4, form, 1.45)
    s = "s02_library"; a2 = LE[4] + 0.2
    rec(s, [(mt(s, "timed") - 1.0, a2), (mt(s, "timed"), W(5, "Timed")), (mt(s, "speed"), W(5, "Speed")), (mt(s, "cloud"), W(5, "Word"))], end=LE[5] + GAP_SEC * 0.5)
    focus(a2, None, dur=0.6)
    for lab, word in (("timed", "Timed"), ("speed", "Speed"), ("cloud", "Word")):
        focus(W(5, word) - 0.35, box(s, lab), 1.7, dur=0.7)
    focus(LE[5] - 0.4, None)
    show_win(L[4] - 0.2, LE[5] + GAP_SEC * 0.5)

    # CH2: editor
    s = "s03_editor"; a = L[6]
    pts = [(mt(s, "new-timed") - 0.6, a), at_click(s, "new-timed", W(6, "Write")), (mt(s, "question"), W(6, "Type")),
           (mt(s, "answer-A"), W(6, "four") - 0.3), at_click(s, "mark-correct", W(7, "Tap") + 0.5), (mt(s, "timer"), W(7, "Choose")),
           (mt(s, "explanation"), W(7, "add")), at_click(s, "save", W(7, "save"))]
    rec(s, pts, end=LE[7] + GAP_SEC * 0.5)
    focus(a, None); focus(W(6, "Type") - 0.4, union(box(s, "title"), box(s, "question")), 1.45)
    focus(W(6, "four") - 0.5, union(box(s, "answer-A"), box(s, "answer-D"), box(s, "mark-correct")), 1.5)
    focus(W(7, "Choose") - 0.4, union(box(s, "timer"), box(s, "explanation")), 1.5)
    focus(W(7, "save") - 0.5, None)
    show_win(L[6] - 0.2, LE[7] + GAP_SEC * 0.5)

    # CH3: import (line 8), then the sheet graphic (9-12), then import again (13-14)
    s = "s04_import"; a = L[8]
    rec(s, [(mt(s, "import") - 1.6, a), at_click(s, "import", W(8, "Import", 2)), at_click(s, "download-template", W(8, "Download"))], end=LE[8] + 0.35)
    focus(a, None); focus(W(8, "Download") - 0.5, box(s, "download-template"), 1.9)
    show_win(L[8] - 0.2, LE[8] + 0.35)
    a = L[13] - 0.3
    rec(s, [(mt(s, "quiz-title") - 0.3, a), (mt(s, "quiz-title"), W(13, "title")), (mt(s, "quiz-type"), W(13, "type")),
            at_click(s, "choose-file", W(13, "pick")), at_click(s, "review", W(13, "Review")), (mt(s, "review-top"), LE[13] + 0.1),
            (mt(s, "review-scrolled"), W(14, "answer")), at_click(s, "save", W(14, "save")), (mt(s, "saved"), W(14, "import"))], end=LE[14] + GAP_SEC * 0.5)
    form = union(box(s, "quiz-title"), box(s, "quiz-type"), box(s, "choose-file"), box(s, "review"))
    focus(a, form, 1.5, dur=0.01); focus(LE[13] + 0.1, None)
    focus(W(14, "import") - 0.3, box(s, "saved"), 1.6)
    show_win(a, LE[14] + GAP_SEC * 0.5)

    # CH4: PDF route
    s = "s05_pdf"; a = L[15]
    rec(s, [(mt(s, "help") - 1.0, a), at_click(s, "help", W(15, "Open")), (mt(s, "prompt"), W(15, "copy") - 0.4), at_click(s, "copy-prompt", W(15, "ready-made"))], end=W(15, "Paste") - 0.1)
    focus(a, None); focus(W(15, "copy") - 0.6, union(box(s, "prompt"), box(s, "copy-prompt")), 1.55)
    show_win(a - 0.2, W(15, "Paste") - 0.1)
    a = W(16, "paste") - 0.6
    rec(s, [(mt(s, "paste") - 0.5, a), at_click(s, "paste", W(16, "paste")), at_click(s, "review", W(16, "review"))], end=W(16, "Always") - 0.1)
    focus(a, box(s, "paste"), 1.5, dur=0.01); focus(W(16, "review") + 0.3, None)
    show_win(a, W(16, "Always") - 0.1)

    # CH5: invite
    s = "s06_lobby"; a = L[17]
    rec(s, [(mt(s, "create-room") - 1.2, a), at_click(s, "create-room", W(17, "Create")), at_click(s, "copy-invite", W(17, "Copy"))], end=LE[17] + 0.4)
    focus(a, None); focus(W(17, "Copy") - 0.6, union(box(s, "pin"), box(s, "copy-invite"), box(s, "qr")), 1.4)
    show_win(a - 0.2, LE[17] + 0.4)
    # line 18 first half: chat graphic; second half: PIN and QR
    a = W(18, "Or") - 0.2; r = mt(s, "copy-invite") + 0.8
    rec(s, [(r, a)], end=LE[18] + 0.3, tail=0.4)
    focus(a, box(s, "pin"), 1.9, dur=0.01); focus(W(18, "QR") - 0.3, box(s, "qr"), 2.0)
    show_win(a, LE[18] + 0.3)
    a = LE[18] + 0.3
    rec(s, [(mt(s, "first-join") - 0.4, a), (mt(s, "all-in"), W(19, "everyone")), at_click(s, "start", W(19, "Start"))], end=LE[19] + GAP_SEC * 0.5)
    rec(s, [(mt(s, "phone-open", True), a), (mt(s, "phone-join", True), W(19, "in")), (mt(s, "phone-join", True) + 1.2, W(19, "everyone"))], side="phone", end=LE[19] + GAP_SEC * 0.5)
    focus(a, union(box(s, "pin"), box(s, "all-in")), 1.25, dur=0.01); focus(W(19, "Start") - 0.4, None)
    show_win(a, LE[19] + GAP_SEC * 0.5); show_phone(a, LE[19] + GAP_SEC * 0.5)

    # CH6: run it
    s = "s07_question"; a = L[20]
    rec(s, [(mt(s, "question") + 0.2, a), at_click(s, "pause", W(20, "Pause")), at_click(s, "add-15", W(20, "add")), (mt(s, "resume") , W(20, "or")),
            at_click(s, "reveal-now", W(20, "reveal")), (mt(s, "breakdown"), W(21, "Spark")), (mt(s, "explanation"), W(21, "common")),
            at_click(s, "leaderboard", W(22, "Show"))], end=LE[22] + 0.4)
    rec(s, [(mt(s, "phone-tap", True) - 1.0, a), (mt(s, "phone-tap", True), W(20, "control"))], side="phone", end=W(20, "reveal") + 1.2)
    ctl = union(box(s, "pause"), box(s, "add-15"), box(s, "reveal-now"))
    focus(a, None); focus(W(20, "Pause") - 0.5, ctl, 1.9)
    focus(W(20, "reveal") + 0.5, None)
    bd = box(s, "breakdown")
    root_cell = {"x": bd["x"] + bd["w"] / 2, "y": bd["y"], "w": bd["w"] / 2, "h": bd["h"] / 2}
    focus(W(21, "common") - 0.4, root_cell, 1.7); focus(LE[21] - 0.2, None)
    show_win(a - 0.2, LE[22] + 0.4); show_phone(a, W(20, "reveal") + 1.2)
    s = "s09_speed"; a = LE[22] + 0.4
    rec(s, [(mt(s, "question") - 0.4, a), (mt(s, "question") + 1.0, W(23, "Students")), (mt(s, "closed"), W(23, "first")), at_click(s, "leaderboard", W(23, "thousand") - 0.4)], end=LE[23] + 0.35)
    rec(s, [(mt(s, "phone-wrong", True) - 1.2, a), (mt(s, "phone-wrong", True), W(23, "again")), (mt(s, "phone-retry", True), W(23, "first") - 0.3)], side="phone", end=LE[23] + 0.35)
    show_win(a, LE[23] + 0.35); show_phone(a, LE[23] + 0.35)
    s = "s10_cloud"; a = LE[23] + 0.35
    rec(s, [(mt(s, "question") + 0.4, a), at_click(s, "reveal", W(24, "answers")), (mt(s, "cloud") + 0.6, W(24, "more"))], end=LE[24] + GAP_SEC * 0.5)
    focus(a, None); focus(W(24, "more") - 0.6, box(s, "cloud"), 2.1)
    show_win(a, LE[24] + GAP_SEC * 0.5)

    # CH7: results
    s = "s08_final"; a = L[25]
    rec(s, [(mt(s, "finish") - 0.8, a), at_click(s, "finish", W(25, "end")), (mt(s, "podium"), W(25, "Download") - 0.6), at_click(s, "download-results", W(25, "Download"))], end=LE[25] + 0.4)
    focus(a, None); focus(W(25, "Download") - 0.6, box(s, "download-results"), 1.8)
    show_win(a - 0.2, LE[25] + 0.4)
sec_rec()

# ---------------- captions ----------------
caps = []
for n in range(1, len(LINES) + 1):
    words = [dict(x) for x in VO[n]["words"]]
    spoken = LINES[n - 1].replace("UTF-8", "U T F 8").replace("CSV", "C S V").replace("PDF", "P D F").split()
    if len(spoken) == len(words):
        for x, tok in zip(words, spoken): x["text"] = tok
    chunk = []
    def flush():
        if chunk:
            caps.append((AUD[n] + chunk[0]["start"], AUD[n] + chunk[-1]["end"], " ".join(x["text"] for x in chunk))); chunk.clear()
    for x in words:
        chunk.append(x)
        txt = " ".join(y["text"] for y in chunk)
        if re.search(r"[.?!,]$", x["text"]) and len(chunk) >= 3 or len(txt) > 38: flush()
    flush()
# spoken spelling back to written form
def fixcap(s):
    s = re.sub(r"\bU T F 8\b", "UTF-8", s); s = re.sub(r"\bC S V\b", "CSV", s); s = re.sub(r"\bP D F\b", "PDF", s)
    return s.replace("spark dot myst dot international", "spark.myst.international")
cap_html = []
for i, (a, b, txt) in enumerate(caps):
    b2 = min(b + 0.35, caps[i + 1][0] - 0.02) if i + 1 < len(caps) else b + 0.8
    js(f'tl.fromTo("#c{i} span",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:.16,ease:"power3.out"}},{a - 0.05:.3f});')
    cap_html.append(f'<div id="c{i}" class="clip cap" data-start="{a - 0.05:.3f}" data-duration="{b2 - a + 0.05:.3f}" data-track-index="9"><span>{html.escape(fixcap(txt))}</span></div>')

# ---------------- export timeline for the mix ----------------
(R / "data").mkdir(exist_ok=True)
json.dump({"total": TOTAL, "aud": AUD, "ls": LS, "le": LE, "sec": SEC, "clicks": sorted(set(round(c, 3) for c in clicks)), "sfx": SFX},
          open(R / "data/timeline.json", "w"), indent=1)
for f in used_files:
    shutil.copy2(R / "rec" / f"{f}.mp4", F / "assets/rec" / f"{f}.mp4")
print(f"total {TOTAL:.2f}s, videos {vid_n}, captions {len(caps)}, cam {len(cam)}")

# graphics are written by graphics.py (imported so it can use the timing helpers)
import importlib.util
spec = importlib.util.spec_from_file_location("graphics", R / "tools/graphics.py"); g = importlib.util.module_from_spec(spec)
g.__dict__.update(dict(W=W, L=LS, LE=LE, SEC=SEC, TOTAL=TOTAL, sfx=sfx, js=js, CH=CH, chat_items=chat_items, CHAT_H=CHAT_H, AUD=AUD))
spec.loader.exec_module(g)
GFX_HTML = g.HTML

# window / phone visibility tweens and camera
def merge(iv):
    iv = sorted(iv); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 0.25: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out
for a, b in merge(win_on):
    js(f'tl.fromTo("#win",{{opacity:0,scale:.94,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{a:.3f});')
    js(f'tl.to("#win",{{opacity:0,scale:.97,filter:"blur(8px)",duration:.25,ease:"power3.in"}},{b - 0.25:.3f});')
    sfx(a - 0.05, "whoosh", 0.5)
for a, b in merge(phone_on):
    js(f'tl.fromTo("#phone",{{opacity:0,x:120}},{{opacity:1,x:0,duration:.55,ease:"expo.out"}},{a:.3f});')
    js(f'tl.to("#win",{{x:-205,duration:.55,ease:"power2.inOut"}},{a:.3f});')
    js(f'tl.to("#phone",{{opacity:0,x:80,duration:.3,ease:"power3.in"}},{b - 0.3:.3f});')
    js(f'tl.to("#win",{{x:0,duration:.45,ease:"power2.inOut"}},{b - 0.3:.3f});')
    sfx(a, "swish", 0.35)
for a, x, y, z, d in sorted(cam):
    js(f'tl.to("#cam",{{x:{x},y:{y},scale:{z},duration:{d},ease:"power2.inOut"}},{max(0, a):.3f});')

page = (R / "tools/film_template.html").read_text(encoding="utf-8")
page = (page.replace("{{TOTAL}}", f"{TOTAL}").replace("{{TVIDEOS}}", "\n".join(videos["t"])).replace("{{PVIDEOS}}", "\n".join(videos["p"]))
        .replace("{{GFX}}", GFX_HTML).replace("{{CAPS}}", "\n".join(cap_html)).replace("{{JS}}", "\n".join(G)))
(F / "index.html").write_text(page, encoding="utf-8")
json.dump({"total": TOTAL, "aud": AUD, "ls": LS, "le": LE, "sec": SEC, "clicks": sorted(set(round(c, 3) for c in clicks)), "sfx": SFX},
          open(R / "data/timeline.json", "w"), indent=1)
print("wrote film/index.html")
