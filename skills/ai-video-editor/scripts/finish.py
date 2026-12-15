"""Put the film together: base footage + HyperFrames overlay + soundtrack -> final MP4.

  python finish.py --base edit/base.mp4 --overlay renders/overlay.webm --audio edit/soundtrack.wav \
                   --out "D:/AI VIDEO EDTIOR/Export/reels/<name>.mp4"

--overlay is the graphics + captions rendered with a transparent background
(`npx hyperframes render . --format webm -o renders/overlay.webm`, or --format mov). Leave it out
to export the bare cut. --audio is the mixed soundtrack from mix.py (already -14 LUFS / -1 dBTP);
without it the base's own audio, or --voice, is used and loudness-normalised here.
Output: 1080x1920, 30 fps, H.264 High CRF 18 yuv420p, AAC 48 kHz 320 kbps, +faststart.
Then it measures the result and prints loudness, true peak and any black frames.
"""
import argparse, os, re, subprocess, sys


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-2500:])
    return r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--overlay")
    ap.add_argument("--audio", help="final soundtrack from mix.py")
    ap.add_argument("--voice", help="raw voice track, normalised here if there is no --audio")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", a.base]
    vi = 0
    if a.overlay:
        if a.overlay.lower().endswith(".webm"):
            cmd += ["-c:v", "libvpx-vp9"]  # the native VP9 decoder drops the alpha channel
        cmd += ["-i", a.overlay]
    aud = a.audio or a.voice
    if aud:
        cmd += ["-i", aud]
    ai = (2 if a.overlay else 1) if aud else 0
    if a.overlay:
        fc = "[0:v][1:v]overlay=0:0:format=auto:shortest=0,format=yuv420p[v]"
        vmap = "[v]"
    else:
        fc, vmap = None, f"{vi}:v"
    af = None if a.audio else "loudnorm=I=-14:TP=-1.0:LRA=7,aresample=48000"
    if fc:
        cmd += ["-filter_complex", fc]
    cmd += ["-map", vmap, "-map", f"{ai}:a"]
    if af:
        cmd += ["-af", af]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cmd += ["-r", "30", "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", a.out]
    run(cmd)
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.out, "-af", "ebur128=peak=true",
               "-vf", "blackdetect=d=0.1:pix_th=0.05", "-f", "null", "-"])
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    print(f"-> {a.out}")
    print(f"loudness {i[-1] if i else '?'} LUFS (target -14), true peak {tp[-1] if tp else '?'} dBTP (max -1)")
    print("black frames: " + (", ".join(f"{s}-{e} s" for s, e in blacks) if blacks else "none"))


if __name__ == "__main__":
    main()
