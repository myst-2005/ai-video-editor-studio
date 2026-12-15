import { chromium } from "playwright-core";
const OUT = "D:/AI VIDEO EDTIOR/Projects/15-vhse-riasec-career-test/capture/shots/";
import fs from "node:fs"; fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe", headless: true });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
const p = await ctx.newPage();
await p.addInitScript(() => {   // slow the 320 ms auto-advance so the selected state can be captured
  const st = window.setTimeout; window.setTimeout = (f, d, ...a) => st(f, d === 320 ? 600000 : d, ...a);
});
await p.goto("https://riasec-test-nine.vercel.app/?demo", { waitUntil: "networkidle" });
await p.waitForTimeout(1200);
const shot = async (n, full = false) => { await p.waitForTimeout(700); await p.screenshot({ path: OUT + n + ".png", fullPage: full }); console.log("shot", n); };
await shot("00_intro");
await p.fill("#f-name", "Aisha");
await p.fill("#f-phone", "98765 43210");
await p.selectOption("#f-grade", "12");
await p.waitForTimeout(300);
const vg = await p.$$eval("#f-vgroup option", o => o.map(x => x.value + "|" + x.textContent.trim()));
console.log(vg.join("\n"));
await p.selectOption("#f-vgroup", { index: 1 });
await p.fill("#f-school", "GVHSS");
await p.evaluate(() => document.activeElement.blur());
await shot("01_intro_filled");
await shot("01_intro_filled_full", true);
await p.click("button[type=submit]");
const ANS = [[1], [1], [2], [2, 3], [4], [2], [4], [2], [3], [0], [1], [2, 3]];
for (let i = 0; i < 12; i++) {
  const nn = String(i + 1).padStart(2, "0");
  await shot(`q${nn}_a`);
  for (const v of ANS[i]) { await p.click(`[data-v="${v}"]`); await p.waitForTimeout(250); }
  await shot(`q${nn}_b`);
  if (i === 0) {   // Malayalam view of the same question
    const ml = await p.$("text=മലയാളം"); if (ml) { await ml.click(); await shot("q01_ml"); await (await p.$("text=English")).click(); await p.waitForTimeout(300); }
  }
  await p.click("#next");
}
await p.waitForTimeout(2500);
await shot("r_top");
await shot("r_full", true);
console.log("height", await p.evaluate(() => document.documentElement.scrollHeight));
await b.close();
