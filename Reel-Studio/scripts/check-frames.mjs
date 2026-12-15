// npm run check -- <id>
// Renders one still at the middle of every caption line, with the Instagram safe zones drawn in red,
// then a contact sheet: reels/<id>/check/contact-sheet.png. Look at it (or ask Claude to) before the full render.
import fs from 'node:fs';
import path from 'node:path';
import {renderStill} from '@remotion/renderer';
import {PUBLIC_REELS, die, ffmpeg, idsFromArgs, reelDir} from './lib.mjs';
import {getComposition} from './bundle.mjs';

for (const id of idsFromArgs(process.argv.slice(2))) {
  const dataPath = path.join(PUBLIC_REELS, id, 'data.json');
  if (!fs.existsSync(dataPath)) die(`${id} is not prepared yet. Run: npm run prep -- ${id}`);
  const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
  const outDir = path.join(reelDir(id), 'check');
  fs.rmSync(outDir, {recursive: true, force: true});
  fs.mkdirSync(outDir, {recursive: true});

  console.log(`\n▶ check ${id}`);
  const {url, composition, inputProps} = await getComposition(id, {showSafeZones: true});
  const lines = data.timing.lines;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    const frame = Math.min(composition.durationInFrames - 1, Math.round(l.start + Math.min(l.end - l.start, 90) * 0.6));
    const file = path.join(outDir, `line-${String(i + 1).padStart(2, '0')}.png`);
    await renderStill({serveUrl: url, composition, inputProps, frame, output: file, imageFormat: 'png'});
    process.stdout.write(`\r  stills ${i + 1}/${lines.length}`);
  }
  const cols = Math.min(6, lines.length);
  const rows = Math.ceil(lines.length / cols);
  ffmpeg(['-loglevel', 'error', '-start_number', '1', '-i', path.join(outDir, 'line-%02d.png'), '-vf', `scale=270:480,tile=${cols}x${rows}:padding=6:color=0x222222`, '-frames:v', '1', path.join(outDir, 'contact-sheet.png')]);
  console.log(`\n  → reels/${id}/check/contact-sheet.png`);
}
