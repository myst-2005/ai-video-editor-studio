// npm run voice-text -- <id>
// Writes reels/<id>/voice-text.txt: the block to paste into ElevenLabs (uses "say" where given, plus any emotion "tag").
import fs from 'node:fs';
import path from 'node:path';
import {idsFromArgs, loadScript, reelDir, sayText} from './lib.mjs';

for (const id of idsFromArgs(process.argv.slice(2))) {
  const s = loadScript(id);
  const text = s.scenes.map((sc) => sc.lines.map((l) => (l.tag ? `${l.tag} ` : '') + sayText(l)).join(' ')).join('\n\n');
  const out = path.join(reelDir(id), 'voice-text.txt');
  fs.writeFileSync(out, text + '\n');
  console.log(`\n=== ${id} (${text.length} characters) → ${path.relative(process.cwd(), out)} ===\n\n${text}\n`);
}
