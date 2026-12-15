// Talks to the game server, wherever it lives (see config.js).
(() => {
  const base = (window.X_BACKEND || "").replace(/\/$/, "");
  const api = (p) => base + p;

  // Free hosting puts the server to sleep when nobody uses it. The first visit wakes it,
  // which can take up to a minute, so say so instead of showing a dead page.
  let note;
  const waking = (on) => {
    if (!note) {
      note = document.createElement("div");
      note.className = "conn wake";
      note.setAttribute("role", "status");
      note.textContent = "Waking up the game server… this can take up to a minute.";
      document.body.appendChild(note);
    }
    note.classList.toggle("show", on);
  };

  function socket(options = {}) {
    const client = io(base || undefined, { ...options, autoConnect: false });
    window.addEventListener("offline", () => client.disconnect());
    window.addEventListener("online", () => client.connect());
    if (navigator.onLine) client.connect();
    return client;
  }

  async function getInfo() {
    const slow = setTimeout(() => waking(true), 2500);
    const until = Date.now() + 120000;
    try {
      for (;;) {
        try {
          const r = await fetch(api("/api/info"), { cache: "no-store" });
          if (r.ok) { const info = await r.json(); waking(false); return info; }
        } catch { /* server still starting */ }
        if (Date.now() > until) {
          waking(true);
          note.textContent = "The game server isn't answering. Refresh in a minute.";
          return new Promise(() => {}); // stay on this message
        }
        waking(true);
        await new Promise((res) => setTimeout(res, 3000));
      }
    } finally { clearTimeout(slow); }
  }

  window.X = {
    api,
    info: getInfo(),
    socket,
  };
})();
