"""One contact sheet per 6 clips: 5 frames across each clip, label with clip + time. -> analysis/frames/sheet_NN.jpg"""
import subprocess, io, os, glob, json
from PIL import Image, ImageDraw, ImageFont, ImageOps
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 18)
clips = sorted(glob.glob('footage_30fps/*.mp4'))
TW, TH, N = 320, 180, 5
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def grab(f, t):
    p = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-f','image2pipe','-vcodec','png','-'], capture_output=True)
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB')
    if im.height > im.width:
        bg = Image.new('RGB', (TW, TH), (25,25,25)); im.thumbnail((TW, TH)); bg.paste(im, ((TW-im.width)//2, 0)); return bg
    return ImageOps.fit(im, (TW, TH))
info = {}
for k in range(0, len(clips), 6):
    g = clips[k:k+6]
    S = Image.new('RGB', (N*(TW+4), len(g)*(TH+4)), (10,10,10))
    for r, f in enumerate(g):
        d = dur(f); name = os.path.basename(f)[4:8]; info[name] = round(d, 2)
        for c in range(N):
            t = d*(c+0.5)/N
            im = grab(f, t); dr = ImageDraw.Draw(im)
            dr.rectangle([0,0,140,22], fill=(0,0,0)); dr.text((4,1), f'{name} @{t:.1f}s', fill=(255,220,0), font=F)
            S.paste(im, (c*(TW+4), r*(TH+4)))
    S.save(f'analysis/frames/sheet_{k//6+1:02d}.jpg', quality=80)
json.dump(info, open('analysis/durations.json','w'), indent=0)
print(len(clips), 'clips,', round(sum(info.values())/60,1), 'min')
