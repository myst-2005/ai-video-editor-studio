import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "build.py"); s = open(p, encoding="utf-8-sig").read()
def R(a, b):
    global s
    assert a in s, "MISSING: " + a[:80]
    s = s.replace(a, b)

R("import json, os\n", """import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import REGIONS, ICONS as RICONS, COL
REG = sys.argv[1] if len(sys.argv) > 1 else "master"
RG = REGIONS[REG]
""")
R("""WORDS = [w for s in d["segments"] for w in s["words"] if w["text"].strip()]
""", """WORDS = [w for s in d["segments"] for w in s["words"] if w["text"].strip()]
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
        txt = w["text"].replace("cafe", "caf\\u00e9")
        cur.append((txt, round(w["start_time"], 2)))
        if txt.endswith("."): SENT.append(cur); cur = []
assert len(SENT) == 4, SENT
""")
R("""s8=find("the", 10), s9=find("the", 12.3),
    s10=find("the", 14), s11=find("the", 15.4),""", """s8=SENT[0][0][1], s9=SENT[1][0][1],
    s10=SENT[2][0][1], s11=SENT[3][0][1],""")
import re
start = s.index('grp("t6"'); end = s.index('grp("t10"')
s = s[:start] + """ENDS = [C["s9"], C["s10"], C["s11"], C["s12"]]
for k, sent in enumerate(SENT):
    ni = next(i for i, (tx, _) in enumerate(sent) if tx.lower().startswith("need"))
    lead = [W(tx, t) for tx, t in sent[:ni]]
    main = [W(sent[ni][0], sent[ni][1]), W(sent[-1][0], sent[-1][1], True)]
    grp("t%d" % (6 + k), sent[0][1], ENDS[k], lead, main)
WCARD_T = [round(sent[1][1] + 0.1, 2) for sent in SENT]
""" + s[end:]
R("""ICON = {""", """ICON = dict(RICONS)
ICON.update({""")
R("""<circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/>',
}""", """<circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/>',
})""")
start = s.index("BIZ = [  # key"); end = s.index("def icon(")
s = s[:start] + 'BIZ = [(k, n, COL[i], ic, m) for i, (k, n, ic, m) in enumerate(RG["biz"])]\n' + s[end:]
start = s.index("SWARM = ["); end = s.index("SMOKE = [")
s = s[:start] + 'SWARM = [(i, BIZ[i][4]) for i in range(4)] + [(0, RG["extra"][0]), (1, RG["extra"][1]), (2, RG["extra"][2]), (3, RG["extra"][3]), (0, RG["extra"][4]), (2, RG["extra"][5])]\n' + s[end:]
start = s.index('    tiles = [("Restaurant"'); end = s.index("    h = ['<div id=\"dash\">")
s = s[:start] + '    tiles = [(n, v, BIZ[i][2]) for i, (n, v) in enumerate(RG["tiles"])]\n' + s[end:]
R("""{world_card(0, find('restaurant')+0.12)}{world_card(1, find('clients')+0.1)}{world_card(2, find('store')+0.1)}{world_card(3, find('trucks')+0.12)}""",
  """{world_card(0, WCARD_T[0])}{world_card(1, WCARD_T[1])}{world_card(2, WCARD_T[2])}{world_card(3, WCARD_T[3])}""")
R("""WCARD_T=[find("restaurant")+0.12, find("clients")+0.1, find("store")+0.1, find("trucks")+0.12])""",
  """WCARD_T=WCARD_T, OBJS=RG["objs"], REG=REG)""")
R('src="assets/audio/soundtrack.wav"', 'src="assets/audio/{SOUND}"')
R('HTML = f"""<!doctype html>', 'SOUND = "soundtrack.wav" if REG == "master" else f"soundtrack_{REG}.wav"\nHTML = f"""<!doctype html>')
R('open(os.path.join(ROOT, "data", "timeline.json"), "w")', 'open(os.path.join(ROOT, "data", "timeline.json" if REG == "master" else f"timeline_{REG}.json"), "w")')
open(p, "w", encoding="utf-8").write(s)
print("build.py patched")
