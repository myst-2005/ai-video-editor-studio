# Spark by Edge: how-to tutorial (storyboard v1, for approval)

**What it is:** a step-by-step tutorial to send to teachers and put on the website and YouTube.
**Main video:** 16:9, 1920×1080, about **3 min**, English, with YouTube chapters.
**Extra:** a 45–60 s 9:16 version for WhatsApp and Instagram that points to the full video.
**Pictures:** real screen recordings of Spark. The app runs on this PC from the same build that's live now (`teacher.js?v=csv-pdf-guide`), so every screen matches spark.myst.international. A phone frame shows the student's side. Demo teacher: "Ms. Anu", demo quiz: Photosynthesis.
**Look:** the new Spark look (cream #fff8e8, royal blue #234fc9, sky/green/yellow/coral, navy live screens, hard ink shadow). Chapter cards, numbered step badges, zoom-ins on the button being clicked, and short captions.
**Sound:** voiceover, quiet music 17 dB under the voice, soft clicks only. −14 LUFS.

**Files that go with the video** (in `csv/`, already checked with Spark's own importer):
- `spark-quiz-template.csv`: the official blank template, the same file as Spark's "Download CSV template".
- `spark-sample-quiz-photosynthesis.csv`: 10 ready questions teachers can upload to try it straight away.

## Script and beats

| # | Time | Chapter | Voiceover | On screen |
|---|---|---|---|---|
| 1 | 0:00–0:08 | Hook | "Live chat moves too fast to tell which mistake your class is making. Spark shows you, in seconds." | Fast-scrolling YouTube chat, then cut to Spark's answer breakdown bars. Spark wordmark. |
| 2 | 0:08–0:20 | What is Spark | "Spark is for teachers who teach on YouTube Live. Students join from a phone or laptop with a link, a PIN or a QR code. No account needed." | Teacher laptop and student phone side by side. Badges: Link · PIN · QR · No account. |
| 3 | 0:20–0:35 | 1 · Choose an activity | "Open Spark and sign in. Pick Timed Quiz, Speed Quiz or Word Cloud." | Sign-in, then the activity library. Zoom on the three types. |
| 4 | 0:35–0:55 | 2 · Write questions | "Type a question and two to four answers. Tick the correct one, set the timer, add an explanation if you like, and save." | The editor, with a zoom on the correct-answer tick and the timer. |
| 5 | 0:55–1:40 | **3 · Import from a spreadsheet (CSV)** | "Have your questions in a spreadsheet already? Choose Import questions, then Download CSV template. Open it in Excel or Google Sheets. One question per row. Keep the headings. Fill answers A and B at least, and write A, B, C or D as the correct answer. Time is 10, 20, 30, 45, 60 or 90 seconds, or leave it blank for 20. Save it as a UTF-8 CSV. Back in Spark, add a title, pick the quiz type, choose your file, and select Review imported questions. Check them, then Save. Up to 100 questions per file." | Import screen, then the template open in Google Sheets with the columns highlighted one by one (question → answers → correct_answer → time → explanation), then File › Download › CSV, upload, the review screen and Save. Callout card: "Times: 10 · 20 · 30 · 45 · 60 · 90". |
| 6 | 1:40–2:00 | 4 · Turn a PDF into questions | "Got a chapter as a PDF? Use the AI quiz builder: add the PDF, choose difficulty and number of questions, then check every answer before saving. Or open Import help, copy the ready prompt, paste it into ChatGPT with your PDF, and paste the CSV it gives you back into Spark." | AI builder form ⚠️(see Q2), then Import help › Copy PDF-to-CSV prompt › paste CSV. Small note: "Use material you're allowed to share. No student data." |
| 7 | 2:00–2:20 | 5 · Invite students | "Select Create game room, then Copy class invite. Paste it into your YouTube Live chat and pin it. Or show the PIN or QR code on your stream. Students type the name you ask for, and they're in." | Lobby with PIN and QR, a mock YouTube chat with the pinned link, and the phone joining. Player chips pop in. |
| 8 | 2:20–2:45 | 6 · Run it and discuss | "Start when everyone's in. You can pause the timer, add 15 seconds, or reveal the answer early. When the answers are in, share your screen and talk about the most common wrong answer, then move on. Speed Quiz has no timer: the first right answer wins 1,000 points. Word Cloud shows the class's words, and the more students say a word, the bigger it gets." | A live timed question with the controls zoomed in (Pause timer · Add 15 seconds · Reveal answer now), the answer breakdown, standings, a quick speed round, then the word cloud. |
| 9 | 2:45–2:55 | 7 · Results and privacy | "At the end, download the results as a CSV. Names and answers can show on your stream, so tell students to keep personal details out." | Podium, then Download results (CSV), then a one-line privacy card. |
| 10 | 2:55–3:03 | Call to action | "Try Spark in your next live class. spark.myst.international" | Spark by Edge wordmark, URL, QR to the site. |

**YouTube chapters:** 0:00 Why Spark · 0:20 Choose an activity · 0:35 Write questions · 0:55 Import from CSV · 1:40 PDF to questions · 2:00 Invite students · 2:20 Run and discuss · 2:45 Results.

## ⚠️ Questions before I build
1. **Voice:** your cloned voice in English? Malayalam and Hindi versions can come after, using the same pictures.
2. **AI quiz builder:** the PC copy has no AI key, so it can't make questions. Two options: you sign in to the live site in Chrome and I record that step there, or the video shows the ChatGPT-prompt route only.
3. **YouTube chat in beat 1 and beat 7:** I'll build a mock chat with made-up student names, not a real stream. Is that OK?
4. **The 9:16 short version:** make it too, or only the full tutorial?
