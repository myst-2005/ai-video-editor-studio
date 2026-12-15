"""voice_raw + music + sfx -> edit/soundtrack.wav at -14 LUFS / -1 dBTP (two-pass loudnorm).
Voice: highpass, light denoise, levelled shot to shot. Music ducks under the voice (sidechain)
and sits lower under the vlog than under the trailer."""
import json, os, re, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); os.chdir(ROOT)
P = json.load(open("edit/picks.json", encoding="utf-8"))
TITLE = next(p for p in P if p["caption"].startswith("TITLE"))
T_BED = TITLE["rec_in"] + TITLE["dur"]

chain = (
    "[0:a]highpass=f=80,afftdn=nf=-28,dynaudnorm=f=150:g=15:m=10:p=0.9,"
    "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,asplit=2[v][vsc];"
    # raw music: trailer cue ~-16.7 LUFS, bed ~-22.2 LUFS. Duck ~7 dB under speech ->
    # trailer music ~4 dB under the voice lines, vlog bed ~12 dB under the voice, ~6 dB under on B-roll.
    f"[1:a]volume='if(lt(t,{T_BED:.2f}),1.4,1.5)':eval=frame[m];"
    "[m][vsc]sidechaincompress=threshold=0.06:ratio=4:attack=25:release=450[md];"
    "[2:a]volume=1.0[s];"
    "[v][md][s]amix=inputs=3:normalize=0:duration=first[mix]"
)
ins = ["-i", "edit/voice_raw.wav", "-i", "edit/music.wav", "-i", "edit/sfx.wav"]
r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *ins, "-filter_complex", chain + ";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)[-1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", chain + f";[mix]{ln},aresample=48000[out]",
                "-map", "[out]", "-c:a", "pcm_s24le", "edit/soundtrack.wav"], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "edit/soundtrack.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
summ = r.stderr[r.stderr.rfind("Summary:"):]
print(" ".join(l.strip() for l in summ.splitlines() if re.search(r"I:|Peak:|LRA:", l)))
