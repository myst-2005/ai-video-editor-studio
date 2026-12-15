"""analysis/whisper/translate/*.json -> analysis/stt/IMG_xxxx.json (same shape as Day 2's split_stt.py output,
read by edit/cutlist.py) + analysis/transcript_by_clip.md. English words come from Whisper large-v3 'translate'."""
import json, glob, os, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
os.makedirs('analysis/stt', exist_ok=True)
log = json.load(open('analysis/durations.json'))
out = open('analysis/transcript_by_clip.md', 'w', encoding='utf-8')
out.write('# Day 3 transcript (English, Whisper large-v3 translate)\n\nTimes are seconds in footage_30fps/. '
          '`?` = low-confidence line (avg logprob < -0.8 or likely not speech): check before using as a caption.\n')
for f in sorted(glob.glob('analysis/whisper/translate/*.json')):
    d = json.load(open(f, encoding='utf-8')); c = d['clip']; dur = log.get(c[4:], 0)
    segs = [s for s in d['segments'] if s['text']]
    words = [{'text': w['text'], 'start': w['start'], 'end': w['end']} for s in segs for w in s['words']]
    json.dump({'clip': c, 'dur': dur, 'words': words}, open(f'analysis/stt/{c}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    out.write(f"\n## {c[4:]}  ({dur:.1f}s, detected {d['language']} {d['lang_prob']})\n")
    if not segs: out.write('  (no speech)\n')
    for s in segs:
        flag = ' ?' if s['avg_logprob'] < -0.8 or s['no_speech_prob'] > 0.5 else ''
        out.write(f"  {s['start']:5.1f}-{s['end']:5.1f}{flag}  {s['text']}\n")
out.close()
print(open('analysis/transcript_by_clip.md', encoding='utf-8').read())
