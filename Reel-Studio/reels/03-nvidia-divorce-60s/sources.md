# 03-nvidia-divorce-60s: sources and script changes (short cut, under 60 s)

## Changes to Nazil's script (approved 17 Nov 2026; same facts as reel 02, wording shortened to fit under 60 s)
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
- To switch to take 2: `npm run prep -- 03-nvidia-divorce-60s --audio reels/03-nvidia-divorce-60s/voice-take-2.mp3`, then `npm run render -- 03-nvidia-divorce-60s --force`.

## Images (Wikimedia Commons)
| File in public/images | Source | Licence | Credit |
|---|---|---|---|
| jensen-huang.jpg | [File:Jensen Huang (cropped).jpg](https://commons.wikimedia.org/wiki/File:Jensen_Huang_(cropped).jpg) | GODL-India (Government Open Data Licence) | "Photo: Prime Minister's Office (GODL-India), via Wikimedia Commons" (shown on screen + put in the Instagram caption) |
| nvidia-logo.png | [File:NVIDIA logo.svg](https://commons.wikimedia.org/wiki/File:NVIDIA_logo.svg) | Apache 2.0 (trademark of Nvidia) | — |
| openai-symbol.png | [File:OpenAI logo 2025 (symbol).svg](https://commons.wikimedia.org/wiki/File:OpenAI_logo_2025_(symbol).svg) | Public domain (trademark of OpenAI) | — |
| chatgpt-logo.png | [File:ChatGPT logo.svg](https://commons.wikimedia.org/wiki/File:ChatGPT_logo.svg) | Public domain (trademark of OpenAI) | — |
| meta-ai-logo.png | [File:Meta AI Logo (2026).svg](https://commons.wikimedia.org/wiki/File:Meta_AI_Logo_(2026).svg) | Public domain (trademark of Meta) | — |

Logos are used only to identify the companies being discussed (editorial use), not to suggest they endorse this reel.
