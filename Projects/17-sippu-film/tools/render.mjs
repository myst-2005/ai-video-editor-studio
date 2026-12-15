// node tools/render.mjs still 1,2.5,4 [samples]   -> tmp/stills
// node tools/render.mjs video [samples]           -> frames/fNNNN.png (skips finished frames, so it can resume)
import { createRequire } from "node:module"; import fs from "node:fs"; import path from "node:path"; import http from "node:http"; import os from "node:os"; import { fileURLToPath } from "node:url";
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); process.env.TMP = process.env.TEMP = path.join(R, "tmp"); // C: is full
const { chromium } = createRequire(os.homedir() + "/.claude/skills/launch-video/engine/package.json")("playwright-core");
const MIME = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".ttf": "font/ttf" };
const srv = http.createServer((q, s) => { const f = path.join(R, "film", decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { "content-type": MIME[path.extname(f)] || "application/octet-stream" }); s.end(d); }); }).listen(0, "127.0.0.1");
await new Promise(r => srv.on("listening", r));
const [mode, a, b] = process.argv.slice(2);
const open = async () => {
  const br = await chromium.launch({ executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe", headless: true, args: ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--force_high_performance_gpu", "--force-color-profile=srgb", "--hide-scrollbars"] });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", e => console.log("ERR", e.message, e.stack?.slice(0, 400))); p.on("console", m => { if (["error", "warning"].includes(m.type())) console.log("[page]", m.text().slice(0, 600)); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/film.html`); console.log("gpu", await p.evaluate(() => window.ready)); return { br, p };
};
let { br, p } = await open();
if (mode === "still") {
  const d = path.join(R, "tmp/stills"); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true }); const T = a.split(",").map(Number), t0 = Date.now();
  for (const t of T) { await p.evaluate(([t, n]) => window.renderAt(t, n), [t, +(b || 8)]); await p.screenshot({ path: path.join(d, `s${String(Math.round(t * 100)).padStart(5, "0")}.png`) }); }
  console.log("ms/frame", (Date.now() - t0) / T.length);
} else {
  const N = 810, n = +(a || 24), t0 = Date.now(); let k = 0;
  for (let i = 0; i < N; i++) {
    const f = path.join(R, "frames", `f${String(i).padStart(4, "0")}.png`); if (fs.existsSync(f)) continue;
    for (let y = 0; ; y++) try { await p.evaluate(([t, n]) => window.renderAt(t, n), [i / 30, n]); const s = await p.screenshot({ type: "png" }); fs.writeFileSync(f + ".part", s); fs.renameSync(f + ".part", f); break; }
      catch (e) { if (y > 3) throw e; console.log("retry", i, e.message.slice(0, 100)); await br.close().catch(() => {}); ({ br, p } = await open()); }
    if (++k % 90 === 0) console.log(i, ((Date.now() - t0) / k | 0) + " ms/frame");
  }
  console.log("done", k);
}
await br.close(); srv.close();
