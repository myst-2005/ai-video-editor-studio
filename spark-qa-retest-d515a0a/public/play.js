const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const KEYS = ["A", "B", "C", "D"];
const buzz = (p) => { if (document.documentElement.dataset.calm !== "true" && matchMedia("(pointer: coarse)").matches && navigator.userActivation?.hasBeenActive && navigator.vibrate) navigator.vibrate(p); };
const { sfx } = Sound;
const screens = ["Join", "Wait", "Ready", "Question", "Locked", "Result", "Cloud", "Final", "CloudDone"];
function show(name) {
  screens.forEach((s) => $("#s" + s).classList.toggle("hidden", s !== name));
  $("#emojis").classList.toggle("hidden", ["Join", "Question", "Ready"].includes(name));
  document.body.classList.remove("flash-good", "flash-bad");
  $("#space").classList.toggle("low", name === "Question");
}
function countUp(el, to, ms = 900) {
  if (document.documentElement.dataset.calm === "true" || matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = to; return; }
  const from = Number(el.dataset.v || 0), t0 = performance.now(); el.dataset.v = to;
  const step = (t) => { const k = document.documentElement.dataset.calm === "true" ? 1 : Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - k, 3); el.textContent = Math.round(from + (to - from) * e); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}
const paintSound = () => { $("#sfxBtn").textContent = Sound.sfxOn ? "Turn off sound effects" : "Turn on sound effects"; };
$("#sfxBtn").onclick = () => Sound.toggleSfx();
Sound.onChange(paintSound); paintSound();

const params = new URLSearchParams(location.search);
$("#pin").value = params.get("pin") || "";
$("#name").value = localStorage.getItem("name") || "";
(params.get("pin") ? $("#name") : $("#pin")).focus();

const socket = X.socket();
let session = JSON.parse(localStorage.getItem("spark-player") || sessionStorage.getItem("session") || "null");

function clearPlayerSession() {
  localStorage.removeItem("spark-player");
  sessionStorage.removeItem("session");
  session = null;
}

function join(pin, name, token) {
  socket.emit("player:join", { pin, name, token }, (res) => {
    if (res.error) {
      if (token) { clearPlayerSession(); show("Join"); }
      sfx.wrong();
      return ($("#joinErr").textContent = res.error);
    }
    session = { pin, token: res.token };
    localStorage.setItem("spark-player", JSON.stringify(session));
    sessionStorage.removeItem("session");
    $("#waitTitle").textContent = `You're in, ${res.name}!`;
    $("#waitMsg").textContent = res.state === "lobby" ? "You can go back to Meet. Spark keeps your place." : "You’re in. The next question starts soon.";
    $("#meScore").textContent = res.name; $("#meScore").classList.remove("hidden");
    if (res.state === "lobby" || !token) { show("Wait"); if (!token) sfx.join(); }
  });
}
$("#sJoin").onsubmit = (e) => {
  e.preventDefault();
  $("#joinErr").textContent = "";
  localStorage.setItem("name", $("#name").value.trim());
  join($("#pin").value.trim(), $("#name").value.trim(), null);
};
socket.on("connect", () => { if (session && (!params.get("pin") || params.get("pin") === session.pin)) join(session.pin, "", session.token); });

let readyTimers = [];
socket.on("getready", (g) => {
  readyTimers.forEach(clearTimeout); readyTimers = [];
  $("#readyNum").textContent = `${g.activityMode === "cloud" ? "Prompt" : "Question"} ${g.index + 1} of ${g.total}`;
  show("Ready");
  const secs = Math.ceil(g.ms / 1000);
  for (let i = 0; i < secs; i++) readyTimers.push(setTimeout(() => {
    const el = $("#readyCount"); el.textContent = secs - i; el.classList.remove("tick"); el.offsetWidth; el.classList.add("tick");
    sfx.readyBeep(false); buzz(15);
  }, i === 0 ? 0 : g.ms - (secs - i) * 1000));
});

socket.on("disconnect", () => $("#conn").classList.add("show"));
socket.on("connect", () => $("#conn").classList.remove("show"));

const miniTile = (i, text, extra = "") => `<div class="ans mini c${i} ${extra}"><span class="key">${KEYS[i]}</span><span class="label">${esc(text)}</span></div>`;
let tick = null, curQ = null, myPick = null;
// Laptop users can answer with A–D or 1–4.
document.addEventListener("keydown", (e) => {
  if ($("#sQuestion").classList.contains("hidden") || e.target.closest?.("input, textarea")) return;
  const i = "abcd".indexOf(e.key.toLowerCase()) >= 0 ? "abcd".indexOf(e.key.toLowerCase()) : "1234".indexOf(e.key);
  const b = $(`#answers [data-i="${i}"]`);
  if (i >= 0 && b && !b.disabled) b.click();
});
let questionEnd = 0;
let pausedRemaining = null;
socket.on("questionClock", ({ remaining, paused }) => {
  questionEnd = Date.now() + remaining;
  pausedRemaining = paused ? remaining : null;
});
socket.on("question", (q) => {
  curQ = q; myPick = null;
  $("#answerStatus").textContent = "";
  readyTimers.forEach(clearTimeout);
  sfx.readyBeep(true);
  $("#qNum").textContent = `${q.activityMode === "cloud" ? "Prompt" : "Question"} ${q.index + 1} of ${q.total}`;
  $("#qText").textContent = q.text;
  const isCloud = q.mode === "cloud";
  const untimed = isCloud || q.mode === "race";
  $("#qTimerBadge").classList.toggle("hidden", untimed);
  $("#qProgress").classList.toggle("hidden", untimed);
  $("#cloudForm").classList.toggle("hidden", !isCloud);
  $("#cloudForm").reset();
  $("#cloudForm button").disabled = false;
  $("#answerStatus").textContent = q.mode === "race"
    ? "First correct answer wins. Try again if you miss."
    : isCloud ? "" : "Choose an answer to submit it.";
  $("#answers").innerHTML = q.options.map((o, i) => `<button class="ans c${i}" data-i="${i}" aria-label="Submit answer ${KEYS[i]}: ${esc(o)}"><span class="key">${KEYS[i]}</span><span class="label">${esc(o)}</span></button>`).join("");
  $("#answers").querySelectorAll("button").forEach((b) => (b.onclick = () => {
    $("#answers").querySelectorAll("button").forEach((x) => { x.disabled = true; x.classList.toggle("dim", x !== b); });
    b.classList.add("chosen"); b.setAttribute("aria-pressed", "true"); myPick = Number(b.dataset.i);
    $("#lockedPick").innerHTML = miniTile(myPick, q.options[myPick], "chosen");
    sfx.lock(); buzz(30);
    $("#answerStatus").textContent = "Sending your answer…";
    socket.timeout(5000).emit("player:answer", Number(b.dataset.i), (error, r) => {
      if (curQ !== q || $("#sQuestion").classList.contains("hidden")) return;
      if (!error && r?.ok) return show("Locked");
      if (r?.error === "incorrect") {
        myPick = null;
        $("#answers").querySelectorAll("button").forEach((answer) => {
          answer.disabled = false;
          answer.classList.remove("dim", "chosen");
          answer.removeAttribute("aria-pressed");
        });
        $("#answerStatus").textContent = "Not quite. Pick another answer.";
        b.focus();
        return;
      }
      $("#answerStatus").textContent = error ? "Could not confirm your answer. Reconnecting may restore it." : "This question has closed.";
    });
  }));
  show("Question");
  $("#studentAnnouncement").textContent = q.text;
  clearInterval(tick);
  if (untimed) return;
  questionEnd = Date.now() + q.time * 1000;
  pausedRemaining = null;
  let last = null;
  const announced = new Set();
  const draw = () => {
    const ms = pausedRemaining ?? questionEnd - Date.now(), left = Math.max(0, Math.ceil(ms / 1000));
    $("#qTime").textContent = left;
    if ((left === 10 || left === 5) && !announced.has(left) && !$("#sQuestion").classList.contains("hidden")) {
      announced.add(left);
      $("#studentAnnouncement").textContent = `${left} seconds left`;
    }
    $("#qBar").style.width = Math.max(0, (100 * ms) / (q.time * 1000)) + "%";
    if (left !== last) { last = left; if (left > 0 && left <= 3 && !$("#sQuestion").classList.contains("hidden")) sfx.tick(); }

  };
  draw(); tick = setInterval(draw, 100);
});

$("#cloudForm").onsubmit = (event) => {
  event.preventDefault();
  const q = curQ;
  const button = $("#cloudForm button");
  button.disabled = true;
  $("#answerStatus").textContent = "Sending your word…";
  socket.timeout(5000).emit("player:answer", $("#cloudWord").value, (error, result) => {
    if (q !== curQ || $("#sQuestion").classList.contains("hidden")) return;
    if (!error && result?.ok) {
      $("#lockedPick").textContent = "Added to the word cloud.";
      return show("Locked");
    }
    button.disabled = false;
    $("#answerStatus").textContent = result?.error === "bad"
      ? "Enter a word or short phrase up to 40 characters."
      : "Couldn’t send your word. Check if the activity is still open.";
  });
};

socket.on("answerLocked", ({ mode } = {}) => {
  $("#lockedPick").textContent = mode === "cloud" ? "Added to the word cloud." : "";
  show("Locked");
});

socket.on("result", (r) => {
  clearInterval(tick);
  if (r.cloud) {
    $("#studentCloud").innerHTML = SparkCloud.render(r.cloud);
    show("Cloud");
    $("#studentCloudTitle").focus();
    return;
  }
  show("Result");
  if (r.correct || r.answered) document.body.classList.add(r.correct ? "flash-good" : "flash-bad");
  $("#rBadge").textContent = r.correct ? "✓" : r.answered ? "×" : "—";
  $("#rHead").textContent = r.correct ? (r.mode === "race" ? "First correct answer!" : "Correct!") : r.answered ? "Not quite" : r.mode === "race" ? "Round closed" : "Time’s up. No answer this time.";
  $("#rPoints").textContent = r.correct ? `+${r.points} points` : "+0 points";
  $("#rStreak").textContent = r.streak >= 2 ? `${r.streak} in a row` : "";
  $("#rPick").innerHTML = myPick !== null && curQ ? `<div class="lbl" style="text-align:left">You picked</div>${miniTile(myPick, curQ.options[myPick], r.correct ? "right" : "")}` : "";
  $("#rCorrect").textContent = [r.correct ? "" : `Correct answer: ${r.correctText}.`, r.explanation].filter(Boolean).join(" ");
  $("#rRank").textContent = `Rank ${r.rank} of ${r.players} · ${r.correctCount} of ${r.questionsSeen} correct so far`;
  countUp($("#rScore"), r.score);
  $("#meScore").textContent = `${r.score} pts`;
  if (r.correct) {
    sfx.correct(); if (r.streak >= 2) setTimeout(() => sfx.streak(), 450);
    Confetti.burst({ x: innerWidth / 2, y: innerHeight * 0.25, count: r.streak >= 3 ? 140 : 70, power: 11 });
  } else sfx.wrong();
  if (r.correct) buzz(30);
});

socket.on("final", (f) => {
  clearPlayerSession();
  if (f.activityMode === "cloud") {
    show("CloudDone");
    $("#studentCloudDoneTitle").focus();
    return;
  }
  show("Final");
  $("#fBadge").textContent = `#${f.rank}`;
  $("#fRank").textContent = f.rank <= 3 ? `You finished #${f.rank}!` : `You finished #${f.rank} of ${f.players}`;
  $("#fScore").textContent = `${f.score} points — great playing!`;
  $("#fPodium").innerHTML = f.podium.map((p) => `<div class="line" style="font-size:17px"><span class="rk">${p.rank}</span><span class="nm">${esc(p.name)}</span><span>${p.score}</span></div>`).join("");
  if (f.rank <= 3) { sfx.fanfare(); setTimeout(() => Confetti.rain(3000), 1200); } else sfx.podium(1);
});

socket.on("lobbyCount", (n) => { if (!$("#sWait").classList.contains("hidden")) $("#waitMsg").textContent = `${n} player${n === 1 ? "" : "s"} in the room. You can go back to Meet. Spark keeps your place.`; });
socket.on("kicked", () => { clearPlayerSession(); show("Join"); $("#joinErr").textContent = "The teacher removed you from this game."; });
socket.on("ended", () => { clearPlayerSession(); show("Wait"); $("#waitTitle").textContent = "Game over"; $("#waitMsg").textContent = "The teacher has closed this game. Thanks for playing!"; });

const reactionNames = {
  "👏": "Applause", "🔥": "Fire reaction", "😂": "Laughter",
  "😮": "Surprise", "🤯": "Mind-blown reaction", "💯": "100 reaction",
};
const reactionFeedback = $("#reactionFeedback");
let reactionPending = false;
let reactionCooldownUntil = 0;
document.querySelectorAll("#emojis button").forEach((button) => {
  button.onclick = () => {
    if (reactionPending || Date.now() < reactionCooldownUntil) return;
    if (!socket.connected) {
      reactionFeedback.textContent = "Reconnect to send a reaction.";
      return;
    }

    const emoji = button.dataset.reaction;
    reactionPending = true;
    reactionFeedback.textContent = `${emoji} Sending ${reactionNames[emoji].toLowerCase()}…`;
    socket.timeout(3000).emit("player:react", emoji, (error, response) => {
      reactionPending = false;
      if (error || !response?.ok) {
        reactionFeedback.textContent = response?.reason === "cooldown"
          ? "Wait a moment before sending another reaction."
          : error ? "Couldn’t confirm your reaction." : "Couldn’t send your reaction.";
        return;
      }

      reactionCooldownUntil = Date.now() + 800;
      reactionFeedback.textContent = `${emoji} ${reactionNames[emoji]} sent!`;
      if (document.documentElement.dataset.calm !== "true" &&
          !matchMedia("(prefers-reduced-motion: reduce)").matches) {
        reactionFeedback.animate([{ scale: 0.94 }, { scale: 1.08 }, { scale: 1 }], { duration: 280 });
      }
      sfx.react();
    });
  };
});
