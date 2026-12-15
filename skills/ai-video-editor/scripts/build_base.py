"""Cut, reframe and grade the talking-head footage into the film's base layer (+ the voice track).

  python build_base.py edl.json --out edit/base.mp4 --voice edit/voice.wav [--work edit/_pieces]

Needs edl.json from build_edl.py with face positions from face_track.py. Per piece, by layout
(style sheet section 5, canvas 1080x1920 @ 30 fps):
  A  split screen: light background, face panel x78-1002, y1340-1920, 60 px rounded top corners.
     The cards and captions above it come from the HyperFrames overlay.
  B  full-face punch-in: face ~470 px tall, centred at y~680.
  C  blurred, darkened backdrop of the same footage (the overlay puts a card on top).
  D  CTA: framed like B.
HDR (iPhone HLG / PQ) is tone-mapped to SDR. Grade: contrast 1.06, saturation 0.90, gamma 0.98,
slight cool balance, light grain (--no-grade to skip). Audio is cut on the same frames, with
10 ms fades so the joins don't click, into one 48 kHz WAV.
"""
import argparse, json, os, subprocess, sys

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
PANEL = (78, 1340, 924, 580)  # x, y, w, h of the layout-A face panel
GRADE = "eq=contrast=1.06:saturation=0.90:gamma=0.98,colorbalance=rs=-0.02:bs=0.02:rh=0.01"
NOISE = "noise=alls=4:allf=t"
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd) + "\n" + r.stderr[-2500:])


def is_hdr(src, cache={}):
    if src not in cache:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=color_transfer", "-of", "csv=p=0", src], capture_output=True, text=True)
        cache[src] = r.stdout.strip() in ("arib-std-b67", "smpte2084")
    return cache[src]


def frame(p, rw, rh, face_h, fx, fy, max_zoom=2.0):
    """Scale of the 1080-wide footage + crop so the face is face_h tall at (fx, fy) in an rw x rh box."""
    sw, sh = p.get("src_w", 1080), p.get("src_h", 1920)
    z = max(face_h / max(p["fh"], 1), rw / sw, rh / sh)
    z = min(z, max(max_zoom, rw / sw, rh / sh))
    zw, zh = int(round(sw * z / 2) * 2), int(round(sh * z / 2) * 2)
    x = int(min(max(p["cx"] * z - fx, 0), zw - rw))
    y = int(min(max(p["cy"] * z - fy, 0), zh - rh))
    return f"scale={zw}:{zh}:flags=lanczos,crop={rw}:{rh}:{x}:{y}"


def make_stills(work):
    bg = os.path.join(work, "bg_light.png")
    if not os.path.exists(bg):
        top, bot = np.array([0xEE, 0xEB, 0xEB]), np.array([0xF0, 0xEA, 0xDF])  # BGR of #EBEBEE -> #DFEAF0
        t = np.linspace(0, 1, H)[:, None, None]
        cv2.imwrite(bg, np.broadcast_to(top * (1 - t) + bot * t, (H, W, 3)).astype(np.uint8))
    mask = os.path.join(work, "panel_mask.png")
    if not os.path.exists(mask):
        _, _, pw, ph = PANEL
        m, r = np.zeros((ph, pw), np.uint8), 60
        cv2.rectangle(m, (0, r), (pw - 1, ph - 1), 255, -1)
        cv2.rectangle(m, (r, 0), (pw - 1 - r, r), 255, -1)
        cv2.circle(m, (r, r), r, 255, -1, cv2.LINE_AA)
        cv2.circle(m, (pw - 1 - r, r), r, 255, -1, cv2.LINE_AA)
        cv2.imwrite(mask, m)
    return bg, mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--out", default="edit/base.mp4")
    ap.add_argument("--voice", default="edit/voice.wav")
    ap.add_argument("--work", default=None)
    ap.add_argument("--no-grade", action="store_true")
    a = ap.parse_args()
    edl = json.load(open(a.edl, encoding="utf-8"))
    if any("cx" not in p for p in edl):
        sys.exit("Run face_track.py on the EDL first.")
    work = a.work or os.path.join(os.path.dirname(os.path.abspath(a.out)), "_pieces")
    os.makedirs(work, exist_ok=True)
    bg, mask = make_stills(work)
    grade = "" if a.no_grade else "," + GRADE + "," + NOISE
    vlist, alist = [], []
    for i, p in enumerate(edl):
        n, dur = p["frames"], p["frames"] / FPS
        lay = p.get("layout", "A")
        tm = ("," + TONEMAP) if is_hdr(p["src"]) else ""
        inp = ["-ss", f"{p['src_in']:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", p["src"]]
        vo = os.path.join(work, f"v{i:03d}.mp4")
        if lay == "A":
            px, py, pw, ph = PANEL
            fc = (f"[0:v]fps={FPS},{frame(p, pw, ph, 300, pw / 2, 200)}{tm}{grade},format=yuva420p[f];"
                  f"[2:v]format=gray,scale={pw}:{ph}[m];[f][m]alphamerge[fa];"
                  f"[1:v]fps={FPS},format=yuv420p,noise=alls=3:allf=t,format=yuva420p[bg];[bg][fa]overlay={px}:{py}:format=auto,format=yuv420p[v]")
            cmd = ["ffmpeg", "-y", "-v", "error", *inp, "-loop", "1", "-i", bg, "-loop", "1", "-i", mask]
        elif lay == "C":
            fc = (f"[0:v]fps={FPS},scale=270:480:force_original_aspect_ratio=increase,crop=270:480{tm},"
                  f"boxblur=18:3,scale={W}:{H},eq=brightness=-0.20:saturation=0.75{grade},format=yuv420p[v]")
            cmd = ["ffmpeg", "-y", "-v", "error", *inp]
        else:  # B, D
            # always push in >=15% so a punch-in reads as one and the face can be lifted to eye line
            fc = f"[0:v]fps={FPS},{frame(p, W, H, max(470, p['fh'] * 1.15), W / 2, 680)}{tm}{grade},format=yuv420p[v]"
            cmd = ["ffmpeg", "-y", "-v", "error", *inp]
        run(cmd + ["-filter_complex", fc, "-map", "[v]", "-frames:v", str(n), "-r", str(FPS),
                   "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", "-an", vo])
        ao = os.path.join(work, f"a{i:03d}.wav")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{p['src_in']:.3f}", "-i", p["src"], "-vn",
             "-af", f"atrim=0:{dur:.4f},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={max(dur - 0.01, 0):.4f}:d=0.01",
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", ao])
        vlist.append(vo); alist.append(ao)
        print(f"{i + 1}/{len(edl)}  {p['beat']} layout {lay}  {dur:.2f} s")
    for lst, name in ((vlist, "v.txt"), (alist, "a.txt")):
        with open(os.path.join(work, name), "w", encoding="utf-8") as f:
            f.writelines(f"file '{os.path.abspath(x).replace(os.sep, '/')}'\n" for x in lst)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.voice)), exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "v.txt"), "-c", "copy", a.out])
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "a.txt"), "-c", "copy", a.voice])
    print(f"base -> {a.out}\nvoice -> {a.voice}\nfilm {sum(p['frames'] for p in edl) / FPS:.2f} s")


if __name__ == "__main__":
    main()
