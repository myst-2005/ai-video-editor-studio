// Sound engine for Spark — every effect and music loop is synthesised live with the Web Audio API.
// Sound.sfx.correct(), Sound.music("lobby" | "question" | "results" | null), Sound.toggleSfx(), Sound.toggleMusic()
window.Sound = (() => {
  let ctx = null, master, sfxBus, musicBus, noiseBuf;
  let sfxOn = localStorage.getItem("x-sfx") !== "off";
  let musicOn = localStorage.getItem("x-music") === "on";
  let calm = localStorage.getItem("spark-calm") === "on";
  let activated = false;
  document.documentElement.dataset.calm = String(calm);
  const calmButton = document.querySelector("#calmBtn");
  function renderCalm() {
    if (calmButton) calmButton.textContent = calm ? "Turn off calm mode" : "Turn on calm mode";
  }
  renderCalm();
  calmButton?.addEventListener("click", () => {
    calm = !calm;
    localStorage.setItem("spark-calm", calm ? "on" : "off");
    document.documentElement.dataset.calm = String(calm);
    if (master) master.gain.value = calm ? 0 : 0.55;
    if (calm) document.dispatchEvent(new Event("spark:calm"));
    renderCalm();
  });
  const listeners = new Set();

  function init() {
    if (ctx) return ctx;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -14; comp.ratio.value = 4;
    master = ctx.createGain(); master.gain.value = calm ? 0 : 0.55;
    sfxBus = ctx.createGain(); sfxBus.gain.value = sfxOn ? 1 : 0;
    musicBus = ctx.createGain(); musicBus.gain.value = musicOn ? 0.55 : 0;
    sfxBus.connect(master); musicBus.connect(master); master.connect(comp); comp.connect(ctx.destination);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const d = noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    return ctx;
  }
  // Browsers only allow audio after a tap/click.
  const unlock = () => {
    activated = true;
    init(); if (!ctx) return;
    const go = () => { if (pendingMusic !== undefined) { const m = pendingMusic; pendingMusic = undefined; music(m); } };
    ctx.state === "suspended" ? ctx.resume().then(go) : go();
  };
  ["pointerdown", "keydown", "touchstart"].forEach((e) => window.addEventListener(e, unlock, { passive: true }));

  const midi = (m) => 440 * Math.pow(2, (m - 69) / 12);

  function tone({ f, type = "sine", t = 0, dur = 0.18, vol = 0.25, attack = 0.005, slideTo, bus, filter }) {
    if (!ctx) return;
    const now = ctx.currentTime + t;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, now);
    if (slideTo) o.frequency.exponentialRampToValueAtTime(slideTo, now + dur);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.exponentialRampToValueAtTime(vol, now + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    let node = o;
    if (filter) { const fl = ctx.createBiquadFilter(); fl.type = "lowpass"; fl.frequency.value = filter; o.connect(fl); node = fl; }
    node.connect(g); g.connect(bus || sfxBus);
    o.start(now); o.stop(now + dur + 0.05);
  }
  function noise({ t = 0, dur = 0.3, vol = 0.2, type = "bandpass", from = 800, to = 4000, q = 1, bus }) {
    if (!ctx) return;
    const now = ctx.currentTime + t;
    const s = ctx.createBufferSource(); s.buffer = noiseBuf; s.loop = true;
    const fl = ctx.createBiquadFilter(); fl.type = type; fl.Q.value = q;
    fl.frequency.setValueAtTime(from, now); fl.frequency.exponentialRampToValueAtTime(to, now + dur);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, now); g.gain.exponentialRampToValueAtTime(vol, now + dur * 0.3); g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    s.connect(fl); fl.connect(g); g.connect(bus || sfxBus);
    s.start(now); s.stop(now + dur + 0.05);
  }
  const chord = (notes, opts) => notes.forEach((n, i) => tone({ f: midi(n), ...opts, t: (opts.t || 0) + (opts.strum || 0) * i }));

  const sfx = {
    click: () => tone({ f: 900, type: "triangle", dur: 0.05, vol: 0.12 }),
    join: () => { tone({ f: midi(79), type: "sine", dur: 0.12, vol: 0.22, slideTo: midi(86) }); tone({ f: midi(91), type: "triangle", t: 0.07, dur: 0.18, vol: 0.12 }); },
    tick: () => tone({ f: 1400, type: "square", dur: 0.03, vol: 0.05, filter: 3000 }),
    tickUrgent: () => { tone({ f: 1760, type: "square", dur: 0.05, vol: 0.09, filter: 4000 }); tone({ f: 880, type: "sine", dur: 0.12, vol: 0.12 }); },
    lock: () => { tone({ f: 220, type: "sine", dur: 0.18, vol: 0.35, slideTo: 110 }); noise({ dur: 0.08, vol: 0.12, from: 2000, to: 800 }); tone({ f: midi(84), type: "triangle", t: 0.04, dur: 0.15, vol: 0.12 }); },
    whoosh: () => noise({ dur: 0.6, vol: 0.28, from: 300, to: 5000, q: 0.8 }),
    readyBeep: (last) => tone({ f: last ? midi(84) : midi(72), type: "triangle", dur: last ? 0.5 : 0.22, vol: 0.28 }),
    go: () => { noise({ dur: 0.7, vol: 0.25, from: 400, to: 8000, q: 0.6 }); chord([72, 76, 79, 84], { type: "triangle", dur: 0.6, vol: 0.12, strum: 0.03 }); },
    timeUp: () => { tone({ f: midi(55), type: "sawtooth", dur: 0.7, vol: 0.18, filter: 1200, slideTo: midi(48) }); tone({ f: midi(43), type: "sine", dur: 0.8, vol: 0.3 }); },
    reveal: () => { noise({ dur: 0.35, vol: 0.2, from: 6000, to: 1500, q: 0.7 }); chord([67, 71, 74, 79], { type: "triangle", t: 0.15, dur: 0.5, vol: 0.12, strum: 0.05 }); },
    correct: () => { chord([72, 76, 79, 84], { type: "triangle", dur: 0.35, vol: 0.2, strum: 0.08 }); tone({ f: midi(88), type: "sine", t: 0.32, dur: 0.6, vol: 0.18 }); },
    wrong: () => { tone({ f: midi(52), type: "sawtooth", dur: 0.22, vol: 0.14, filter: 900 }); tone({ f: midi(47), type: "sawtooth", t: 0.2, dur: 0.4, vol: 0.14, filter: 700 }); },
    streak: () => [0, 0.06, 0.12, 0.18, 0.24].forEach((t, i) => tone({ f: midi(79 + i * 3), type: "sine", t, dur: 0.12, vol: 0.12 })),
    rank: () => chord([67, 74, 79], { type: "triangle", dur: 0.4, vol: 0.1, strum: 0.04 }),
    drumroll: (secs = 2.4) => { for (let t = 0; t < secs; t += 0.045) noise({ t, dur: 0.05, vol: 0.05 + 0.1 * (t / secs), type: "highpass", from: 1500, to: 1500 }); },
    podium: (place) => { const base = { 3: 64, 2: 67, 1: 72 }[place] || 72; chord([base, base + 4, base + 7, base + 12], { type: "triangle", dur: 0.8, vol: 0.14, strum: 0.06 }); },
    fanfare: () => {
      const seq = [[72, 0], [72, 0.15], [72, 0.3], [76, 0.45], [79, 0.75], [76, 0.95], [79, 1.1], [84, 1.3]];
      seq.forEach(([n, t]) => { tone({ f: midi(n), type: "sawtooth", t, dur: 0.3, vol: 0.09, filter: 2600 }); tone({ f: midi(n), type: "triangle", t, dur: 0.3, vol: 0.12 }); });
      chord([60, 64, 67, 72, 76], { type: "triangle", t: 1.3, dur: 1.6, vol: 0.09 });
      noise({ t: 1.3, dur: 1.2, vol: 0.1, type: "highpass", from: 6000, to: 9000 });
    },
    react: () => tone({ f: midi(88 + Math.floor(Math.random() * 6)), type: "sine", dur: 0.1, vol: 0.08 }),
  };
  // Guard every effect: no-op until audio is unlocked.
  for (const k of Object.keys(sfx)) { const fn = sfx[k]; sfx[k] = (...a) => { if (activated && !calm && ctx?.state === "running" && sfxOn) fn(...a); }; }

  // ---------------- Original synthesized music, no recordings or samples ----------------
  const SONGS = {
    lobby: { bpm: 86, chords: [[50, 57, 64], [47, 54, 62], [55, 62, 69], [52, 59, 66]], arp: [0, 2, 1, 0, 1, 2, 2, 1], swing: true },
    question: { bpm: 104, chords: [[47, 54, 61], [47, 54, 62], [50, 57, 64], [45, 52, 59]], arp: [0, 2, 1, 2, 0, 2, 1, 2], tense: true },
    results: { bpm: 94, chords: [[50, 57, 66], [55, 62, 67], [52, 59, 64], [45, 52, 61]], arp: [0, 1, 2, 3, 2, 1, 0, 2] },
  };
  let current = null, step = 0, nextTime = 0, timerId = null, songGain = null, pendingMusic;

  function scheduleStep(song, time) {
    const bar = Math.floor(step / 16) % song.chords.length, s = step % 16;
    const ch = song.chords[bar];
    const at = time - ctx.currentTime;
    // kick
    if (s % (song.tense ? 4 : 8) === 0) tone({ f: 120, slideTo: 45, type: "sine", t: at, dur: 0.25, vol: 0.32, bus: songGain });
    // hats
    if (song.tense ? true : s % 2 === 0) noise({ t: at, dur: 0.035, vol: s % 4 === 2 ? 0.06 : 0.03, type: "highpass", from: 8000, to: 8000, bus: songGain });
    // bass
    if (s % 4 === 0 || (song.tense && s % 2 === 0)) tone({ f: midi(ch[0] - 12), type: "triangle", t: at, dur: song.tense ? 0.14 : 0.3, vol: 0.2, bus: songGain });
    // arp pluck
    if (s % 2 === 0) {
      const idx = song.arp[(s / 2) % song.arp.length];
      const n = (ch[idx] ?? ch[0] + 12) + 12;
      tone({ f: midi(n), type: "triangle", t: at, dur: 0.22, vol: 0.075, filter: 2400, bus: songGain });
    }
    // pad on bar start
    if (s === 0) ch.forEach((n) => tone({ f: midi(n + 12), type: "sawtooth", t: at, dur: (60 / song.bpm) * 4, vol: 0.022, attack: 0.4, filter: 1100, bus: songGain }));
    // tension bell on the last beat
    if (song.tense && s === 12 && bar === 3) tone({ f: midi(ch[2] + 24), type: "sine", t: at, dur: 0.4, vol: 0.07, bus: songGain });
  }
  function tick() {
    const song = SONGS[current]; if (!song) return;
    const stepDur = 60 / song.bpm / 4;
    while (nextTime < ctx.currentTime + 0.12) {
      const swing = song.swing && step % 2 ? stepDur * 0.12 : 0;
      scheduleStep(song, nextTime + swing);
      nextTime += stepDur; step++;
    }
  }
  function music(name) {
    if (!ctx || ctx.state !== "running") { pendingMusic = name; return; }
    if (name === current) return;
    if (songGain) { const g = songGain; g.gain.setTargetAtTime(0, ctx.currentTime, 0.15); setTimeout(() => g.disconnect(), 1200); }
    clearInterval(timerId); current = name; songGain = null;
    if (!name) return;
    songGain = ctx.createGain(); songGain.gain.value = 0; songGain.connect(musicBus);
    songGain.gain.setTargetAtTime(1, ctx.currentTime, 0.4);
    step = 0; nextTime = ctx.currentTime + 0.08;
    timerId = setInterval(tick, 25);
  }

  function setSfx(on) { sfxOn = on; localStorage.setItem("x-sfx", on ? "on" : "off"); if (sfxBus) sfxBus.gain.value = on ? 1 : 0; listeners.forEach((f) => f()); }
  function setMusic(on) { musicOn = on; localStorage.setItem("x-music", on ? "on" : "off"); if (musicBus) musicBus.gain.setTargetAtTime(on ? 0.55 : 0, ctx.currentTime, 0.1); listeners.forEach((f) => f()); }

  return {
    sfx, music,
    get sfxOn() { return sfxOn; }, get musicOn() { return musicOn; },
    toggleSfx: () => setSfx(!sfxOn), toggleMusic: () => setMusic(!musicOn),
    onChange: (f) => listeners.add(f),
  };
})();
