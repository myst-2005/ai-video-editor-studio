import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const REELS = path.join(ROOT, 'reels');
export const PUBLIC_REELS = path.join(ROOT, 'public', 'reels');
export const EXPORT = path.resolve(ROOT, '..', 'Export', 'reels');
export const FPS = 30;

export const die = (msg) => {
  console.error(`\n✖ ${msg}\n`);
  process.exit(1);
};

export const reelDir = (id) => path.join(REELS, id);

export const loadScript = (id) => {
  const p = path.join(reelDir(id), 'script.json');
  if (!fs.existsSync(p)) die(`No script at ${p}. Run: npm run new -- ${id}`);
  const s = JSON.parse(fs.readFileSync(p, 'utf8'));
  if (!Array.isArray(s.scenes) || !s.scenes.length) die('script.json has no scenes');
  s.scenes.forEach((sc, i) => {
    if (!sc.visual?.type) die(`scene ${i + 1} has no visual.type`);
    if (!sc.lines?.length) die(`scene ${i + 1} has no lines`);
  });
  return s;
};

/** Text the voice reads for one caption line. */
export const sayText = (line) => (line.say ?? line.text).replace(/\*/g, '').trim();

export const ffmpeg = (args, {capture = false} = {}) => {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-y', ...args], {encoding: capture ? 'buffer' : 'utf8', maxBuffer: 1 << 30});
  if (r.status !== 0) die(`ffmpeg failed:\n${(r.stderr || '').toString().slice(-2000)}`);
  return r;
};

export const probeDuration = (file) => {
  const r = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file], {encoding: 'utf8'});
  return parseFloat(r.stdout.trim());
};

/** Reel ids from argv, or every reel folder with --all. */
export const idsFromArgs = (argv, filter = () => true) => {
  const all = argv.includes('--all');
  const ids = all
    ? fs.readdirSync(REELS).filter((d) => fs.existsSync(path.join(REELS, d, 'script.json'))).filter(filter)
    : argv.filter((a) => !a.startsWith('--'));
  if (!ids.length) die('Give a reel id (folder name in reels/), or --all');
  return ids;
};
