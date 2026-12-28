#!/usr/bin/env node
/* Build + test a game.
   node scripts/build.js <game.js> [-o out.html] [--no-browser]
   1. syntax check   2. headless dry run (build() + 600 simulated frames in Node)
   3. writes one self-contained HTML   4. real-browser smoke test if Playwright/Puppeteer is installed
   Exit code 0 = safe to hand over. Non-zero = fix game.js and run again. */
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const args = process.argv.slice(2);
if (!args.length || args[0].startsWith('-')) { console.error('usage: node build.js <game.js> [-o out.html] [--no-browser]'); process.exit(2); }
const gamePath = path.resolve(args[0]);
const oi = args.indexOf('-o');
const outPath = path.resolve(oi >= 0 ? args[oi + 1] : gamePath.replace(/(\.game)?\.js$/, '') + '.html');
const noBrowser = args.includes('--no-browser');
const assets = path.join(__dirname, '..', 'assets');
const read = f => fs.readFileSync(f, 'utf8');
const game = read(gamePath);
let failed = false;
const say = (ok, label, detail) => { console.log((ok ? 'PASS  ' : 'FAIL  ') + label + (detail ? '\n      ' + String(detail).split('\n').slice(0, 12).join('\n      ') : '')); if (!ok) failed = true; };

// 1. syntax
const chk = cp.spawnSync(process.execPath, ['--check', gamePath], { encoding: 'utf8' });
say(chk.status === 0, 'syntax', chk.status === 0 ? '' : chk.stderr);
if (!/\bGame\s*\(/.test(game)) say(false, 'contract', 'game.js must call Game({...}) exactly once');
if (/https?:\/\//.test(game.replace(/\/\/.*$/gm, ''))) say(false, 'offline', 'game.js contains a URL. The game must not load anything from the network (no CDN, fonts, images, audio).');
if (/\bimport\s|\brequire\s*\(/.test(game)) say(false, 'offline', 'no import/require in game.js: everything is in the engine or written inline');

// 2. dry run
if (!failed) {
  const dr = cp.spawnSync(process.execPath, [path.join(__dirname, 'dryrun.js'), gamePath], { encoding: 'utf8', timeout: 120000 });
  let r = null; try { r = JSON.parse(dr.stdout.trim().split('\n').pop()); } catch (e) { }
  if (!r) say(false, 'dry run', (dr.stderr || dr.stdout || 'no output').slice(-1500));
  else {
    say(r.errors.length === 0, 'dry run (' + r.frames + ' frames simulated)', r.errors.join('\n'));
    const s = r.stats; console.log('      scene: ~' + s.drawCalls + ' draw calls, ~' + Math.round(s.triangles / 1000) + 'k triangles, ' + s.lights + ' point lights, ' + s.colliders + ' colliders, ' + s.zones + ' zones/pickups' + (s.ended ? ', bot reached an ending: ' + s.ended : ''));
    console.log('      bot travelled ' + r.travelled.toFixed(1) + ' m from the start' + (r.travelled < 1.5 ? '  <-- the player barely moves: check player.start, colliders around it, and bounds' : ''));
    if (r.travelled < 0.2) say(false, 'movement', 'the simulated player could not move at all');
    r.warnings.forEach(w => console.log('WARN  ' + w));
  }
}

// 3. assemble
const safe = s => s.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const title = (game.match(/title\s*:\s*(['"`])((?:(?!\1).)*)\1/) || [])[2] || 'Game';
const html = read(path.join(assets, 'template.html'))
  .replace('__TITLE__', () => title.replace(/[<>&]/g, ''))
  .replace('__THREE__', () => safe(read(path.join(assets, 'three.min.js'))))
  .replace('__ENGINE__', () => safe(read(path.join(assets, 'engine.js'))))
  .replace('__GAME__', () => safe(game));
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, html);
console.log('BUILT ' + outPath + ' (' + Math.round(html.length / 1024) + ' KB, single file, no network needed)');

// 4. browser smoke test (optional)
(async () => {
  if (!failed && !noBrowser) {
    const res = await browserTest(outPath);
    if (res.skipped) console.log('SKIP  browser test: ' + res.skipped + '. The dry run above is the verification; say so in your answer.');
    else {
      say(res.errors.length === 0 && res.done, 'browser run (' + res.frames + ' frames, ~' + (res.stats.fps || '?') + ' fps in headless, ' + (res.stats.calls || '?') + ' draw calls)', res.errors.join('\n') || (res.done ? '' : 'game did not reach the play phase'));
      if (res.screenshot) console.log('      screenshot: ' + res.screenshot + '  <-- look at it before answering');
    }
  }
  console.log(failed ? '\nRESULT: FAIL — fix game.js and run the build again.' : '\nRESULT: OK');
  process.exit(failed ? 1 : 0);
})();

async function browserTest(file) {
  let lib = null, kind = '';
  for (const n of ['playwright', 'playwright-core', 'puppeteer', 'puppeteer-core']) { try { lib = require(n); kind = n; break; } catch (e) { } }
  if (!lib) { try { const root = cp.execSync('npm root -g', { encoding: 'utf8' }).trim(); for (const n of ['playwright', 'puppeteer']) { try { lib = require(path.join(root, n)); kind = n; break; } catch (e) { } } } catch (e) { } }
  if (!lib) return { skipped: 'no Playwright or Puppeteer installed' };
  let browser;
  try {
    const flags = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'];
    browser = kind.startsWith('playwright') ? await lib.chromium.launch({ args: flags }) : await lib.launch({ args: flags.concat('--no-sandbox'), headless: 'new' });
    const page = await browser.newPage(); if (page.setViewportSize) await page.setViewportSize({ width: 1280, height: 720 }); else await page.setViewport({ width: 1280, height: 720 });
    const errors = []; page.on('pageerror', e => errors.push(String(e && e.message || e))); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    await page.goto('file://' + file + '#autotest');
    const t0 = Date.now(); let st = null;
    while (Date.now() - t0 < 90000) { st = await page.evaluate(() => window.__g3 ? { done: window.__g3.done, frames: window.__g3.frames, errors: window.__g3.errors, stats: window.__g3.stats } : null); if (st && (st.done || st.errors.length)) break; await new Promise(r => setTimeout(r, 500)); }
    const shot = file.replace(/\.html$/, '') + '.test.png'; await page.screenshot({ path: shot });
    await browser.close();
    if (!st) return { errors: errors.concat('engine did not start'), done: false, frames: 0, stats: {} };
    return { errors: errors.concat(st.errors), done: st.done, frames: st.frames, stats: st.stats, screenshot: shot };
  } catch (e) { try { if (browser) await browser.close(); } catch (x) { } return { skipped: 'browser could not start (' + String(e.message).split('\n')[0] + ')' }; }
}
