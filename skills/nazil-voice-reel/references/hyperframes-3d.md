# 3D reels with Three.js inside HyperFrames

Working example: `assets/examples/3d-gallery-journey.html` (57.6 s reel: museum corridor, hero
painting, side paintings with plaques and their own spotlights, AI tag drop/fall, critique rings,
plaque reveal, stacked label-bias pair, lens scan, painting turns, dust, journey camera, glass
overlays). Copy it and change the story rather than starting from zero.

## Structure
- One `<canvas id="gl" class="clip" data-start="0" data-duration="FILM">` full frame at z-index 1;
  HTML overlays (GSAP, `class="clip host"`) above it; one `<audio id="soundtrack">`.
- Load `three@0.149.0/build/three.min.js` (last UMD build) from jsdelivr, GSAP 3.15 the same way.
- `renderAt(t)` derives **everything** from `t`: camera, object states, light levels, dust.
  Register `window.addEventListener("hf-seek", e => renderAt(e.detail.time))` and use
  `e.detail.waitUntil(ready.then(...))` until textures load.
- Async setup (textures, `document.fonts.ready` for canvas text) goes in one promise registered as
  `window.__hf.buildReady.<name>`.
- Renderer: `preserveDrawingBuffer: true`, pixelRatio 1, size 1080×1920, sRGB output, ACES tone
  mapping, PCF soft shadows (one shadow-casting spot only).

## The journey camera
- Keyframes `[t, pos, look]`, smoothstep between them. Put a key on every beat so the camera is
  always going somewhere.
- **Portrait frames have a narrow horizontal view** (~29° at fov 50): side walls 4 m away are out
  of shot. Keep corridors narrow (walls at ±2.7 m) and make the camera **glance**: move the look
  target to a side painting for ~1 s on the way in/out (`look: [±2.7, 1.8, z]`). That's what makes
  "journey" read.
- Fly-in 0–3 s from far down the corridor past side works = the hook motion. Pull back down the
  corridor at the end under the CTA.
- Slight lateral drift (±0.3 m) during talky sections so nothing is static.

## Things that read well
- Framed paintings: image plane + 4 gold box bars (metalness 0.6, roughness 0.45); museum plaque
  as a canvas texture (Playfair title, italic subtitle) under each.
- Tags as rounded-rect canvas textures (`AI-GENERATED` signal orange; `CLAUDE MONET` cream/gold)
  that drop with a back-ease and later fall to the floor (rotate + ease-in) on the twist.
- Rings (torus, unlit, red) popping on painting regions as critics speak; a white lens torus with
  a faint disc scanning, rings appearing where it passes.
- Spotlights per artwork that switch on as the camera first passes, dim in suspense, burst on the
  reveal (`intensity = base*on*(1-0.75*dim) + burst`).
- Dust: ~400 points, seeded positions, soft round sprite (radial-gradient canvas texture), size
  0.03, additive, drifting with `t`. Keep it near the hero (z 0.3–3) — near-camera points turn
  into big squares without the round sprite.
- Same object twice (stacked vertically for 9:16) to show "same thing, different label"; dim one
  with a translucent plane on the cue word.

## Pitfalls we hit
- Tags/labels sized for the wide shot run off-frame in close-ups — place them near the centre-bottom
  of the object and check close-up snapshots.
- Overlays and 3D labels fight for the top of frame; 3D labels go bottom-left/bottom-right.
- Ceiling light strips read as white bars at the top of a portrait frame — leave them out.
- Side spotlights with wide angles pool light on the floor near the camera — narrow angle (0.36),
  short distance (5 m), aimed at the wall.
- Canvas text needs its font already loaded in the DOM (use the same families as the overlays and
  await `document.fonts.ready`).
- GSAP: two tweens on the same property → the later one needs `immediateRender:false`.
- HyperFrames `check` warnings about sub-compositions/size are fine for a single-file 3D reel;
  fix errors, contrast and text-size warnings.
- Always sample frames from the **rendered MP4** too — WebGL in headless capture can differ from
  snapshots.

## Images for the 3D world
Public domain or clearly licensed only: Wikimedia Commons API search
(`generator=search&gsrnamespace=6&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1000`),
keep files whose `LicenseShortName` is Public domain / CC0, log title + file page in `sources.md`.
Use a generic User-Agent; don't send his personal details.
