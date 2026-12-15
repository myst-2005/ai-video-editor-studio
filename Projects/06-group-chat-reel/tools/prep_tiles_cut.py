import sys, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
tiles = {
 'problem': (478,62,814,325), 'analysis': (829,62,1165,325), 'planning': (1180,62,1515,325),
 'solution': (478,381,814,615), 'automation': (829,381,1165,615),
 'execution': (478,675,814,910), 'growth': (829,675,1165,910), 'global': (1180,675,1515,910)}
sheet = []
for name,(a0,b0,a1,b1) in tiles.items():
    c = im[b0:b1, a0:a1].copy(); h,w = c.shape[:2]
    mask = np.zeros((h,w), np.uint8)
    bgd = np.zeros((1,65)); fgd = np.zeros((1,65))
    cv2.grabCut(c, mask, (8,8,w-16,h-12), bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    lum = c.mean(axis=2)
    mask[lum > 100] = cv2.GC_FGD
    cv2.grabCut(c, mask, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
    a = np.where((mask==1)|(mask==3), 255, 0).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    keep = np.zeros_like(a)
    for k in range(1,n):
        if st[k, cv2.CC_STAT_AREA] > 400: keep[lab==k] = 255
    a = cv2.GaussianBlur(keep, (3,3), 0)
    # soften tile edges anyway
    yy,xx = np.mgrid[0:h,0:w]; d = np.minimum(np.minimum(xx,w-1-xx), np.minimum(yy,h-1-yy)).astype(np.float32)
    a = (a * np.clip(d/10.0,0,1)).astype(np.uint8)
    rgba = cv2.cvtColor(c, cv2.COLOR_BGR2BGRA); rgba[:,:,3] = a
    up = cv2.resize(rgba, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(up[:,:,:3], (0,0), 2.0)
    up[:,:,:3] = cv2.addWeighted(up[:,:,:3], 1.35, bl, -0.35, 0)
    cv2.imwrite(f"{out}/cut_{name}.png", up)
    bgc = np.zeros((h,w,3), np.uint8); bgc[:] = (90,30,20)
    al = (a[:,:,None]/255.0); comp = (c*al + bgc*(1-al)).astype(np.uint8)
    cv2.putText(comp, name, (6,18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    sheet.append(cv2.resize(comp, (336,263)))
rows = [np.hstack(sheet[i:i+4]) for i in (0,4)]
cv2.imwrite(sys.argv[3], np.vstack(rows))
