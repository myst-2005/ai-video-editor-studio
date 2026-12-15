"""storyboard_template.md + timeline.md + chapters.txt -> ../storyboard.md (run cutlist.py first)."""
import os, csv
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, 'timeline.csv'), encoding='utf-8')))
tot = float(rows[-1]['rec_out']); m, s = divmod(tot, 60)
t = open(os.path.join(here, 'storyboard_template.md'), encoding='utf-8').read()
t = t.replace('{TOTAL}', f'{int(m)}:{int(s):02d}').replace('{PIECES}', str(len(rows)))
t = t.replace('{TIMELINE}', open(os.path.join(here, 'timeline.md'), encoding='utf-8').read())
t = t.replace('{CHAPTERS}', open(os.path.join(here, 'chapters.txt'), encoding='utf-8').read())
open(os.path.join(here, '..', 'storyboard.md'), 'w', encoding='utf-8').write(t)
print('storyboard.md', f'{int(m)}:{int(s):02d}', len(rows), 'pieces')
