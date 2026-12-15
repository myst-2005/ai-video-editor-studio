# Spark by edge — live class quizzes

An **edge** product · A MYST initiative. Brand files live in `public/brand/` (logo, wordmark, app icons cut from the edge identity).

Spark helps teachers get more students to participate in live online classes. Live quizzes are the first tool and also work in person. The teacher hosts on their screen (or shares it on Zoom/Meet). Students join from any phone or laptop with a 6-digit PIN, a link, or a QR code. Nothing to install: it's a web app, and students can "Add to Home Screen" so it opens like an app.

## What it does

**Teacher** (`/teacher`)
- Write a quiz by hand: 2–4 answers per question, a timer from 10 to 90 seconds, and an optional explanation.
- **Create with AI**: give a topic or paste lesson notes, then pick the level, number of questions, difficulty and language. Review and edit before saving.
- Host live: a lobby with PIN, link and QR code. Remove a player by clicking their name. Answers come in live and the timer runs on the server.
- After each question: how many picked each answer, the explanation, and the top 5.
- At the end: a podium, the full ranking, and a CSV download of results.
- Students' emoji reactions float up on the teacher's screen.

**Sound & feel**
- Lobby music, tense question music and relaxed results music, all generated live in the browser (no audio files). The 🎵 and 🔊 buttons switch music and effects on or off.
- Effects for players joining, the 3-2-1 get-ready countdown, timer ticks (faster for the last 5 seconds), answers locking in, the reveal, correct and wrong answers, streaks, and a podium drumroll and fanfare.
- Confetti for correct answers and the winners. Phones vibrate on answer and result.
- When teaching on Zoom/Meet, tick "Share sound" when sharing the screen so students hear the music.

**Student** (`/play`)
- Join with a PIN and name. Students see the question and answers on their own device, which helps in online classes.
- Faster correct answers score more. Streaks earn bonus points.
- After each answer: correct or wrong, points, rank, and how far behind the next person they are.
- Auto-reconnects if the phone locks or Wi-Fi drops.

## Run it

```powershell
cd x-live-quiz
npm install
npm start
```

- Teacher: http://localhost:3000/teacher
- Students on the same Wi-Fi: the address the server prints, for example `http://192.168.x.x:3000/play`

### Switch on AI questions
Set `GROQ_API_KEY` in Render or `.env` to draft with GPT-OSS 20B on Groq. If no Groq key is configured, Spark can use Model Studio. Set `DASHSCOPE_API_KEY` in Render’s Environment settings or in `.env` for local use, then restart. Use an API key from the Spark workspace in Alibaba Cloud Model Studio (Singapore). The default model is `qwen3.7-flash`. Set `DASHSCOPE_MODEL` to override it. Model Studio pricing and usage limits apply.

### Rename the app
Set `APP_NAME=YourName` in `.env`. The name, logo letter and page titles all change. Also update `public/manifest.json` and `public/icon.svg`.

## Quick share from your laptop (ngrok)
1. Start the app: `npm start`
2. In a second terminal: `ngrok http 3000`
3. Open `http://localhost:3000/teacher` on your computer and host a game. The join link and QR code switch to the public ngrok address automatically.

Keep both windows open and the laptop awake during class. The ngrok address changes each time ngrok restarts, unless you claim your free static domain in the ngrok dashboard and run `ngrok http 3000 --url=<your-domain>`. On ngrok's free plan, each student sees an ngrok notice once and taps "Visit Site".

**Teacher accounts:** teachers create an account with their name, email and password, or with Google, and each teacher sees only their own quizzes. Students never need an account; they join with the PIN and a name.

- The first account created takes over quizzes made before accounts existed. Every later teacher starts with the sample quiz.
- Accounts are stored with quizzes (`data/users.json`, or the `users` table in Postgres). Passwords are stored only as scrypt hashes. Sign-ins last 30 days.

**Google sign-in (optional):**
1. In Google Cloud Console → APIs & Services → OAuth consent screen, set up an External app (name "Spark by edge", your support email).
2. Credentials → Create credentials → OAuth client ID → Web application.
3. Under Authorized JavaScript origins, add every address the teacher page is opened from: `https://<site>.vercel.app`, `http://localhost` and `http://localhost:3000`.
4. Put the Client ID in `.env` as `GOOGLE_CLIENT_ID=` (and in Render's settings), then restart or redeploy. The "Continue with Google" button appears by itself.

**Presenting:** press Space, Enter or → on the teacher screen to run the main button (start, show answer, leaderboard, next). Students on laptops can answer with A–D or 1–4.

## Permanent hosting (Vercel + Render + Neon, all free, no card)
| Part | Where | What it does |
|---|---|---|
| Website | Vercel | The pages students and teachers open (`public/`) |
| Game server | Render (Singapore) | Live rooms, quiz API, AI, teacher accounts (`server.js`, `render.yaml`) |
| Database | Neon Postgres (create it from Vercel → Storage) | Quizzes and teacher accounts |

**Order (each signs in with GitHub):**
1. **Vercel:** import the repo and deploy. Note the address, e.g. `https://x-live-quiz.vercel.app`.
2. **Neon:** in the Vercel project, open Storage → Create Database → Neon (free). Copy `DATABASE_URL`.
3. **Render:** open https://render.com/deploy?repo=https://github.com/myst-2005/x-live-quiz and fill in:
   - `FRONTEND_ORIGIN`: the Vercel address, with no slash at the end
   - `DATABASE_URL`: from Neon. **Required**, because Render's free disk is wiped on every restart.
   - `GOOGLE_CLIENT_ID` and `DASHSCOPE_API_KEY`: optional

   `SESSION_SECRET` is generated automatically.
4. **Vercel again:** set `X_BACKEND_URL` = the Render address (e.g. `https://x-live-quiz.onrender.com`), then Redeploy.

Every push to `main` redeploys both.

**Free-plan note:** Render's free server sleeps after 15 minutes with no visitors. The first visit after that takes up to a minute, and the site shows "Waking up the game server…". Open the teacher page a minute before class. Games in progress keep it awake. Render's Starter plan (about $7/month) removes the sleep.

**Alternative, always-on server:** `deploy/oracle/` sets up an Oracle Cloud Always Free VM instead (needs a card at Oracle sign-up). Run `bash deploy/oracle/deploy.sh --ip <IP> --key <key file>`.

## Files
- `server.js` — game server: quiz API, passcode and the live game engine (Socket.IO)
- `storage.js` — storage for quizzes and accounts: Postgres when `DATABASE_URL` is set, otherwise JSON files in `data/`
- `accounts.js` — teacher sign-up, sign-in, Google sign-in and session tokens
- `ai.js` — AI quiz generation
- `public/config.js` + `public/net.js` — where the website finds the game server
- `public/teacher.*` — teacher screens · `public/play.*` — student screens · `public/style.css` — design

## Not built yet (suggested next steps)
Self-paced homework mode, team mode, image questions, class reports over time, native Android/iOS apps.
