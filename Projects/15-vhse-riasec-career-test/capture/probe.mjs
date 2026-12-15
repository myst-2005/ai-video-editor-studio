import puppeteer from "puppeteer";
const b = await puppeteer.launch({ executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe", headless: "new" });
const p = await b.newPage();
await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await p.goto(process.argv[2], { waitUntil: "networkidle2", timeout: 60000 });
await new Promise(r => setTimeout(r, 1500));
await p.screenshot({ path: process.argv[3] });
const info = await p.evaluate(() => ({ title: document.title, text: document.body.innerText.slice(0, 3000),
  buttons: [...document.querySelectorAll("button,a,input,select,[role=button]")].slice(0, 60).map(e => `${e.tagName} ${e.type||""} | ${(e.innerText||e.placeholder||e.name||"").trim().slice(0,60)}`) }));
console.log(JSON.stringify(info, null, 1));
await b.close();
