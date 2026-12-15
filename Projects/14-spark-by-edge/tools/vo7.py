"""v7 YouTube Live film: voice in three languages + Scribe check.
usage: python -X utf8 -I tools/vo7.py en|ml|hi [line numbers]  -> vo/v7/<lang>/lineNN.mp3 + json"""
import importlib.util, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("vo5", R / "tools/vo5.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
VOICE = {"en": "2zRM7PkgwBPiau2jvVXc", "ml": "YC7kIECPG5vM2RiP22Rd", "hi": "1qEiC6qsybMkmnNdVMbK"}   # Monika (Indian English), Namitha, Monika (Hindi)
CODE = {"en": "eng", "ml": "mal", "hi": "hin"}
TAGS = ["[curious]", "[confident]", "[cheerfully]", "[cheerfully]", "[confident]", "[excited]", "[warmly]", "[excited]", "[excited]"]   # line 9 is the benefits beat; it plays before line 8
LINES = {
 "en": ["Teaching live on YouTube? Hundreds watch. Two reply.",
        "Drop one Spark PIN in the chat.",
        "Students join on a phone or laptop. No account needed.",
        "Open with a word cloud.",
        "Run a timed quiz, and see exactly where the class went wrong.",
        "End with a speed round. First correct answer gets a thousand points.",
        "No time to prepare? AI drafts a quiz from your notes. You check it, and host.",
        "Spark by Edge. Make every live class engaging.",
        "More engagement. Better interaction. Students learn more. And your channel grows!"],
 "ml": ["YouTube-ൽ live class എടുക്കുന്നുണ്ടോ? കാണാൻ നൂറുകണക്കിന് പേർ. Reply, രണ്ടു പേർ മാത്രം.",
        "Chat-ൽ ഒരു Spark PIN share ചെയ്യൂ.",
        "ഫോണിലോ laptop-ലോ students join ചെയ്യും. Account വേണ്ട.",
        "ഒരു word cloud-ൽ തുടങ്ങാം.",
        "ഇടയ്ക്ക് ഒരു timed quiz. എവിടെയാണ് തെറ്റിയതെന്ന് അപ്പോൾ തന്നെ കാണാം.",
        "അവസാനം, speed round. ആദ്യത്തെ ശരിയുത്തരത്തിന് ആയിരം points.",
        "Quiz ഉണ്ടാക്കാൻ സമയമില്ലേ? നിങ്ങളുടെ notes-ൽ നിന്ന് AI draft ചെയ്യും. നോക്കിയിട്ട് host ചെയ്യാം.",
        "Spark by Edge. ഓരോ live class-ഉം engaging ആക്കാം.",
        "Students-ന്റെ engagement കൂടും. Interaction മെച്ചപ്പെടും. അവർ കൂടുതൽ പഠിക്കും. നിങ്ങളുടെ channel-ഉം വളരും!"],
 "hi": ["YouTube पर live पढ़ाते हैं? देखते सैकड़ों हैं, जवाब देते हैं सिर्फ़ दो।",
        "Chat में बस एक Spark PIN डालिए।",
        "Students phone या laptop से join करेंगे। Account की ज़रूरत नहीं।",
        "Word cloud से class शुरू कीजिए।",
        "बीच में एक timed quiz। Class कहाँ अटकी है, तुरंत दिख जाएगा।",
        "आख़िर में speed round। पहले सही जवाब पर, एक हज़ार points।",
        "Quiz बनाने का time नहीं? आपके notes से AI draft बना देगा। आप check कीजिए, और host कीजिए।",
        "Spark by Edge. अपनी हर class को engaging बनाइए।",
        "Students का engagement बढ़ेगा। Interaction बेहतर होगा। वो ज़्यादा सीखेंगे। और आपका channel भी grow करेगा!"]}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); L = sys.argv[1]
    v.VOICE, v.LINES, v.TAGS, v.OUT = VOICE[L], LINES[L], TAGS, R / "vo/v7" / L; v.OUT.mkdir(parents=True, exist_ok=True)
    import urllib.request; _r = urllib.request.Request          # vo5.stt is fixed to Malayalam; swap the language code
    def Req(url, data=None, headers={}): return _r(url, data=data.replace(b"\r\n\r\nmal\r\n", f"\r\n\r\n{CODE[L]}\r\n".encode()) if data else data, headers=headers)
    urllib.request.Request = Req
    for i in ([int(x) for x in sys.argv[2:]] or range(1, 10)):
        v.tts(i); v.stt(i)
        w = [x for x in json.loads((v.OUT / f"line{i:02d}.json").read_text(encoding="utf-8"))["words"] if x["type"] == "word"]
        print("    ", " ".join(f"{x['text']}@{x['start']:.2f}-{x['end']:.2f}" for x in w))
