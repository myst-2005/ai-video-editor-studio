# 02-nvidia-divorce-what-if: sources and script changes

## Changes to Nazil's script (approved 17 Nov 2026)
| Original | Changed to | Why |
|---|---|---|
| "Nvidia CEO Jensen Huang-നും" | "Nvidia-യുടെ മുൻ CEO Jensen Huang-നും" | He resigned as CEO on 12 Nov 2026. |
| "ChatGPT, Google Gemini, Meta AI തുടങ്ങി…" | "ChatGPT, Meta AI തുടങ്ങി…" | Google runs Gemini mostly on its own TPU chips, not Nvidia's. |
| — | 17 ElevenLabs emotion tags | Requested: more emotion in the voice. |

The divorce is presented as hypothetical in the voice ("imagine", "hypothetical situation") and on screen
("HYPOTHETICAL" doodle label, stamp "No divorce has been filed", "WHAT IF · Example scenario, not real data" chart).

## Facts
| Fact | Status | Sources |
|---|---|---|
| Jensen Huang resigned as Nvidia CEO, 12 Nov 2026 | Verified | [Nvidia 8-K (SEC)](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000082/nvidiaannouncesceotransiti.htm), [NPR](https://www.npr.org/2026/11/12/nx-s1-6038865/ceo-jensen-huang-resigns-from-chip-giant-nvidia) |
| No divorce has been filed / announced | Verified as of 17 Nov 2026 | [Forbes](https://www.forbes.com/sites/alisondurkee/2026/11/12/allegations-of-third-jensen-huang-affair-ramp-up-divorce-speculation-billionaires-wife-could-get-half-his-140-billion-fortune/), [The Week](https://www.theweek.in/news/biz-tech/2026/11/13/jensen-huangs-third-affair-reports-fuel-divorce-talk-could-wife-lori-walk-away-with-50percent-of-marital-assets.html) |
| Jensen and Lori Huang hold Nvidia shares together (co-trustees of a living trust) | Verified via SEC Form 4 (secondary summary); add the EDGAR link before publishing | [Form 4 summary](https://quantisnow.com/insight/sec-form-4-filed-by-huang-jen-hsun-6463916) |
| Nvidia announced plans (2025) to invest up to $100B in OpenAI | Verified (Sept 2025); add 2 links before publishing | Nvidia / OpenAI announcement, Sept 2025 |
| "AI STOCKS −8%" panic chart | Illustration, labelled on screen | — |

## Voice
- `voice-take-1.mp3` (used) and `voice-take-2.mp3`: ElevenLabs, voice "Nazil", Eleven v4, stability 50, similarity 75.
- To switch to take 2: `npm run prep -- 02-nvidia-divorce-what-if --audio reels/02-nvidia-divorce-what-if/voice-take-2.mp3`, then `npm run render -- 02-nvidia-divorce-what-if --force`.
