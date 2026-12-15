"""Script-v2 (teacher hook) Malayalam VO for the 3D build, reusing vo3.py's TTS/STT calls.
usage: python -X utf8 -I tools/vo_s2.py tts|stt [line numbers...]   -> vo/v3/mlv2/lineNN.mp3 + .json
F = Namitha (problem + close), M = Ajay (Spark reveal + product).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import vo3

L = "mlv2"
vo3.LINES = json.loads((ROOT / "data/s2_lines.json").read_text(encoding="utf-8"))
vo3.VOICES[L], vo3.VOICES_M[L], vo3.STT_LANG[L] = vo3.VOICES["ml"], vo3.VOICES_M["ml"], "mal"
vo3.SPK = ["F", "F", "F", "F", "F", "M", "M", "M", "F", "F"]
vo3.TAGS = ["[curious]", "[curious]", "[sighs]", "[worried]", "[sighs]", "[excited]", "[confident]",
            "[cheerfully]", "[warmly]", "[warmly]"]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1]
    picks = [int(x) for x in sys.argv[2:]] or range(1, len(vo3.LINES[L]) + 1)
    out = ROOT / "vo/v3" / L
    for i in picks:
        (vo3.tts if mode == "tts" else vo3.stt)(L, i, out)
