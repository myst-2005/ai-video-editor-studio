"""Find the face in every EDL piece and store where it is, so each layout can frame it.

  python face_track.py edl.json [--model path/to/face_detection_yunet_2023mar.onnx]

Grabs 3 frames per piece with ffmpeg (auto-rotated, scaled to 1080 px wide, like the film) and
detects the face. Writes into each piece, in that 1080-wide frame:
  cx, cy  face centre (median of the samples)    fh  face box height in px
Detectors, in order: OpenCV YuNet (needs the 230 KB model file, default location
../assets/models/face_detection_yunet_2023mar.onnx; OpenCV 5 has only this one), then the
OpenCV 4 Haar cascade. With neither, or no face found, the piece keeps any cx/cy/fh already in
it (set by hand in picks.json), else the previous piece's, else a centred guess, and is marked
"face": "guessed" so you know to look at it.
"""
import argparse, json, os, subprocess, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL = os.path.join(HERE, "..", "assets", "models", "face_detection_yunet_2023mar.onnx")


def make_detector(model):
    if model and os.path.exists(model) and hasattr(cv2, "FaceDetectorYN"):
        yn = cv2.FaceDetectorYN.create(model, "", (320, 320), 0.8)

        def det(img):
            yn.setInputSize((img.shape[1], img.shape[0]))
            _, f = yn.detect(img)
            if f is None or len(f) == 0:
                return None
            x, y, w, h = max(f, key=lambda b: b[2] * b[3])[:4]
            return x + w / 2, y + h / 2, h
        return det, "yunet"
    if hasattr(cv2, "CascadeClassifier"):
        cc = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))

        def det(img):
            g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
            f = cc.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(120, 120))
            if len(f) == 0:
                return None
            x, y, w, h = max(f, key=lambda b: b[2] * b[3])
            return x + w / 2, y + h / 2, h
        return det, "haar"
    return None, "none"


def grab(src, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
                        "-vf", "scale=1080:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        return None
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    a = ap.parse_args()
    detect, kind = make_detector(a.model)
    if not detect:
        print("No face detector available (OpenCV 5 needs the YuNet model file, see the docstring). "
              "Using hand-set or centred positions; check every frame.")
    edl = json.load(open(a.edl, encoding="utf-8"))
    last = None
    for p in edl:
        d = p["src_out"] - p["src_in"]
        hits = []
        for k in (0.15, 0.5, 0.85):
            img = grab(p["src"], p["src_in"] + d * k)
            if img is None:
                continue
            p["src_w"], p["src_h"] = img.shape[1], img.shape[0]
            r = detect(img) if detect else None
            if r:
                hits.append(r)
        if hits:
            m = np.median(np.array(hits), axis=0)
            p.update(cx=int(m[0]), cy=int(m[1]), fh=int(m[2]), face=kind)
        elif "cx" in p and p.get("face") != "guessed":
            p["face"] = "hand-set"
        else:
            # median of Nazil's desk setup in v1 (iPhone portrait, seated): face centre ~52% down, ~340 px tall
            cx, cy, fh = last or (560, int(p.get("src_h", 1920) * 0.52), 340)
            p.update(cx=cx, cy=cy, fh=fh, face="guessed")
        last = (p["cx"], p["cy"], p["fh"])
        print(f"{p['beat']:>5} {p['clip']} {p['src_in']:7.2f}  {p['src_w']}x{p['src_h']}  face {p['face']:8} "
              f"cx {p['cx']} cy {p['cy']} fh {p['fh']}")
    json.dump(edl, open(a.edl, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
