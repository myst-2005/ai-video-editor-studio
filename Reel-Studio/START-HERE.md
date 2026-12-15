# Start here

The guide's workflow is set up in this folder. Remotion, the reel template, the audio-sync scripts
and the frame checker all work (see `D:\AI VIDEO EDTIOR\Export\reels\00-demo.mp4`, made with a
stand-in Windows voice).

## What only you can do (one time)

1. **Clone your voice in ElevenLabs** (paid plan needed for cloning).
   Voices → Create a Voice → Instant Voice Clone. Upload 1–3 minutes of clean audio of you talking
   naturally (no music, no echo, one speaker, Malayalam + English mix is fine).
   Settings: Eleven v4, stability 50, similarity 75, speed 1.0.
2. **Add your photo**: a clear, square photo with a plain background saved as
   `public\brand\presenter.png`.
3. **Fill the ✏️ lines in `BRAND.md`** (handle, website, audience, topics, voice name).
4. Optional: install/connect **Claude in Chrome** so Claude can generate the ElevenLabs audio for you.

## Making a reel

Open a Claude session in this folder (`D:\AI VIDEO EDTIOR\Reel-Studio`) and use the prompts in
`PROMPTS.md`. Claude follows `CLAUDE.md`. By hand, the commands are:

```
npm run new -- 01-my-topic "My topic"   # create reels/01-my-topic/
npm run voice-text -- 01-my-topic       # text to paste into ElevenLabs
npm run prep -- 01-my-topic             # after the MP3 is in reels/01-my-topic/
npm run check -- 01-my-topic            # contact sheet with safe zones
npm run render -- 01-my-topic           # MP4 → Export\reels\
npm run studio                          # live preview in the browser
```
