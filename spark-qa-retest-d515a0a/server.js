// X — live classroom quiz server.
// Teachers build quizzes (by hand or with AI), open a room with a PIN, and students join from any phone or laptop.
import express from "express";
import http from "node:http";
import os from "node:os";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { Server } from "socket.io";
import QRCode from "qrcode";
import { createStore } from "./storage.js";
import { extractPdfText, suggestedCount, weekStart, WEEKLY_LIMIT, WEEK_MS } from "./ai-input.js";
import { createAccounts, createSessions, sessionSecret, publicUser, AuthError } from "./accounts.js";
import { OAuth2Client } from "google-auth-library";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
try { process.loadEnvFile(path.join(__dirname, ".env")); } catch { /* no .env file — fine */ }
const { generateQuiz, aiAvailable, QuizProviderError } = await import("./ai.js");

const APP_NAME = process.env.APP_NAME && process.env.APP_NAME !== "X" ? process.env.APP_NAME : "Spark";
const PORT = Number(process.env.PORT) || 3000;
const DATA_DIR = process.env.DATA_DIR || path.join(__dirname, "data");
const DATA_FILE = path.join(DATA_DIR, "quizzes.json");

// ---------- Storage: Postgres when DATABASE_URL is set, else JSON files in the data folder ----------
const store = await createStore({ dataFile: DATA_FILE, databaseUrl: process.env.DATABASE_URL });
let quizzes = await store.load();
const SAMPLE = JSON.parse(fs.readFileSync(path.join(__dirname, "sample-quiz.json"), "utf8"));

// ---------- Teacher accounts ----------
const GOOGLE_CLIENT_ID = (process.env.GOOGLE_CLIENT_ID || "").trim();
const google = GOOGLE_CLIENT_ID ? new OAuth2Client(GOOGLE_CLIENT_ID) : null;
const accounts = await createAccounts({ store });
const sessions = createSessions(sessionSecret(DATA_DIR));
const userFromToken = (tok) => accounts.byId(sessions.verify(tok));
const requireTeacher = (req, res, next) => {
  const user = userFromToken(req.get("x-teacher"));
  if (!user) return res.status(401).json({ error: "Please sign in." });
  req.user = user; next();
};

// A new teacher's library: the very first account takes over quizzes made before accounts existed; everyone else starts with the sample quiz.
async function setUpLibrary(user, firstAccount) {
  const unowned = quizzes.filter((q) => !q.ownerId);
  const mine = firstAccount && unowned.length ? unowned.map((q) => ({ ...q, ownerId: user.id })) : [{ ...SAMPLE, id: crypto.randomUUID(), ownerId: user.id, updatedAt: Date.now() }];
  for (const q of mine) await store.upsert(q);
  quizzes = [...mine, ...quizzes.filter((q) => !mine.some((m) => m.id === q.id))];
}

function cleanQuiz(q) {
  const activityMode = ["timed", "race", "cloud"].includes(q.activityMode) ? q.activityMode : undefined;
  const questions = (q.questions || [])
    .map((x) => ({
      text: String(x.text || "").trim().slice(0, 300),
      options: (x.options || []).map((o) => String(o).trim().slice(0, 120)).filter(Boolean).slice(0, 4),
      correct: Number(x.correct) || 0,
      mode: activityMode || (["race", "cloud"].includes(x.mode) ? x.mode : "timed"),
      time: [10, 20, 30, 45, 60, 90].includes(Number(x.time)) ? Number(x.time) : 20,
      explanation: String(x.explanation || "").trim().slice(0, 300),
    }))
    .filter((x) => x.text && (x.mode === "cloud" || (x.options.length >= 2 && x.correct >= 0 && x.correct < x.options.length)));
  return { activityMode, title: String(q.title || "Untitled activity").trim().slice(0, 120), questions };
}

// ---------- HTTP ----------
const app = express();
app.set("trust proxy", 1);
app.use(express.json({ limit: "1mb" }));

// The website can live on another address (Vercel). FRONTEND_ORIGIN lists the addresses allowed to call this server.
const FRONTEND_ORIGINS = (process.env.FRONTEND_ORIGIN || "").split(",").map((s) => s.trim().replace(/\/$/, "")).filter(Boolean);
app.use((req, res, next) => {
  const origin = req.get("origin");
  if (origin && FRONTEND_ORIGINS.includes(origin)) {
    res.set({ "Access-Control-Allow-Origin": origin, Vary: "Origin", "Access-Control-Allow-Headers": "Content-Type, x-teacher", "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS", "Access-Control-Max-Age": "600" });
    if (req.method === "OPTIONS") return res.sendStatus(204);
  }
  next();
});
app.use(express.static(path.join(__dirname, "public"), { extensions: ["html"] }));

function lanAddress() {
  for (const list of Object.values(os.networkInterfaces())) {
    for (const a of list || []) if (a.family === "IPv4" && !a.internal) return a.address;
  }
  return "localhost";
}
// Public address for join links/QR: PUBLIC_URL if set, else a running ngrok tunnel, else the Wi-Fi address.
let tunnelUrl = null;
async function refreshTunnel() {
  try {
    const r = await fetch("http://127.0.0.1:4040/api/tunnels", { signal: AbortSignal.timeout(1500) });
    const t = (await r.json()).tunnels?.find((x) => x.public_url?.startsWith("https://") && String(x.config?.addr || "").endsWith(String(PORT)));
    tunnelUrl = t?.public_url || null;
  } catch { tunnelUrl = null; }
}
// Look for a local ngrok tunnel only when no fixed address is configured.
if (!process.env.PUBLIC_URL && !FRONTEND_ORIGINS.length && !process.env.RENDER) { refreshTunnel(); setInterval(refreshTunnel, 15000); }
const legacySparkOrigin = "https://x-live-quiz.onrender.com";
const sparkOrigin = "https://spark.myst.international";
function publicUrl() {
  const origin = (process.env.PUBLIC_URL || FRONTEND_ORIGINS[0] || process.env.RENDER_EXTERNAL_URL || tunnelUrl || `http://${lanAddress()}:${PORT}`).replace(/\/$/, "");
  return origin === legacySparkOrigin ? sparkOrigin : origin;
}

app.get("/healthz", (_req, res) => res.json({ ok: true, storage: store.kind }));

app.get("/api/info", (_req, res) => res.json({ appName: APP_NAME, ai: aiAvailable(), google: GOOGLE_CLIENT_ID || null, joinBase: publicUrl() }));

// Slow down password guessing: 5 misses from one address = 1 minute wait.
const attempts = new Map(); // ip -> { n, until }
const blocked = (req) => Date.now() < (attempts.get(req.ip)?.until || 0);
const missed = (req) => {
  const a = attempts.get(req.ip) || { n: 0, until: 0 };
  a.n++; if (a.n >= 5) { a.n = 0; a.until = Date.now() + 60000; }
  attempts.set(req.ip, a);
};
const signedIn = (res, user) => res.json({ token: sessions.issue(user.id), user: publicUser(user) });
const authRoute = (fn) => async (req, res) => {
  if (blocked(req)) return res.status(429).json({ error: "Too many tries. Wait a minute and try again." });
  try { await fn(req, res); } catch (e) {
    if (!(e instanceof AuthError)) { console.error("Auth error:", e.message); return res.status(500).json({ error: "Something went wrong. Please try again." }); }
    if (e.extra.badLogin) missed(req);
    res.status(e.status).json({ error: e.message, ...e.extra });
  }
};

app.post("/api/auth/signup", authRoute(async (req, res) => {
  const first = accounts.count() === 0;
  const user = await accounts.signup(req.body || {});
  await setUpLibrary(user, first);
  attempts.delete(req.ip);
  signedIn(res, user);
}));
app.post("/api/auth/login", authRoute(async (req, res) => {
  const user = await accounts.login(req.body || {});
  attempts.delete(req.ip);
  signedIn(res, user);
}));
app.post("/api/auth/google", authRoute(async (req, res) => {
  if (!google) throw new AuthError(400, "Google sign-in isn't set up on this server.");
  let payload;
  try {
    payload = (await google.verifyIdToken({ idToken: String(req.body?.credential || ""), audience: GOOGLE_CLIENT_ID })).getPayload();
  } catch { throw new AuthError(401, "Google sign-in didn't go through. Please try again."); }
  const first = accounts.count() === 0;
  const { user, isNew } = await accounts.google(payload);
  if (isNew) await setUpLibrary(user, first);
  signedIn(res, user);
}));
app.get("/api/auth/me", requireTeacher, (req, res) => res.json(publicUser(req.user)));

app.use(["/api/quizzes", "/api/ai"], requireTeacher);

const mineOnly = (req) => quizzes.filter((q) => q.ownerId === req.user.id);
const findMine = (req) => quizzes.find((q) => q.id === req.params.id && q.ownerId === req.user.id);
app.get("/api/quizzes", (req, res) => res.json(mineOnly(req).map(({ id, title, questions, activityMode, updatedAt }) => {
  const modes = new Set(questions.map((question) => question.mode || "timed"));
  return { id, title, activityMode: activityMode || (modes.size > 1 ? "mixed" : [...modes][0]), count: questions.length, updatedAt };
})));
app.get("/api/quizzes/:id", (req, res) => {
  const q = findMine(req);
  q ? res.json(q) : res.status(404).json({ error: "Quiz not found" });
});
const saveFailed = (res, e) => { console.error("Storage error:", e.message); res.status(500).json({ error: "Could not save. Please try again." }); };
app.post("/api/quizzes", async (req, res) => {
  const q = { id: crypto.randomUUID(), ...cleanQuiz(req.body), ownerId: req.user.id, updatedAt: Date.now() };
  if (!q.questions.length) return res.status(400).json({ error: "Add at least one complete question." });
  try { await store.upsert(q); } catch (e) { return saveFailed(res, e); }
  quizzes.unshift(q); res.json(q);
});
app.put("/api/quizzes/:id", async (req, res) => {
  const i = quizzes.findIndex((x) => x.id === req.params.id && x.ownerId === req.user.id);
  if (i < 0) return res.status(404).json({ error: "Quiz not found" });
  const q = { id: req.params.id, ...cleanQuiz(req.body), ownerId: req.user.id, updatedAt: Date.now() };
  if (!q.questions.length) return res.status(400).json({ error: "Add at least one complete question." });
  try { await store.upsert(q); } catch (e) { return saveFailed(res, e); }
  quizzes.splice(i, 1); quizzes.unshift(q); res.json(q);
});
app.delete("/api/quizzes/:id", async (req, res) => {
  if (!findMine(req)) return res.status(404).json({ error: "Quiz not found" });
  try { await store.remove(req.params.id); } catch (e) { return saveFailed(res, e); }
  quizzes = quizzes.filter((x) => x.id !== req.params.id); res.json({ ok: true });
});
async function aiQuota(userId, week = weekStart()) {
  const used = await store.aiUsed(userId, week);
  return { limit: WEEKLY_LIMIT, remaining: Math.max(0, WEEKLY_LIMIT - used), resetsAt: new Date(week + WEEK_MS).toISOString() };
}
app.get("/api/ai/quota", async (req, res) => {
  res.set("Cache-Control", "no-store");
  res.json(await aiQuota(req.user.id));
});
app.post("/api/ai/pdf", express.raw({ type: "application/pdf", limit: "10mb" }), async (req, res) => {
  res.set("Cache-Control", "no-store");
  try {
    res.json({ text: await extractPdfText(req.body) });
  } catch (error) {
    const message = error.message;
    res.status(422).json({ error: /^(Choose a valid|Use a PDF|This PDF)/.test(message) ? message : "Could not read this PDF. Try an unlocked PDF with selectable text." });
  }
});
app.post("/api/ai/generate", async (req, res) => {
  if (!aiAvailable()) return res.status(503).json({ error: "AI generation is currently unavailable." });
  const { topic, notes, level, difficulty, language, count } = req.body || {};
  const topicText = typeof topic === "string" ? topic.trim().slice(0, 300) : "";
  const notesText = typeof notes === "string" ? notes.trim().slice(0, 20000) : "";
  if (!topicText && !notesText) return res.status(400).json({ error: "Add a topic, lesson notes, or a PDF." });
  const week = weekStart();
  const userId = req.user.id;
  const quota = await aiQuota(userId, week);
  const requested = count == null ? suggestedCount(difficulty) : Number(count);
  if (!Number.isInteger(requested) || requested < 1 || requested > WEEKLY_LIMIT) {
    return res.status(400).json({ error: "Choose between 1 and 20 questions." });
  }
  const reserved = Math.min(requested, quota.remaining);
  if (!reserved || !await store.reserveAi(userId, week, reserved, WEEKLY_LIMIT)) {
    return res.status(429).json({ error: "Your weekly question allowance is used or reserved by another draft.", quota: await aiQuota(userId, week) });
  }
  let quiz;
  try {
    quiz = await generateQuiz({ topic: topicText, notes: notesText, level, difficulty, language, count: reserved });
    if (!quiz.questions.length) throw new Error("No usable questions were generated. Try a different source.");
  } catch (e) {
    await store.releaseAi(userId, week, reserved);
    console.error("AI error:", e.message);
    if (e instanceof QuizProviderError) return res.status(e.status).json({ error: e.message });
    return res.status(502).json({ error: "No draft was created. Try again with clearer lesson material." });
  }
  const unused = reserved - quiz.questions.length;
  if (unused > 0) await store.releaseAi(userId, week, unused);
  res.json({ ...quiz, quota: await aiQuota(userId, week) });
});
app.get("/api/qr", async (req, res) => {
  const url = String(req.query.url || "").slice(0, 300);
  res.type("svg").send(await QRCode.toString(url, { type: "svg", margin: 1, color: { dark: "#14112b", light: "#ffffff" } }));
});

// ---------- Live game rooms ----------
const server = http.createServer(app);
const io = new Server(server, FRONTEND_ORIGINS.length ? { cors: { origin: FRONTEND_ORIGINS } } : {});
const rooms = new Map(); // pin -> room

function newPin() {
  let pin;
  do pin = String(Math.floor(100000 + Math.random() * 900000)); while (rooms.has(pin));
  return pin;
}
const playerList = (room) => [...room.players.values()].map((p) => ({ id: p.id, name: p.name, online: !!p.socketId }));
const leaderboard = (room) =>
  [...room.players.values()].sort((a, b) => b.score - a.score).map((p, i) => ({ rank: i + 1, id: p.id, name: p.name, score: p.score, streak: p.streak }));

function sendLobby(room) {
  io.to(room.hostSocket).emit("lobby", { pin: room.pin, players: playerList(room) });
  io.to(`play:${room.pin}`).emit("lobbyCount", room.players.size);
}

const READY_MS = 3000;
function studentReady(room, ms) {
  return { index: room.qIndex, total: room.quiz.questions.length, activityMode: room.quiz.activityMode, ms };
}
function startQuestion(room) {
  // Short "get ready" phase: everyone sees the question number (teacher's screen also shows the text) before answers open.
  const q = room.quiz.questions[room.qIndex];
  room.state = "ready";
  room.readyEndsAt = Date.now() + READY_MS;
  const intro = { ...studentReady(room, READY_MS), text: q.text };
  io.to(room.hostSocket).emit("getready", intro);
  io.to(`play:${room.pin}`).emit("getready", studentReady(room, READY_MS));
  clearTimeout(room.timer);
  room.timer = setTimeout(() => openQuestion(room), READY_MS);
}

const isUntimed = (q) => q.mode === "race" || q.mode === "cloud";
function questionPayload(room, time) {
  const q = room.quiz.questions[room.qIndex];
  return { index: room.qIndex, total: room.quiz.questions.length, text: q.text,
    options: q.mode === "cloud" ? [] : q.options, time, activityMode: room.quiz.activityMode, mode: q.mode || "timed" };
}
function syncQuestionClock(room) {
  if (isUntimed(room.quiz.questions[room.qIndex])) return;
  clearTimeout(room.timer);
  const remaining = room.pausedAt ? room.qEnd - room.pausedAt : Math.max(0, room.qEnd - Date.now());
  const clock = { remaining, paused: Boolean(room.pausedAt) };
  if (!room.pausedAt) room.timer = setTimeout(() => reveal(room), remaining);
  io.to(room.hostSocket).to(`play:${room.pin}`).emit("questionClock", clock);
}

function openQuestion(room) {
  const q = room.quiz.questions[room.qIndex];
  room.state = "question";
  room.answers = new Map();
  room.qStart = Date.now();
  room.qEnd = room.qStart + q.time * 1000;
  room.pausedAt = null;
  const payload = questionPayload(room, q.time);
  io.to(room.hostSocket).emit("question", payload);
  io.to(`play:${room.pin}`).emit("question", payload);
  syncQuestionClock(room);
}

function reveal(room) {
  if (room.state !== "question") return;
  clearTimeout(room.timer);
  room.state = "reveal";
  const q = room.quiz.questions[room.qIndex];
  if (q.mode === "cloud") {
    const words = new Map();
    for (const { word } of room.answers.values()) {
      const key = word.toLocaleLowerCase();
      const entry = words.get(key) || { word, count: 0 };
      entry.count++;
      words.set(key, entry);
    }
    const cloud = [...words.values()].sort((a, b) => b.count - a.count || a.word.localeCompare(b.word)).slice(0, 40);
    room.lastReveal = { cloud, answered: room.answers.size, players: room.players.size,
      leaderboard: room.quiz.activityMode === "cloud" ? [] : leaderboard(room).slice(0, 5), last: room.qIndex === room.quiz.questions.length - 1 };
    io.to(room.hostSocket).emit("reveal", room.lastReveal);
    for (const p of room.players.values()) {
      p.lastResult = { cloud };
      if (p.socketId) io.to(p.socketId).emit("result", p.lastResult);
    }
    return;
  }
  const counts = q.options.map(() => 0);
  for (const p of room.players.values()) {
    const a = room.answers.get(p.id);
    if (a) counts[a.choice]++;
    if (a && a.choice === q.correct) {
      p.streak++;
      const timeFraction = Math.min(a.ms / (q.time * 1000), 1);
      a.points = q.mode === "race" ? 1000 : 800 + Math.round(200 * (1 - timeFraction));
      p.correctCount = (p.correctCount || 0) + 1;
      p.score += a.points;
    } else {
      p.streak = 0;
      if (a) a.points = 0;
    }
  }
  const board = leaderboard(room);
  const last = room.qIndex === room.quiz.questions.length - 1;
  room.lastReveal = { correct: q.correct, counts, explanation: q.explanation, leaderboard: board.slice(0, 5), answered: room.answers.size, players: room.players.size, last };
  io.to(room.hostSocket).emit("reveal", room.lastReveal);
  const ranks = new Map(board.map(({ id, rank }) => [id, rank]));
  for (const p of room.players.values()) {
    const a = room.answers.get(p.id);
    p.lastResult = {
      answered: !!a, correct: !!a && a.choice === q.correct, points: a?.points || 0, score: p.score, streak: p.streak,
      correctCount: p.correctCount || 0, questionsSeen: room.qIndex + 1,
      mode: q.mode, rank: ranks.get(p.id), players: board.length, correctText: q.options[q.correct], explanation: q.explanation,
    };
    if (p.socketId) io.to(p.socketId).emit("result", p.lastResult);
  }
}

function finish(room) {
  clearTimeout(room.timer);
  room.state = "final";
  if (room.quiz.activityMode === "cloud") {
    room.lastFinal = { activityMode: "cloud", prompts: room.quiz.questions.length };
    io.to(room.hostSocket).to(`play:${room.pin}`).emit("final", room.lastFinal);
    return;
  }
  const board = leaderboard(room);
  room.lastFinal = { leaderboard: board, questions: room.quiz.questions.length };
  io.to(room.hostSocket).emit("final", room.lastFinal);
  for (const p of room.players.values()) {
    const r = board.find((b) => b.id === p.id);
    if (p.socketId) io.to(p.socketId).emit("final", { rank: r.rank, score: p.score, players: board.length, podium: board.slice(0, 3) });
  }
}

io.on("connection", (socket) => {
  // ----- Teacher -----
  socket.on("host:create", ({ quizId }, ack) => {
    const user = userFromToken(socket.handshake.auth?.teacher);
    if (!user) return ack?.({ error: "signin" });
    const quiz = quizzes.find((q) => q.id === quizId && q.ownerId === user.id);
    if (!quiz) return ack?.({ error: "Quiz not found" });
    const pin = newPin();
    const room = { pin, quiz, ownerId: user.id, hostName: user.name, hostSocket: socket.id, players: new Map(), state: "lobby", qIndex: -1, answers: new Map(), timer: null };
    rooms.set(pin, room);
    socket.data.hostPin = pin;
    ack?.({ pin, joinUrl: `${publicUrl()}/play?pin=${pin}`, title: quiz.title, total: quiz.questions.length, activityMode: quiz.activityMode });
    sendLobby(room);
  });

  const hostRoom = () => {
    const room = rooms.get(socket.data.hostPin);
    return room?.hostSocket === socket.id ? room : undefined;
  };
  socket.on("host:start", () => { const r = hostRoom(); if (r && r.state === "lobby" && r.players.size) { r.qIndex = 0; startQuestion(r); } });
  socket.on("host:pause", () => {
    const room = hostRoom();
    if (!room || room.state !== "question" || isUntimed(room.quiz.questions[room.qIndex])) return;
    const now = Date.now();
    if (room.pausedAt) {
      const pauseDuration = now - room.pausedAt;
      room.qEnd += pauseDuration;
      room.qStart += pauseDuration;
      room.pausedAt = null;
    } else {
      room.pausedAt = now;
    }
    syncQuestionClock(room);
  });
  socket.on("host:extend", () => {
    const room = hostRoom();
    if (!room || room.state !== "question" || isUntimed(room.quiz.questions[room.qIndex])) return;
    room.qEnd += 15000;
    syncQuestionClock(room);
  });
  socket.on("host:skip", () => { const r = hostRoom(); if (r) reveal(r); });
  socket.on("host:next", () => {
    const r = hostRoom(); if (!r || r.state !== "reveal") return;
    if (r.qIndex >= r.quiz.questions.length - 1) return finish(r);
    r.qIndex++; startQuestion(r);
  });
  socket.on("host:kick", (playerId) => {
    const r = hostRoom(); if (!r) return;
    const p = r.players.get(playerId);
    if (p?.socketId) io.to(p.socketId).emit("kicked");
    r.players.delete(playerId); sendLobby(r);
  });
  socket.on("host:end", () => {
    const r = hostRoom(); if (!r) return;
    clearTimeout(r.timer); io.to(`play:${r.pin}`).emit("ended"); rooms.delete(r.pin);
  });

  // ----- Student -----
  socket.on("player:join", ({ pin, name, token }, ack) => {
    const room = rooms.get(String(pin || "").trim());
    if (!room) return ack?.({ error: `No live class with PIN ${String(pin || "").slice(0, 6)}. Check the number on your teacher’s screen.` });
    name = String(name || "").trim().replace(/\s+/g, " ").slice(0, 20);
    let player = token && room.players.get(token);
    if (!player) {
      if (!name) return ack?.({ error: "Please enter your name." });
      if (room.state === "final") return ack?.({ error: "This game has finished." });
      if ([...room.players.values()].some((p) => p.name.toLowerCase() === name.toLowerCase())) return ack?.({ error: `Someone already joined as ${name}. Add your initial.` });
      if (room.players.size >= 300) return ack?.({ error: "This room is full." });
      player = { id: crypto.randomUUID(), name, score: 0, streak: 0, socketId: null };
      room.players.set(player.id, player);
    }
    player.socketId = socket.id;
    socket.data.pin = room.pin; socket.data.playerId = player.id;
    socket.join(`play:${room.pin}`);
    ack?.({ ok: true, token: player.id, name: player.name, title: room.quiz.title, state: room.state });
    sendLobby(room);
    if (room.state === "ready") {
      const remaining = Math.max(0, room.readyEndsAt - Date.now());
      if (remaining > 0) socket.emit("getready", studentReady(room, remaining));
    }
    // Rejoining mid-question: send the current question if not answered yet.
    if (room.state === "reveal") {
      if (room.lastReveal.cloud) socket.emit("result", { cloud: room.lastReveal.cloud });
      else if (player.lastResult) socket.emit("result", player.lastResult);
    }
    if (room.state === "question" && room.answers.has(player.id)) socket.emit("answerLocked", { mode: room.quiz.questions[room.qIndex].mode });
    if (room.state === "question" && !room.answers.has(player.id)) {
      const q = room.quiz.questions[room.qIndex];
      const left = Math.max(0, (room.qEnd - (room.pausedAt || Date.now())) / 1000);
      socket.emit("question", questionPayload(room, Math.ceil(left)));
      if (!isUntimed(q)) socket.emit("questionClock", { remaining: Math.round(left * 1000), paused: Boolean(room.pausedAt) });
    }
  });

  socket.on("player:answer", (choice, ack) => {
    const room = rooms.get(socket.data.pin); const id = socket.data.playerId;
    if (!room || room.state !== "question" || (!isUntimed(room.quiz.questions[room.qIndex]) && !room.pausedAt && Date.now() >= room.qEnd) || room.players.get(id)?.socketId !== socket.id || room.answers.has(id)) return ack?.({ error: "late" });
    const q = room.quiz.questions[room.qIndex];
    if (q.mode === "cloud") {
      const word = typeof choice === "string" ? choice.normalize("NFC").trim().replace(/\s+/g, " ") : "";
      if (!word || word.length > 40) return ack?.({ error: "bad" });
      room.answers.set(id, { word });
    } else {
      if (!(Number.isInteger(choice) && choice >= 0 && choice < q.options.length)) return ack?.({ error: "bad" });
      if (q.mode === "race" && choice !== q.correct) return ack?.({ error: "incorrect" });
      room.answers.set(id, { choice, ms: Date.now() - room.qStart });
    }
    ack?.({ ok: true });
    io.to(room.hostSocket).emit("answerCount", { answered: room.answers.size, players: room.players.size });
    if (q.mode === "race") reveal(room);

  });

  let lastReact = 0;
  socket.on("player:react", (emoji, acknowledge) => {
    const reply = typeof acknowledge === "function" ? acknowledge : () => {};
    const room = rooms.get(socket.data.pin);
    if (!room?.players.has(socket.data.playerId) || !["👏", "🔥", "😂", "😮", "🤯", "💯"].includes(emoji)) {
      return reply({ ok: false });
    }
    if (Date.now() - lastReact < 800) return reply({ ok: false, reason: "cooldown" });
    lastReact = Date.now();
    io.to(room.hostSocket).emit("react", emoji);
    reply({ ok: true });
  });

  socket.on("disconnect", () => {
    const hostPin = socket.data.hostPin;
    if (hostPin && rooms.get(hostPin)?.hostSocket === socket.id) {
      // Give the teacher 2 minutes to come back (e.g. page refresh) before closing the room.
      const room = rooms.get(hostPin);
      room.hostGone = setTimeout(() => { io.to(`play:${hostPin}`).emit("ended"); clearTimeout(room.timer); rooms.delete(hostPin); }, 120000);
    }
    const room = rooms.get(socket.data.pin);
    const p = room?.players.get(socket.data.playerId);
    if (p && p.socketId === socket.id) {
      p.socketId = null;
      if (room.state === "lobby") {
        setTimeout(() => {
          if (room.state !== "lobby" || p.socketId || p.disconnectedAt !== disconnectedAt) return;
          room.players.delete(p.id);
          sendLobby(room);
        }, 120000).unref();
        const disconnectedAt = Date.now();
        p.disconnectedAt = disconnectedAt;
      }
      sendLobby(room);
    }
  });

  socket.on("host:resume", ({ pin }, ack) => {
    const user = userFromToken(socket.handshake.auth?.teacher);
    if (!user) return ack?.({ error: "signin" });
    const room = rooms.get(String(pin));
    if (!room || room.ownerId !== user.id) return ack?.({ error: "gone" });
    clearTimeout(room.hostGone);
    room.hostSocket = socket.id; socket.data.hostPin = room.pin;
    ack?.({ ok: true, pin: room.pin, joinUrl: `${publicUrl()}/play?pin=${room.pin}`, title: room.quiz.title, total: room.quiz.questions.length, activityMode: room.quiz.activityMode, state: room.state });
    sendLobby(room);
    if (room.state === "question") {
      const q = room.quiz.questions[room.qIndex];
      const left = Math.max(0, (room.qEnd - (room.pausedAt || Date.now())) / 1000);
      socket.emit("question", questionPayload(room, Math.ceil(left)));
      if (!isUntimed(q)) socket.emit("questionClock", { remaining: Math.round(left * 1000), paused: Boolean(room.pausedAt) });
      socket.emit("answerCount", { answered: room.answers.size, players: room.players.size });
    } else if (room.state === "reveal") {
      socket.emit("question", questionPayload(room, 1));
      socket.emit("reveal", room.lastReveal);
    } else if (room.state === "ready") {
      const remaining = Math.max(0, room.readyEndsAt - Date.now());
      if (remaining) socket.emit("getready", { ...studentReady(room, remaining), text: room.quiz.questions[room.qIndex].text });
    } else if (room.state === "final") socket.emit("final", room.lastFinal);
  });
});

server.listen(PORT, process.env.HOST || undefined, () => {
  console.log(`\n  ${APP_NAME} is running`);
  console.log(`  Teacher:  http://localhost:${PORT}/teacher`);
  console.log(`  Students: ${publicUrl()}/play   (same Wi-Fi)`);
  console.log(`  Storage: ${store.kind === "postgres" ? "Postgres database" : "data/quizzes.json"}`);
  console.log(`  AI questions: ${aiAvailable() ? "on" : "off — add DASHSCOPE_API_KEY to .env"}\n`);
  if (process.env.RENDER && store.kind !== "postgres") {
    console.warn("  WARNING: DATABASE_URL is not set. Render's free disk is wiped on every restart, so quizzes and teacher accounts will be lost. Add a Neon database URL.\n");
  }
});
