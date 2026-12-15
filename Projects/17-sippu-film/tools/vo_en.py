import json,sys,pathlib,urllib.request,uuid,subprocess
R=pathlib.Path(__file__).resolve().parent.parent
KEY=next(l.split("=",1)[1].strip().strip('"') for l in (pathlib.Path.home()/".claude/skills/launch-video/.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY="))
N,S="0naUOaPsJQjKMakakAA3","8VTILyp3oibFrXwPpZJQ"   # Nazil, Sunaina (the Sippu orange)
L=[(S,"[excited] Wow, look at this crowd! How do we bring them to our stall?"),
(N,"[confident] Simple! Make it a game."),
(N,"[excited] Scan. ... Run! ... Score points! ... Win discounts!"),
(S,"[excited] Look! Everyone's coming to the stall!"),
(N,"[confident] We built it for Sippu. We helped them increase footfall. A complete brand activation!"),
(N,"[friendly] Want this for your brand? Contact Myst International.")]
sys.stdout.reconfigure(encoding="utf-8")
for i in ([int(x) for x in sys.argv[1:]] or range(1,len(L)+1)):
    p=R/f"vo/e{i}.mp3"; v,t=L[i-1]
    q=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128",data=json.dumps({"text":t,"model_id":"eleven_v3","voice_settings":{"stability":0.5,"similarity_boost":0.75}}).encode(),headers={"xi-api-key":KEY,"Content-Type":"application/json"})
    p.write_bytes(urllib.request.urlopen(q,timeout=180).read())
    b=uuid.uuid4().hex
    fld=lambda n,v:f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    d=fld("model_id","scribe_v1")+fld("language_code","eng")+f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+p.read_bytes()+f"\r\n--{b}--\r\n".encode()
    r=json.loads(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text",data=d,headers={"xi-api-key":KEY,"Content-Type":f"multipart/form-data; boundary={b}"}),timeout=180).read())
    (R/f"vo/e{i}.json").write_text(json.dumps(r,ensure_ascii=False),encoding="utf-8")
    dur=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]).decode().strip()
    print(i,dur,"|"," ".join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in r["words"] if w["type"]=="word"))
