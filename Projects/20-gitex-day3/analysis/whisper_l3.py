"""faster-whisper large-v3 on clips. usage: python analysis/whisper_l3.py <task translate|transcribe> <lang|auto> clip1 clip2 ...
-> analysis/whisper/<task>/<clip>.json (segments + words)"""
import sys, os, json, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
task, lang, clips = sys.argv[1], sys.argv[2], sys.argv[3:]
M = 'D:/hf-models/models--Systran--faster-whisper-large-v3/snapshots/edaa852ec7e145841d8ffdb056a99866b5f0a478'
try:
    model = WhisperModel(M, device='cuda', compute_type='int8_float16'); dev = 'cuda'
    list(model.transcribe('footage_30fps/IMG_0931.mp4')[0])
except Exception as e:
    print('cuda unavailable:', str(e)[:80]); model = WhisperModel(M, device='cpu', compute_type='int8', cpu_threads=12); dev = 'cpu'
out = f'analysis/whisper/{task}'; os.makedirs(out, exist_ok=True)
for c in clips:
    t0 = time.time()
    segs, info = model.transcribe(f'footage_30fps/{c}.mp4', task=task, language=None if lang == 'auto' else lang,
                                  beam_size=5, word_timestamps=True, vad_filter=True, vad_parameters={'min_silence_duration_ms': 400},
                                  condition_on_previous_text=False, initial_prompt='GITEX Global 2026, Dubai. Vlog in Malayalam and English (Manglish).')
    S = [{'start': round(s.start, 2), 'end': round(s.end, 2), 'text': s.text.strip(), 'avg_logprob': round(s.avg_logprob, 2), 'no_speech_prob': round(s.no_speech_prob, 2),
          'words': [{'text': w.word.strip(), 'start': round(w.start, 2), 'end': round(w.end, 2), 'p': round(w.probability, 2)} for w in (s.words or [])]} for s in segs]
    json.dump({'clip': c, 'language': info.language, 'lang_prob': round(info.language_probability, 2), 'segments': S}, open(f'{out}/{c}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'== {c} [{info.language} {info.language_probability:.2f}] {dev} {time.time()-t0:.0f}s', flush=True)
    for s in S: print(f"  {s['start']:6.2f}-{s['end']:6.2f} {s['text']}", flush=True)
