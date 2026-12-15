import sys, numpy as np, cv2
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
H, W = im.shape[:2]
# ---- hero: grabcut cutout
x0,y0,x1,y1 = 0, 80, 475, 1010
crop = im[y0:y1, x0:x1].copy()
mask = np.zeros(crop.shape[:2], np.uint8)
rect = (30, 20, 430, 900)
bgd = np.zeros((1,65), np.float64); fgd = np.zeros((1,65), np.float64)
cv2.grabCut(crop, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
# force bright body pixels as fg
lum = crop.mean(axis=2)
mask[(lum > 95)] = cv2.GC_FGD
cv2.grabCut(crop, mask, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
a = np.where((mask==1)|(mask==3), 255, 0).astype(np.uint8)
# keep biggest component
n, lab, st, _ = cv2.connectedComponentsWithStats(a)
if n > 1:
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a = np.where(lab==k, 255, 0).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((7,7),np.uint8))
a = cv2.GaussianBlur(a, (5,5), 0)
rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA); rgba[:,:,3] = a
up = cv2.resize(rgba, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(f"{out}/mascot_hero.png", up)
# ---- tiles: feathered vignette
tiles = {
 'problem': (478,62,814,325), 'analysis': (829,62,1165,325), 'planning': (1180,62,1515,325),
 'solution': (478,381,814,615), 'automation': (829,381,1165,615), 'collab': (1180,381,1515,615),
 'execution': (478,675,814,910), 'growth': (829,675,1165,910), 'global': (1180,675,1515,910)}
for name,(a0,b0,a1,b1) in tiles.items():
    c = im[b0:b1, a0:a1]
    h, w = c.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    # rounded-rect distance feather
    dx = np.minimum(xx, w-1-xx); dy = np.minimum(yy, h-1-yy)
    d = np.minimum(dx, dy).astype(np.float32)
    m = np.clip((d - 6) / 34.0, 0, 1); m = m*m*(3-2*m)
    rgba = cv2.cvtColor(c, cv2.COLOR_BGR2BGRA); rgba[:,:,3] = (m*255).astype(np.uint8)
    up = cv2.resize(rgba, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
    # gentle unsharp
    bl = cv2.GaussianBlur(up[:,:,:3], (0,0), 2.0)
    up[:,:,:3] = cv2.addWeighted(up[:,:,:3], 1.35, bl, -0.35, 0)
    cv2.imwrite(f"{out}/mascot_{name}.png", up)
print("ok")
