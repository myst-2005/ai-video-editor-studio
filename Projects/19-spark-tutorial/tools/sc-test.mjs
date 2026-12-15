import { createRequire } from 'node:module'; import path from 'node:path'; import os from 'node:os';
const { chromium } = createRequire(path.join(os.homedir(), '.claude/skills/launch-video/engine/render.mjs'))('playwright-core');
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
for (const [vp, dpr, mob, max] of [[{width:1536,height:864},1.5,false,{maxWidth:2304,maxHeight:1296}],[{width:390,height:844},2,true,{maxWidth:780,maxHeight:1688}]]) {
  const c = await b.newContext({ viewport: vp, deviceScaleFactor: dpr, isMobile: mob, hasTouch: mob }); const p = await c.newPage();
  await p.goto('http://127.0.0.1:38500/'); const cdp = await c.newCDPSession(p);
  const got = new Promise(ok => cdp.on('Page.screencastFrame', f => ok({ ...f.metadata, d: f.data })));
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 80, ...max }); await p.mouse.move(10, 10);
  const m = await got; const buf = Buffer.from(m.d, 'base64'); let i = 2; while (i < buf.length) { const mk = buf[i + 1]; const len = buf.readUInt16BE(i + 2); if (mk >= 0xC0 && mk <= 0xC2) { console.log(JSON.stringify(vp), 'jpeg', buf.readUInt16BE(i + 7), 'x', buf.readUInt16BE(i + 5)); break; } i += 2 + len; }
}
await b.close();
