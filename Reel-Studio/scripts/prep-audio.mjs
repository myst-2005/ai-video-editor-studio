// npm run prep -- <id> [--audio file.mp3] [--max-pause 0.6] [--keep-pauses]
//
// 1. Finds the voice file in reels/<id>/ (the ElevenLabs MP3, or --audio).
// 2. Trims leading silence, shortens long pauses, normalises loudness to -14 LUFS.
// 3. Detects the pauses and matches each caption line to the pause where it starts
//    (so scenes and captions change exactly when you say them).
// 4. Measures voice loudness per frame (drives the presenter ring).
// 5. Writes public/reels/<id>/voice.wav + data.json for Remotion.
import fs from 'node:fs';
import path from 'node:path';
import {FPS, PUBLIC_REELS, die, ffmpeg, idsFromArgs, loadScript, probeDuration, reelDir, sayText} from './lib.mjs';

const argv = process.argv.slice(2);
const opt = (name, def) => {
  const i = argv.indexOf(name);
  return i >= 0 ? argv[i + 1] : def;
};
const maxPause = parseFloat(opt('--max-pause', '0.6'));
const keepPauses = argv.includes('--keep-pauses');
const audioArg = opt('--audio');
const positional = argv.filter((a, i) => !a.startsWith('--') && !['--audio', '--max-pause'].includes(argv[i - 1]));

const findVoice = (id) => {
  if (audioArg) return path.resolve(audioArg);
  const dir = reelDir(id);
  const files = fs
    .readdirSync(dir)
    .filter((f) => /\.(mp3|wav|m4a|aac|ogg|flac)$/i.test(f))
    .map((f) => path.join(dir, f))
    .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
  if (!files.length) die(`No voice file in reels/${id}/. Download the ElevenLabs MP3 into that folder.`);
  if (files.length > 1) console.log(`  (several audio files, using the newest: ${path.basename(files[0])})`);
  return files[0];
};

const detectSilences = (file, noise = '-38dB', d = 0.16) => {
  const r = ffmpeg(['-i', file, '-af', `silencedetect=noise=${noise}:d=${d}`, '-f', 'null', '-']);
  const out = r.stderr;
  const starts = [...out.matchAll(/silence_start: ([\d.]+)/g)].map((m) => +m[1]);
  const ends = [...out.matchAll(/silence_end: ([\d.]+)/g)].map((m) => +m[1]);
  return starts.map((s, i) => ({start: s, end: ends[i] ?? Infinity}));
};

const envelopeOf = (file, frames) => {
  const rate = 6000;
  const r = ffmpeg(['-loglevel', 'error', '-i', file, '-ac', '1', '-ar', String(rate), '-f', 's16le', '-'], {capture: true});
  const buf = r.stdout;
  const n = buf.length / 2;
  const per = rate / FPS;
  const rms = [];
  for (let f = 0; f < frames; f++) {
    let sum = 0, c = 0;
    for (let i = Math.floor(f * per); i < Math.min(n, Math.floor((f + 1) * per)); i++) {
      const v = buf.readInt16LE(i * 2) / 32768;
      sum += v * v;
      c++;
    }
    rms.push(c ? Math.sqrt(sum / c) : 0);
  }
  const sorted = [...rms].sort((a, b) => a - b);
  const p95 = sorted[Math.floor(sorted.length * 0.95)] || 1;
  let prev = 0;
  return rms.map((v) => {
    const x = Math.min(1, v / p95);
    prev = x > prev ? x : prev * 0.82 + x * 0.18; // fast attack, slow release
    return Math.round(prev * 1000) / 1000;
  });
};

/**
 * Choose where each caption line starts. Expected positions come from the length of each line's
 * spoken text; real pauses near those positions win (longer pauses win more, and scene changes
 * prefer the longest pauses). If no pause fits, the expected position is used.
 */
const alignLines = (lines, silences, duration) => {
  const N = lines.length;
  const lead = silences.find((s) => s.start <= 0.02);
  const speechStart = lead ? Math.min(lead.end, duration) : 0;
  const tail = silences.find((s) => s.end === Infinity || s.end >= duration - 0.02);
  const speechEnd = tail ? tail.start : duration;
  if (N === 1) return [{t: 0, fake: false}];

  const weights = lines.map((l) => [...sayText(l)].length + 6);
  const total = weights.reduce((a, b) => a + b, 0);
  const span = speechEnd - speechStart;
  const expected = [];
  let acc = 0;
  for (let k = 1; k < N; k++) {
    acc += weights[k - 1];
    expected.push(speechStart + (acc / total) * span);
  }
  const scale = span / N;
  const cands = silences
    .filter((s) => s.start > speechStart + 0.2 && s.end < speechEnd - 0.1)
    .map((s) => ({mid: (s.start + s.end) / 2, t: s.end - 0.06, len: s.end - s.start, fake: false}));
  expected.forEach((e) => cands.push({mid: e, t: e, len: 0, fake: true}));
  cands.sort((a, b) => a.mid - b.mid);

  const isScene = (k) => lines[k].scene !== lines[k - 1].scene; // boundary before line k
  const cost = (k, c) => {
    const err = (c.mid - expected[k - 1]) / scale;
    const bonus = Math.min(c.len, 1) * (isScene(k) ? 2.2 : 1.2);
    return err * err - bonus + (c.fake ? 0.9 : 0);
  };
  // Each line should last roughly as long as its text needs: penalise lines far shorter/longer than expected.
  const expDur = weights.map((w) => (w / total) * span);
  const durPen = (line, d) => 2.5 * Math.log(Math.max(d, 0.05) / expDur[line]) ** 2;
  const MIN_GAP = 0.45;
  const P = cands.length;
  const dp = Array.from({length: N}, () => new Array(P).fill(Infinity));
  const from = Array.from({length: N}, () => new Array(P).fill(-1));
  for (let j = 0; j < P; j++) if (cands[j].mid - speechStart >= MIN_GAP) dp[1][j] = cost(1, cands[j]) + durPen(0, cands[j].mid - speechStart);
  for (let k = 2; k < N; k++)
    for (let j = 0; j < P; j++) {
      let best = Infinity, bi = -1;
      for (let i = 0; i < j; i++) {
        if (cands[j].mid - cands[i].mid < MIN_GAP) continue;
        const v = dp[k - 1][i] + durPen(k - 1, cands[j].mid - cands[i].mid);
        if (v < best) (best = v), (bi = i);
      }
      if (bi >= 0) (dp[k][j] = best + cost(k, cands[j])), (from[k][j] = bi);
    }
  let end = -1, best = Infinity;
  for (let j = 0; j < P; j++) {
    if (speechEnd - cands[j].mid < 0.3) continue;
    const v = dp[N - 1][j] + durPen(N - 1, speechEnd - cands[j].mid);
    if (v < best) (best = v), (end = j);
  }
  if (end < 0) die('Could not fit the caption lines into the audio. Is this the right voice file for this script?');
  const picked = [];
  for (let k = N - 1, j = end; k >= 1; j = from[k][j], k--) picked.unshift(cands[j]);
  const out = [0, ...picked.map((c) => c.t)].map((t, i) => ({t, fake: picked[i - 1]?.fake ?? false}));
  // A boundary with no real pause: place it between the neighbouring real boundaries,
  // split by the length of the two lines it separates (local speaking rate, not global).
  for (let k = 1; k < N; k++) {
    if (!out[k].fake) continue;
    let a = k - 1;
    let b = k + 1;
    while (b < N && out[b].fake) b++;
    const tA = a === 0 ? speechStart : out[a].t;
    const tB = b >= N ? speechEnd : out[b].t;
    const wsum = weights.slice(a, b).reduce((x, y) => x + y, 0);
    out[k].t = tA + ((tB - tA) * weights.slice(a, k).reduce((x, y) => x + y, 0)) / wsum;
    // later fakes in the same run use this one as their left anchor
  }
  return out;
};

/** Preview without a voice: silent audio, each line timed from its length (~13 chars/s). */
const estimate = (id, script) => {
  const outDir = path.join(PUBLIC_REELS, id);
  fs.mkdirSync(outDir, {recursive: true});
  const lines = script.scenes.flatMap((sc, si) => sc.lines.map((l, li) => ({...l, scene: si, line: li})));
  const durs = lines.map((l) => Math.max(1.8, [...sayText(l)].length / 13 + 0.35));
  let t = 0;
  const starts = durs.map((d) => ((t += d), t - d));
  const total = t;
  const durationInFrames = Math.ceil(total * FPS) + Math.round(FPS * 0.8);
  const fr = (x) => Math.round(x * FPS);
  const timedLines = lines.map((l, i) => ({scene: l.scene, line: l.line, start: fr(starts[i]), end: i === lines.length - 1 ? durationInFrames : fr(starts[i + 1])}));
  const scenes = script.scenes.map((_, si) => {
    const ls = timedLines.filter((l) => l.scene === si);
    return {start: ls[0].start, end: ls[ls.length - 1].end};
  });
  ffmpeg(['-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', String(durationInFrames / FPS), '-c:a', 'pcm_s16le', path.join(outDir, 'voice.wav')]);
  const envelope = Array.from({length: durationInFrames}, (_, f) => Math.round((0.35 + 0.35 * Math.abs(Math.sin(f / 3.1)) * Math.abs(Math.sin(f / 7.3))) * 1000) / 1000);
  fs.writeFileSync(path.join(outDir, 'data.json'), JSON.stringify({script, audio: `reels/${id}/voice.wav`, timing: {fps: FPS, durationInFrames, lines: timedLines, scenes}, envelope, estimated: true}));
  console.log(`  ESTIMATED timing (no voice yet): ${lines.length} lines, ${scenes.length} scenes, ${(durationInFrames / FPS).toFixed(1)} s`);
  const sceneLens = scenes.map((s) => (s.end - s.start) / FPS);
  console.log(`  scene length: min ${Math.min(...sceneLens).toFixed(1)} s, avg ${(sceneLens.reduce((a, b) => a + b, 0) / sceneLens.length).toFixed(1)} s, max ${Math.max(...sceneLens).toFixed(1)} s`);
};

for (const id of positional.length ? idsFromArgs(positional) : idsFromArgs(argv)) {
  console.log(`\n▶ prep ${id}`);
  const script = loadScript(id);
  if (argv.includes('--estimate')) {
    estimate(id, script);
    continue;
  }
  const src = findVoice(id);
  const outDir = path.join(PUBLIC_REELS, id);
  fs.mkdirSync(outDir, {recursive: true});
  const wav = path.join(outDir, 'voice.wav');

  const trim = `silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05`;
  const pauses = keepPauses ? '' : `,silenceremove=stop_periods=-1:stop_duration=${maxPause}:stop_threshold=-45dB:stop_silence=${Math.max(0.2, maxPause - 0.25)}`;
  ffmpeg(['-loglevel', 'error', '-i', src, '-af', `${trim}${pauses},loudnorm=I=-14:TP=-1.5:LRA=11`, '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', wav]);
  const duration = probeDuration(wav);
  console.log(`  voice: ${path.basename(src)} → ${duration.toFixed(2)} s, -14 LUFS`);

  const lines = script.scenes.flatMap((sc, si) => sc.lines.map((l, li) => ({...l, scene: si, line: li})));
  const silences = detectSilences(wav);
  const starts = alignLines(lines, silences, duration);

  const durationInFrames = Math.ceil(duration * FPS) + Math.round(FPS * 0.8);
  const fr = (t) => Math.max(0, Math.round(t * FPS));
  const timedLines = lines.map((l, i) => ({
    scene: l.scene,
    line: l.line,
    start: i === 0 ? 0 : fr(starts[i].t),
    end: i === lines.length - 1 ? durationInFrames : fr(starts[i + 1].t),
  }));
  const scenes = script.scenes.map((_, si) => {
    const ls = timedLines.filter((l) => l.scene === si);
    return {start: ls[0].start, end: ls[ls.length - 1].end};
  });

  const data = {
    script,
    audio: `reels/${id}/voice.wav`,
    timing: {fps: FPS, durationInFrames, lines: timedLines, scenes},
    envelope: envelopeOf(wav, durationInFrames),
  };
  fs.writeFileSync(path.join(outDir, 'data.json'), JSON.stringify(data));

  console.log(`  ${silences.length} pauses found, ${lines.length} caption lines, ${scenes.length} scenes, ${(durationInFrames / FPS).toFixed(1)} s`);
  timedLines.forEach((l, i) => {
    const flag = i > 0 && starts[i].fake ? '  ~ no clear pause, estimated' : '';
    const sceneMark = l.line === 0 ? `[${script.scenes[l.scene].label}]`.padEnd(16) : ''.padEnd(16);
    console.log(`  ${(l.start / FPS).toFixed(2).padStart(6)}s ${sceneMark} ${lines[i].text.replace(/\*/g, '').slice(0, 60)}${flag}`);
  });
  if (durationInFrames / FPS > 90) console.log('  ⚠ longer than 90 s. Reels work best at 45–70 s.');
}
console.log('\nNext: npm run check -- <id>   (renders a still per caption line with safe zones)\n');
