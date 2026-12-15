// node v6/render.mjs stills out.jpg t,t,t        contact sheet
// node v6/render.mjs film out.mp4 scale [workers]   resumable: sub-frames stay in v6/frames_<scale> (delete the folder after changing film.js)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
const { chromium } = createRequire(path.join(os.homedir(), '.claude/skills/launch-video/engine/render.mjs'))('playwright-core');
const H = path.dirname(fileURLToPath(import.meta.url)), [mode, out, arg, wk] = process.argv.slice(2);
// 16 triangle-weighted sub-frames over a 270 degree shutter, only where things move fast
const SUB = 16, BLUR = [[0, 2.7], [3.3, 4.95], [5.1, 5.35], [5.56, 8.15], [8.3, 8.65], [8.95, 10.65], [10.88, 11.45], [11.6, 12.1], [12.8, 13.9]];
const scale = mode === 'film' ? +arg : .5;
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files', '--force-color-profile=srgb', '--hide-scrollbars'] });
const open = async () => {
  const p = await (await b.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale })).newPage();
  p.on('pageerror', (e) => console.error('PAGE', e.message)); await p.goto(pathToFileURL(path.join(H, 'film.html')).href); await p.evaluate(() => window.ready); return p;
};
const ff = (a) => { const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...a], { stdio: 'inherit' }); if (r.status) throw Error('ffmpeg failed'); };
if (mode === 'stills') {
  const d = path.join(H, 'stills'); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d);
  const p = await open(), ts = arg.split(',').map(Number);
  for (const [i, t] of ts.entries()) { await p.evaluate((t) => renderAt(t), t); await p.screenshot({ path: path.join(d, `s${String(i).padStart(3, '0')}.png`) }); }
  const c = Math.min(6, ts.length), r = Math.ceil(ts.length / c);
  ff(['-i', path.join(d, 's%03d.png'), '-vf', `scale=${c > 4 ? 330 : 440}:-1,tile=${c}x${r}:padding=6:color=gray`, '-frames:v', '1', '-update', '1', '-q:v', '3', out]);
} else {
  const ext = scale >= 1 ? 'png' : 'jpg', d = path.join(H, 'frames_' + scale), fn = (f, k) => path.join(d, `s${String(f * SUB + k).padStart(5, '0')}.${ext}`); fs.mkdirSync(d, { recursive: true });
  let next = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: +(wk || 3) }, async () => {
    const p = await open();
    for (let f; (f = next++) < 450;) {
      const t = f / 30, bl = BLUR.some(([a, z]) => t >= a && t < z);
      for (let k = 0; k < SUB; k++) {
        if (fs.existsSync(fn(f, k))) continue;
        if (!bl && k) { fs.linkSync(fn(f, 0), fn(f, k)); continue; }
        await p.evaluate((t) => renderAt(t), t + (bl ? k / SUB * .75 / 30 : 0));
        fs.writeFileSync(fn(f, k) + '.tmp', await p.screenshot(ext === 'png' ? { type: 'png' } : { type: 'jpeg', quality: 95 })); fs.renameSync(fn(f, k) + '.tmp', fn(f, k));
      }
      if (f % 50 === 0) console.log(f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
  }));
  ff(['-framerate', String(30 * SUB), '-i', path.join(d, `s%05d.${ext}`), '-vf', `tmix=frames=${SUB}:weights='1 2 3 4 5 6 7 8 8 7 6 5 4 3 2 1',select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/30/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1`,
    '-r', '30', '-frames:v', '450', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out]);
}
await b.close();
