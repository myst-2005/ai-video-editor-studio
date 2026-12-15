"""Print a transcript as timed words with the pauses marked, so takes can be picked by eye.

  python words.py "Raw footage/transcripts/IMG_3593.json" [--from 19 --to 60] [--gap 0.25]

Reads Whisper JSON (--word_timestamps True) or an ElevenLabs Speech-to-Text JSON export.
Output, one line per phrase (a new line starts after any pause longer than --gap):
  [ 19.55– 21.78]  I recently consulted for a company.        (pause 0.44)
"""
import argparse, json, sys


def load_words(path):
    d = json.load(open(path, encoding="utf-8"))
    out = []
    if "segments" in d:  # Whisper
        for s in d["segments"]:
            for w in s.get("words", []):
                out.append((float(w["start"]), float(w["end"]), w["word"].strip()))
    elif "words" in d:  # ElevenLabs STT export
        for w in d["words"]:
            if w.get("type", "word") == "word":
                out.append((float(w["start"]), float(w["end"]), w["text"].strip()))
    else:
        sys.exit("Unknown transcript format: expected Whisper 'segments' or ElevenLabs 'words'.")
    return [w for w in out if w[2]]


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--from", dest="t0", type=float, default=0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--gap", type=float, default=0.25)
    a = ap.parse_args()
    ws = [w for w in load_words(a.transcript) if w[0] >= a.t0 and w[1] <= a.t1]
    if not ws:
        sys.exit("No words in that range.")
    line = [ws[0]]
    for prev, w in zip(ws, ws[1:]):
        gap = w[0] - prev[1]
        if gap > a.gap:
            print(f"[{line[0][0]:7.2f}–{line[-1][1]:7.2f}]  {' '.join(x[2] for x in line):<60} (pause {gap:.2f})")
            line = []
        line.append(w)
    print(f"[{line[0][0]:7.2f}–{line[-1][1]:7.2f}]  {' '.join(x[2] for x in line)}")


if __name__ == "__main__":
    main()
