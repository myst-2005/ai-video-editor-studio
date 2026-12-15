import subprocess, io, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 22)
items = [x.split('@') for x in sys.argv[2:]]
rows = []
for clip, t in items:
    p = subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f'footage_30fps/IMG_{clip}.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-'], capture_output=True)
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB')
    vs = [('orig', im), ('cw90', im.rotate(-90, expand=True)), ('ccw90', im.rotate(90, expand=True)), ('180', im.rotate(180)), ('mirror', ImageOps.mirror(im))]
    tiles = []
    for name, v in vs:
        v = v.copy(); v.thumbnail((300, 300)); c = Image.new('RGB', (300, 300), (20,20,20)); c.paste(v, ((300-v.width)//2, (300-v.height)//2))
        d = ImageDraw.Draw(c); d.rectangle([0,0,170,26], fill=0); d.text((4,1), f'{clip} {name}', fill=(255,220,0), font=F); tiles.append(c)
    rows.append(tiles)
S = Image.new('RGB', (5*304, len(rows)*304), 0)
for r, tiles in enumerate(rows):
    for c, t in enumerate(tiles): S.paste(t, (c*304, r*304))
S.save(sys.argv[1], quality=85)
