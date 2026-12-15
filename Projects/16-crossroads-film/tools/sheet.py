"""Contact sheet of tmp/stills. usage: python tools/sheet.py [columns] [cell width]"""
import glob, sys
from PIL import Image
f = sorted(glob.glob('tmp/stills/*.png')); n = int(sys.argv[1]) if len(sys.argv) > 1 else 8; w = int(sys.argv[2]) if len(sys.argv) > 2 else 240; h = w * 16 // 9
s = Image.new('RGB', (n * w, -(-len(f) // n) * h))
for i, x in enumerate(f): s.paste(Image.open(x).convert('RGB').resize((w, h), Image.LANCZOS), ((i % n) * w, i // n * h))
s.save('tmp/sheet.jpg', quality=90)
