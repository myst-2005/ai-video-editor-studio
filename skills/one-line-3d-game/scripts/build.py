#!/usr/bin/env python3
"""Fallback for machines without Node: assembles the HTML only. It runs NO checks,
so say in your answer that the build was not tested. Prefer scripts/build.js.
usage: python3 build.py <game.js> [-o out.html]"""
import os, re, sys
if len(sys.argv) < 2: sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(__file__)); assets = os.path.join(here, '..', 'assets')
src = sys.argv[1]; out = sys.argv[sys.argv.index('-o') + 1] if '-o' in sys.argv else re.sub(r'(\.game)?\.js$', '', src) + '.html'
read = lambda p: open(p, encoding='utf-8').read()
safe = lambda s: re.sub(r'</script', r'<\\/script', s, flags=re.I).replace('<!--', '<\\!--')
game = read(src); m = re.search(r"title\s*:\s*(['\"`])(.*?)\1", game)
html = read(os.path.join(assets, 'template.html')).replace('__TITLE__', re.sub(r'[<>&]', '', m.group(2)) if m else 'Game')
for key, name in (('__THREE__', 'three.min.js'), ('__ENGINE__', 'engine.js')): html = html.replace(key, safe(read(os.path.join(assets, name))))
html = html.replace('__GAME__', safe(game))
open(out, 'w', encoding='utf-8').write(html)
print('BUILT %s (%d KB) - assembled only, NOT tested' % (out, len(html) // 1024))
