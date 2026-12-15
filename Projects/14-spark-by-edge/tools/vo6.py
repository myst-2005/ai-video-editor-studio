"""v6 15 s film voice. usage: python -X utf8 -I tools/vo6.py [line numbers]  -> vo/v6/lineNN.mp3 + Scribe json"""
import json, sys, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("vo5", R / "tools/vo5.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.OUT = R / "vo/v6"
v.TAGS = ["[curious]", "[confident]", "[excited]", "[confident]", "[confident]"]
v.LINES = ["ഓൺലൈൻ ക്ലാസിൽ, ആരും മിണ്ടുന്നില്ലേ?", "ഒരു PIN മതി.", "എല്ലാവരും answer ചെയ്യും.",
           "ആർക്ക് മനസ്സിലായില്ലെന്ന് live ആയി അറിയാം.", "Ask. Answer. Learn."]
for i in ([int(x) for x in sys.argv[1:]] or range(1, 6)):
    v.tts(i); v.stt(i)
    w = [x for x in json.loads((v.OUT / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if x["type"] == "word"]
    print("   ", [(x["text"], round(x["start"], 2), round(x["end"], 2)) for x in w])
