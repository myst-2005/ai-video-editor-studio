import json, os, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, "data", "check.json"), encoding="utf-8", errors="replace").read()
d, _ = json.JSONDecoder().raw_decode(raw[raw.find("{"):])
c = Counter(); errs = set()
def walk(o):
    if isinstance(o, dict):
        if "severity" in o:
            c[(o.get("severity"), o.get("code"))] += 1
            if o.get("severity") == "error":
                errs.add(f'{o.get("code")} | {str(o.get("message"))[:150]} | {str(o.get("selector") or "")[:120]}')
            return
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(d)
for e in sorted(errs)[:25]: print("ERR", e)
for k, v in c.most_common(): print(v, k)
