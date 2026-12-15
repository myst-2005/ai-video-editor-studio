"""Fit the voiceover to the film and write every word's time on the final timeline.

  python fit_vo.py --vo take_a.mp3 --words take_a.words.json --out-audio assets/audio/vo_fit.wav \
                   --out-timing data/timing.json [--film 54] [--keep-pauses 9,10,11] [--offset 0.15]

- Pauses longer than --gap (0.30 s) are shortened to it, except after the word indices in
  --keep-pauses (dramatic beats like "Days? ... Weeks?").
- With --film, applies a gentle speed-up so the last word ends ~0.45 s before the end; refuses to go
  past --max-rate (1.09) — run longer instead. Without --film, no speed change and the film is the
  voice length + 0.8 s.
Reads word timings in any of: {"words":[{start,end}]} (eleven_api / pause_map) or the ElevenLabs
Speech-to-Text export {"segments":[{"words":[{start_time,end_time}]}]}.
"""
import argparse, json, subprocess, sys


def load_words(path):
    d = json.load(open(path, encoding="utf-8"))
    if "segments" in d:
        w = [x for s in d["segments"] for x in s["words"] if x["text"].strip()]
        return [{"text": x["text"], "start": x["start_time"], "end": x["end_time"]} for x in w]
    return [{"text": x["text"], "start": x["start"], "end": x["end"]} for x in d["words"] if x["text"].strip()]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    p = argparse.ArgumentParser()
    p.add_argument("--vo", required=True); p.add_argument("--words", required=True)
    p.add_argument("--out-audio", required=True); p.add_argument("--out-timing", required=True)
    p.add_argument("--film", type=float, default=0); p.add_argument("--offset", type=float, default=0.15)
    p.add_argument("--gap", type=float, default=0.30); p.add_argument("--keep-pauses", default="")
    p.add_argument("--max-rate", type=float, default=1.09)
    a = p.parse_args()
    w = load_words(a.words)
    keep = {int(x) for x in a.keep_pauses.split(",") if x.strip()}
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.vo]).stdout)
    tail = min(dur, w[-1]["end"] + 0.30)
    cuts = []
    for i in range(len(w) - 1):
        g0, g1 = w[i]["end"], w[i + 1]["start"]
        if i not in keep and g1 - g0 > a.gap + 0.04:
            mid, rem = (g0 + g1) / 2, (g1 - g0) - a.gap
            cuts.append((mid - rem / 2, mid + rem / 2))
    tight_len = tail - sum(b - c for c, b in cuts)
    if a.film:
        rate = max(1.0, tight_len / (a.film - 0.45 - a.offset))
        if rate > a.max_rate:
            need = tight_len / a.max_rate + 0.45 + a.offset
            sys.exit(f"Needs {rate:.3f}x speed-up (> {a.max_rate}). Use --film {need:.1f} or longer, or trim the script.")
        film = a.film
    else:
        rate, film = 1.0, round(a.offset + tight_len + 0.8, 1)

    def tight(t):
        return t - sum((b - c) if t >= b else max(0.0, t - c) for c, b in cuts)

    final = lambda t: round(a.offset + tight(t) / rate, 3)
    keep_segs, pos = [], 0.0
    for c, b in cuts:
        keep_segs.append((pos, c)); pos = b
    keep_segs.append((pos, tail))
    parts = [f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, e - s - 0.008):.4f}:d=0.008[s{k}]"
             for k, (s, e) in enumerate(keep_segs)]
    fc = ";".join(parts) + ";" + "".join(f"[s{k}]" for k in range(len(keep_segs))) + \
        f"concat=n={len(keep_segs)}:v=0:a=1,aresample=48000,atempo={rate:.5f},adelay={int(a.offset*1000)}|{int(a.offset*1000)},apad=whole_dur={film}[vo]"
    run(["ffmpeg", "-v", "error", "-y", "-i", a.vo, "-filter_complex", fc, "-map", "[vo]", "-ac", "2", "-t", str(film), a.out_audio])
    words = [{"i": i, "text": x["text"], "start": final(x["start"]), "end": final(x["end"])} for i, x in enumerate(w)]
    json.dump({"film": film, "rate": rate, "offset": a.offset, "words": words}, open(a.out_timing, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"film {film}s, speed x{rate:.3f}, {len(cuts)} pauses shortened; last word ends {words[-1]['end']}s")


if __name__ == "__main__":
    main()
