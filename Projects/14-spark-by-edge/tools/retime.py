"""Retime generated HTML from the Nazil layout to the Namitha layout using warp.W (old abs s -> new abs s)."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from warp import W, NEW_START, NEW_DUR, NEW_TOTAL

MUSIC_OFFSET = round(W(18.0) - 18.0, 2)   # keep the music lift on the reveal
MUSIC_LEN = 46.0
POS = re.compile(r"^(\s*tl\.(?:to|fromTo|from|set)\(.*,\s*)(-?\d+(?:\.\d+)?)(\);\s*)$")
DUR = re.compile(r"duration:\s*(\d+(?:\.\d+)?)")


def r3(x):
    return f"{round(x, 3):g}"


def retime_script(src, scene_start, new_scene_start):
    out = []
    for line in src.split("\n"):
        m = POS.match(line)
        if m:
            p = float(m.group(2)); a = scene_start + p
            np_ = W(a) - new_scene_start
            head = m.group(1)
            durs = list(DUR.finditer(head))
            if durs:  # stretch long tweens with the local time-warp; keep short entrances snappy
                d = float(durs[-1].group(1))
                if d >= 1.0:
                    nd = W(a + d) - W(a)
                    s0, e0 = durs[-1].span(1)
                    head = head[:s0] + r3(nd) + head[e0:]
            line = head + r3(max(0.0, np_)) + m.group(3)
        out.append(line)
    return "\n".join(out)


def apply(files, scenes):
    starts = {cid: st for cid, st, _ in scenes}
    res = {}
    for path, html in files.items():
        if path.startswith("compositions/"):
            cid = path.split("/")[1][:-5]
            res[path] = retime_script(html, starts[cid], W(starts[cid]))
    idx = retime_script(files["index.html"], 0.0, 0.0)
    idx = idx.replace('data-duration="44.5" data-width="1080" data-height="1920" data-fps="30"',
                      f'data-duration="{NEW_TOTAL}" data-width="1080" data-height="1920" data-fps="30"')
    tag = re.compile(r'(id="(?P<id>[^"]+)"[^>]*?data-start=")(?P<s>[\d.]+)("\s+data-duration=")(?P<d>[\d.]+)')

    def sub(m):
        i, s, d = m.group("id"), float(m.group("s")), float(m.group("d"))
        if i in starts:
            ns, nd = W(s), W(s + d) - W(s)
        elif re.fullmatch(r"vo\d", i):
            k = int(i[2:]) - 1; ns, nd = NEW_START[k], NEW_DUR[k]
        elif i == "music":
            ns, nd = MUSIC_OFFSET, min(MUSIC_LEN, NEW_TOTAL - MUSIC_OFFSET)
        elif i.startswith("sfx"):
            ns, nd = W(s), d
        else:
            return m.group(0)
        return f'{m.group(1)}{r3(ns)}{m.group(4)}{r3(nd)}'
    res["index.html"] = tag.sub(sub, idx)
    return res
