import json,glob,os,sys
sys.stdout.reconfigure(encoding='utf-8')
for f in sorted(glob.glob('analysis/transcripts/*.json')):
    d=json.load(open(f,encoding='utf-8'))
    print('==',os.path.basename(f)[:-5].replace('Nazilvlog_',''), d.get('language'))
    for s in d['segments']:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f} [{s.get('no_speech_prob',0):.2f}] {s['text'].strip()}")
