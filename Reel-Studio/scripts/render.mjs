// npm run render -- <id> [<id> ...]      render one or more reels
// npm run render -- --all                 render every prepared reel that has no MP4 yet (overnight batch)
// npm run render -- --all --force         re-render everything
// Output: D:\AI VIDEO EDTIOR\Export\reels\<id>.mp4
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {renderMedia} from '@remotion/renderer';
import {EXPORT, PUBLIC_REELS, ffmpeg, idsFromArgs} from './lib.mjs';
import {getComposition} from './bundle.mjs';

const argv = process.argv.slice(2);
const force = argv.includes('--force');
const prepared = (id) => fs.existsSync(path.join(PUBLIC_REELS, id, 'data.json'));
const ids = idsFromArgs(argv, (id) => prepared(id) && (force || !fs.existsSync(path.join(EXPORT, `${id}.mp4`))));
fs.mkdirSync(EXPORT, {recursive: true});

const concurrency = Math.max(2, Math.min(6, Math.floor(os.cpus().length / 2)));
for (const id of ids) {
  if (!prepared(id)) {
    console.log(`\n✖ skip ${id}: run npm run prep -- ${id} first`);
    continue;
  }
  const t0 = Date.now();
  console.log(`\n▶ render ${id}`);
  const {url, composition, inputProps} = await getComposition(id);
  const out = path.join(EXPORT, `${id}.mp4`);
  const tmp = path.join(EXPORT, `${id}.tmp.mp4`);
  await renderMedia({
    serveUrl: url,
    composition,
    inputProps,
    codec: 'h264',
    crf: 18,
    pixelFormat: 'yuv420p',
    audioCodec: 'aac',
    audioBitrate: '320k',
    concurrency,
    outputLocation: tmp,
    onProgress: ({progress}) => process.stdout.write(`\r  ${(progress * 100).toFixed(0).padStart(3)}%`),
  });
  // Final mix to Instagram loudness (-14 LUFS, -1 dBTP). Video stream is copied untouched.
  ffmpeg(['-loglevel', 'error', '-i', tmp, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out]);
  fs.rmSync(tmp);
  console.log(`\n  ✔ ${out}  (${((Date.now() - t0) / 60000).toFixed(1)} min)`);
}
