export const WEEKLY_LIMIT = 20;
export const WEEK_MS = 7 * 24 * 60 * 60 * 1000;
const IST_MS = (5 * 60 + 30) * 60 * 1000;
const COUNTS = { Easy: 5, Mixed: 8, Hard: 10 };

export function weekStart(now = Date.now()) {
  const date = new Date(now + IST_MS);
  const daysSinceMonday = (date.getUTCDay() + 6) % 7;
  return Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate() - daysSinceMonday) - IST_MS;
}

export function suggestedCount(difficulty) {
  return Object.hasOwn(COUNTS, difficulty) ? COUNTS[difficulty] : COUNTS.Mixed;
}

export async function extractPdfText(buffer) {
  if (!Buffer.isBuffer(buffer) || buffer.subarray(0, 5).toString() !== "%PDF-") {
    throw new Error("Choose a valid PDF file.");
  }
  const { getDocument } = await import("pdfjs-dist/legacy/build/pdf.mjs");
  const dataDirectory = (name) => fileURLToPath(new URL(`./node_modules/pdfjs-dist/${name}/`, import.meta.url));
  const task = getDocument({
    data: new Uint8Array(buffer), isEvalSupported: false, stopAtErrors: true,
    standardFontDataUrl: dataDirectory("standard_fonts"),
    cMapUrl: dataDirectory("cmaps"),
    cMapPacked: true,
  });
  const pages = [];
  let length = 0;
  try {
    const pdf = await task.promise;
    if (pdf.numPages > 50) throw new Error("Use a PDF with 50 pages or fewer.");
    for (let number = 1; number <= pdf.numPages && length < 20000; number++) {
      const page = await pdf.getPage(number);
      const text = await page.getTextContent();
      const pageText = text.items.map((item) => "str" in item ? item.str + (item.hasEOL ? "\n" : " ") : "").join("");
      pages.push(pageText);
      length += pageText.length + 2;
      page.cleanup();
    }
  } finally {
    await task.destroy();
  }
  const text = pages.join("\n\n").trim().slice(0, 20000);
  if (text.length < 30) throw new Error("This PDF has too little selectable text. Try a text PDF or paste your notes.");
  return text;
}
import { fileURLToPath } from "node:url";
