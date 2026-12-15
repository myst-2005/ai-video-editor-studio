// npm run new -- 02-upi-refund-scam "UPI refund scam"
import fs from 'node:fs';
import path from 'node:path';
import {die, reelDir} from './lib.mjs';

const [id, title = 'Untitled reel'] = process.argv.slice(2);
if (!id || !/^[a-z0-9-]+$/.test(id)) die('Usage: npm run new -- <id> "<title>"   (id: lowercase letters, numbers, dashes, e.g. 02-upi-scam)');
const dir = reelDir(id);
if (fs.existsSync(path.join(dir, 'script.json'))) die(`${id} already exists`);
fs.mkdirSync(dir, {recursive: true});

const script = {
  id,
  title,
  language: 'ml',
  scenes: [
    {label: 'Hook', visual: {type: 'title', text: 'Hook *headline*'}, lines: [{text: 'First 3 seconds: the hook'}]},
    {label: 'Story', visual: {type: 'counter', value: 100, label: 'what the number means'}, lines: [{text: 'A real case', say: 'how the voice reads it'}]},
    {label: 'How it works', visual: {type: 'chat', name: 'Unknown number', messages: [{from: 'them', text: 'Message'}]}, lines: [{text: 'The trick in one picture'}]},
    {label: 'What to do', visual: {type: 'checklist', items: ['Tip 1', 'Tip 2', 'Best tip last']}, lines: [{text: 'Tip 1'}, {text: 'Tip 2'}, {text: 'Best tip last'}]},
    {label: 'Follow', visual: {type: 'cta', text: 'Follow *MYST Edge*', sub: 'Share this with one friend'}, lines: [{text: 'Follow for more'}]},
  ],
};
fs.writeFileSync(path.join(dir, 'script.json'), JSON.stringify(script, null, 2));
fs.writeFileSync(path.join(dir, 'sources.md'), `# ${title}: sources\n\n| Fact | Status (verified / estimate / opinion) | Source 1 | Source 2 |\n|---|---|---|---|\n`);
fs.writeFileSync(path.join(dir, 'instagram-caption.md'), `# ${title}\n\nCaption:\n\nHashtags:\n`);
console.log(`Created reels/${id}/ (script.json, sources.md, instagram-caption.md)`);
