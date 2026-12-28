---
name: one-line-3d-game
description: Build a playable 3D game or explorable 3D world from a single line of text and hand it back as ONE self-contained HTML file that opens in any browser, with lighting, fog, glow, wet-ground reflections, a cinematic camera intro, keyboard/mouse and touch controls, and generated sound and music. Use this skill whenever the user asks to build, make, create or generate a 3D game, an interactive or playable 3D scene, street, city, room, island, planet or world, a walking, driving or flying game, a first-person or third-person demo, or says things like "build an interactive 3D cyberpunk Tokyo street", "make me a game where…", "a 3D world I can walk around", even when the request is one short line with no details. Also use it for every follow-up change to a game made with it (different city, time of day, goal, vehicle, difficulty) and when the user uploads one of its HTML files and wants it changed.
---

# One-line 3D game

The user types one line. You return one HTML file they can double-click: a small, good-looking, playable 3D world with a goal, a camera intro, controls for desktop and phone, and sound. No questions back, no installs, no network.

The skill ships a tested engine. Your whole job is one file, `game.js`, which describes the world and the rules. A build script puts three.js, the engine and your `game.js` into a single HTML and tests it. Because the engine never changes, a later request ("make it Paris at dawn", "add something to chase") is an edit to `game.js` and a rebuild, not a restart.

```
SKILL_DIR/                      (the folder this file is in)
├── assets/engine.js            the engine. Never edit it, never paste it into game.js
├── assets/three.min.js         three.js r128, inlined into every build
├── scripts/build.js            syntax check → dry run → one HTML → browser test
├── scripts/extract.js          gets game.js back out of a built HTML
├── references/api.md           everything `E` can do. Read it before writing game.js
└── examples/neon-street.game.js   a complete game in the expected shape
```

## Workflow

### 1. Write the brief yourself

Do not ask the user anything. A one-line request is the whole spec; the user wants to be surprised by a finished thing, and a list of questions is the opposite of that. Decide, in your head or in a short comment at the top of `game.js`:

- **Setting**: the place, the time of day, the weather. Make it specific ("a rain-soaked alley of bars in Shinjuku at 23:41", not "a city").
- **Goal**: one thing to do that takes two to five minutes and can be won. Collect and deliver, reach a place, escape something, beat a clock, survive, find what is hidden. A pure "look around" scene still gets a light goal (find five things), because a goal is what makes people explore.
- **Mood**: pick one engine mood (`neon-night`, `golden-hour`, `storm`, …). The mood sets light, fog, sky, glow and colour grade together, which is where the look comes from.
- **Controls**: `walk`, `drive` or `fly`, first or third person. Pick what the request implies: a street is walked, a race is driven, a canyon is flown.

If the user did give details, they win over your defaults. If something they asked for is outside what one HTML file can do (multiplayer, saved accounts, photoreal characters), build the closest single-player version and say so in one line.

### 2. Write game.js

Read `references/api.md` once, and skim `examples/neon-street.game.js` for the shape. Then write `game.js` in your working directory (not inside the skill folder): one `Game({...})` call with `build(E)`, optionally `start(E)` and `update(E, dt, t)`.

What makes the result good rather than merely working:

- **Give the eye a landmark.** One tall or bright thing visible from the start (a tower, a lighthouse, a volcano) that is also where the goal ends. It makes the intro shot and tells the player where to go.
- **Light with glow, not with lights.** Bright things are `E.glowMat` surfaces, `E.sign` panels and `E.halo` sprites; the engine's bloom turns them into light. Real point lights (`E.light`) are costly, so keep them to ten or fewer and put them where they colour the ground near the player.
- **Use the ground.** `E.ground({ wet: … })` gives real-time reflections; at night with glowing signs that is most of the picture. By day use `E.terrain` with a height function so the horizon is not flat.
- **Fill the space at human scale.** A person is 1.75 m, a door 2.1 m, a storey 3 m, a lane 3.5 m. Empty worlds read as unfinished: add repeated small things (lamps, crates, trees, parked cars, people) with the prefabs and `E.instances`.
- **Make something move** that the player did not cause: traffic, a train, people, a patrol, weather. Write it in `update`.
- **Close the loop on every action.** Pickups make a sound and update a HUD stat; reaching the goal calls `E.win(...)`; failing calls `E.lose(...)`. Tell the player the objective with `E.hud.objective` in `start`.
- **Direct the intro.** Give `intro` three or four keyframes that start wide on the landmark and end at the player's eyes. Mark two to five `E.poi(...)` points so the C-key cinematic mode has places to film.
- **Text in the world is free.** `E.sign` draws any script (Japanese, Arabic, Cyrillic…) with the system font. Use the language of the place and write real words.

Rules that keep the file valid:

- Exactly one `Game({...})` call. No imports, no `require`, no URLs, no fetch, no external fonts, images or audio. The build fails on these, because the promise to the user is a file that works offline.
- Do not create a renderer, a render loop, post-processing, pointer-lock code, key listeners for movement, or an audio context. The engine owns those; a second copy fights it.
- three.js is r128 and available as `E.THREE`. There are no add-ons (no OrbitControls, GLTFLoader, EffectComposer) and no `CapsuleGeometry`. Build shapes from the `E.*` helpers and r128 core geometry.
- Stay inside the budget the build prints: under about 900 draw calls, 900k triangles, 10 point lights. Put static scenery built from many small meshes in an `E.group()` and `E.bake()` it; use `E.instances` for repeats.

### 3. Build and test

```bash
node SKILL_DIR/scripts/build.js game.js -o <output folder>/<short-name>.html
```

The script checks syntax, runs your `build()` and 600 simulated frames in Node with a bot that walks, turns, jumps and presses the action and fire buttons, writes the HTML, and, if Playwright or Puppeteer is installed, runs it in a real headless browser and saves a screenshot next to the HTML.

- `RESULT: FAIL` → read the error, fix `game.js`, run again. Do not hand over a failing build. Most one-shot 3D games die on a typo or an undefined call in `update`; this step is what catches it.
- `WARN` lines (too many draw calls, lights, player starting inside a wall, bot could not move) → fix them; they are real problems the player will hit.
- If a screenshot was written, look at it. Black frame, blown-out white, or nothing but sky means the camera, the mood or the scale is wrong.
- If the line says the browser test was skipped, the dry run is your verification. That is fine; just do not claim more than was checked.

Without Node, `python3 SKILL_DIR/scripts/build.py game.js -o out.html` assembles the file but tests nothing; say so.

### 4. Hand it over

Put the HTML where the user can open it (the outputs folder or the working directory, and present it with whatever file tool the environment gives you). Never paste the HTML into the chat: it is about 700 KB.

Then write a short note, in the user's language:

- one line on what the game is and what the goal is;
- the controls for their mode, plus: **C** starts a hands-free cinematic camera with the interface hidden (good for recording), **M** mutes, on a phone the controls are on screen;
- what was verified (dry run only, or dry run and browser run);
- one line inviting changes in plain words.

Keep it to that. The game is the answer.

## Changing a game

A follow-up ("make it snow", "add a car", "harder", "now Mexico City") is an edit to the existing `game.js` followed by the same build command and a new HTML. Keep everything the user did not ask to change. If `game.js` is gone because this is a new conversation and the user uploaded the HTML, recover it first:

```bash
node SKILL_DIR/scripts/extract.js their-game.html -o game.js
```

Never edit `engine.js` to satisfy a request. If the engine cannot do something, do it in `game.js` with `E.THREE` and `E.onUpdate`, or build the nearest thing it can do and say what you swapped.

## Picking the shape of the game

| The request sounds like | Player | Mood to start from | A goal that fits |
|---|---|---|---|
| a street, alley, market, station | walk, first person | `neon-night`, `golden-hour`, `overcast` | find N hidden things, then reach the landmark |
| a forest, island, ruins, mountain | walk, first or third | `dawn-fog`, `golden-hour`, `moonlit` | light the beacons, reach the summit |
| a race, chase, delivery, taxi | drive, third person | `noon`, `desert-heat`, `neon-night` | checkpoints against a clock, deliver before time runs out |
| space, canyon run, dragon, drone | fly, third person | `deep-space`, `storm`, `dream` | fly through rings, reach the gate |
| horror, escape, stealth | walk, first person | `horror`, `storm`, `toxic` | find the keys and the exit while something hunts you |
| underwater, cave, alien world | walk or fly | `underwater`, `toxic`, `dream` | collect samples, get back to the hatch |

These are starting points, not a menu. An odd request deserves an odd game.
