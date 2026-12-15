# Sources and credits: MYST_GroupChat_Master_45s

- Brief: "Editor Brief: My Businesses Have a Group Chat Reel" (MYST International, 26 Nov 2026), copied to `src-brief/brief.pdf`.
- Script: used word for word from the brief. Business messages in the worlds ("Sales down 12% this week", etc.) and the dashboard tiles are the brief's own example copy. The extra swarm messages ("Chef called in sick", "Payroll due Friday"…) are illustrative only, not claims.
- Voiceover: ElevenLabs, stock voice "Brian – Deep, Resonant and Comforting", Eleven v4 (stability 50, similarity 75), take A. Word timings: ElevenLabs Speech to Text. A 2.2 s quiet beat is inserted after "…tell me?".
- Music: "Clean Signal", generated with ElevenLabs Music v2.5 (instrumental, 116 BPM minimal electronic). The first part runs to the quiet beat, then the track's fuller second half returns as the mascot lands.
- Sound effects: generated with ElevenLabs Sound Effects (glass ping, airy whoosh, MYST reveal chime, room hum + exhale), plus kit sounds (pop, tick, snap, success, thump, short whoosh; Nazil's own Reel-Studio / Motion-Graphics kit). No CC BY sounds were used, so the caption needs no credit line.
- Mascot: every pose is cut from the MYST AI mascot sheet inside the brief PDF (Hero, Analysis, Automation, Execution, Planning, Global Impact).
- Logo: `21112026144737298-LOGO.png` (MYST International), recoloured to white + neon green for the dark end card.
- Presenter: an illustrated stand-in (SVG figure: navy crew-neck, beige trousers, white sneakers, black stool). No presenter plate was supplied. Swap in the real cut-out plate when it is shot.
- 3D objects (plate + cutlery, glass house, folded shirt, chrome truck, cracked gear): built in Three.js, no third-party models.
- Fonts: Manrope 500/800 (OFL), Instrument Serif Italic (OFL), Inter (OFL).

## Regional versions (UAE / UK / US)
- Same film; only the four businesses change: phone chips, the four colour worlds and their 3D objects, message cards, swarm messages and dashboard tiles. Config: `tools/regions.py`. Build one with `python -I tools/build.py <uae|uk|us>` + `python -I tools/mix.py <region>`, then render.
- Voice: only the "…needs you" line (10.8–16.9 s) is re-recorded in the same Brian voice (`assets/vo-takes/region_a.mp3`, timings `data/region_a_eng.json`). Every other word is the master take.
  - UAE: pharmacy / gym / car wash / clients. UK: café / salon / site / tenants. US: restaurant / garage / clinic / tenants.
- Regional messages and dashboard figures are illustrative example copy, not claims.
