"""Lay the rendered graphics (mg/renders/graphics.webm) onto a full-length transparent track at their vlog times:
mg/renders/track.mov (PNG-in-MOV, RGBA, 30 fps, same frame count as base.mp4). Built piece by piece, then joined."""
import json, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
S = json.load(open("mg/segments.json")); FPS = 30
TOTAL = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                            "-of", "csv=p=0", "edit/base.mp4"], capture_output=True, text=True).stdout.strip())
os.makedirs("mg/renders/parts", exist_ok=True)
enc = ["-c:v", "png", "-pix_fmt", "rgba", "-r", str(FPS)]
parts, pos = [], 0
def gap(n, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0.0:s=1920x1080:r={FPS},format=rgba",
                    "-frames:v", str(n), *enc, name], check=True)
for i, s in enumerate(S):
    a, n = round(s["at"] * FPS), round(s["dur"] * FPS)
    if a > pos:
        parts.append(f"mg/renders/parts/gap{i:02d}.mov"); gap(a - pos, parts[-1])
    parts.append(f"mg/renders/parts/seg{i:02d}.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", "mg/renders/graphics.webm", "-vf",
                    f"trim=start_frame={round(s['mg_start'] * FPS)}:end_frame={round(s['mg_start'] * FPS) + n},setpts=PTS-STARTPTS,format=rgba",
                    "-frames:v", str(n), *enc, parts[-1]], check=True)
    pos = a + n
if TOTAL > pos:
    parts.append("mg/renders/parts/gap_end.mov"); gap(TOTAL - pos, parts[-1])
open("mg/renders/parts/list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "mg/renders/parts/list.txt", "-c", "copy", "mg/renders/track.mov"], check=True)
n = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0",
                    "mg/renders/track.mov"], capture_output=True, text=True).stdout.strip()
print(f"track.mov frames {n} / base {TOTAL}")
