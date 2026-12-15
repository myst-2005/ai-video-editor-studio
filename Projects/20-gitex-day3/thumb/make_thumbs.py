"""YouTube thumbnails (1280x720) for the GITEX Day 3 vlog, from frames of the edit.
A robots: table-tennis robot + your cut-out shocked face   B air taxi: your real frame under the propellers
C all AI: blurred AI booth + cut-out face.   -> Export/youtube/thumbnail_A_robots.jpg etc."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H = 1280, 720; OUT = "../../../Export/youtube"
IMPACT = "C:/Windows/Fonts/impact.ttf"; SEG = "C:/Windows/Fonts/seguibl.ttf"
YEL, BLUE, RED = (255, 214, 0), (5, 130, 249), (229, 57, 53)

def cover(path, box=None, blur=0, bright=1.0, sat=1.15):
    im = Image.open(path).convert("RGB")
    if box: im = im.crop(box)
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((l, t, l + W, t + H))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Contrast(im).enhance(1.08)
    return ImageEnhance.Brightness(im).enhance(bright)

def shade(im, side="left", strength=.75, width=.6):
    g = Image.new("L", (W, H))
    for x in range(W):
        f = x / W if side == "left" else 1 - x / W
        a = max(0.0, 1 - f / width) * strength
        ImageDraw.Draw(g).line([(x, 0), (x, H)], fill=int(255 * a))
    return Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, g)

def vignette(im, s=.45):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-W * .25, -H * .35, W * 1.25, H * 1.35), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120)); dark = ImageEnhance.Brightness(im).enhance(1 - s)
    return Image.composite(im, dark, m)

def person(path, height, crop=None):
    p = Image.open(path).convert("RGBA")
    if crop: p = p.crop(crop)
    p = p.crop(p.getbbox()); s = height / p.height
    return p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)

def paste_person(im, p, x, y, stroke=9):
    a = p.split()[3]
    sh = Image.new("RGBA", p.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * .7))
    im.paste(sh, (x + 14, y + 16), sh)
    ring = a.filter(ImageFilter.MaxFilter(stroke * 2 + 1)); white = Image.new("RGBA", p.size, (255, 255, 255, 255)); white.putalpha(ring)
    im.paste(white, (x, y), white); im.paste(p, (x, y), p)

def text(d, xy, s, size, fill=(255, 255, 255), font=IMPACT, stroke=10, anchor="la"):
    f = ImageFont.truetype(font, size)
    d.text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    return d.textbbox(xy, s, font=f, stroke_width=stroke, anchor=anchor)

def badge(d, xy, s):
    f = ImageFont.truetype(SEG, 30); b = d.textbbox(xy, s, font=f)
    d.rounded_rectangle((b[0] - 18, b[1] - 10, b[2] + 18, b[3] + 12), 12, fill=BLUE); d.text(xy, s, font=f, fill=(255, 255, 255))

def save(im, name):
    im = im.convert("RGB"); im.save(f"{OUT}/thumbnail_{name}.jpg", quality=92)
    small = im.resize((320, 180), Image.LANCZOS); small.save(f"small_{name}.png")   # how it looks in the feed

# ---- A: phone under water for 100 minutes ----
im = cover("bg_water.png", box=(300, 0, 1920, 1080), sat=1.2, bright=1.03)
im = vignette(im, .35); im = shade(im, "left", .7, .5)
p = person("cut_260.4.png", 430, crop=(150, 0, 1920, 1080)); paste_person(im, p, -40, H - p.height + 10)
d = ImageDraw.Draw(im)
b = text(d, (40, 26), "100 MIN", 150, fill=YEL)
text(d, (44, b[3] + 4), "UNDERWATER?!", 92)
d.ellipse((628, 196, 822, 292), outline=RED, width=10)                         # circle the dive timer (105 min)
badge(d, (870, 650), "GITEX 2026 · DUBAI")
save(im, "A_underwater")

# ---- B: Dubai runs on AI ----
im = cover("bg_data.png", blur=5, sat=1.25, bright=.9)
im = vignette(im, .4); im = shade(im, "left", .65, .6)
p = person("cut_160.png", 720, crop=(250, 0, 1450, 1080)); paste_person(im, p, W - p.width + 120, H - p.height + 10)
d = ImageDraw.Draw(im)
text(d, (44, 40), "DUBAI", 140)
b = text(d, (44, 190), "RUNS ON", 120)
text(d, (44, b[3] + 4), "AI?!", 180, fill=YEL)
badge(d, (60, 650), "GITEX 2026 · DUBAI")
save(im, "B_dubaiAI")

# ---- C: a screen you can see through ----
im = cover("bg_glass.png", sat=1.2, bright=.95)
im = vignette(im, .35); im = shade(im, "left", .55, .5)
p = person("cut_116.png", 640, crop=(880, 0, 1700, 1080)); paste_person(im, p, W - p.width + 60, H - p.height + 10)
d = ImageDraw.Draw(im)
text(d, (44, 30), "YOU CAN SEE", 112)
text(d, (44, 150), "THROUGH IT?!", 128, fill=YEL)
badge(d, (60, 650), "GITEX 2026 · DUBAI")
save(im, "C_seethrough")

# preview: the three at half size + how they look in the feed
from PIL import Image as _I
S = _I.new("RGB", (W // 2 * 3 + 20, H // 2 + 200), (24, 24, 24))
for i, n in enumerate(["A_underwater", "B_dubaiAI", "C_seethrough"]):
    S.paste(_I.open(f"{OUT}/thumbnail_{n}.jpg").resize((W // 2, H // 2)), (i * (W // 2 + 10), 0))
    S.paste(_I.open(f"small_{n}.png"), (i * (W // 2 + 10), H // 2 + 10))
S.save("preview.jpg", quality=85)
print("done")
