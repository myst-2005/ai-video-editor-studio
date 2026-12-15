"""Fallback word timings when no transcript is available.

  python pause_map.py --audio take_a.mp3 --script script.txt --out take_a.words.json

Splits the script into sentences (. ? ! and line breaks), finds the N-1 longest pauses in the
audio as sentence boundaries, and spreads each sentence's words across its speech span by
character length. Sentence starts are reliable; words inside a sentence are estimates
(marked "estimated": true). Tags like [curious] and markdown ** are ignored.
"""
import argparse, json, re, subprocess, sys


def pauses(audio, db=-36, d=0.15):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", f"silencedetect=noise={db}dB:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio],
                               capture_output=True, text=True).stdout)
    return list(zip(starts, ends + [dur] * (len(starts) - len(ends)))), dur


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    p = argparse.ArgumentParser()
    p.add_argument("--audio", required=True); p.add_argument("--script", required=True); p.add_argument("--out", required=True)
    a = p.parse_args()
    text = re.sub(r"\[[^\]]*\]", " ", open(a.script, encoding="utf-8").read().replace("**", ""))
    sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n+", text) if s.strip()]
    gaps, dur = pauses(a.audio)
    lead = gaps[0][1] if gaps and gaps[0][0] < 0.05 else 0.0
    tail = gaps[-1][0] if gaps and gaps[-1][1] >= dur - 0.05 else dur
    inner = [g for g in gaps if g[0] > lead + 0.1 and g[1] < tail - 0.1]
    cut = sorted(sorted(inner, key=lambda g: g[1] - g[0], reverse=True)[: max(0, len(sents) - 1)])
    spans, pos = [], lead
    for g in cut:
        spans.append((pos, g[0])); pos = g[1]
    spans.append((pos, tail))
    if len(spans) != len(sents):
        print(f"warning: {len(sents)} sentences but {len(spans)} speech spans; check the result")
    words, i = [], 0
    for sent, (s0, s1) in zip(sents, spans):
        toks = sent.split()
        total = sum(len(t) + 1 for t in toks) or 1
        acc = 0
        for t in toks:
            ws = s0 + (s1 - s0) * acc / total
            acc += len(t) + 1
            we = s0 + (s1 - s0) * acc / total
            words.append({"i": i, "text": t, "start": round(ws, 3), "end": round(we, 3), "estimated": acc != len(t) + 1})
            i += 1
    json.dump({"source": "pause_map", "sentences": [{"text": s, "start": round(a_, 3), "end": round(b, 3)} for s, (a_, b) in zip(sents, spans)],
               "words": words}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s, (a_, b) in zip(sents, spans):
        print(f"{a_:6.2f}-{b:6.2f}  {s[:60]}")


if __name__ == "__main__":
    main()
