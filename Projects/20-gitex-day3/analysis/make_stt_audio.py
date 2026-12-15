"""Join clip audio into one MP3 for a single ElevenLabs STT run, 2 s silence between clips.
usage: python analysis/make_stt_audio.py <name> <clip> <clip> ...   -> analysis/audio/<name>.mp3 + <name>_offsets.json"""
import subprocess, json, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
name, clips = sys.argv[1], sys.argv[2:]
A = 'analysis/audio'; GAP = 2.0
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',str(GAP),f'{A}/gap.wav'], check=True)
offs, t, lst = [], 0.0, []
for c in clips:
    w = f'{A}/{c}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'footage_30fps/{c}.mp4','-vn','-ac','1','-ar','44100',w], check=True)
    d = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',w]))
    offs.append({'clip': c, 'start': round(t, 3), 'dur': round(d, 3)}); t += d + GAP
    lst += [f"file '{c}.wav'", "file 'gap.wav'"]
open(f'{A}/{name}_list.txt','w').write('\n'.join(lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{A}/{name}_list.txt','-c:a','libmp3lame','-b:a','128k',f'{A}/{name}.mp3'], check=True)
json.dump(offs, open(f'{A}/{name}_offsets.json','w'), indent=1)
print(name, len(clips), 'clips', round(t/60, 2), 'min')
