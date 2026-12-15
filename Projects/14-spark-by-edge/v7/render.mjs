// node v7/render.mjs stills out.jpg t,t,t   |   node v7/render.mjs film out.mp4 scale workers subframes
// Low-disk renderer: each 30-frame chunk is captured, motion-blurred and packed to a near-lossless clip, then its sub-frames are deleted. Re-run to resume.
// Delete v7/chunks_<scale> after changing film.js.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
const { chromium } = createRequire(path.join(os.homedir(), '.claude/skills/launch-video/engine/render.mjs'))('playwright-core');
const H = path.dirname(fileURLToPath(import.meta.url)), [mode, out, arg, wk, sub] = process.argv.slice(2);
const scale = mode === 'film' ? +arg : .5, SUB = +(sub || 10), CH = 30;
const launch = () => chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files', '--force-color-profile=srgb', '--hide-scrollbars'] });
const open = async (b) => {
  const p = await (await b.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale })).newPage();
  p.on('pageerror', (e) => console.error('PAGE', e.message)); await p.goto(pathToFileURL(path.join(H, 'film.html')).href); return [p, await p.evaluate(() => window.ready)];
};
const ff = (a) => new Promise((ok, no) => spawn('ffmpeg', ['-y', '-v', 'error', ...a], { stdio: 'inherit' }).on('exit', (c) => c ? no(Error('ffmpeg ' + c)) : ok()));
const b = await launch();
if (mode === 'stills') {
  const d = path.join(H, 'stills'); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d);
  const [p] = await open(b), ts = arg.split(',').map(Number);
  for (const [i, t] of ts.entries()) { await p.evaluate((t) => renderAt(t), t); await p.screenshot({ path: path.join(d, `s${String(i).padStart(3, '0')}.png`) }); }
  const c = Math.min(7, ts.length), r = Math.ceil(ts.length / c);
  await ff(['-i', path.join(d, 's%03d.png'), '-vf', `scale=300:-1,tile=${c}x${r}:padding=6:color=gray`, '-frames:v', '1', '-update', '1', '-q:v', '3', out]);
} else {
  const D = path.join(H, 'chunks_' + scale); fs.mkdirSync(D, { recursive: true });
  const [p0, { Q, PH, TOTAL }] = await open(b); await p0.close(); const N = Math.round(TOTAL * 30), n = Math.ceil(N / CH); let next = 0; const t0 = Date.now();
  // crisp: the two circle floods and the resting moments
  const still = [[Q.flood - .05, Q.flood + .46], [Q.mark - .02, Q.mark + .56], [PH[15] + 1, TOTAL]], crisp = (t) => still.some(([a, z]) => t >= a && t < z);
  const wts = Array.from({ length: SUB }, (_, i) => Math.min(i, SUB - 1 - i) + 1).join(' '), name = (c) => path.join(D, `c${String(c).padStart(3, '0')}.mkv`);
  await Promise.all(Array.from({ length: +(wk || 3) }, async () => {
    let [p] = await open(b);
    for (let c; (c = next++) < n;) {
      if (fs.existsSync(name(c))) continue;
      const dir = path.join(D, 'tmp' + c); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir); const end = Math.min(N, (c + 1) * CH);
      for (let f = c * CH; f < end; f++) for (let k = 0; k < SUB; k++) {
        const fn = (k) => path.join(dir, `s${String((f - c * CH) * SUB + k).padStart(5, '0')}.jpg`), cr = crisp(f / 30);
        if (cr && k) { fs.linkSync(fn(0), fn(k)); continue; }
        await p.evaluate((t) => renderAt(t), f / 30 + (cr ? 0 : k / SUB * .7 / 30)); fs.writeFileSync(fn(k), await p.screenshot({ type: 'jpeg', quality: 98 }));
      }
      await ff(['-framerate', String(30 * SUB), '-i', path.join(dir, 's%05d.jpg'), '-vf', `tmix=frames=${SUB}:weights='${wts}',select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/30/TB`, '-r', '30', '-frames:v', String(end - c * CH), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '6', name(c) + '.part.mkv']);
      fs.renameSync(name(c) + '.part.mkv', name(c)); fs.rmSync(dir, { recursive: true, force: true }); console.log(`chunk ${c + 1}/${n}`, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
  }));
  fs.writeFileSync(path.join(D, 'list.txt'), Array.from({ length: n }, (_, c) => `file 'c${String(c).padStart(3, '0')}.mkv'`).join('\n'));
  await ff(['-f', 'concat', '-safe', '0', '-i', path.join(D, 'list.txt'), '-vf', 'scale=in_range=pc:in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1', '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', out]);
}
await b.close();
