const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const KEYS = ["A", "B", "C", "D"];
const { sfx } = Sound;

function confirmAction(title, body, keep, act) {
  const dialog = $("#teacherConfirm");
  $("#confirmTitle").textContent = title;
  $("#confirmBody").textContent = body;
  $("#confirmKeep").textContent = keep;
  $("#confirmAct").textContent = act;
  dialog.returnValue = "keep";
  return new Promise((resolve) => {
    dialog.addEventListener("close", () => resolve(dialog.returnValue === "act"), { once: true });
    dialog.showModal();
  });
}
const views = ["Login", "Library", "Import", "Ai", "Editor", "Lobby", "Ready", "Question", "Reveal", "Board", "Final"];
let currentView = "";
function show(name) {
  currentView = name;
  views.forEach((v) => $("#v" + v).classList.toggle("hidden", v.toLowerCase() !== name));
  $("#space").classList.toggle("low", ["ready", "question", "reveal", "board", "final"].includes(name));
  window.scrollTo(0, 0);
}
function toast(msg) { const t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); t.textContent = msg; document.body.append(t); setTimeout(() => t.remove(), 2600); }
function countUp(el, to, from = 0, ms = 900) {
  if (document.documentElement.dataset.calm === "true" || matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = to; return; }
  const t0 = performance.now();
  const step = (t) => { const k = document.documentElement.dataset.calm === "true" ? 1 : Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - k, 3); el.textContent = Math.round(from + (to - from) * e); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}
const steps = (el, index, total) => (el.innerHTML = Array.from({ length: total }, (_, i) => `<i class="${i < index ? "done" : i === index ? "now" : ""}"></i>`).join(""));

// ---------------- Teacher accounts ----------------
let token = localStorage.getItem("x-teacher") || "";
let me = null;
async function api(url, opts = {}) {
  if (!navigator.onLine) throw new Error("You’re offline. Reconnect to the internet and try again.");
  let r;
  try {
    r = await fetch(X.api(url), { ...opts, headers: { "Content-Type": "application/json", "x-teacher": token, ...(opts.headers || {}) } });
  } catch {
    throw new Error("Connection interrupted. Try again when you’re back online.");
  }
  if (r.status === 401) { signedOut(); throw new Error("Please sign in."); }
  const data = await r.json().catch(() => ({ error: r.status === 413 ? "Use a PDF under 10 MB." : "Something went wrong." }));
  if (!r.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}
async function post(url, body) {
  const r = await fetch(X.api(url), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  return { ok: r.ok, data: await r.json().catch(() => ({ error: "Something went wrong." })) };
}
function signedIn(data) {
  token = data.token; me = data.user; localStorage.setItem("x-teacher", token);
  socket.disconnect().connect();
  $("#authForm").reset();
  paintMe(); sfx.join();
  show("library"); loadLibrary();
}
function signedOut() { token = ""; me = null; paintMe(); localStorage.removeItem("x-teacher"); sessionStorage.removeItem("hostPin"); setAuthMode("signin"); show("login"); }
const paintMe = () => { $("#whoami").textContent = me ? me.name : ""; $("#whoami").title = me ? me.email : ""; };
$("#signOut").onclick = () => { window.google?.accounts?.id.disableAutoSelect(); signedOut(); };

let authMode = "signin";
function setAuthMode(mode) {
  authMode = mode;
  const up = mode === "signup";
  $("#authTitle").textContent = up ? "Create your teacher account" : "Teacher sign-in";
  $("#fName").classList.toggle("hidden", !up);
  $("#passHint").classList.toggle("hidden", !up);
  $("#aPass").autocomplete = up ? "new-password" : "current-password";
  $("#authSubmit").textContent = up ? "Create teacher account" : "Sign in with email";
  $("#authSwitch").innerHTML = up
    ? 'Already have an account? <button type="button" class="link-btn" data-mode="signin">Use email sign-in</button>'
    : 'New to Spark? <button type="button" class="link-btn" data-mode="signup">Open sign-up form</button>';
  $("#authSwitch [data-mode]").onclick = (e) => { setAuthMode(e.target.dataset.mode); (up ? $("#aEmail") : $("#aName")).focus(); };
  $("#authForm").classList.remove("hidden"); $("#authSwitch").classList.remove("hidden");
  $("#loginErr").textContent = "";
}
$("#authForm").onsubmit = async (e) => {
  e.preventDefault();
  const up = authMode === "signup";
  const body = { email: $("#aEmail").value, password: $("#aPass").value };
  if (up) Object.assign(body, { name: $("#aName").value});
  // Friendly checks before asking the server (the server checks again).
  const err = up && !body.name.trim() ? "Please enter your name." : !/^\S+@\S+\.\S+$/.test(body.email.trim()) ? "Please enter a valid email address." : up && body.password.length < 8 ? "Use a password of at least 8 characters." : "";
  if (err) { sfx.wrong(); return ($("#loginErr").textContent = err); }
  $("#authSubmit").disabled = true;
  const { ok, data } = await post(up ? "/api/auth/signup" : "/api/auth/login", body).finally(() => ($("#authSubmit").disabled = false));
  if (!ok) { sfx.wrong(); return ($("#loginErr").textContent = data.error); }
  signedIn(data);
};

// Google: the button gives us a signed credential; the server checks it with Google.
async function onGoogle({ credential }) {
  $("#loginErr").textContent = "";
  const { ok, data } = await post("/api/auth/google", { credential });
  if (ok) return signedIn(data);
  sfx.wrong();
  $("#loginErr").textContent = data.error;
}

function setUpGoogle(clientId) {
  const s = document.createElement("script");
  s.src = "https://accounts.google.com/gsi/client"; s.async = true;
  s.onload = () => {
    google.accounts.id.initialize({ client_id: clientId, callback: onGoogle, ux_mode: "popup", use_fedcm_for_button: true, context: "signin" });
    const button = $("#gBtn");
    $("#gWrap").classList.remove("hidden");
    let renderedWidth = 0;
    new ResizeObserver(() => {
      const width = Math.min(400, button.clientWidth);
      if (!width || width === renderedWidth) return;
      renderedWidth = width;
      button.replaceChildren();
      google.accounts.id.renderButton(button, {
        theme: "outline", size: "large", shape: "rectangular",
        text: "signin_with", logo_alignment: "left", width: String(width),
      });
    }).observe(button);
  };
  s.onerror = () => $("#gWrap").classList.add("hidden"); // blocked or offline: email sign-in still works
  document.head.append(s);
}

// ---------------- Sound toggles ----------------
function paintSound() {
  $("#musicBtn").textContent = Sound.musicOn ? "Turn off music" : "Turn on music";
  $("#sfxBtn").textContent = Sound.sfxOn ? "Turn off sound effects" : "Turn on sound effects";
}
$("#musicBtn").onclick = () => Sound.toggleMusic();
$("#sfxBtn").onclick = () => Sound.toggleSfx();
Sound.onChange(paintSound); paintSound();

X.info.then(async (i) => {
  document.title = "Spark by edge — live quizzes for online classes";
  document.querySelectorAll(".app-name").forEach((e) => (e.textContent = i.appName === 'Spark' ? 'S.P.A.R.K.' : i.appName));
  $("#aiOff").textContent = i.ai ? "" : "AI drafting is unavailable until the server has an AI provider API key.";
  setAuthMode("signin");
  if (i.google) setUpGoogle(i.google);
  if (!token) return show("login");
  try { me = await api("/api/auth/me"); paintMe(); show("library"); loadLibrary(); } catch { /* api() already showed sign-in */ }
});

// ---------------- Library ----------------
const activityNames = { timed: "Timed quiz", race: "Speed quiz", cloud: "Word cloud", mixed: "Mixed activity" };
async function loadLibrary() {
  let list;
  try { list = await api("/api/quizzes"); } catch { return; }
  $("#quizList").innerHTML = list.length
    ? list.map((q) => `
      <div class="card lift quiz-item">
        <div class="row" style="flex-wrap:nowrap;gap:16px;min-width:0"><div class="thumb" aria-hidden="true">${esc((q.title.trim()[0] || "?").toUpperCase())}</div>
          <div style="min-width:0"><h3>${esc(q.title)}</h3><span class="muted small">${activityNames[q.activityMode] || activityNames.timed} · ${q.count} ${q.activityMode === "cloud" ? "prompt" : "question"}${q.count === 1 ? "" : "s"}</span></div></div>
        <div class="row">
          <button class="link-btn" data-edit="${q.id}" aria-label="Edit activity: ${esc(q.title)}">Edit activity</button>
          <button class="link-btn danger" data-del="${q.id}" aria-label="Delete activity: ${esc(q.title)}" data-title="${esc(q.title)}">Delete activity</button>
          <button class="btn" data-host="${q.id}" aria-label="Create game room for: ${esc(q.title)}">Create game room</button>
        </div>
      </div>`).join("")
    : `<div class="card" style="text-align:center;padding:44px"><h2>No activities yet</h2><p class="muted" style="margin:8px 0 18px">Choose an activity above to get started.</p></div>`;
  document.querySelectorAll("[data-edit]").forEach((b) => (b.onclick = async () => openEditor(await api("/api/quizzes/" + b.dataset.edit))));
  document.querySelectorAll("[data-del]").forEach((b) => (b.onclick = async () => { if (await confirmAction("Delete activity?", `“${b.dataset.title}” will be removed from your activities. You can’t undo this.`, "Keep activity", "Delete activity")) { await api("/api/quizzes/" + b.dataset.del, { method: "DELETE" }); loadLibrary(); } }));
  document.querySelectorAll("[data-host]").forEach((b) => (b.onclick = () => hostQuiz(b.dataset.host)));
}
document.querySelectorAll("[data-new-activity]").forEach((button) => {
  button.onclick = () => openEditor({ title: "", activityMode: button.dataset.newActivity, questions: [blankQ()] });
});
$("#btnImport").onclick = () => {
  $("#importError").textContent = "";
  show("import");
  $("#importTitle").focus();
};
$("#copyCsvPrompt").onclick = async () => {
  const prompt = $("#pdfCsvPrompt");
  const status = $("#csvPromptStatus");
  try {
    await navigator.clipboard.writeText(prompt.value);
    status.textContent = "Prompt copied.";
  } catch {
    prompt.focus();
    prompt.select();
    status.textContent = "Prompt selected. Copy it from the text field.";
  }
};
$("#importForm").onsubmit = async (event) => {
  event.preventDefault();
  const error = $("#importError");
  error.textContent = "";
  const title = $("#importName").value.trim();
  const file = $("#importFile").files[0];
  const activityMode = $("#importMode").value;
  const pasted = $("#importPaste").value.trim();
  if (!title || (!file && !pasted)) { error.textContent = "Enter a quiz title and upload or paste your CSV."; return; }
  if (file && pasted) { error.textContent = "Choose one source. Clear the pasted CSV or remove the file."; return; }
  if ((file?.size ?? new Blob([pasted]).size) > 1024 * 1024) {
    error.textContent = "Use a CSV no larger than 1 MB.";
    return;
  }

  $("#reviewImport").disabled = true;
  try {
    const { importQuizCsv } = await import("./quiz-import.js");
    const text = file ? await file.text() : pasted.replace(/^```(?:csv)?[ \t]*\r?\n([\s\S]*?)\r?\n```$/i, "$1");
    const questions = importQuizCsv(text, activityMode);
    if (currentView !== "import") return;
    openEditor({ title, activityMode, questions }, true);
    $("#importForm").reset();
    $("#quizTitle").focus();
  } catch (err) {
    error.textContent = err.message || "Spark couldn’t read this CSV.";
  } finally {
    $("#reviewImport").disabled = false;
  }
};
$("#btnAi").onclick = () => {
  show("ai");
  $("#aiTopic").focus();
  refreshQuota();
};
document.querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => { show(b.dataset.go); if (b.dataset.go === "library") loadLibrary(); }));

// ---------------- AI ----------------
let aiRemaining = 20;
let aiRunning = false;
const aiSuggestions = { Easy: 5, Mixed: 8, Hard: 10 };
function setSuggestedCount() {
  $("#aiCount").value = Math.max(1, Math.min(aiSuggestions[$("#aiDiff").value], aiRemaining));
}
$("#aiDiff").onchange = setSuggestedCount;
function paintQuota(quota) {
  aiRemaining = quota.remaining;
  $("#aiCount").max = Math.max(1, aiRemaining);
  if (Number($("#aiCount").value) > aiRemaining) setSuggestedCount();
  const reset = new Date(quota.resetsAt).toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" });
  $("#aiQuota").textContent = `${aiRemaining} of ${quota.limit} questions left this week. Resets ${reset} at midnight IST.`;
  $("#aiGo").disabled = aiRunning || !aiRemaining;
}
async function refreshQuota() {
  try { paintQuota(await api("/api/ai/quota")); }
  catch (error) { $("#aiQuota").textContent = error.message; }
}
$("#aiForm").onsubmit = async (e) => {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  if (aiRunning || !aiRemaining) return;
  const pdf = $("#aiPdf").files[0];
  if (pdf && pdf.size > 10 * 1024 * 1024) return ($("#aiErr").textContent = "Use a PDF under 10 MB.");
  if (!pdf && !body.topic.trim() && !body.notes.trim()) return ($("#aiErr").textContent = "Add a topic, notes, or a PDF.");
  aiRunning = true;
  $("#aiErr").textContent = ""; $("#aiGo").disabled = true; $("#aiBusy").classList.remove("hidden"); $("#aiOrb").classList.add("busy");
  try {
    if (pdf) {
      const extracted = await api("/api/ai/pdf", { method: "POST", headers: { "Content-Type": "application/pdf" }, body: pdf });
      body.notes = extracted.text;
    }
    const data = await api("/api/ai/generate", { method: "POST", body: JSON.stringify(body) });
    paintQuota(data.quota);
    sfx.correct();
    openEditor({ ...data, activityMode: "timed" }, true);
    toast(`${data.questions.length} questions ready. Check them, then save.`);
  } catch (err) { $("#aiErr").textContent = err.message; sfx.wrong(); }
  finally { aiRunning = false; $("#aiGo").disabled = !aiRemaining; refreshQuota(); $("#aiBusy").classList.add("hidden"); $("#aiOrb").classList.remove("busy"); }
};

// ---------------- Editor ----------------
let editing = null, dirty = false;
const blankQ = () => ({ text: "", options: ["", "", "", ""], correct: 0, time: 20, explanation: "" });
function openEditor(quiz, unsavedDraft = false) {
  editing = structuredClone(quiz);
  if (activityNames[editing.activityMode] && editing.activityMode !== "mixed") {
    for (const question of editing.questions) question.mode = editing.activityMode;
  }
  $("#editorTitle").textContent = activityNames[editing.activityMode] || "Quiz editor";
  $("#addQ").classList.toggle("hidden", editing.activityMode === "cloud");
  editing.questions.forEach((q) => { while (q.options.length < 4) q.options.push(""); });
  $("#quizTitle").value = editing.title || "";
  $("#edErr").textContent = "";
  dirty = unsavedDraft;
  renderEditor(); show("editor");
  if (!editing.title) $("#quizTitle").focus();
}
function summary() {
  const n = editing.questions.length, secs = editing.questions.reduce((a, q) => a + Number(q.time) + 8, 0);
  $("#saveQuiz").textContent = editing.id ? "Save changes"
    : editing.activityMode === "cloud" ? "Save word cloud" : "Save quiz";
  if (editing.activityMode === "cloud") {
    $("#edSummary").textContent = "One prompt · no timer";
    return;
  }
  if (editing.activityMode === "race") {
    $("#edSummary").textContent = `${n} question${n === 1 ? "" : "s"} · first correct answer wins`;
    return;
  }
  if (editing.questions.some((q) => q.mode === "race" || q.mode === "cloud")) {
    $("#edSummary").textContent = `${n} activities · includes untimed rounds`;
    return;
  }
  $("#edSummary").textContent = `${n} question${n === 1 ? "" : "s"} · about ${Math.max(1, Math.round(secs / 60))} min to play`;
}
function renderEditor() {
  summary();
  $("#qEditors").innerHTML = editing.questions.map((q, i) => `
    <div class="card qcard stack" data-i="${i}">
      <div class="row spread"><h3>${editing.activityMode === "cloud" ? "Word cloud prompt" : `Question ${i + 1}`}</h3>
        <div class="row" style="gap:4px">
          <label ${editing.activityMode ? "hidden" : 'class="sr-only"'} for="m${i}">Activity type</label>
          <select class="input" id="m${i}" data-f="mode" ${editing.activityMode ? "disabled hidden" : ""} style="width:auto">
            ${[["timed","Timed quiz"],["race","First correct answer"],["cloud","Word cloud"]].map(([mode,label]) => `<option value="${mode}" ${(q.mode || "timed") === mode ? "selected" : ""}>${label}</option>`).join("")}
          </select>
          <label class="sr-only" for="t${i}">Time limit</label>
          <select class="input" id="t${i}" data-f="time" ${q.mode === "race" || q.mode === "cloud" ? 'disabled hidden' : ""} style="width:auto">${[10, 20, 30, 45, 60, 90].map((t) => `<option value="${t}" ${q.time == t ? "selected" : ""}>${t} sec</option>`).join("")}</select>
          <button class="btn icon" data-up ${editing.activityMode === "cloud" ? "hidden" : ""} ${i ? "" : "disabled"} title="Move question up" aria-label="Move question ${i + 1} up">↑</button>
          <button class="link-btn danger" data-rm ${editing.activityMode === "cloud" ? "hidden" : ""}>Remove question</button>
        </div>
      </div>
      <div>
        <label class="lbl" for="q${i}">Question text</label>
        <textarea class="input" id="q${i}" data-f="text" rows="2" placeholder="Type your question">${esc(q.text)}</textarea>
      </div>
      <div ${q.mode === "cloud" ? "hidden" : ""}><div class="lbl">Answers — tap the letter of the correct one</div>${q.options.map((o, j) => `
        <div class="optrow"><button type="button" class="mark k${j} ${q.correct === j ? "on" : ""}" data-correct="${j}" aria-pressed="${q.correct === j}" aria-label="Mark answer ${KEYS[j]} as correct">${q.correct === j ? "✓" : KEYS[j]}</button>
        <input class="input" data-opt="${j}" value="${esc(o)}" aria-label="Answer ${KEYS[j]}" placeholder="Answer ${KEYS[j]}${j > 1 ? " (optional)" : ""}"></div>`).join("")}
      </div>
      <label class="sr-only" for="e${i}">Explanation</label>
      <input class="input" id="e${i}" data-f="explanation" ${q.mode === "cloud" ? "hidden" : ""} value="${esc(q.explanation)}" placeholder="Explanation shown after the answer (optional)">
    </div>`).join("");
  $("#qEditors").querySelectorAll(".qcard").forEach((card) => {
    const q = editing.questions[card.dataset.i];
    card.querySelectorAll("[data-f]").forEach((el) => (el.oninput = () => { q[el.dataset.f] = el.dataset.f === "time" ? Number(el.value) : el.value; dirty = true; if (el.dataset.f === "time") summary();
      if (el.dataset.f === "mode") { renderEditor(); document.getElementById(el.id).focus(); } }));
    card.querySelectorAll("[data-opt]").forEach((el) => (el.oninput = () => { q.options[el.dataset.opt] = el.value; dirty = true; }));
    card.querySelectorAll("[data-correct]").forEach((el) => (el.onclick = () => { q.correct = Number(el.dataset.correct); dirty = true; sfx.click(); renderEditor(); }));
    card.querySelector("[data-rm]").onclick = () => { editing.questions.splice(card.dataset.i, 1); if (!editing.questions.length) editing.questions.push({ ...blankQ(), mode: editing.activityMode || "timed" }); dirty = true; renderEditor(); };
    card.querySelector("[data-up]").onclick = () => { const i = +card.dataset.i; [editing.questions[i - 1], editing.questions[i]] = [editing.questions[i], editing.questions[i - 1]]; dirty = true; renderEditor(); };
  });
}
$("#quizTitle").oninput = () => (dirty = true);
$("#edBack").onclick = async () => { if (dirty && !await confirmAction("Discard unsaved changes?", "Any changes since your last save will be lost.", "Keep editing", "Discard changes")) return; dirty = false; show("library"); loadLibrary(); };
window.addEventListener("beforeunload", (e) => { if (currentView === "editor" && dirty) e.preventDefault(); });
$("#addQ").onclick = () => { editing.questions.push({ ...blankQ(), mode: editing.activityMode || "timed" }); dirty = true; renderEditor(); const cards = document.querySelectorAll(".qcard"); cards[cards.length - 1].scrollIntoView({ behavior: "smooth" }); cards[cards.length - 1].querySelector("textarea").focus(); };
$("#saveQuiz").onclick = async () => {
  editing.title = $("#quizTitle").value.trim() || "Untitled quiz";
  const questions = [];
  for (const [i, q] of editing.questions.entries()) {
    const kept = q.options.map((o, j) => ({ o: o.trim(), j })).filter((x) => x.o);
    const correct = kept.findIndex((x) => x.j === q.correct);
    if (!q.text.trim()) return ($("#edErr").textContent = `Question ${i + 1} has no text.`);
    if (q.mode === "cloud") { questions.push({ ...q, options: [], correct: 0 }); continue; }
    if (kept.length < 2) return ($("#edErr").textContent = `Question ${i + 1} needs at least 2 answers.`);
    if (correct < 0) return ($("#edErr").textContent = `Question ${i + 1}: the answer marked correct is empty.`);
    questions.push({ ...q, options: kept.map((x) => x.o), correct });
  }
  try {
    await api(editing.id ? "/api/quizzes/" + editing.id : "/api/quizzes", { method: editing.id ? "PUT" : "POST", body: JSON.stringify({ title: editing.title, activityMode: editing.activityMode, questions }) });
  } catch (err) { return ($("#edErr").textContent = err.message); }
  dirty = false; sfx.lock(); toast("Quiz saved"); show("library"); loadLibrary();
};

// ---------------- Live hosting ----------------
const socket = X.socket({ auth: (cb) => cb({ teacher: token }) });
let game = null;
socket.on("disconnect", () => $("#conn").classList.add("show"));
socket.on("connect", () => {
  $("#conn").classList.remove("show");
  const pin = sessionStorage.getItem("hostPin");
  if (game || !pin) return;
  socket.emit("host:resume", { pin }, (res) => {
    if (res.error) { sessionStorage.removeItem("hostPin"); return; }
    setGame(res); if (res.state === "lobby") { show("lobby"); Sound.music("lobby"); }
  });
});

function hostQuiz(quizId) {
  socket.emit("host:create", { quizId }, (res) => {
    if (res.error) return res.error === "signin" ? signedOut() : toast(res.error);
    setGame(res); show("lobby"); sfx.whoosh(); Sound.music("lobby");
  });
}
function setGame(res) {
  game = res;
  sessionStorage.setItem("hostPin", res.pin);
  $("#lobbyTitle").textContent = res.title; $("#fTitle").textContent = res.title;
  $("#lobbyPin").textContent = res.pin;
  const url = new URL(res.joinUrl);
  $("#joinHost").textContent = url.host;
  $("#qr").src = X.api("/api/qr?url=") + encodeURIComponent(res.joinUrl);
}
$("#copyLink").onclick = () => {
  const text = `Join our live quiz "${game.title}": ${game.joinUrl}\nOr go to ${new URL(game.joinUrl).origin} and enter PIN ${game.pin}`;
  navigator.clipboard.writeText(text).then(() => toast("Invite copied. Paste it in your class chat."));
};
$("#startGame").onclick = () => socket.emit("host:start");
$("#skipQ").onclick = () => socket.emit("host:skip");
$("#endGame").onclick = async () => { if (await confirmAction("Close the game room?", "Everyone will leave the game and this PIN will stop working.", "Keep room open", "Close game room")) { socket.emit("host:end"); sessionStorage.removeItem("hostPin"); Sound.music(null); location.reload(); } };

// Space / Enter / → runs the main action of the screen (handy while presenting).
document.addEventListener("keydown", (e) => {
  if ($("#teacherConfirm").open || !["Space", "Enter", "ArrowRight"].includes(e.code) || e.target.closest?.("input, textarea, select, button")) return;
  const btn = { lobby: "#startGame", question: "#skipQ", reveal: "#toBoard", board: "#nextQ" }[currentView];
  if (btn && !$(btn).disabled) { e.preventDefault(); $(btn).click(); }
});

let knownPlayers = new Set();
socket.on("lobby", ({ players }) => {
  if (players.some((p) => !knownPlayers.has(p.id))) sfx.join();
  knownPlayers = new Set(players.map((p) => p.id));
  $("#pCount").textContent = players.length;
  $("#startGame").disabled = players.length === 0;
  $("#playerChips").innerHTML = players.length
    ? players.map((p) => `<button class="player-chip ${p.online ? "" : "off"}" data-kick="${p.id}" data-name="${esc(p.name)}" >Remove ${esc(p.name)}</button>`).join("")
    : `<div class="empty-lobby"><span class="dots">Waiting for students to join</span></div>`;
  document.querySelectorAll("[data-kick]").forEach((el) => (el.onclick = async () => { if (await confirmAction("Remove player?", `${el.dataset.name} will be sent back to the join screen and removed from the game roster.`, "Keep player", "Remove player")) socket.emit("host:kick", el.dataset.kick); }));
});

let readyTimers = [];
socket.on("getready", (g) => {
  readyTimers.forEach(clearTimeout); readyTimers = [];
  $("#readyNum").textContent = `Question ${g.index + 1} of ${g.total}`;
  steps($("#readySteps"), g.index, g.total);
  $("#readyText").textContent = g.text;
  const loader = document.querySelector("#vReady .loader i"); loader.style.animation = "none"; loader.offsetWidth; loader.style.animation = "";
  show("ready"); sfx.whoosh(); Sound.music("question");
  const secs = Math.round(g.ms / 1000);
  for (let i = 0; i < secs; i++) readyTimers.push(setTimeout(() => {
    const el = $("#readyCount"); el.textContent = secs - i; el.classList.remove("tick"); el.offsetWidth; el.classList.add("tick");
    sfx.readyBeep(false);
  }, i * 1000));
});

let tick = null, current = null;
let questionEnd = 0;
let pausedRemaining = null;
socket.on("questionClock", ({ remaining, paused }) => {
  questionEnd = Date.now() + remaining;
  pausedRemaining = paused ? remaining : null;
  $("#pauseQ").textContent = paused ? "Resume timer" : "Pause timer";
});
$("#pauseQ").onclick = () => socket.emit("host:pause");
$("#extendQ").onclick = () => socket.emit("host:extend");
document.addEventListener("keydown", (event) => {
  if (currentView !== "question" || event.repeat || event.ctrlKey || event.altKey || event.metaKey || event.target.closest?.("input, textarea, select, [contenteditable]")) return;
  if (event.key.toLowerCase() === "p") $("#pauseQ").click();
  if (event.key === "+") $("#extendQ").click();
});
socket.on("question", (q) => {
  current = q;
  sfx.go();
  $("#qNum").textContent = `Question ${q.index + 1} of ${q.total}`;
  steps($("#qSteps"), q.index, q.total);
  $("#qText").textContent = q.text;
  $("#ansCount").textContent = 0; $("#ansTotal").textContent = knownPlayers.size;
  $("#hostAnswers").innerHTML = q.options.map((o, i) => `<div class="ans c${i}"><span class="key">${KEYS[i]}</span><span class="label">${esc(o)}</span></div>`).join("");
  show("question");
  clearInterval(tick);
  const untimed = q.mode === "race" || q.mode === "cloud";
  for (const selector of ["#pauseQ", "#extendQ", "#timer"]) $(selector).classList.toggle("hidden", untimed);
  $("#skipQ").firstChild.textContent = q.mode === "cloud" ? "Show word cloud " : "Reveal answer now ";
  if (q.mode === "cloud") $("#hostAnswers").textContent = "Students can send one word or short phrase.";
  if (q.mode === "race") $("#qNum").textContent += " · First correct answer";
  if (untimed) return;
  questionEnd = Date.now() + q.time * 1000;
  pausedRemaining = null;
  let lastSec = null;
  const draw = () => {
    const ms = pausedRemaining ?? questionEnd - Date.now(), left = Math.max(0, Math.ceil(ms / 1000));
    $("#timerNum").textContent = left;
    $("#timer").style.setProperty("--p", Math.max(0, (100 * ms) / (q.time * 1000)) + "%");
    $("#timer").classList.toggle("urgent", left <= 5 && left > 0);
    if (left !== lastSec) { lastSec = left; if (left === 0) { sfx.timeUp(); } else if (left <= 5) sfx.tickUrgent(); else sfx.tick(); }
  };
  draw(); tick = setInterval(draw, 100);
});
socket.on("answerCount", ({ answered, players }) => { $("#ansCount").textContent = answered; $("#ansTotal").textContent = players; sfx.click(); });

let prevRanks = new Map(), prevScores = new Map(), lastReveal = null;
function boardHtml(rows) {
  return rows.map((p, i) => {
    const before = prevRanks.get(p.id), moved = before ? before - p.rank : 0;
    return `<div class="line" style="animation-delay:${i * 0.09}s"><span class="rk">${p.rank}</span><span class="nm">${esc(p.name)}</span>${moved > 0 ? `<span class="move" aria-label="up ${moved}">▲${moved}</span>` : ""}${p.streak >= 2 ? `<span class="streak-count">${p.streak} in a row</span>` : ""}<span class="pts">${prevScores.get(p.id) || 0}</span></div>`;
  }).join("");
}

socket.on("reveal", (r) => {
  clearInterval(tick);
  lastReveal = r;
  if (!current) return;
  Sound.music(null); sfx.reveal();
  const total = Math.max(1, r.answered);
  const label = `Question ${current.index + 1} of ${current.total}`;
  $("#rNum").textContent = `${label} · ${r.answered}/${r.players} answered`;
  $("#bNum").textContent = label;
  [$("#rSteps"), $("#bSteps")].forEach((el) => steps(el, current.index, current.total));
  $("#rText").textContent = current.text;
  $("#revealAnswers").classList.toggle("word-cloud", Boolean(r.cloud));
  if (r.cloud) {
    $("#revealAnswers").innerHTML = SparkCloud.render(r.cloud);
    $("#rExplainCard").classList.add("hidden");
    $("#toBoard").firstChild.textContent = "Show leaderboard ";
    show("reveal");
    return;
  }
  const sorted = r.counts.map((count, index) => ({ count, index })).sort((a, b) => b.count - a.count);
  const mistake = sorted.find(({ count, index }) => count > 0 && index !== r.correct)?.index;
  $("#revealAnswers").innerHTML = sorted.map(({ index: i }) => `
    <div class="ans c${i} ${i === r.correct ? "right" : "dim"}">
      <span class="bar" data-w="${(100 * r.counts[i]) / total}"></span>
      <span class="key">${i === r.correct ? "✓" : KEYS[i]}</span><span class="label">${esc(current.options[i])}${i === mistake ? ' <small class="common-mistake">Common mistake</small>' : ""}</span>
      <span class="stat"><b>${r.counts[i]}</b><small>${Math.round((100 * r.counts[i]) / total)}%</small></span></div>`).join("");
  requestAnimationFrame(() => requestAnimationFrame(() => document.querySelectorAll("#revealAnswers .bar").forEach((b) => (b.style.width = b.dataset.w + "%"))));
  const accuracy = r.answered ? `${Math.round(100 * r.counts[r.correct] / r.answered)}% of answers correct.` : "No answers received.";
  $("#rExplain").textContent = [accuracy, r.explanation].filter(Boolean).join(" ");
  $("#rExplainCard").classList.remove("hidden");
  $("#toBoard").firstChild.textContent = "Show leaderboard ";
  show("reveal");
  setTimeout(() => Sound.music("lobby"), 1400);
});

$("#toBoard").onclick = () => {
  if (!lastReveal) return;
  const rows = lastReveal.leaderboard;
  $("#nextQ").firstChild.textContent = lastReveal.last ? "Show final results " : "Start next question ";
  $("#rBoard").innerHTML = boardHtml(rows);
  $("#rBoard").querySelectorAll(".pts").forEach((s, i) => setTimeout(() => countUp(s, rows[i].score, prevScores.get(rows[i].id) || 0), 300 + i * 90));
  rows.forEach((p) => { prevRanks.set(p.id, p.rank); prevScores.set(p.id, p.score); });
  show("board"); sfx.rank();
  $("#nextQ").focus({ preventScroll: true });
};
$("#nextQ").onclick = () => { sfx.click(); socket.emit("host:next"); };

let finalBoard = [];
socket.on("final", ({ leaderboard }) => {
  finalBoard = leaderboard;
  sessionStorage.removeItem("hostPin");
  Sound.music(null);
  const [a, b, c] = leaderboard;
  const step = (p, cls, n) => (p ? `<div class="step ${cls}"><div class="who"><div class="nm">${esc(p.name)}</div><div class="muted">${p.score} pts</div></div><div class="block">${n}</div></div>` : "");
  $("#podium").innerHTML = step(b, "p2", 2) + step(a, "p1", 1) + step(c, "p3", 3);
  show("final");
  if (c) setTimeout(() => sfx.podium(3), 900);
  if (b) setTimeout(() => sfx.podium(2), 1900);
  sfx.drumroll(2.6);
  setTimeout(() => {
    sfx.fanfare();
    const p1 = document.querySelector(".podium .p1 .block")?.getBoundingClientRect();
    Confetti.burst({ x: p1 ? p1.left + p1.width / 2 : innerWidth / 2, y: p1 ? p1.top : innerHeight / 2, count: 180, power: 16 });
    Confetti.rain(3500);
  }, 3200);
  setTimeout(() => Sound.music("results"), 5200);
});
$("#downloadCsv").onclick = () => {
  const rows = [["Rank", "Name", "Score"], ...finalBoard.map((p) => [p.rank, p.name, p.score])];
  // Prefix cells that start with = + - @ so a student name can't run as a spreadsheet formula.
  const cell = (v) => { let s = String(v); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return `"${s.replace(/"/g, '""')}"`; };
  const csv = rows.map((r) => r.map(cell).join(",")).join("\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  a.download = `${(game?.title || "results").replace(/[^\w-]+/g, "_")}_results.csv`; a.click();
};

socket.on("react", (emoji) => {
  const s = document.createElement("span");
  s.textContent = ({ "👏": "Clap", "🔥": "Fire", "😂": "Laugh", "😮": "Wow", "🤯": "Mind blown", "💯": "100" })[emoji] || ""; s.style.left = Math.random() * 80 + "px";
  $("#reactions").append(s); setTimeout(() => s.remove(), 3200);
  sfx.react();
});
