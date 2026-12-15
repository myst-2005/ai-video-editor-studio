import json,subprocess,io,os
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import csv, sys
sys.path.insert(0,'edit')
from day3_fix import ROTATE, PIL_ROT
rows=list(csv.DictReader(open('edit/timeline.csv',encoding='utf-8')))
F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',20)
W,H=384,216
def grab(r):
    if r['clip'].startswith('P'):
        im=ImageOps.exif_transpose(Image.open(r['src'])).convert('RGB')
    else:
        t=(float(r['src_in'])+float(r['src_out']))/2
        p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',r['src'],'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True)
        im=Image.open(io.BytesIO(p.stdout)).convert('RGB')
    if r['clip'] in ROTATE: im=im.rotate(PIL_ROT[ROTATE[r['clip']]],expand=True)
    if r['flip']=='True': im=ImageOps.mirror(im)
    # 16:9 frame; portrait -> blurred fill
    bg=ImageOps.fit(im,(W,H)).filter(ImageFilter.GaussianBlur(12)) if im.width<im.height*1.5 else None
    fg=im.copy(); fg.thumbnail((W,H)) if bg else None
    if bg is None: return ImageOps.fit(im,(W,H))
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2)); return bg
tiles=[]
for r in rows:
    im=grab(r); d=ImageDraw.Draw(im)
    lab=f"S{int(r['n']):02d}  {float(r['rec_in'])//60:.0f}:{float(r['rec_in'])%60:04.1f}  ({r['clip']})"
    d.rectangle([0,0,W,26],fill=(0,0,0)); d.text((6,2),lab,fill=(255,220,0),font=F)
    tiles.append(im)
cols=6; per=36
for k in range(0,len(tiles),per):
    g=tiles[k:k+per]; rws=(len(g)+cols-1)//cols
    S=Image.new('RGB',(cols*(W+6),rws*(H+6)),(15,15,15))
    for i,t in enumerate(g): S.paste(t,((i%cols)*(W+6),(i//cols)*(H+6)))
    S.save(f'edit/storyboard_frames_{k//per+1}.jpg',quality=82)
print('ok')
