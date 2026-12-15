"""base.mp4 + motion graphics (mg/renders/graphics.webm, placed per mg/segments.json) + graphics.ass + soundtrack
-> Export/youtube/GITEX_Global_2026_Day3_Vlog_1080p.mp4.  --preview=T1,T2 writes single PNG frames instead."""
import json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
S = json.load(open("mg/segments.json"))
OUT = "../../Export/youtube/GITEX_Global_2026_Day3_Vlog_1080p.mp4"

def graph(ass=True):
    return "[0:v][1:v]overlay=0:0:eof_action=pass[o];[o]" + ("ass=edit/graphics.ass," if ass else "") + "format=yuv420p[v]"

# graphics already placed on a full-length transparent track by edit/mg_track.py
ins = ["-i", "edit/base.mp4", "-i", "mg/renders/track.mov"]
prev = [a for a in sys.argv if a.startswith("--preview=")]
if prev:
    for t in prev[0].split("=")[1].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph(), "-map", "[v]",
                        "-ss", t, "-frames:v", "1", f"analysis/frames/mg_{float(t):07.2f}.png"], check=True)
    sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", "edit/soundtrack.wav", "-filter_complex", graph(),
                "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high",
                "-r", "30", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("wrote", OUT)
