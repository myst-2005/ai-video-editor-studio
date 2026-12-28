# Engine API

Everything a `game.js` can use. The engine object is passed to your callbacks as `E`.

## Contents

1. Conventions
2. `Game({...})`
3. Moods
4. Materials and shapes
5. World pieces: ground, terrain, buildings, signs, glow, weather, prefabs
6. Collision and movement
7. Gameplay: pickups, zones, timers, win and lose
8. HUD and feedback
9. Input
10. Audio
11. Camera: intro, cinematic mode, look controls
12. Player object
13. Gotchas

## 1. Conventions

- Units are metres. **Y is up.** At `yaw: 0` the player faces **−Z**; positive yaw turns left.
- `E.box`, `E.cyl`, `E.cone` and the prefabs are anchored at the **centre of their base**: `y` is where the bottom sits, so `y: 0` stands on the ground. `E.sphere` and `E.plane` are anchored at their centre.
- Colours are CSS strings (`'#ff2a6d'`). Use `E.mat`, `E.glowMat` or `E.color()` so they are converted correctly; a raw `new THREE.Color('#…')` will look washed out.
- Brightness above 1 glows. `E.glowMat(color, 2.5)` is a neon tube; `0.5` is a lit shop window; `4+` is a headlight.
- Random numbers: use `E.rand()` and `E.pick()`, not `Math.random()`, in `build`. They are seeded from the title, so the world is the same on every load and in the test run.

## 2. `Game({...})`

```js
Game({
  title: 'Neon Koi',                 // shown on the start card and in the intro
  subtitle: 'Tokyo · 23:41 · rain',
  mood: 'neon-night',                // see Moods
  moodOverrides: { fog: ['#101020', 0.02], bloom: [1.1, 0.9] },   // optional, any mood field
  accent: '#3df5ff',                 // HUD accent colour; defaults to the mood's
  seed: 7,                           // optional; default is derived from the title
  fov: 68,

  player: {
    mode: 'walk',                    // 'walk' | 'drive' | 'fly'
    view: 'first',                   // 'first' | 'third'  (default: walk=first, drive/fly=third)
    start: [0, 0, 6], yaw: 0,
    speed: 5.2,                      // m/s. defaults: walk 5.2, drive 30, fly 34
    sprint: 1.7, jump: 7.2, gravity: 22,          // walk. jump: 0 disables jumping
    minSpeed: 0,                     // fly: cannot go slower than this
    camDist: 4.2, color: '#c2412d',  // third person: camera distance, default avatar colour
    steps: true                      // footstep sounds
  },

  audio: { ambience: ['rain', ['city', 0.7]], music: 'synthwave' },   // names in Audio
  controls: [['E', 'Use']],          // extra lines for the start card: [key, label]
  touchButtons: ['jump', 'action'],  // phone buttons: any of 'jump' 'action' 'fire' 'sprint'
  touchLabels: { action: 'Grab' },

  intro: [ { pos: [0, 60, -140], look: [0, 40, -215] },          // first key: where the camera starts
           { pos: [7, 24, -96],  look: [0, 12, -150], dur: 3.6 }, // dur = seconds to reach this key
           { pos: [0, 2.3, 3.5], look: [0, 1.7, -10], dur: 3 } ], // end near the player's eyes
  cinematic: [ [ {pos, look}, {pos, look, dur: 6} ], … ],         // optional shots for the C key

  build(E)  { /* create the world. runs once, before the first frame */ },
  start(E)  { /* runs when the intro ends and play begins: set the objective here */ },
  update(E, dt, t) { /* every frame while playing. dt seconds, t = E.time */ },
  onCrash(E, speed) { /* drive/fly: called on a hard collision */ }
});
```

Leave `intro` out and the engine makes a crane shot down to the player. Leave `cinematic` out and it films the points you marked with `E.poi`.

## 3. Moods

A mood sets sky, fog, sun, ambient light, shadows, bloom, colour grade, grain, vignette and HUD accent as one tuned set.

| Mood | Looks like | Shadows |
|---|---|---|
| `neon-night` | city night, purple haze, strong glow | no |
| `moonlit` | cold clear night, stars, moon | yes |
| `golden-hour` | low warm sun, long shadows | yes |
| `noon` | bright clear day | yes |
| `overcast` | flat grey daylight | yes |
| `dawn-fog` | pink mist, soft sun | yes |
| `storm` | dark, desaturated, heavy fog | no |
| `snow-day` | white haze, pale sun | yes |
| `desert-heat` | hard sun, dusty horizon | yes |
| `deep-space` | black sky, dense stars, hard key light | no |
| `underwater` | teal murk, thick fog | no |
| `toxic` | green haze, sickly glow | no |
| `dream` | pastel sky, soft glow | yes |
| `horror` | near black, grain, tight vignette | no |

`moodOverrides` fields: `sky: [top, horizon, bottom]`, `fog: [color, density]`, `hemi: [skyColor, groundColor, intensity]`, `sun: [color, intensity, [dirX, dirY, dirZ]]`, `exposure`, `bloom: [strength, threshold]`, `grade: { tint: [r, g, b], sat, contrast }`, `grain`, `vignette`, `aberration`, `stars`, `sunDisc`, `shadows`, `accent`.

Fog density guide: 0.004 clear, 0.012 hazy, 0.03 thick, 0.05 claustrophobic.

## 4. Materials and shapes

```js
E.mat('#888')                                   // matte grey
E.mat({ color, rough: 0.8, metal: 0, emissive: '#f00', glow: 2, opacity: 0.5, flat: true, double: true })
E.glowMat('#05d9e8', 2.5)                        // unlit, glows. second arg = brightness
E.color('#ff2a6d')                               // a correctly converted THREE.Color

E.box(w, h, d, mat, x, y, z, opts)               // base-anchored
E.cyl(rTop, rBottom, h, mat, x, y, z, opts)      // base-anchored
E.cone(r, h, mat, x, y, z, opts)                 // base-anchored
E.sphere(r, mat, x, y, z, opts)                  // centre
E.plane(w, h, mat, x, y, z, opts)                // centre, faces +Z; rx: -Math.PI/2 lays it flat
E.mesh(geometry, mat, x, y, z, opts)             // any THREE geometry
E.group(x, y, z, opts)                           // empty parent, already in the scene
E.add(object, opts)                              // add an object you made with E.THREE
```

`opts`: `{ rx, ry, rz, solid: true, parent: group, name, seg: 16, cast: false }`. `solid` registers a collider. `seg` is the segment count for cylinders and spheres (lower it for small things).

All return the `THREE.Mesh` (or `Group`), so you can keep it and move it in `update`.

Materials and geometries are **cached and shared**. To change one object's colour later, give it its own material: `m.material = m.material.clone()`. To resize one object, set `m.scale`, do not edit its geometry.

Many copies, one draw call:

```js
E.instances(new E.THREE.BoxGeometry(1, 1, 1), E.mat('#a44'),
  [{ x, y, z, ry, s: 2, sx, sy, sz, color: '#4a4' }, …], { solid: true });
```

Static scenery made of many small meshes: build it inside a group, then merge it.

```js
var g = E.group();
for (…) E.box(…, { parent: g });
E.bake(g);          // merges by material. Call once, after building. Baked meshes can no longer move.
```

## 5. World pieces

```js
E.ground({ size: 400, color: '#1b1c22', rough: 0.55, wet: 0.95, puddles: 0.55, y: 0 })
```
A flat floor. `wet` (0–1) switches on real-time reflections with rain ripples; `puddles` (0–1) is how much of it is mirror-smooth. Use it for wet streets, ice, polished floors, shallow water. One wet ground per game.

```js
E.terrain({ size: 400, seg: 128, height: (x, z) => Math.sin(x * 0.05) * 4,
            color: '#4a6b3a', colorFn: (x, y, z) => y > 6 ? '#fff' : '#4a6b3a', flat: true })
```
Hills the player walks on. `E.heightAt(x, z)` then returns the terrain height; the tree and rock prefabs sit on it automatically. Use either `ground` or `terrain` as the floor.

```js
E.water({ y: -1, size: 600, color: '#1b4a66', opacity: 0.82 })      // a glossy sheet, not solid
```

```js
E.building({ x, z, w: 14, d: 12, h: 40, color: '#30323c', lit: 0.4,
             winColors: ['#ffd9a0', '#9fd8ff'], glow: 1.15, style: 'cells' | 'bands', solid: true })
```
A box with a window grid. `w` is the size along X, `d` along Z. `lit` is the fraction of lit windows; `glow` their brightness.

```js
E.sign('ラーメン', { x, y, z, ry, h: 1, color: '#ff2a6d', bg: '#07070c', vertical: true,
                    glow: 2.2, double: true, border: true })
```
A glowing text panel in any script. `h` is the height in metres; width follows the text. `vertical` stacks the characters. The panel faces +Z at `ry: 0`; use `double: true` for signs seen from both sides.

```js
E.halo(x, y, z, '#ffd9a0', size, strength, parent)   // soft additive glow sprite. cheap, use many
E.light('#ff2a6d', intensity, x, y, z, distance, parent)   // a real point light. expensive, 10 at most
E.canvasTex(512, 512, (ctx, w, h) => { /* draw with the 2D canvas API */ })   // → texture
```
Use `canvasTex` for posters, screens, road paint, patterns: `new E.THREE.MeshBasicMaterial({ map: tex, color: new E.THREE.Color(2, 2, 2) })` makes it glow; `E.ground({ tex, texSize: 8 })` tiles it on the floor.

```js
E.weather('rain' | 'snow' | 'dust' | 'embers' | 'fireflies' | 'bubbles', { count, area, height, speed, color, size })
```
Follows the camera. Several kinds can be combined.

Prefabs (origin at the base, facing −Z; all take `{ y, ry, color, solid, parent }`):

```js
E.prefab.lamp(x, z, { h: 6, color: '#ffd9a0', light: true })    // street lamp; light: true adds a real light
E.prefab.tree(x, z, { s: 1, pine: true, color })
E.prefab.rock(x, z, { s: 1.5 })
E.prefab.crate(x, z, { s: 1 })      E.prefab.barrel(x, z)
E.prefab.person(x, z, { color, skin, legs, umbrella: true | '#c00' })
E.prefab.car(x, z, { color, ry, solid: true })
E.prefab.ship(x, z, { color, glow })                              // small aircraft
```
They return a `Group`; move them in `update` for traffic, crowds and enemies.

`E.poi(x, y, z, radius)` marks a point of interest for the cinematic camera, which orbits it at about `radius`.

## 6. Collision and movement

Colliders are axis-aligned boxes. The player cannot walk through them, can stand on top of them, and steps up anything 0.5 m high or less (kerbs, stairs).

```js
E.box(…, { solid: true })           // most common
E.solid(object)                     // register an object's bounding box after the fact
E.collider(x, y, z, w, h, d)        // an invisible box; x, z centre, y base
E.unsolid(objectOrCollider)         // switch one off (opening a door)
E.setBounds(minX, maxX, minZ, maxZ) // hard edge of the world. Always set it or wall the map in.
E.heightAt(x, z)                    // floor height at a point
E.blocked(x, z, radius, y)          // true if a circle there overlaps a collider
E.dist(a, b)                        // horizontal distance; takes objects or positions
E.moveToward(object, target, speed, dt, radius)   // walk an object toward a point or object,
                                                  // sliding round colliders, turning to face it.
                                                  // returns the distance left
```

A collider is fixed where it was registered: it does not follow an object you move later, and a rotated object gets the box around its rotated shape. For moving hazards, test distance yourself in `update`:

```js
if (E.dist(enemy, E.player.pos) < 1.2) E.lose('Caught');
```

## 7. Gameplay

```js
E.pickup({ x, y, z, color: '#ffd84a', mesh, radius: 1.3, sfx: 'pickup', onCollect() { … } })
```
A spinning, bobbing collectable that disappears and plays a sound when touched. Leave `y` out to float 1 m above the floor. `mesh` is optional.

```js
var z = E.zone({ x, y, z, radius: 2.5, prompt: 'Open the gate', once: true,
                 onEnter() {}, onLeave() {}, onAction() {}, follow: object })
E.removeZone(z)
```
A proximity trigger. With `onAction`, a "press E" prompt appears while the player is inside (a Use button on phones). `follow` makes the zone track a moving object.

```js
E.after(2, fn)          E.every(1.5, fn)      // both return { cancel() }
E.onUpdate((dt, t) => { … })                  // an extra per-frame callback, also runs during the intro
E.win('Uplink complete', 'Reached in 94 s')   // end card with Play again
E.lose('Tagged', 'The drone caught you')
E.rand()  E.rand(max)  E.rand(min, max)       E.pick(array)
E.state                                        // a free object for your game's variables
E.time  E.dt
```

## 8. HUD and feedback

```js
E.hud.objective('Find the data shards', 'Objective')     // top left
E.hud.stat('shards', 'Data shards', '2 / 5', 0.4)        // top right; last arg draws a bar (0–1)
E.hud.removeStat('shards')
E.hud.toast('Shard 2 of 5', 2.6)                         // centre message
E.hud.prompt('Press to open', 'E')                       // manual prompt; null hides it
E.hud.crosshair(false)
E.flash('#ff2a2a', 0.7)                                  // screen flash
E.shake(0.4)                                             // camera shake
```

For anything else (a minimap, a speedometer) add your own element to `document.body` with `position: fixed; pointer-events: none` and update it in `update`.

## 9. Input

Movement and looking are handled by the engine. Read input only for your own actions:

```js
E.input.pressed('action')   // true on the frame it goes down. names: 'jump' 'sprint' 'action' 'fire'
E.input.action  E.input.fire  E.input.jump  E.input.sprint      // held
E.input.move.x  E.input.move.y                                   // −1…1
E.input.key('KeyQ')                                              // any keyboard key, held
```

`action` is E, F or Enter; `fire` is the left mouse button; on phones both are on-screen buttons if listed in `touchButtons`. A key read with `E.input.key` has no phone equivalent, so put anything the game needs on `action` or `fire`.

## 10. Audio

All sound is synthesised in the browser. It starts on the player's first click, so calls made earlier are queued.

```js
audio: { ambience: ['rain', ['city', 0.7]], music: 'synthwave' }      // in Game({...})
```

- Ambience: `rain` `wind` `city` `forest` `ocean` `space` `cave` `crowd` `fire` `night` `machine` `underwater`. Combine two or three.
- Music: `synthwave` `ambient` `tense` `playful` `epic` `lofi` `eastern` `chiptune` `drone` `desert`, or `'none'`. Custom: `music: 'tense', musicOpts: { bpm: 140, root: 43, scale: 'phrygian' }`. Scales: `minor major dorian phrygian lydian penta japanese arabic whole`.

```js
E.audio.sfx('pickup', { vol: 1, pitch: 1 })
```
Names: `pickup coin jump land step hit explosion laser whoosh ui alarm door splash power hurt win lose`.

```js
E.audio.tone({ freq: 880, to: 440, dur: 0.2, vol: 0.2, type: 'square', filter: 3000, rev: 0.4 })
E.audio.noise({ dur: 0.5, vol: 0.3, type: 'bandpass', freq: 800, to: 200, brown: true, attack: 0.1 })
E.audio.music('tense')            // switch track mid-game
E.audio.intensity = 1.5           // push drums and arpeggio up for a chase; 1 is normal
E.audio.engine(0.6)               // engine drone, 0–1.5. drive and fly modes call it for you
```

## 11. Camera

- **Intro**: `intro` keyframes, see section 2. The last 1.3 s blend into the player's view. Any key or click skips it.
- **Cinematic mode**: the player presses **C**; the HUD hides, letterbox bars come in and the camera flies shot after shot until C or Esc. With no `cinematic` array, it orbits each `E.poi`, choosing paths that do not pass through colliders.
- **Live look**: `E.look({ exposure, bloom, sat, contrast, vignette, grain, aberration, tint: [r, g, b], fog, fogColor })`. Change it in `update` for effects such as a red tint at low health or fog rolling in.
- `E.camera` is the THREE camera. Do not move it yourself; the engine sets it every frame.

## 12. Player object

`E.player`: `pos` (Vector3, the feet), `vel`, `yaw`, `pitch`, `onGround`, `speedNow`, `mode`, `view`, `speed`, `avatar`, and `freeze` (set `true` to lock controls during a scripted moment).

Teleport with `E.player.pos.set(x, y, z)`. Push with `E.player.vel.y = 12`.

Third person uses a default figure, car or aircraft. To use your own, build it and call `E.setAvatar(group)` in `build`; it should face −Z with its origin at the base.

## 13. Gotchas

- `build` runs before `E.player` is placed. Use `player.start` from your own numbers there, and read `E.player.pos` only in `start` and `update`.
- `E.time` counts from page load, including the start card and intro. For a game clock, store `E.state.t0 = E.time` in `start`.
- `update` does not run on the start card or during the intro; `E.onUpdate` callbacks do.
- An exception in `update` is shown in a red bar on screen and stops `update`. The dry run catches most of these; a branch the bot never reaches (the win path, a late-game event) is on you, so read those once more.
- Do not put more than about 10 `E.light` calls in a loop over buildings; count them.
- Transparent materials (`opacity < 1`) do not write depth: fine for glass and water, wrong for anything solid.
- Do not write to `document.title`, call `requestAnimationFrame`, or add `keydown` listeners that call `preventDefault`.
