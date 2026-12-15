import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "mix.py"); s = open(p, encoding="utf-8").read()
def R(a, b):
    global s
    assert a in s, "MISSING " + a[:70]
    s = s.replace(a, b)
R('import json, os, subprocess, numpy as np\n', '''import json, os, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import REGIONS
REG = sys.argv[1] if len(sys.argv) > 1 else "master"
RG = REGIONS[REG]
OUTN = "soundtrack.wav" if REG == "master" else f"soundtrack_{REG}.wav"
''')
R('K = json.load(open(os.path.join(ROOT, "data", "timeline.json")))', 'K = json.load(open(os.path.join(ROOT, "data", "timeline.json" if REG == "master" else f"timeline_{REG}.json")))')
R('vo = vo / (np.sqrt(np.mean(vo[np.abs(vo).max(axis=1) > 0.01] ** 2)) + 1e-9) * db(-19)  # speech RMS -> -19 dBFS\n',
'''vo = vo / (np.sqrt(np.mean(vo[np.abs(vo).max(axis=1) > 0.01] ** 2)) + 1e-9) * db(-19)  # speech RMS -> -19 dBFS
if RG["vo"]:
    # swap the "needs you" line for this region's take, first word landing on 10.82 s like the master
    rv = load(A("vo-takes/region_a.mp3"))
    rv = rv / (np.sqrt(np.mean(rv[np.abs(rv).max(axis=1) > 0.01] ** 2)) + 1e-9) * db(-19)
    rd = json.load(open(os.path.join(ROOT, "data", "region_a_eng.json"), encoding="utf-8"))
    first = min(w["start_time"] for s_ in rd["segments"] for w in s_["words"] if w["text"].strip() and w["start_time"] >= RG["vo"][0])
    v0, v1 = RG["vo"]
    i0, i1 = int(10.55 * SR), int(17.10 * SR)
    vo[i0:i1] = 0
    chunk = fade(rv[int(v0 * SR): int(v1 * SR)], 0.03, 0.06)
    j = int((10.82 - (first - v0)) * SR)
    vo[j: j + len(chunk)] += chunk[: len(vo) - j]
''')
R('A("audio/soundtrack.wav")', 'A("audio/" + OUTN)')
open(p, "w", encoding="utf-8").write(s)
print("mix.py patched")
