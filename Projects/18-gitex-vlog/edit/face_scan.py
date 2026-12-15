"""Face size per piece of base.mp4 (YuNet). Writes edit/face_scan.json: n, rec_in, dur, clip, face h fraction (median of 5 samples), cx, cy."""
import cv2, json, os, numpy as np
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
P = json.load(open("edit/picks.json", encoding="utf-8"))
det = cv2.FaceDetectorYN.create(os.path.expanduser("~/.claude/skills/ai-video-editor/assets/models/face_detection_yunet_2023mar.onnx"), "", (960, 540), 0.6)
cap = cv2.VideoCapture("edit/base.mp4"); out = []
for p in P:
    hs, cs = [], []
    for k in range(5):
        t = p["rec_in"] + p["dur"] * (0.1 + 0.2 * k)
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if not ok: continue
        f = cv2.resize(f, (960, 540)); _, faces = det.detect(f)
        if faces is not None and len(faces):
            b = max(faces, key=lambda r: r[3]); hs.append(b[3] / 540); cs.append(((b[0] + b[2] / 2) / 960, (b[1] + b[3] / 2) / 540))
        else: hs.append(0)
    h = float(np.median(hs)) if hs else 0
    c = np.mean(cs, 0).round(2).tolist() if cs else None
    out.append(dict(n=p["n"], rec_in=round(p["rec_in"], 2), dur=round(p["dur"], 2), clip=p["clip"], section=p["section"], audio=p["audio"], face=round(h, 2), c=c, caption=p["caption"][:90]))
json.dump(out, open("edit/face_scan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out: print(f'{o["n"]:>2} {o["rec_in"]:7.2f} {o["dur"]:5.2f} {o["clip"]:>4} {o["face"]:.2f} {str(o["c"]):12s} {o["section"][:14]:14s} {o["caption"]}')
