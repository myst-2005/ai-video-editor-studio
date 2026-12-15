const columns = ["question", "answer_a", "answer_b", "answer_c", "answer_d", "correct_answer", "time_seconds", "explanation"];
const timeLimits = [10, 20, 30, 45, 60, 90];

function parseRows(text) {
  const rows = [];
  const field = /(?:"((?:[^"]|"")*)"|([^"\r\n,]*))([,\r\n]|$)/y;
  let cells = [];
  let offset = 0;
  let line = 1;
  let rowLine = line;
  do {
    field.lastIndex = offset;
    const match = field.exec(text);
    if (!match) throw new Error(`CSV row starting on line ${rowLine} has an invalid quote or separator.`);
    const [, quoted, plain, separator] = match;
    cells.push(quoted === undefined ? plain : quoted.replaceAll('""', '"'));
    offset = field.lastIndex;
    line += (match[0].match(/\r\n|[\r\n]/g) || []).length;
    if (separator === ",") continue;
    if (separator === "\r" && text[offset] === "\n") offset++;
    if (cells.some((cell) => cell.trim())) rows.push({ cells, line: rowLine });
    cells = [];
    rowLine = line;
    if (!separator || offset === text.length) break;
  } while (offset <= text.length);
  return rows;
}

export function importQuizCsv(text, activityMode) {
  const [header, ...rows] = parseRows(text.replace(/^\uFEFF/, ""));
  if (!header || header.cells.length !== columns.length ||
      header.cells.some((cell, i) => cell.trim().toLowerCase() !== columns[i])) {
    throw new Error("Use the template’s column headings in their original order. Export the sheet as comma-separated CSV.");
  }
  if (!rows.length) throw new Error("Add at least one question below the headings.");
  if (rows.length > 100) throw new Error("Include up to 100 questions per file.");

  return rows.map(({ cells, line }) => {
    const fail = (reason) => { throw new Error(`Line ${line}: ${reason}`); };
    if (cells.length > columns.length || cells.length < 6) fail("Check the number of columns and quote any cells that contain commas.");
    const [text, a, b, c, d, answer, seconds = "", explanation = ""] = cells.map((cell) => cell.trim());
    const options = [a, b, c, d];
    const correct = ["A", "B", "C", "D"].indexOf(answer.toUpperCase());
    const time = activityMode === "race" || !seconds ? 20 : Number(seconds);
    if (!text || text.length > 300) fail("Enter a question of 1 to 300 characters.");
    if (!a || !b || options.some((option) => option.length > 120)) fail("Fill answers A and B and keep each choice within 120 characters.");
    const filled = options.filter(Boolean);
    if (new Set(filled.map((option) => option.toLowerCase())).size !== filled.length) fail("Use distinct answer choices.");
    if (correct < 0 || !options[correct]) fail("Enter A, B, C, or D for a filled correct answer.");
    if (!timeLimits.includes(time)) fail("Use 10, 20, 30, 45, 60, or 90 seconds, or leave the time blank.");
    if (explanation.length > 300) fail("Keep the explanation within 300 characters.");
    return { text, options, correct, time, explanation };
  });
}
