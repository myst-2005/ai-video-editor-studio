// Vercel build step: write public/config.js so the website knows where the game server (Render) lives.
import fs from "node:fs";
const url = (process.env.X_BACKEND_URL || "").trim().replace(/\/$/, "");
if (!url) console.warn("X_BACKEND_URL is not set yet, so the site will look for the game server at its own address.");
fs.writeFileSync("public/config.js", `// Written at build time from X_BACKEND_URL.\nwindow.X_BACKEND = ${JSON.stringify(url)};\n`);
console.log("config.js ->", url || "(same address)");
