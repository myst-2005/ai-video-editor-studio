"""picks.json + per-clip STT -> edit/graphics.ass (captions, title, chapter tags, labels, end screen)
and edit/captions_en.srt (subtitles only, for YouTube upload). Also writes edit/events.json (SFX cue times)."""
import json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
P = json.load(open("edit/picks.json", encoding="utf-8"))
W, H = 1920, 1080
BLUE = "&H00F98205&"   # #0582F9 (ASS = BGR)
WHITE, INK = "&H00FFFFFF&", "&H001A191A&"

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
def srt_ts(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

def words(src):
    f = f"analysis/stt/{os.path.basename(src)[:-4]}.json"
    return [w for w in json.load(open(f, encoding="utf-8"))["words"] if not w["text"].startswith("[")] if os.path.exists(f) else []

def spoken(cap):
    q = re.findall(r'"(.*)"', cap)
    if not q: return ""
    return q[0].replace("⚠️", "").strip()

def chunks(text, maxc=40):
    out, cur = [], ""
    for w in text.split():
        if cur and (len(cur) + 1 + len(w) > maxc or (cur[-1] in ".!?" and len(cur) >= 16)): out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    # avoid a dangling 1-word last chunk
    if len(out) > 1 and len(out[-1].split()) == 1 and len(out[-2]) + len(out[-1]) < maxc + 10:
        tail = out.pop(); out[-1] += " " + tail
    return out

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI,62,{WHITE},{WHITE},&H00101010&,&H96000000&,-1,0,0,0,100,100,0,0,1,3.2,2,2,120,120,64,1
Style: Title,Segoe UI Black,150,{WHITE},{WHITE},&H00101010&,&H80000000&,-1,0,0,0,100,100,1,0,1,0,6,1,110,110,150,1
Style: Kicker,Segoe UI,44,{WHITE},{WHITE},&H00101010&,&H80000000&,-1,0,0,0,100,100,6,0,1,0,3,1,114,110,120,1
Style: TagSmall,Segoe UI,34,{WHITE},{WHITE},{BLUE},&H00000000&,-1,0,0,0,100,100,4,0,3,12,0,7,80,80,64,1
Style: TagBig,Segoe UI,66,{WHITE},{WHITE},&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,4,7,84,80,118,1
Style: Lower,Segoe UI,44,{INK},{INK},{WHITE},&H00000000&,-1,0,0,0,100,100,0,0,3,16,0,1,84,80,150,1
Style: Label,Segoe UI,54,{INK},{INK},{WHITE},&H00000000&,-1,0,0,0,100,100,0,0,3,14,0,7,0,0,0,1
Style: End,Segoe UI Black,110,{WHITE},{WHITE},&H00101010&,&H90000000&,-1,0,0,0,100,100,0,0,1,0,5,4,140,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev, srt, cues = [], [], []
def add(layer, a, b, style, text): ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{text}")

# ---- captions ----
n_srt = 0
for p in P:
    text = spoken(p["caption"])
    if not text or p["audio"] not in ("sync", "stage sound"): continue
    r0 = p["rec_in"]
    ws = [w for w in words(p["src"]) if p["in"] - 0.05 <= w["start"] < p["out"]]
    s0 = (ws[0]["start"] - p["in"]) if ws else 0.0
    s1 = (min(ws[-1]["end"], p["out"]) - p["in"]) if ws else p["dur"]
    s0, s1 = max(0, s0), min(p["dur"], max(s1, s0 + 0.8))
    cs = chunks(text)
    tot = sum(len(c) for c in cs); t = s0
    for i, c in enumerate(cs):
        d = (s1 - s0) * len(c) / tot
        a, b = r0 + t, r0 + (s1 if i == len(cs) - 1 else t + d)
        b = min(b + 0.15, r0 + p["dur"])  # small hold, never past the shot
        if b - a < 0.6: b = min(a + 0.6, r0 + p["dur"])
        add(5, a, b, "Cap", c)
        n_srt += 1; srt.append(f"{n_srt}\n{srt_ts(a)} --> {srt_ts(b)}\n{c}\n")
        t += d

# ---- section tags ----
TAGS = {"Getting there": ("THE JOURNEY", "Getting there"), "What is GITEX": ("INSIDE", "What is GITEX?"),
        "#1 Paper tablet": ("COOL THING #1", "AI paper tablet"), "#2 Translator earbuds": ("COOL THING #2", "Translator earbuds"),
        "#3 Robots": ("COOL THING #3", "Robots everywhere"), "#4 Dubai Government": ("COOL THING #4", "Dubai Government"),
        "CRMs & AI agents": ("THE SOFTWARE FLOOR", "CRMs & AI agents"), "Main stage & AI creatives": ("MAIN STAGE", "Keynotes & AI creatives"),
        "Wrap-up": ("WRAP-UP", "Day 2 ends")}
last = None
for p in P:
    sec = p["section"]
    if sec != last and sec in TAGS:
        a = p["rec_in"] + 0.15; b = a + 2.8; k, big = TAGS[sec]
        add(8, a, b, "TagSmall", r"{\fad(180,250)\move(80,64,92,64,0,300)}" + k)
        add(8, a + 0.12, b, "TagBig", r"{\fad(220,250)\blur0.6}" + big)
        cues.append({"t": round(p["rec_in"], 3), "type": "whoosh"}); cues.append({"t": round(a + 0.05, 3), "type": "tag"})
    last = sec

# ---- title card (trailer end) ----
tp = next(p for p in P if p["caption"].startswith("TITLE"))
a, b = tp["rec_in"], tp["rec_in"] + tp["dur"]
add(9, a + 0.05, b - 0.05, "Kicker", r"{\fad(250,200)\pos(114,770)}MY VLOG  ·  DUBAI")
add(9, a + 0.15, b - 0.05, "Title", r"{\fad(200,200)\pos(110,930)\t(0,400,\fscx100\fscy100)\fscx92\fscy92}GITEX GLOBAL " + r"{\c" + BLUE + "}2026")
cues.append({"t": round(a, 3), "type": "hit"}); cues.append({"t": round(a - 1.6, 3), "type": "riser"})
# trailer cut whooshes (every other cut keeps it from getting noisy)
for i, p in enumerate([p for p in P if p["section"] == "Trailer"][1:-1]):
    if i % 2 == 0: cues.append({"t": round(p["rec_in"], 3), "type": "swish"})

# ---- lower third + labels ----
for p in P:
    if "lower third 'GITEX Global" in p.get("caption", "") or p["section"] == "What is GITEX" and p["in"] > 11 and p["clip"] == "51" and p["in"] < 12:
        add(7, p["rec_in"] + 0.3, p["rec_in"] + 3.6, "Lower", r"{\fad(200,250)}GITEX Global 2026  ·  Dubai")
    if p["clip"] == "P38":
        add(7, p["rec_in"] + 0.15, p["rec_in"] + p["dur"], "Lower", r"{\fad(150,150)}AINOTE Air 2")
    lab = p["fx"].get("label")
    if lab:
        if "label_pos" in p["fx"]:
            x, y = p["fx"]["label_pos"]
            add(7, p["rec_in"] + 0.1, p["rec_in"] + p["dur"], "Label", r"{\fad(120,0)\pos(%d,%d)}%s" % (x * W, y * H, lab))
            cues.append({"t": round(p["rec_in"] + 0.1, 3), "type": "pop"})
        else:
            add(7, p["rec_in"] + 0.4, p["rec_in"] + p["dur"] - 0.2, "Lower", r"{\fad(200,200)\an9\pos(1836,84)}" + lab)

# ---- end screen (text left, right half free for YouTube's end-screen cards) ----
e = P[-1]; a, b = e["rec_in"], e["rec_in"] + e["dur"]
add(9, a + 0.3, b, "End", r"{\fad(300,0)\pos(140,470)}Thanks for watching")
add(9, a + 0.7, b, "Kicker", r"{\fad(300,0)\an4\pos(146,590)\c" + BLUE + r"}SUBSCRIBE {\c&HFFFFFF&}for Day 3")
cues.append({"t": round(a, 3), "type": "whoosh"})

open("edit/graphics.ass", "w", encoding="utf-8-sig").write(head + "\n".join(ev) + "\n")
open("edit/captions_en.srt", "w", encoding="utf-8").write("\n".join(srt))
json.dump(sorted(cues, key=lambda c: c["t"]), open("edit/events.json", "w"), indent=1)
print(f"{len(ev)} events, {n_srt} caption lines, {len(cues)} sfx cues")
