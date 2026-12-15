"""Spark tutorial voiceover with a free Microsoft neural voice (edge-tts), with word timings.
usage: python -X utf8 tools/vo_free.py [--voice en-IN-PrabhatNeural] [line numbers]  -> vo/lineNN.mp3 + vo/lineNN.json"""
import asyncio, json, pathlib, subprocess, sys
import edge_tts

R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "vo"; OUT.mkdir(exist_ok=True)
LINES = json.loads((R / "data/lines.json").read_text(encoding="utf-8"))
args = sys.argv[1:]
VOICE = args[args.index("--voice") + 1] if "--voice" in args else "en-IN-PrabhatNeural"
nums = [int(a) for a in args if a.isdigit()]
RATE = "+4%"


async def tts(i):
    text = LINES[i - 1].replace("UTF-8", "U T F 8").replace("CSV", "C S V").replace("PDF", "P D F")
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7; words.append({"text": ch["text"], "start": round(s, 3), "end": round(s + ch["duration"] / 1e7, 3)})
    p = OUT / f"line{i:02d}.mp3"; p.write_bytes(bytes(audio))
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())
    (OUT / f"line{i:02d}.json").write_text(json.dumps({"text": LINES[i - 1], "voice": VOICE, "dur": d, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{i:2d} {d:5.2f}s  {LINES[i - 1][:70]}")


async def main():
    for i in (nums or range(1, len(LINES) + 1)):
        for k in range(6):
            try: await tts(i); break
            except Exception as e: print("  retry", i, type(e).__name__); await asyncio.sleep(3 + 4 * k)
        else: raise SystemExit(f"line {i} failed")
        await asyncio.sleep(0.8)

asyncio.run(main())
