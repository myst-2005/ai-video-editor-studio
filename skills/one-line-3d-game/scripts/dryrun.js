#!/usr/bin/env node
/* Headless dry run: loads three.js + the engine + game.js in Node with a stubbed DOM, runs build(),
   then simulates 600 frames with a bot that walks, turns, jumps and presses action/fire.
   Catches the errors that break one-shot games: typos, undefined calls, bad update logic. Prints one JSON line. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const assets = path.join(__dirname, '..', 'assets');
const hole = new Proxy(function () { }, { get(t, k) { if (k === Symbol.toPrimitive) return () => 0; if (k === 'then') return undefined; if (k === 'length') return 0; if (k === Symbol.iterator) return function* () { }; return hole; }, set() { return true; }, apply() { return hole; }, construct() { return hole; } });
const out = { frames: 0, errors: [], warnings: [], stats: {}, travelled: 0 };
try {
  global.window = global; global.self = global;
  global.__G3_HEADLESS__ = true;
  global.document = { createElement: () => hole, getElementById: () => hole, addEventListener() { }, body: hole, head: hole, readyState: 'complete' };
  global.location = { hash: '', reload() { } };
  global.addEventListener = () => { }; global.innerWidth = 1280; global.innerHeight = 720; global.devicePixelRatio = 1;
  global.requestAnimationFrame = () => 0; global.matchMedia = () => ({ matches: false });
  global.THREE = require(path.join(assets, 'three.min.js'));
  vm.runInThisContext(fs.readFileSync(path.join(assets, 'engine.js'), 'utf8'), { filename: 'engine.js' });
  vm.runInThisContext(fs.readFileSync(process.argv[2], 'utf8'), { filename: path.basename(process.argv[2]) });
  const g = global.__g3; g.boot();
  if (g.ready) {
    const P = global.__g3player = null;
    let start = null, far = 0;
    for (let i = 0; i < 600 && g.errors.length === 0; i++) { g.step(1 / 60); const p = g.pos && g.pos(); if (p) { if (!start) start = p; far = Math.max(far, Math.hypot(p[0] - start[0], p[2] - start[2])); } }
    out.travelled = far;
  }
  out.frames = g.frames; out.errors = g.errors.map(e => String(e).split('\n').slice(0, 4).join('\n')); out.warnings = g.warnings; out.stats = g.stats;
} catch (e) { out.errors.push(String(e && e.stack || e).split('\n').slice(0, 5).join('\n')); }
console.log(JSON.stringify(out));
