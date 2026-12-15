"""picks.json -> edit/base.mp4 (1920x1080 30fps, picture only) + edit/voice.wav (all on-camera sound).

Per piece: flip front-camera clips, rotate sideways clips (day3_fix.ROTATE), portrait -> blurred fill, punch-in zoom,
B-roll covers, photos with a slow push-in, light grade. Pieces render in parallel, then concat.
Usage: python edit/render_base.py [--only S05,S06]
"""
import json, os, subprocess, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
SEG = "edit/_pieces"; os.makedirs(SEG, exist_ok=True)
PH = "edit/_photos"; os.makedirs(PH, exist_ok=True)
W, H, FPS = 1920, 1080, 30
GRADE = "eq=contrast=1.05:saturation=0.95,unsharp=5:5:0.35:5:5:0"
from day3_fix import ROTATE
VOL = {"sync": 1.0, "stage sound": 0.8, "nat": 0.35, "music": 0.15, "music hit": 0.0}
picks = json.load(open("edit/picks.json", encoding="utf-8"))

def prep_photo(path, flip):
    """Oriented, flipped, composed on a 3840x2160 canvas (portrait -> blurred fill)."""
    out = os.path.join(PH, os.path.basename(path)[:-4] + "_v2.png")
    if os.path.exists(out): return out
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if flip: im = ImageOps.mirror(im)
    CW, CH = 3840, 2160
    if im.width / im.height >= 1.2:  # landscape (incl. 4:3) fills the frame; portrait gets blurred fill
        canvas = ImageOps.fit(im, (CW, CH))
    else:
        canvas = ImageOps.fit(im, (CW, CH)).filter(ImageFilter.GaussianBlur(60))
        canvas = Image.eval(canvas, lambda v: int(v * 0.8))
        fg = im.copy(); fg.thumbnail((CW, CH)); canvas.paste(fg, ((CW - fg.width) // 2, (CH - fg.height) // 2))
    canvas.save(out); return out

def vchain(inp, clip, flip, portrait, zoom=None):
    f = [f"[{inp}]"]
    ops = []
    if clip in ROTATE: ops.append(ROTATE[clip])
    if flip: ops.append("hflip")
    if zoom:
        x, y, w = zoom
        ops.append(f"crop=iw*{w}:ih*{w}:iw*{x}:ih*{y}")
    if portrait:
        pre = ",".join(ops) + "," if ops else ""
        return (f"[{inp}]{pre}split[b{inp}][f{inp}];"
                f"[b{inp}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:2,eq=brightness=-0.08[bb{inp}];"
                f"[f{inp}]scale=-2:{H}[ff{inp}];[bb{inp}][ff{inp}]overlay=(W-w)/2:0,setsar=1")
    ops += [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}", "setsar=1"]
    return f"[{inp}]" + ",".join(ops)

def photo_inputs(path, dur):
    return ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", path]

def photo_chain(inp, dur, push=0.06):
    n = int(round(dur * FPS))
    return (f"[{inp}]zoompan=z='1+{push}*on/{max(n,1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1")

def render(p):
    tag = f"S{p['n']:02d}"; vid, wav = f"{SEG}/{tag}.mp4", f"{SEG}/{tag}.wav"
    if os.path.exists(vid) and os.path.exists(wav) and "--force" not in sys.argv: return tag, "cached"
    dur, last = p["dur"], p["n"] == len(picks)
    srcdur = p["out"] - p["in"]
    args, fc = ["ffmpeg", "-v", "error", "-y"], []
    if p["clip"].startswith("P"):
        args += photo_inputs(prep_photo(p["src"], p["flip"]), dur); fc.append(photo_chain(0, dur) + f",{GRADE}[v0]")
        has_audio = False
    else:
        fat = p["fx"].get("freeze_at")
        args += ["-ss", f"{max(0.0, (fat if fat is not None else p['in']) - 0.5 / FPS):.3f}", "-t", f"{srcdur:.3f}", "-i", p["src"]]
        frz = f",trim=end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={dur:.3f}" if p["fx"].get("freeze") or fat is not None else ""
        dim = ",boxblur=24:2,eq=brightness=-0.22:saturation=0.8" if p["fx"].get("dim") else ""
        fc.append(vchain(0, p["clip"], p["flip"], p["portrait"], p["fx"].get("zoom")) + f"{frz},{GRADE}{dim}[v0]")
        has_audio = True
    cur = "v0"; k = 1
    for c in p["fx"].get("cover", []):
        cd = c["to"] - c["at"]
        if c["clip"].startswith("P"):
            args += photo_inputs(prep_photo(c["src"], c["flip"]), cd); chain = photo_chain(k, cd, 0.04)
        else:
            args += ["-ss", f"{c['src_in']:.3f}", "-t", f"{cd:.3f}", "-i", c["src"]]; chain = vchain(k, c["clip"], c["flip"], c["portrait"])
        fc.append(chain + f",{GRADE},setpts=PTS-STARTPTS+{c['at']}/TB[c{k}]")
        fc.append(f"[{cur}][c{k}]overlay=eof_action=pass:enable='between(t,{c['at']},{c['to']})'[o{k}]"); cur = f"o{k}"; k += 1
    hold = f",tpad=stop_mode=clone:stop_duration={dur - srcdur:.3f}" if last and dur > srcdur + 0.01 else ""
    fc.append(f"[{cur}]fps={FPS},trim=duration={dur:.4f},setpts=PTS-STARTPTS{hold},format=yuv420p[vout]")
    vol = VOL.get(p["audio"], 1.0)
    ain = "0:a"
    if has_audio and p["fx"].get("freeze_at") is not None:  # picture frozen elsewhere, sound from the real in-point
        args += ["-ss", f"{p['in']:.3f}", "-t", f"{srcdur:.3f}", "-i", p["src"]]; ain = f"{k}:a"
    if has_audio and vol > 0:
        fc.append(f"[{ain}]aresample=48000,aformat=channel_layouts=stereo,volume={vol},afade=t=in:d=0.012,"
                  f"areverse,afade=t=in:d=0.012,areverse,apad,atrim=0:{dur:.4f}[aout]")
    else:
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.4f}[aout]")
    cmd = args + ["-filter_complex", ";".join(fc),
                  "-map", "[vout]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(FPS), "-an", vid,
                  "-map", "[aout]", "-c:a", "pcm_s16le", wav]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: return tag, "FAIL " + r.stderr[-800:]
    return tag, "ok"

if __name__ == "__main__":
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
    todo = [p for p in picks if not only or f"S{p['n']:02d}" in only]
    with ThreadPoolExecutor(3) as ex:
        for tag, st in ex.map(render, todo):
            if st != "cached": print(tag, st, flush=True)
    if only: sys.exit()
    # verify durations, then concat
    with open(f"{SEG}/v.txt", "w") as fv, open(f"{SEG}/a.txt", "w") as fa:
        for p in picks:
            t = f"S{p['n']:02d}"; fv.write(f"file '{t}.mp4'\n"); fa.write(f"file '{t}.wav'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/v.txt", "-c", "copy", "edit/base.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/a.txt", "-c", "copy", "edit/voice_raw.wav"], check=True)
    for f in ("edit/base.mp4", "edit/voice_raw.wav"):
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
        print(f, f"{d:.2f}s")
    print("timeline", picks[-1]["rec_in"] + picks[-1]["dur"])
