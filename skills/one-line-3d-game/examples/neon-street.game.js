/* Request: "Build an interactive 3D cyberpunk Tokyo street."
   Brief: a rain-soaked night street in a near-future Tokyo. Walk it in first person, find five data
   shards hidden along the block, then reach the Koi Tower at the far end. A patrol drone wakes up
   after the first shard and follows you. Mood: neon-night, rain, synth music. */
Game({
  title: 'Neon Koi',
  subtitle: 'Tokyo · 23:41 · rain',
  mood: 'neon-night',
  player: { mode: 'walk', view: 'first', start: [0, 0, 6], yaw: 0 },
  audio: { ambience: ['rain', ['city', 0.7]], music: 'synthwave' },
  controls: [['E', 'Use']],
  intro: [
    { pos: [0, 62, -140], look: [0, 44, -215] },
    { pos: [7, 24, -96], look: [0, 12, -150], dur: 3.6 },
    { pos: [-3.5, 5.5, -34], look: [0, 4, -72], dur: 3.4 },
    { pos: [0, 2.3, 3.5], look: [0, 1.7, -10], dur: 3 }
  ],

  build: function (E) {
    var S = E.state, T = E.THREE;
    var NEON = ['#ff2a6d', '#05d9e8', '#f9f002', '#ff6b1a', '#b967ff', '#01ff89'];
    var WORDS = ['ラーメン', '居酒屋', 'カラオケ', '寿司', 'ホテル', '喫茶', '焼肉', 'バー', 'ゲーム', '薬', '酒', '電気', '東京', '24時間', 'ネオン', '本'];

    // ground: wet asphalt (reflective) + raised pavements you can step onto
    E.ground({ size: 700, color: '#1b1c22', rough: 0.55, wet: 0.95, puddles: 0.55 });
    var pave = E.mat({ color: '#2b2d36', rough: 0.6 });
    [[-8, 0, 14, -101], [8, 0, 14, -101], [-8, 0, -119, -206], [8, 0, -119, -206]].forEach(function (p) {
      E.box(4, 0.16, Math.abs(p[3] - p[2]), pave, p[0], 0, (p[2] + p[3]) / 2, { solid: true });
    });
    // lane markings and the crossing
    var paint = E.mat({ color: '#b9bcc8', rough: 0.5 });
    var marks = E.group();
    for (var z = 8; z > -200; z -= 9) if (z > -100 || z < -120) E.box(0.18, 0.012, 3.6, paint, 0, 0, z, { parent: marks });
    for (var i = -5; i <= 5; i++) { E.box(0.7, 0.012, 4.5, paint, i * 1.1, 0, -103.5, { parent: marks }); E.box(0.7, 0.012, 4.5, paint, i * 1.1, 0, -116.5, { parent: marks }); }
    E.bake(marks);

    // buildings on both sides, with shop fronts and signs
    var realLights = 0, frame = E.mat({ color: '#0d0e12', rough: 0.4, metal: 0.5 }), frames = E.group();
    [-1, 1].forEach(function (side) {
      var z = 16;
      while (z > -204) {
        var len = E.rand(11, 20);
        if (z - len < -101 && z > -119) { z = -119; continue; }           // leave the cross street open
        if (z > -101 && z - len < -101) len = z + 101;
        var zc = z - len / 2, h = E.rand(18, 64), c = E.pick(NEON);
        E.building({ x: side * 17, z: zc, w: 14, d: len - 0.6, h: h, lit: E.rand(0.25, 0.6), color: E.pick(['#30323c', '#252833', '#3a3440', '#1f2630']), winColors: E.pick([['#ffd9a0', '#ffe9c4'], ['#9fd8ff', '#ffe9c4'], ['#ff8fb0', '#ffd9a0', '#9fd8ff']]) });
        // glowing shop front + awning
        E.box(0.12, 2.3, len - 3, E.glowMat(c, 0.5), side * 9.96, 0.45, zc);
        for (var q = zc - len / 2 + 1.5; q <= zc + len / 2 - 1.4; q += 2.4) E.box(0.2, 2.7, 0.14, frame, side * 9.9, 0.16, q, { parent: frames });
        E.box(1.6, 0.12, len - 1.5, E.mat({ color: '#15161c', rough: 0.4 }), side * 9.2, 3.05, zc);
        E.sign(E.pick(WORDS), { x: side * 9.9, y: 3.75, z: zc, ry: -side * Math.PI / 2, h: 0.95, color: c });
        // blade signs hanging over the pavement
        var n = 1 + Math.floor(E.rand(2.4));
        for (var k = 0; k < n; k++) {
          var sc = E.pick(NEON), sy = E.rand(6, Math.min(h - 6, 22)), sz = zc + E.rand(-len / 2 + 2, len / 2 - 2);
          E.sign(E.pick(WORDS), { x: side * 8.9, y: sy, z: sz, vertical: true, h: E.rand(3.5, 7), color: sc, double: true, glow: 2.6 });
          E.halo(side * 8.9, sy, sz, sc, 9, 0.22);
        }
        if (realLights < 8 && E.rand() < 0.45) { realLights++; E.light(c, 2.6, side * 7.5, 3.2, zc, 24); }
        z -= len;
      }
    });

    E.bake(frames);

    // street furniture
    for (z = 4; z > -200; z -= 26) { if (z < -96 && z > -124) continue; E.prefab.lamp(-6.4, z, { ry: -Math.PI / 2, color: '#bfe4ff', h: 6.5 }); E.prefab.lamp(6.4, z - 13, { ry: Math.PI / 2, color: '#ffc9a0', h: 6.5 }); }
    var lanterns = [];
    for (z = -18; z > -62; z -= 2.6) { lanterns.push({ x: -6.25, y: 3.3 + Math.sin(z) * 0.08, z: z }, { x: 6.25, y: 3.3 + Math.cos(z) * 0.08, z: z }); }
    E.instances(new T.SphereGeometry(0.27, 10, 8), E.glowMat('#ff3b2f', 2.4), lanterns);
    [[-9.3, -10], [9.3, -38], [-9.3, -84], [9.3, -132], [-9.3, -168]].forEach(function (p, i) {
      E.box(0.8, 1.9, 1.15, E.mat({ color: '#d8dde6', rough: 0.4, metal: 0.3 }), p[0], 0.16, p[1], { solid: true });
      E.box(0.06, 1.3, 0.95, E.glowMat(NEON[i % NEON.length], 2.2), p[0] - Math.sign(p[0]) * 0.42, 0.6, p[1]);
    });
    [[-4.6, -24, 0], [4.6, -52, Math.PI], [-4.6, -140, 0], [4.6, -176, Math.PI], [4.6, -8, Math.PI]].forEach(function (p, i) {
      E.prefab.car(p[0], p[1], { ry: p[2], color: ['#1c1f26', '#b3202a', '#d9dde3', '#20406e', '#101114'][i], solid: true });
    });
    [[-7, -47], [-7.9, -47.6], [-7.4, -46.4]].forEach(function (p) { E.prefab.crate(p[0], p[1], { y: 0.16 }); });
    E.prefab.crate(-7.4, -47, { y: 1.16, s: 0.9 });

    // elevated railway with a passing train
    var steel = E.mat({ color: '#23262e', rough: 0.5, metal: 0.6 });
    [-7.2, 7.2, -30, 30].forEach(function (x) { E.box(1.4, 8, 1.4, steel, x, 0, -66, { solid: true }); E.box(1.4, 8, 1.4, steel, x, 0, -74, { solid: true }); });
    E.box(110, 1.3, 10, steel, 0, 8, -70); E.box(110, 1.1, 0.3, steel, 0, 9.3, -65.2); E.box(110, 1.1, 0.3, steel, 0, 9.3, -74.8);
    E.sign('新宿 Shinjuku', { x: 0, y: 7.3, z: -64.9, h: 1.1, color: '#05d9e8' });
    S.train = E.group(-160, 9.3, -70);
    for (i = 0; i < 5; i++) { E.box(15, 3, 3, E.mat({ color: '#c9ced6', rough: 0.35, metal: 0.6 }), i * 15.6, 0, 0, { parent: S.train }); E.box(13.5, 0.95, 3.06, E.glowMat('#ffe6b0', 2.2), i * 15.6, 1.35, 0, { parent: S.train }); }

    // the cross street: barriers at both ends, traffic passing through
    [-38, 38].forEach(function (x) { E.box(0.6, 1.1, 18, E.mat({ color: '#30323a', rough: 0.6 }), x, 0, -110, { solid: true }); E.box(0.1, 0.25, 17, E.glowMat('#ff6b1a', 2.5), x - Math.sign(x) * 0.36, 0.7, -110); });
    [-1, 1].forEach(function (s) { E.building({ x: s * 30, z: -127, w: 26, d: 14, h: 30, lit: 0.5 }); E.building({ x: s * 30, z: -93, w: 26, d: 14, h: 40, lit: 0.45 }); });
    S.traffic = [];
    for (i = 0; i < 4; i++) { var car = E.prefab.car(-60 + i * 34, -110 + (i % 2 ? 2.6 : -2.6), { ry: i % 2 ? Math.PI / 2 : -Math.PI / 2, color: E.pick(['#e8e8ea', '#16181d', '#b3202a', '#e0a020']) }); car.userData.dir = i % 2 ? -1 : 1; S.traffic.push(car); }
    E.setBounds(-36, 36, -203, 12);
    E.box(40, 5, 1, E.mat({ color: '#1c1e25', rough: 0.6 }), 0, 0, 15.5, { solid: true });
    E.sign('工事中 ROAD CLOSED', { x: 0, y: 2.6, z: 14.9, ry: Math.PI, h: 1.2, color: '#ff6b1a' });

    // people with umbrellas
    S.people = [];
    for (i = 0; i < 16; i++) { var px = (i % 2 ? 1 : -1) * E.rand(6.8, 9.1), p = E.prefab.person(px, E.rand(-195, 8), { y: 0.16, color: E.pick(['#2b2f3a', '#4a3040', '#22343c', '#3a3a3a']), umbrella: E.pick([true, '#c8ddf0', '#b3202a', true]) }); p.userData.v = (i % 3 ? -1 : 1) * E.rand(0.9, 1.5); p.rotation.y = p.userData.v < 0 ? 0 : Math.PI; S.people.push(p); }

    // the Koi Tower
    E.cyl(13, 15, 96, E.mat({ color: '#121726', rough: 0.3, metal: 0.7 }), 0, 0, -222, { solid: true, seg: 28 });
    for (i = 0; i < 9; i++) E.cyl(13.4 + (i === 8 ? 1.5 : 0), 13.4, 0.5, E.glowMat(i % 2 ? '#05d9e8' : '#ff2a6d', 2.4), 0, 14 + i * 10, -222, { seg: 28 });
    var koi = E.canvasTex(512, 720, function (g, w, h) {
      var gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a1e6e'); gr.addColorStop(1, '#03103a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      for (var r = 0; r < 40; r++) { g.strokeStyle = 'rgba(90,190,255,' + (0.06 + 0.1 * Math.random()) + ')'; g.lineWidth = 2; g.beginPath(); g.ellipse(Math.random() * w, Math.random() * h, 30 + Math.random() * 90, 10 + Math.random() * 24, 0, 0, 6.3); g.stroke(); }
      function fish(x, y, s, rot, c1, c2) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.fillStyle = c1; g.beginPath(); g.moveTo(0, -110); g.bezierCurveTo(60, -80, 55, 60, 0, 120); g.bezierCurveTo(-55, 60, -60, -80, 0, -110); g.fill();
        g.beginPath(); g.moveTo(0, 110); g.bezierCurveTo(50, 150, 60, 200, 20, 215); g.bezierCurveTo(8, 180, -8, 180, -20, 215); g.bezierCurveTo(-60, 200, -50, 150, 0, 110); g.fill();
        g.fillStyle = c2; g.beginPath(); g.ellipse(8, -40, 26, 34, 0.3, 0, 6.3); g.fill(); g.beginPath(); g.ellipse(-12, 40, 22, 30, -0.2, 0, 6.3); g.fill(); g.fillStyle = '#111'; g.beginPath(); g.arc(-20, -84, 5, 0, 6.3); g.arc(20, -84, 5, 0, 6.3); g.fill(); g.restore(); }
      fish(190, 300, 1.25, 0.5, '#ff5a1f', '#fff2e6'); fish(350, 470, 0.95, -2.5, '#fff2e6', '#ff3b2f');
      g.fillStyle = '#fff'; g.font = '800 96px sans-serif'; g.textAlign = 'center'; g.fillText('鯉', 256, 110); g.font = '700 30px sans-serif'; g.fillText('KOI TOWER', 256, 690);
    });
    S.screen = E.plane(19, 26.7, new T.MeshBasicMaterial({ map: koi, color: new T.Color(2, 2, 2) }), 0, 30, -205.8);
    E.halo(0, 30, -203, '#3a7bff', 60, 0.3);
    E.light('#3a7bff', 3, 0, 8, -200, 40);
    E.box(5, 4.2, 0.4, E.glowMat('#05d9e8', 1.6), 0, 0, -206.9);
    E.sign('入口 ENTER', { x: 0, y: 5, z: -206.6, h: 0.9, color: '#05d9e8' });

    E.weather('rain');
    E.poi(0, 30, -205, 55); E.poi(0, 6, -70, 26); E.poi(0, 2, -110, 20); E.poi(0, 3, -30, 14);

    // gameplay: five shards, then the tower
    S.got = 0; S.total = 5; S.t0 = 0;
    [[8.4, 1.2, -14], [-7.4, 3.0, -47], [0, 1.1, -70], [-26, 1.1, -113], [7.6, 1.2, -160]].forEach(function (p) {
      E.pickup({ x: p[0], y: p[1], z: p[2], color: '#05d9e8', mesh: E.box(0.32, 0.5, 0.08, E.glowMat('#05d9e8', 3.2), 0, 0, 0), onCollect: function () {
        S.got++; E.hud.stat('shards', 'Data shards', S.got + ' / ' + S.total, S.got / S.total);
        if (S.got === 1) wakeDrone();
        if (S.got === S.total) { E.hud.objective('Reach the Koi Tower'); E.hud.toast('All shards found — the tower door is open'); E.audio.sfx('power'); S.open = true; }
        else E.hud.toast('Shard ' + S.got + ' of ' + S.total);
      } });
    });
    E.zone({ x: 0, y: 0, z: -203.5, radius: 3.6, prompt: 'Enter the Koi Tower', onAction: function () {
      if (!S.open) { E.hud.toast('Locked. Find all ' + S.total + ' data shards first'); E.audio.sfx('ui'); return; }
      E.win('Uplink complete', 'Koi Tower reached in ' + Math.round(E.time - S.t0) + ' s');
    } });

    S.drone = E.group(0, -50, 0);
    E.sphere(0.34, E.glowMat('#ff2a2a', 3), 0, 0, 0, { parent: S.drone, seg: 12 }); E.box(1.2, 0.06, 0.16, E.mat({ color: '#111', metal: 0.8, rough: 0.3 }), 0, 0.2, 0, { parent: S.drone }); E.halo(0, 0, 0, '#ff2a2a', 4, 0.6, S.drone);
    function wakeDrone() { S.hunt = true; S.drone.position.set(E.player.pos.x, 5, E.player.pos.z + 40); E.audio.sfx('alarm'); E.hud.toast('Patrol drone alerted — keep moving', 3.5); E.audio.intensity = 1.5; }
  },

  start: function (E) {
    var S = E.state; S.t0 = E.time;
    E.hud.objective('Find the data shards hidden along the street');
    E.hud.stat('shards', 'Data shards', '0 / ' + S.total, 0);
    E.every(1.1, function () { if (S.hunt) { var d = E.dist(S.drone, E.player.pos); if (d < 30) E.audio.tone({ freq: 1250, dur: 0.06, vol: 0.12 * (1 - d / 30), type: 'square', filter: 3000 }); } });
  },

  update: function (E, dt, t) {
    var S = E.state, P = E.player, i;
    // train every 16 s
    var tx = ((t * 34) % 540) - 270; S.train.position.x = tx;
    if (Math.abs(tx) < 3 && !S.rumble && Math.abs(P.pos.z + 70) < 90) { S.rumble = true; E.audio.noise({ dur: 4.5, vol: 0.5 * E.clamp(1 - Math.abs(P.pos.z + 70) / 90, 0, 1), freq: 260, brown: true, attack: 1.2 }); } else if (Math.abs(tx) > 60) S.rumble = false;
    for (i = 0; i < S.traffic.length; i++) { var c = S.traffic[i]; c.position.x += c.userData.dir * 13 * dt; if (c.position.x > 70) c.position.x = -70; if (c.position.x < -70) c.position.x = 70; }
    for (i = 0; i < S.people.length; i++) { var p = S.people[i]; p.position.z += p.userData.v * dt; p.position.y = 0.16 + Math.abs(Math.sin(t * 5 + i)) * 0.03; if (p.position.z > 10) p.position.z = -198; if (p.position.z < -198) p.position.z = 10; if (p.position.z < -100 && p.position.z > -120) p.position.y = 0; }
    S.screen.material.color.setScalar(1.8 + Math.sin(t * 1.3) * 0.35);
    if (S.hunt) {
      var d = E.moveToward(S.drone, P.pos, 3.3 + S.got * 0.25, dt, 0.3);
      S.drone.position.y = E.damp(S.drone.position.y, P.pos.y + 1.7 + Math.sin(t * 3) * 0.15, 2, dt);
      if (d < 1.1 && Math.abs(S.drone.position.y - P.pos.y - 1.5) < 1.6) { E.flash('#ff2a2a', 0.7); E.shake(0.5); E.lose('Tagged', 'The patrol drone caught you with ' + S.got + ' of ' + S.total + ' shards'); }
    }
  }
});
