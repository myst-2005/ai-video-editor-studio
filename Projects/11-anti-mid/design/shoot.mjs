// Render design pages to PNG with the launch-video skill's playwright + Chrome.
//   node shoot.mjs screens            -> assets/screens/<name>.png (1170x2532)
//   node shoot.mjs page <file.html> <out.png> <w> <h> [scale]
import { createRequire } from "node:module";
import path from "node:path";
import fs from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
const require = createRequire("C:/Users/muham/.claude/skills/launch-video/engine/package.json");
const { chromium } = require("playwright-core");
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const browser = await chromium.launch({ executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe", headless: true, args: ["--allow-file-access-from-files"] });
const [mode, ...a] = process.argv.slice(2);
async function shot(url, out, w, h, scale) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await page.screenshot({ path: out, omitBackground: true });
  await ctx.close();
  console.log("shot", path.relative(root, out));
}
if (mode === "screens") {
  const names = a.length ? a : ["splash", "scan", "profile", "closet", "today", "plan", "shop", "tryon"];
  for (const n of names) await shot(pathToFileURL(path.join(here, "screens.html")).href + "#" + n, path.join(root, "assets/screens", n + ".png"), 390, 844, 3);
} else if (mode === "page") {
  const [file, out, w, h, s] = a;
  const [f, hash] = file.split("#");
  await shot(pathToFileURL(path.resolve(f)).href + (hash ? "#" + hash : ""), path.resolve(out), Number(w), Number(h), Number(s || 1));
}
await browser.close();
