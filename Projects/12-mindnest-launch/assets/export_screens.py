# Cut phone screens (1170x2532) out of the stitched Figma frames in frames/, trimming gray canvas edges.
import numpy as np
from PIL import Image
W,H=1170,2532
m={'category':'catsub_0','subcat':'catsub_1','home_trauma':'trauma_0','cred':'cred_0','review':'status_0','approved':'status_1',
   'therapists':'ther_0','book':'ther_1','chat':'ther_2','video':'ther_5','community':'comm_0','post':'comm_1',
   'wellness':'selfhelp_0','sounds':'selfhelp_1','player':'selfhelp_2','meditate':'selfhelp_3'}
for k in range(6): m[f'home{k+1}']=f'homes_{k}'
def trimmed(src):
    im=Image.open(f'frames/{src}.png').convert('RGB'); a=np.asarray(im).astype(int)
    g=(np.abs(a-245).sum(2)<10)
    L=int(np.argmax(g.mean(0)<0.6)); T=int(np.argmax(g[:, L:].mean(1)<0.6)); R=int(np.argmax(g.mean(0)[::-1]<0.6))
    return im.crop((L, T, im.width-R, im.height))
for name,src in m.items():
    im=trimmed(src); fw=min(im.width,682); fh=round(fw*H/W)
    c=im.crop((0,0,fw,min(fh,im.height)))
    if c.height<fh:
        n=Image.new('RGB',(fw,fh),c.getpixel((fw//2,c.height-3))); n.paste(c,(0,0)); c=n
    c.resize((W,H),Image.LANCZOS).save(f'screens/{name}.png')
for name,src in [('trauma_full','trauma_0'),('cred_full','cred_0')]:
    im=trimmed(src); fw=min(im.width,682); im=im.crop((0,0,fw,im.height))
    h=round(im.height*W/fw); h-=h%2; im.resize((W,h),Image.LANCZOS).save(f'screens/{name}.png')
print('ok')
