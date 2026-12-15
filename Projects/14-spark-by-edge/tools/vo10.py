"""v9 reel: Viraj voice (eleven_v3, English) + Scribe word timings.
usage: python -X utf8 -I tools/vo8.py [line numbers]  -> vo/v10/lineNN.mp3 + .json"""
import importlib.util, json, pathlib, sys, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("vo5", R / "tools/vo5.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.VOICE = "bajNon13EdhNMndG3z05"   # Viraj - Energetic and Confident (Indian English)
v.TAGS = ["[excited]", "[confident]", "[cheerfully]", "[cheerfully]", "[confident]", "[excited]"]
v.LINES = ["Big news, teachers! Spark is now on... Claude!",
           "Live quizzes, in three simple steps.",
           "Step one. In Claude, add a custom connector, and paste the Spark link.",
           "Step two. Drop your notes or a PDF, and ask for a quiz.",
           "Step three. Say, host it. Share the PIN, and your class plays live.",
           "And the best part? It's free! Spark by Edge, now on Claude. The link is in the bio!"]
v.OUT = R / "vo/v10"; v.OUT.mkdir(parents=True, exist_ok=True)
_r = urllib.request.Request
def Req(url, data=None, headers={}): return _r(url, data=data.replace(b"\r\n\r\nmal\r\n", b"\r\n\r\neng\r\n") if data else data, headers=headers)
urllib.request.Request = Req
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for i in ([int(x) for x in sys.argv[1:]] or range(1, 7)):
        v.tts(i); v.stt(i)
        w = [x for x in json.loads((v.OUT / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if x["type"] == "word"]
        print("    ", " ".join(f"{x['text']}@{x['start']:.2f}-{x['end']:.2f}" for x in w))
