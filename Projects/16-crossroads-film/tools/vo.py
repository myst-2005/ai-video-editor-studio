import json,sys,pathlib,urllib.request,uuid,subprocess
R=pathlib.Path(__file__).resolve().parent.parent
KEY=next(l.split("=",1)[1].strip().strip('"') for l in (pathlib.Path.home()/".claude/skills/launch-video/.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
V="yK5OyHRDkLof80lsqkUP"
S=["പ്ലസ് ടു കഴിഞ്ഞാൽ, ഇനി എന്ത്?",
"ഉത്തരം തുടങ്ങുന്നത്, സ്വയം അറിയുന്നതിൽ നിന്നാണ്.",
"Myst Edge. Government of Kerala V H S E-ക്കും, Enskool-നും ഒപ്പം, ഈ test ഒരു app ആക്കി.",
"കുറച്ച് ചോദ്യങ്ങൾ. നിങ്ങളുടെ സ്വന്തം Holland code. പിന്നെ, ഒരു clear career pathway.",
"Science Fair-ൽ, നൂറുകണക്കിന് students, സ്വന്തം വഴി കണ്ടെത്തി.",
"Myst Edge. We built the tech, for education."]
sys.stdout.reconfigure(encoding="utf-8")
for i in ([int(x) for x in sys.argv[1:]] or range(1,7)):
    p=R/f"vo/l{i}.mp3"
    q=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128",data=json.dumps({"text":S[i-1],"model_id":"eleven_v3","voice_settings":{"stability":0.5,"similarity_boost":0.75}}).encode(),headers={"xi-api-key":KEY,"Content-Type":"application/json"})
    p.write_bytes(urllib.request.urlopen(q,timeout=180).read())
    b=uuid.uuid4().hex
    fld=lambda n,v:f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    d=fld("model_id","scribe_v1")+fld("language_code","eng" if i==6 else "mal")+f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+p.read_bytes()+f"\r\n--{b}--\r\n".encode()
    r=json.loads(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text",data=d,headers={"xi-api-key":KEY,"Content-Type":f"multipart/form-data; boundary={b}"}),timeout=180).read())
    (R/f"vo/l{i}.json").write_text(json.dumps(r,ensure_ascii=False),encoding="utf-8")
    dur=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]).decode().strip()
    print(i,dur,"|",r["text"]," ".join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in r["words"] if w["type"]=="word"))
