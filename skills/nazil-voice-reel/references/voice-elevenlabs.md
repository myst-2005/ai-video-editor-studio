# Voiceover in Nazil's cloned voice (ElevenLabs)

Voice name **Nazil** (Instant Voice Clone, Malayalam). Settings: model **Eleven v4**, stability
**50**, similarity **75**, speed **1.0**, output MP3 44.1 kHz 128 kbps. Only Nazil's own voice is
cloned; never clone anyone else.

## Preparing the text
- Use his script word for word. Remove markdown (`**bold**`), keep paragraph breaks (they become
  natural pauses; the editor may show them as `[short pause]`).
- Add only light tone tags at paragraph starts: `[curious]` hook, `[mysterious]` before a reveal,
  `[excited]` on the twist, `[thoughtful]` for the explanation, `[confident]` for the takeaway,
  `[friendly]` for the CTA. Tags aren't spoken.
- Spell what the voice would misread: numbers as words ("Fourteen", "ആറ് മണിക്കൂർ നാൽപ്പത് മിനിറ്റ്"),
  "Myst Edge" not "MYST" (else it spells M-Y-S-T), "three S", years as words.
- Rough length: ~1 s per 18–20 characters of Malayalam-English. 900 chars ≈ 48 s, 1,100 ≈ 57 s,
  1,500 ≈ 80 s. If he wants 45–70 s and the script is longer, tell him before generating.

## Route A — API (cloud, any device)
Needs `ELEVENLABS_API_KEY` in the environment (he provides it; never print it).
```bash
python scripts/eleven_api.py voices                       # find the "Nazil" voice id
python scripts/eleven_api.py tts --text-file script.txt --voice Nazil --out vo/take_a.mp3
#   -> vo/take_a.mp3 + vo/take_a.words.json (word timings from the alignment)
python scripts/eleven_api.py stt --audio vo/take_a.mp3 --out vo/take_a.words.json   # timings for any audio
```
`tts` picks the newest "v4" model the account lists (falls back to v3, then multilingual v2);
pass `--model` to force one. The script is written against the public REST API and has not been
run against every account plan — if a call fails, read the error and use Route B.

## Route B — his Chrome (Claude in Chrome)
1. Load the chrome tools in one ToolSearch; `tabs_context_mcp`; open a **new tab** at
   `https://elevenlabs.io/app/speech-synthesis/text-to-speech`. He's signed in; never type a password.
2. Settings tab: confirm Voice "Nazil", Eleven v4, 50/75.
3. Click the editor (`find` "main text editor textbox"), `ctrl+a Delete`, then `type` the text.
   Long Malayalam text often reports a **timeout but still types fully** — verify with
   `javascript_tool`: read `document.querySelector('[contenteditable="true"]').innerText` and check
   the first/last sentence and that no old text remains. Don't click "Auto-tag".
4. Click "Generate speech". Two takes appear (Generation 1/2, ~20–30 s). Pause playback, then
   download each (download icons on the generation cards). **On his PC Chrome saves to `D:\`
   root**, named `ElevenLabs_<timestamp>_Nazil_ivc_s50_sim75_v4.mp3`; check with ffprobe that the
   durations match the new script (older generations keep the same name pattern).
5. Move takes into the project (`assets/vo-takes/`); the root of `D:\` is protected from `rm`, so
   move, don't delete.
6. Timings: `https://elevenlabs.io/app/speech-to-text` → upload via the hidden file input
   (`find` "file input (type=file)" then `file_upload`, <10 MB) → Transcribe → open the transcript
   → Export → JSON → Download (timestamps on). The JSON lands in `D:\` as `<name>_mal.json`
   (`segments[].words[]` with `start_time`/`end_time`). Malayalam transcription is good; English
   words come back in Latin script.

If Chrome disconnects (`list_connected_browsers` empty), don't stall: use
`scripts/pause_map.py` for sentence-level timings and tell him which moments are estimates; tighten
later with the transcript.
