"""Turn the approved takes (picks.json) into a frame-exact edit decision list with pauses cut.

  python build_edl.py picks.json --footage "D:/AI VIDEO EDTIOR/Raw footage" --out edl.json

picks.json (one entry per kept take, in film order; layout is A/B/C/D from the style sheet):
[
  {"beat": "B1", "clip": "IMG_3591", "in": 5.08, "out": 8.12, "layout": "A"},
  {"beat": "B3", "clip": "IMG_3593", "in": 19.55, "out": 24.70, "layout": "B"}
]
Word times come from <footage>/transcripts/<clip>.json (Whisper or ElevenLabs STT). Inside each
take, every pause longer than --max-gap (0.25 s) is cut, keeping --tail (0.06 s) of air on each
side. Set "keep_pauses": true on a pick to leave it whole (a dramatic pause).
Each output piece: beat, clip, src, src_in, src_out, rec_in, rec_out, frames, layout.
"""
import argparse, glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import load_words  # noqa: E402


def find_src(footage, clip):
    hits = [p for p in glob.glob(os.path.join(footage, clip + ".*")) if os.path.isfile(p)]
    if not hits:
        sys.exit(f"No media file for clip {clip} in {footage}")
    return os.path.abspath(hits[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("picks")
    ap.add_argument("--footage", required=True)
    ap.add_argument("--transcripts", help="default: <footage>/transcripts")
    ap.add_argument("--out", default="edl.json")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--max-gap", type=float, default=0.25)
    ap.add_argument("--tail", type=float, default=0.06)
    a = ap.parse_args()
    tdir = a.transcripts or os.path.join(a.footage, "transcripts")
    picks = json.load(open(a.picks, encoding="utf-8"))
    cache, edl, rec_frames = {}, [], 0
    for p in picks:
        clip = p["clip"]
        if clip not in cache:
            tp = os.path.join(tdir, clip + ".json")
            cache[clip] = load_words(tp) if os.path.exists(tp) else []
        spans = [(p["in"], p["out"])]
        ws = [w for w in cache[clip] if w[0] >= p["in"] - 0.05 and w[1] <= p["out"] + 0.05]
        if ws and not p.get("keep_pauses"):
            spans, start = [], p["in"]
            for prev, w in zip(ws, ws[1:]):
                if w[0] - prev[1] > a.max_gap:
                    spans.append((start, min(prev[1] + a.tail, p["out"])))
                    start = max(w[0] - a.tail, p["in"])
            spans.append((start, p["out"]))
        elif not ws and not p.get("keep_pauses"):
            print(f"note: no transcript words for {clip} {p['in']}-{p['out']}; kept whole")
        for s, e in spans:
            n = round((e - s) * a.fps)
            if n < 3:
                continue
            piece = dict(beat=p["beat"], clip=clip, src=find_src(a.footage, clip),
                         src_in=round(s, 3), src_out=round(s + n / a.fps, 3),
                         rec_in=round(rec_frames / a.fps, 4), rec_out=round((rec_frames + n) / a.fps, 4),
                         frames=n, layout=p.get("layout", "A"))
            piece.update({k: p[k] for k in ("cx", "cy", "fh") if k in p})  # hand-set framing
            edl.append(piece)
            rec_frames += n
    json.dump(edl, open(a.out, "w", encoding="utf-8"), indent=1)
    print(f"{len(edl)} pieces from {len(picks)} takes, film {rec_frames / a.fps:.2f} s -> {a.out}")


if __name__ == "__main__":
    main()
