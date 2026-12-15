// Records the Spark tutorial screens from the local copy of the live build (port 38500).
// usage: node tools/record.mjs [scene ...]   (no args = all, in order; scenes share one teacher session)
// Output: rec/<scene>_teacher.mp4, rec/<scene>_phone.mp4 (where used), rec/<scene>.json (marks: label, t, box in viewport px)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { io } from './sio.mjs';
const { chromium } = createRequire(path.join(os.homedir(), '.claude/skills/launch-video/engine/render.mjs'))('playwright-core');

const P = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const ROOT = 'http://127.0.0.1:38500', LIVE = 'https://spark.myst.international';
const REC = path.join(P, 'rec'); fs.mkdirSync(REC, { recursive: true });
const TMP = 'D:/hf-tmp/spark-rec'; fs.mkdirSync(TMP, { recursive: true });
const CSV = path.join(P, 'csv/spark-sample-quiz-photosynthesis.csv');
const W = 1536, H = 864, DPR = 1.5;                       // teacher: 16:9, frames 2304x1296
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ease = (x) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

// ---------- visible cursor (teacher) and touch dot (phone), drawn inside the page ----------
const CURSOR = () => {
  try { let _s; Object.defineProperty(window, 'Sound', { configurable: true, get() { return _s; }, set(v) { if (v) v.music = () => {}; _s = v; } }); localStorage.setItem('x-music', 'off'); localStorage.setItem('x-sfx', 'off'); } catch {}
  const mk = () => {
    if (document.getElementById('__cur')) return;
    const phone = matchMedia('(pointer: coarse)').matches || innerWidth < 600;
    const st = document.createElement('style');
    st.textContent = `#__cur{position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;will-change:transform}
#__cur svg{display:block;filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))}
.__rip{position:fixed;z-index:2147483646;pointer-events:none;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:3px solid #234fc9;background:rgba(35,79,201,.18);animation:__r .5s ease-out forwards}
@keyframes __r{from{transform:scale(.3);opacity:1}to{transform:scale(1.25);opacity:0}}`;
    document.documentElement.appendChild(st);
    const c = document.createElement('div'); c.id = '__cur';
    c.innerHTML = phone ? '' : '<svg width="26" height="30" viewBox="0 0 26 30"><path d="M2 2 L2 24 L8 18.5 L12.5 28 L16.5 26.2 L12.2 17 L20.5 17 Z" fill="#fff" stroke="#201c31" stroke-width="2" stroke-linejoin="round"/></svg>';
    document.documentElement.appendChild(c);
    const pos = JSON.parse(sessionStorage.getItem('__cur') || '[760,520]');
    const set = (x, y) => { c.style.transform = `translate(${x - 2}px,${y - 2}px)`; sessionStorage.setItem('__cur', JSON.stringify([x, y])); };
    set(...pos);
    addEventListener('mousemove', (e) => set(e.clientX, e.clientY), true);
    addEventListener('mousedown', (e) => { const r = document.createElement('div'); r.className = '__rip'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px'; document.documentElement.appendChild(r); setTimeout(() => r.remove(), 600); }, true);
  };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', mk); else mk();
};

// ---------- screencast recorder ----------
async function recorder(page, name) {
  const cdp = await page.context().newCDPSession(page);
  const dir = path.join(TMP, name); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const frames = []; let n = 0, on = true;
  cdp.on('Page.screencastFrame', (f) => {
    cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
    if (!on) return;
    const file = path.join(dir, `f${String(n++).padStart(6, '0')}.jpg`);
    fs.writeFileSync(file, Buffer.from(f.data, 'base64')); frames.push({ file, ts: Date.now() / 1000 });
  });
  const vs = page.viewportSize(); await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1, maxWidth: vs.width, maxHeight: vs.height });
  const t0 = Date.now() / 1000;
  return {
    t0,
    async halt() { this.tEnd = Date.now() / 1000; on = false; await cdp.send('Page.stopScreencast').catch(() => {}); },
    async stop(out) {
      const tEnd = this.tEnd;
      if (!frames.length) throw Error('no frames for ' + name);
      // exact 30 fps: for each output frame, the newest captured frame at that moment
      const N = Math.round((tEnd - t0) * 30), ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
      const done = new Promise((ok, no) => ff.on('exit', (c) => c ? no(Error('ffmpeg ' + name)) : ok()));
      let j = 0, last = null, buf = null;
      for (let k = 0; k < N; k++) {
        const tk = t0 + k / 30;
        while (j + 1 < frames.length && frames[j + 1].ts <= tk) j++;
        if (last !== j) { buf = fs.readFileSync(frames[j].file); last = j; }
        if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      }
      ff.stdin.end(); await done;
      fs.rmSync(dir, { recursive: true, force: true });
      return { frames: frames.length, dur: tEnd - t0 };
    },
  };
}

// ---------- human-ish input ----------
function actor(page, rec, marks, phone = false) {
  let cx = 760, cy = 520;
  const now = () => +(Date.now() / 1000 - rec().t0).toFixed(3);
  const boxOf = async (l) => { const b = await l.boundingBox(); return b && { x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1) }; };
  const A = {
    mark: async (label, l) => marks.push({ label, t: now(), box: l ? await boxOf(l) : null }),
    async glide(l, ms = 650, dx = 0, dy = 0) {
      await l.scrollIntoViewIfNeeded(); const b = await l.boundingBox();
      const tx = b.x + Math.min(b.width / 2, 60 + b.width * .25) + dx, ty = b.y + b.height / 2 + dy;
      if (phone) { cx = tx; cy = ty; return; }
      const sx = cx, sy = cy, steps = Math.max(8, Math.round(ms / 16));
      for (let i = 1; i <= steps; i++) { const k = ease(i / steps); await page.mouse.move(sx + (tx - sx) * k, sy + (ty - sy) * k); await sleep(ms / steps); }
      cx = tx; cy = ty;
    },
    async click(l, label, { pause = 250, ms } = {}) { await A.glide(l, ms); await sleep(pause); if (label) await A.mark(label, l); await page.mouse.move(cx, cy); await page.mouse.down(); await sleep(70); await page.mouse.up(); await sleep(120); },
    async type(l, text, label, delay = 42) { await A.click(l, label); for (const ch of text) { await page.keyboard.type(ch); await sleep(delay * (.6 + Math.random() * .8)); } },
    async hover(l, label, hold = 900) { await A.glide(l); if (label) await A.mark(label, l); await sleep(hold); },
    async wheel(dy, steps = 12, ms = 900) { for (let i = 0; i < steps; i++) { await page.mouse.wheel(0, dy / steps); await sleep(ms / steps); } },
  };
  return A;
}

// ---------- headless students ----------
const NAMES = ['Ananya', 'Fathima', 'Arjun', 'Meera', 'Joel', 'Sana', 'Kiran', 'Devika', 'Nihal', 'Aisha', 'Vishnu'];
function bots(pin, names = NAMES) {
  const list = names.map((name) => ({ name, s: io(ROOT, { transports: ['websocket'], forceNew: true }), q: null }));
  for (const b of list) b.s.on('question', (q) => { b.q = q; });
  return {
    list,
    async join(gap = 350) { for (const b of list) { await new Promise((ok) => b.s.connected ? ok() : b.s.once('connect', ok)); await new Promise((ok, no) => b.s.emit('player:join', { pin, name: b.name }, (r) => r?.error ? no(Error(r.error)) : ok(r))); await sleep(gap); } },
    answer: (i, choice) => new Promise((ok) => list[i].s.timeout(4000).emit('player:answer', choice, () => ok())),
    close() { for (const b of list) b.s.close(); },
  };
}

// ---------- API ----------
let header;
const api = async (ctx, method, url, data) => { const r = await ctx.request[method](ROOT + url, { headers: header, data }); if (!r.ok()) throw Error(`${method} ${url} ${r.status()} ${await r.text()}`); return r.json(); };

// ================= main =================
const want = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--no-proxy-server', '--force-color-profile=srgb', '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--mute-audio'] });
const tc = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR, colorScheme: 'light', permissions: ['clipboard-read', 'clipboard-write'], acceptDownloads: true });
const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: 'light' });
for (const c of [tc, pc]) {
  await c.addInitScript(CURSOR);
  await c.route(`${LIVE}/**`, async (route) => { const u = new URL(route.request().url()); await route.fulfill({ status: 302, headers: { location: ROOT + u.pathname + u.search } }); });
}
const t = await tc.newPage(), ph = await pc.newPage();
for (const p of [t, ph]) { p.setDefaultTimeout(15000); p.on('pageerror', (e) => console.error('PAGE', e.message)); }
t.on('filechooser', (fc) => fc.setFiles(CSV));
t.on('download', (d) => d.saveAs(path.join(TMP, d.suggestedFilename())).catch(() => {}));

const L = (s) => t.locator(s), Lp = (s) => ph.locator(s);
let cur = null, phoneRec = null; const JOBS = []; const marks = [], pmarks = [];
const T = actor(t, () => cur, marks), Ph = actor(ph, () => phoneRec || cur, pmarks, true);
async function scene(name, fn, { phone = false } = {}) {
  if (want.length && !want.includes(name)) return false;
  marks.length = 0; pmarks.length = 0;
  cur = await recorder(t, name + '_teacher'); phoneRec = phone ? await recorder(ph, name + '_phone') : null;
  await sleep(400); await t.mouse.move(761, 521); await sleep(300);
  await fn();
  await sleep(700);
  await cur.halt(); if (phoneRec) await phoneRec.halt();
  const c = cur, pr = phoneRec, m = [...marks], pm = [...pmarks];
  JOBS.push(async () => {
    const info = { teacher: await c.stop(path.join(REC, `${name}_teacher.mp4`)) };
    if (pr) { info.phone = await pr.stop(path.join(REC, `${name}_phone.mp4`)); info.phoneOffset = +(pr.t0 - c.t0).toFixed(3); }
    fs.writeFileSync(path.join(REC, name + '.json'), JSON.stringify({ ...info, viewport: [W, H], marks: m, phoneMarks: pm }, null, 1));
    console.log(name, JSON.stringify(info));
  });
  return true;
}

process.on('uncaughtException', async (e) => { console.error('FAILED', e.message.split(String.fromCharCode(10))[0]); for (const j of JOBS.splice(0)) await j().catch(() => {}); process.exit(1); });
process.on('unhandledRejection', async (e) => { console.error('FAILED', String(e?.message || e).split(String.fromCharCode(10))[0]); for (const j of JOBS.splice(0)) await j().catch(() => {}); process.exit(1); });
// fresh data -> first account gets the sample quiz
await t.goto(ROOT + '/teacher'); await L('#vLogin').waitFor({ state: 'visible' }).catch(() => {});
const signedIn = await L('#vLibrary').isVisible();

await scene('s01_signup', async () => {
  await sleep(900);
  await T.click(t.getByRole('button', { name: 'Open sign-up form' }), 'signup-link');
  await sleep(500);
  await T.type(L('#aName'), 'Anu Thomas', 'name');
  await T.type(L('#aEmail'), 'anu.teacher@example.test', 'email', 30);
  await T.type(L('#aPass'), 'Spark-demo-2026!', 'password', 30);
  await T.click(L('#authSubmit'), 'create-account');
  await L('#vLibrary').waitFor({ state: 'visible' }); await sleep(1500);
});
if (!(await L('#vLibrary').isVisible())) {   // later scenes without the signup scene
  if (!signedIn) {
    await L('#aEmail').fill('anu.teacher@example.test'); await L('#aPass').fill('Spark-demo-2026!'); await L('#authSubmit').click();   // sign-in form is the default
    await sleep(1500);
    await L('#vLibrary').waitFor({ state: 'visible' });
  }
}
header = { 'x-teacher': await t.evaluate(() => localStorage.getItem('x-teacher')) };
const home = async () => {
  for (let k = 0; k < 3 && !(await L('#vLibrary').isVisible()); k++) {
    await t.evaluate(() => { sessionStorage.clear(); }).catch(() => {});
    await t.goto(ROOT + '/teacher'); await sleep(1500);
    if (!(await L('#vLibrary').isVisible())) { await L('#endGame').click({ timeout: 3000 }).catch(() => {}); await L('#confirmAct').click({ timeout: 3000 }).catch(() => {}); await sleep(1200); }
  }
  await L('#vLibrary').waitFor({ state: 'visible' }); await sleep(300);
};
const on = (n) => !want.length || want.includes(n);

await home();
await scene('s02_library', async () => {
  await sleep(700);
  await T.hover(L('[data-new-activity=timed]'), 'timed', 1300);
  await T.hover(L('[data-new-activity=race]'), 'speed', 1300);
  await T.hover(L('[data-new-activity=cloud]'), 'cloud', 1300);
  await T.hover(L('#btnImport'), 'import', 900);
  await T.hover(L('#btnAi'), 'ai', 900);
});

await home();
await scene('s03_editor', async () => {
  await T.click(L('[data-new-activity=timed]'), 'new-timed');
  await L('#vEditor').waitFor({ state: 'visible' }); await sleep(600);
  await T.type(L('#quizTitle'), 'Plants quick check', 'title');
  await T.type(L('#q0'), 'Which gas do plants take in?', 'question');
  const card = L('.qcard').first();
  const opts = ['Oxygen', 'Nitrogen', 'Carbon dioxide', 'Hydrogen'];
  for (let j = 0; j < 4; j++) await T.type(card.locator(`[data-opt="${j}"]`), opts[j], 'answer-' + 'ABCD'[j], 38);
  await T.click(card.locator('[data-correct="2"]'), 'mark-correct'); await sleep(500);
  await T.glide(L('#t0')); await T.mark('timer', L('#t0')); await L('#t0').selectOption('30'); await sleep(700);
  await T.type(L('#e0'), 'Plants take in carbon dioxide through their leaves.', 'explanation', 26);
  await sleep(400);
  await T.click(L('#saveQuiz'), 'save'); await L('#vLibrary').waitFor({ state: 'visible' }); await sleep(1400);
});

await home();
await scene('s04_import', async () => {
  await T.click(L('#btnImport'), 'import');
  await L('#vImport').waitFor({ state: 'visible' }); await sleep(900);
  await T.click(t.getByRole('link', { name: 'Download CSV template' }), 'download-template'); await sleep(1100);
  await T.type(L('#importName'), 'Photosynthesis · Class 8', 'quiz-title', 40);
  await T.glide(L('#importMode')); await T.mark('quiz-type', L('#importMode')); await L('#importMode').selectOption('timed'); await sleep(600);
  await T.click(L('#importFile'), 'choose-file', { pause: 300 }); await sleep(1300);
  await T.click(L('#reviewImport'), 'review');
  await L('#vEditor').waitFor({ state: 'visible' }); await sleep(1200);
  await T.mark('review-top');
  await T.glide(L('.qcard').nth(1)); await T.wheel(1300, 26, 2600); await sleep(500); await T.wheel(1300, 26, 2600); await sleep(600);
  await T.mark('review-scrolled');
  await T.wheel(-2600, 20, 1200); await sleep(600);
  await T.click(L('#saveQuiz'), 'save'); await L('#vLibrary').waitFor({ state: 'visible' }); await sleep(1500);
  await T.mark('saved', t.getByRole('button', { name: 'Create game room for: Photosynthesis · Class 8', exact: true }));
  await sleep(800);
});

await home();
await scene('s05_pdf', async () => {
  await T.click(L('#btnImport'), 'import');
  await L('#vImport').waitFor({ state: 'visible' }); await sleep(700);
  await T.click(L('#importGuide summary'), 'help'); await sleep(900);
  await T.glide(L('#importGuide h2').nth(1)); await T.wheel(380, 14, 900); await sleep(600);
  await T.mark('prompt', L('#pdfCsvPrompt'));
  await T.click(L('#copyCsvPrompt'), 'copy-prompt'); await sleep(1400);
  // what ChatGPT gives back: the sample, pasted
  await t.evaluate((s) => navigator.clipboard.writeText(s), fs.readFileSync(CSV, 'utf8').replace(/^\uFEFF/, ''));
  await T.type(L('#importName'), 'Plants · from my PDF', 'quiz-title', 40);
  await T.click(L('#importPaste'), 'paste'); await t.keyboard.press('Control+V'); await sleep(1300);
  await T.click(L('#reviewImport'), 'review'); await L('#vEditor').waitFor({ state: 'visible' }); await sleep(1600);
  await T.click(L('#edBack'), 'back'); await sleep(300);
  if (await L('#confirmAct').isVisible()) { await L('#confirmAct').click(); }
  await sleep(600);
});

// ---------- live timed game: lobby, join, question, controls, reveal, board ----------
let B, pin;
await home();
await scene('s06_lobby', async () => {
  await T.click(t.getByRole('button', { name: 'Create game room for: Photosynthesis · Class 8', exact: true }), 'create-room');
  await L('#vLobby').waitFor({ state: 'visible' }); await sleep(1000);
  pin = (await L('#lobbyPin').innerText()).replace(/\D/g, '');
  await T.mark('pin', L('#lobbyPin')); await T.mark('qr', L('#qr'));
  await T.click(L('#copyLink'), 'copy-invite'); await sleep(1100);
  // the phone student
  await ph.goto(ROOT + '/play'); await Lp('#pin').waitFor(); await sleep(500);
  await Ph.mark('phone-open', Lp('#pin'));
  await Lp('#pin').click(); for (const ch of pin) { await ph.keyboard.type(ch); await sleep(110); }
  await Lp('#name').click(); for (const ch of 'Rahul') { await ph.keyboard.type(ch); await sleep(90); }
  await Ph.mark('phone-join', ph.getByRole('button', { name: /Join game/ }));
  await ph.getByRole('button', { name: /Join game/ }).click(); await sleep(400);
  await T.mark('first-join');
  B = bots(pin); await B.join(380);
  await sleep(900); await T.mark('all-in', L('#pCount'));
  await T.click(L('#startGame'), 'start', { pause: 500 });
  await L('#vQuestion').waitFor({ state: 'visible', timeout: 20000 }); await sleep(300);
}, { phone: true });

await scene('s07_question', async () => {
  await T.mark('question', L('#qText')); await sleep(1200);
  const plan = [[0, 1, 1.4], [1, 1, 2.0], [2, 0, 2.3], [3, 1, 2.8], [4, 1, 3.1], [5, 2, 3.6], [6, 1, 3.9], [7, 1, 4.5], [8, 0, 5.0], [9, 1, 5.4]];  // Leaf = 1
  const t0 = Date.now();
  const answers = plan.map(([i, c, s]) => sleep(s * 1000).then(() => B.answer(i, c)));
  await sleep(1500); await Ph.mark('phone-tap', Lp('#answers button').nth(1)); await Lp('#answers button').nth(1).click();
  await sleep(Math.max(0, 5600 - (Date.now() - t0)));
  await T.click(L('#pauseQ'), 'pause'); await sleep(1800);
  await T.click(L('#extendQ'), 'add-15'); await sleep(1500);
  await T.click(L('#pauseQ'), 'resume'); await sleep(1300);
  await Promise.all(answers);
  await T.click(L('#skipQ'), 'reveal-now');
  await L('#vReveal').waitFor({ state: 'visible' }); await sleep(800);
  await T.mark('breakdown', L('#revealAnswers')); await sleep(2600);
  await T.hover(L('#rExplainCard'), 'explanation', 1400);
  await T.click(L('#toBoard'), 'leaderboard');
  await L('#vBoard').waitFor({ state: 'visible' }); await sleep(2800);
}, { phone: true });

// fast-forward questions 2..9 (not recorded), then record the last one into the podium
async function playThrough(stopBefore) {
  for (;;) {
    if (await L('#vBoard').isVisible()) { await L('#nextQ').click(); await sleep(700); }
    if (await L('#vFinal').isVisible()) return;
    await L('#vQuestion').waitFor({ state: 'visible' });
    const n = +((await L('#qNum').innerText()).match(/\d+/)?.[0] || 0);
    if (n >= stopBefore) return;
    await Promise.all(B.list.map((_, i) => B.answer(i, (i % 4 === 3) ? 0 : 1)));
    await Lp('#answers button').nth(1).click().catch(() => {});
    if (!(await L('#vReveal').isVisible())) await L('#skipQ').click().catch(() => {});
    await L('#vReveal').waitFor({ state: 'visible' }); await sleep(300);
    await L('#toBoard').click(); await L('#vBoard').waitFor({ state: 'visible' }); await sleep(300);
  }
}
if (B) {
  await playThrough(10);
  await Promise.all(B.list.map((_, i) => B.answer(i, i % 3 ? 0 : 1)));
  await Lp('#answers button').nth(0).click().catch(() => {});
  if (!(await L('#vReveal').isVisible())) await L('#skipQ').click().catch(() => {});
  await L('#vReveal').waitFor({ state: 'visible' }); await L('#toBoard').click(); await L('#vBoard').waitFor({ state: 'visible' }); await sleep(500);
}
await scene('s08_final', async () => {
  await T.click(L('#nextQ'), 'finish');
  await L('#vFinal').waitFor({ state: 'visible' }); await sleep(4200);
  await T.mark('podium', L('#podium'));
  await T.click(L('#downloadCsv'), 'download-results'); await sleep(1800);
}, { phone: true });
if (B) { B.close(); B = null; }

// ---------- speed round ----------
if (on('s09_speed')) {
await home();
const speedQuiz = await api(tc, 'post', '/api/quizzes', { title: 'Speed round · Plants', activityMode: 'race', questions: [
  { text: 'Plants store extra glucose as…', options: ['Salt', 'Starch', 'Oxygen', 'Wax'], correct: 1 },
  { text: 'Which tube carries water up a plant?', options: ['Phloem', 'Xylem'], correct: 1 }] });
await t.reload(); await L('#vLibrary').waitFor({ state: 'visible' });
await t.getByRole('button', { name: 'Create game room for: Speed round · Plants', exact: true }).click(); await L('#vLobby').waitFor({ state: 'visible' });
pin = (await L('#lobbyPin').innerText()).replace(/\D/g, ''); B = bots(pin, NAMES.slice(0, 8)); await B.join(60);
await ph.goto(ROOT + '/play?pin=' + pin); await Lp('#name').fill('Rahul'); await ph.getByRole('button', { name: /Join game/ }).click(); await sleep(800);
await scene('s09_speed', async () => {
  await T.click(L('#startGame'), 'start', { pause: 300 });
  await L('#vQuestion').waitFor({ state: 'visible', timeout: 20000 }); await T.mark('question', L('#qText'));
  await sleep(1600); await B.answer(2, 0); await T.mark('wrong');
  await sleep(500); await Ph.mark('phone-wrong', Lp('#answers button').nth(2)); await Lp('#answers button').nth(2).click();
  await sleep(1200); await B.answer(4, 3);
  await sleep(900); await Ph.mark('phone-retry', Lp('#answers button').nth(1)); await Lp('#answers button').nth(1).click().catch(() => {});
  await L('#vReveal').waitFor({ state: 'visible' }); await T.mark('closed', L('#revealAnswers')); await sleep(2600);
  await T.click(L('#toBoard'), 'leaderboard'); await L('#vBoard').waitFor({ state: 'visible' }); await sleep(2600);
}, { phone: true });
await L('#endGame').click().catch(() => {}); await L('#confirmAct').click().catch(() => {}); B.close(); B = null;
}
// ---------- word cloud ----------
await home();
const have = await t.getByRole('button', { name: 'Create game room for: Warm-up · Plants', exact: true }).count();
if (!have) await api(tc, 'post', '/api/quizzes', { title: 'Warm-up · Plants', activityMode: 'cloud', questions: [{ text: 'One word: what does a plant need to make food?' }] });
await t.reload(); await L('#vLibrary').waitFor({ state: 'visible' });
await t.getByRole('button', { name: 'Create game room for: Warm-up · Plants', exact: true }).click(); await L('#vLobby').waitFor({ state: 'visible' });
pin = (await L('#lobbyPin').innerText()).replace(/\D/g, ''); B = bots(pin); await B.join(60);
await ph.goto(ROOT + '/play?pin=' + pin); await Lp('#name').fill('Rahul'); await ph.getByRole('button', { name: /Join game/ }).click(); await sleep(800);
await scene('s10_cloud', async () => {
  await T.click(L('#startGame'), 'start', { pause: 300 });
  await L('#vQuestion').waitFor({ state: 'visible', timeout: 20000 }); await T.mark('question', L('#qText')); await sleep(1000);
  const words = ['Sunlight', 'Water', 'sunlight', 'Carbon dioxide', 'Sunlight', 'water', 'Chlorophyll', 'SUNLIGHT', 'Air', 'carbon dioxide', 'Sunlight'];
  await Lp('#cloudWord').click(); for (const ch of 'Water') { await ph.keyboard.type(ch); await sleep(110); } await Ph.mark('phone-send', Lp('#cloudForm button')); await Lp('#cloudForm button').click();
  for (let i = 0; i < words.length; i++) { await sleep(260 + Math.random() * 260); await B.answer(i, words[i]); }
  await sleep(900);
  await T.click(L('#skipQ'), 'reveal'); await L('#vReveal').waitFor({ state: 'visible' }); await sleep(600);
  await T.mark('cloud', L('#revealAnswers')); await sleep(4200);
}, { phone: true });
await L('#endGame').click().catch(() => {}); await L('#confirmAct').click().catch(() => {}); if (B) B.close();

await browser.close();
for (const j of JOBS) await j();
console.log('done');
process.exit(0);
