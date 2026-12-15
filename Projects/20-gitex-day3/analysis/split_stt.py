import json,sys,os
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('analysis/gitex_all_audio_mal.json',encoding='utf-8'))
offs=json.load(open('analysis/audio/offsets.json'))
words=[w for s in d['segments'] for w in s['words'] if w['text'].strip()]
os.makedirs('analysis/stt',exist_ok=True)
out=open('analysis/transcript_by_clip.md','w',encoding='utf-8')
for o in offs:
    a,b=o['start'],o['start']+o['dur']+0.3
    ws=[{'text':w['text'],'start':round(w['start_time']-a,2),'end':round(min(w['end_time'],a+o['dur'])-a,2)} for w in words if a-0.05<=w['start_time']<b]
    json.dump({'clip':o['clip'],'dur':o['dur'],'words':ws},open(f"analysis/stt/{o['clip']}.json",'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    name=o['clip'].replace('Nazilvlog_','').replace('_video','')
    out.write(f"\n## {name}  ({o['dur']:.1f}s)\n")
    # phrases split on gaps >0.6
    ph=[];cur=[]
    for w in ws:
        if cur and w['start']-cur[-1]['end']>0.6: ph.append(cur);cur=[]
        cur.append(w)
    if cur: ph.append(cur)
    if not ph: out.write("  (no speech)\n")
    for p in ph: out.write(f"  {p[0]['start']:5.1f}-{p[-1]['end']:5.1f}  {' '.join(x['text'] for x in p)}\n")
out.close()
print(open('analysis/transcript_by_clip.md',encoding='utf-8').read())
