# Spark by edge · Frontend research brief

5 December 2026 · Phase 1

## Scope and confidence

Desk research combines Kerala’s rural education survey, platform documentation, published research on live quizzes, and a review of Spark’s existing player and host flows. **Evidence** records what a source or the app establishes. **Inference** explains a design implication. **Assumption to test** identifies a question for fieldwork. This phase provides no participant interviews, measured competitor task times, or new game rules.

## Who the interface needs to serve

| Segment | Goals and constraints to validate |
|---|---|
| College lecturers | **Assumption to test.** Want to check understanding during a lecture and discuss misconceptions immediately. They may be reluctant to switch tools while sharing a screen or risk a stalled start in front of a class. |
| Online tutors and exam coaches | **Assumption to test.** Want to run short practice rounds repeatedly and see who needs help. Validate which groups use English, Malayalam, or Manglish for instructions and whether they teach from a phone. |
| Skills and corporate facilitators | **Assumption to test.** Want a quick activity and clear results for discussion. Check how often they share from a low-end laptop and whether a public ranking feels appropriate for adults. |
| Students with their own phone | **Assumption to test.** Want to join from chat, return to the call, and know their answer was accepted. Validate concern about classmates seeing mistakes or ranks, especially among slower readers. |
| Students using a shared phone, including minors | **Evidence.** In ASER’s rural Kerala sample of ages 14–16, 99.1% reported a smartphone at home. Among respondents who could use one, 29.1% reported owning one personally. These figures describe the surveyed age group and geography. [ASER 2024 Kerala, table 10](https://asercentre.org/wp-content/uploads/2022/12/Kerala-1.pdf#page=4) |
| Learners under time pressure | **Evidence.** A review of 93 Kahoot studies identifies time pressure, fear of losing, difficulty catching up, and questions that are hard to read on projected screens. Teachers reported that speed scoring can reduce reflection and prompt guesses. [Wang and Tahir, 2020](https://doi.org/10.1016/j.compedu.2020.103818) |

**Inference.** Prioritize the student’s immediate action and help the teacher notice participation and misconceptions at a glance. Keep names, correctness, and rankings understandable through the existing flows. Test whether public rankings deter participation rather than assuming they do for all groups. [ASER Kerala](https://asercentre.org/wp-content/uploads/2022/12/Kerala-1.pdf#page=4) · [Wang and Tahir](https://doi.org/10.1016/j.compedu.2020.103818)

## Devices and classroom conditions

| Factor | What is known or needs testing |
|---|---|
| Android viewport and RAM | **Assumption to test.** Use 360, 390 and 412 CSS pixels as design cases and include a low-memory Android phone. Representative viewport and RAM distributions for Spark’s audience are unverified. Physical screen resolution is a separate measure from CSS viewport width. |
| Browser and chat links | **Evidence.** Statcounter publishes national mobile browser share, including Chrome, but it does not establish how this class opens links from WhatsApp or Meet. **Assumption to test.** Try both chat links on participants’ actual phones and record the browser surface that opens and whether a repeat visit restores the game. [Statcounter India mobile browser share](https://gs.statcounter.com/browser-market-share/mobile/india) |
| Network and data cost | **Evidence.** TRAI reports subscriptions by service area. Membership in that count does not establish usable classroom throughput, latency, jitter or available data. **Assumption to test.** Record join time and recovery on Wi-Fi, mobile data, and a throttled connection. Ask whether data allowance affects participation without assuming a cost threshold. [TRAI performance indicators](https://cms.trai.gov.in/sites/default/files/2025-01/QPIR_01012025.pdf#page=61) |
| Switching out of Spark | **Evidence.** Chrome can freeze or discard hidden pages. Google’s cited Meet picture-in-picture guide describes Chrome on computers. **Assumption to test.** Android Meet and Zoom behavior during app switching, including call audio, overlays and whether a quiz tab reloads, needs direct testing on each device. [Chrome Page Lifecycle](https://developer.chrome.com/docs/web-platform/page-lifecycle-api) · [Meet picture-in-picture](https://support.google.com/meet/answer/13665919?hl=en) |
| Shared screen | **Assumption to test.** Compare the actual 1280×720 host view with its appearance inside a call on a 360 px phone. Fit-to-width alone would give 28% of the original scale before margins, controls or split view. Test those conditions rather than treating 28% as a measured display size. |
| Battery and responsiveness | **Inference.** Make the join screen lightweight, minimize idle animation, and test while a call is running. Chrome’s Android engineering report establishes that scrolling responsiveness is a real device constraint. It does not establish Spark’s battery or frame-rate performance. [Chromium Android scrolling report](https://blog.google/chromium/smoother-scrolling-how-we-halved-scroll-jank-in-chrome-on-android/) |

## Reading, language and accessibility

- **Evidence.** ASER’s Kerala digital assessment includes Malayalam prompts. That establishes the relevance of Malayalam in this context. It does not establish the preferred interface language or reading speed for Spark users. [ASER Kerala digital literacy](https://asercentre.org/wp-content/uploads/2022/12/Kerala-1.pdf#page=4)
- **Inference.** Preserve author-entered Malayalam and mixed-script content. Use Anek Malayalam with a compatible fallback, generous line height, natural wrapping, and native-reader review of conjuncts, chillus and vowel signs in both Latin-heavy and Malayalam-heavy sentences. Test PIN digits and English button labels in the same flow. Compare English and bilingual instructions with native readers before choosing a translation strategy. [Unicode South Asian scripts](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-12/) · [ASER Kerala digital literacy](https://asercentre.org/wp-content/uploads/2022/12/Kerala-1.pdf#page=4)
- **Evidence.** WCAG 2.2 AA includes normal-text contrast of 4.5:1, 3:1 for large text and applicable non-text contrast, no color-only meaning, 200% text resizing, and programmatically identifiable status messages. Its minimum target-size criterion is 24 CSS pixels with exceptions. The requested 48 px controls, 64 px tiles and 7:1 host-stage contrast are Spark design targets. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
- **Inference.** Keep A–D labels alongside color. Announce question, time milestones and result without reading every second. Pair sounds and haptics with visible states. Define reduced-motion support and a Calm mode in the next phase and verify that resizing or keyboard navigation preserves access to the main action. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

## Competitor workflows

**Evidence.** The rows describe published workflows. End-to-end host time, join time, device layouts under throttling, and comparative learning outcomes were not measured.

| Product | Host, join and answer | Feedback and game elements |
|---|---|---|
| Kahoot! | Host shares a session PIN, QR or link. A link bypasses PIN entry and a nickname or additional join step may follow. Questions on players’ devices should be verified for the mode used in a comparison test. | Use the projected reveal and player view as separate comparison surfaces. The research literature documents speed scoring, time pressure and fear of losing. Streak and music behavior across modes was not verified for this brief. [Kahoot join help](https://support.kahoot.com/hc/en-us/articles/360039890713-Kahoot-join-How-to-join-a-Kahoot-game) · [Wang and Tahir](https://doi.org/10.1016/j.compedu.2020.103818) |
| Wayground | Teachers choose a live session and its settings before sharing access. Compare teacher-led and student-paced modes separately. | The settings guide covers timer and leaderboard controls. Verify the exact on-phone feedback, streaks, and music in the selected mode rather than generalizing across modes. [Wayground session settings](https://help.wayground.com/support/solutions/articles/158000404930-navigate-session-settings) |
| Mentimeter | A teacher adds Quiz Competition slides to a presentation and shares the participation code or link. Participants respond on their devices. | The teacher can choose fixed or speed-weighted scoring, change response time, enable quiz music, and insert top-ten leaderboards at chosen points. These controls describe Quiz Competition slides. [Mentimeter quiz guide](https://help.mentimeter.com/en/articles/410463-how-to-create-a-quiz-competition) |
| Slido | A host creates and runs a quiz within an event. Participants join the event and answer questions on their devices. | The quiz guide describes a timer, question results and a leaderboard. Music and streak options were not verified. [Slido quiz guide](https://community.slido.com/interactive-poll-types-210/create-and-run-a-quiz-538) |

## Game elements and design implications

1. **Inference — make joining the only primary student action.** Give the PIN and link paths a clear entry point. In the waiting view, show the student’s name and explain what happens next. [Kahoot join help](https://support.kahoot.com/hc/en-us/articles/360039890713-Kahoot-join-How-to-join-a-Kahoot-game) · [ASER Kerala](https://asercentre.org/wp-content/uploads/2022/12/Kerala-1.pdf#page=4)
2. **Inference — design for interrupted attention.** Keep the full question and response state on the phone. After an interruption, describe the state the server actually confirms. Make joining, reconnecting and answer received visibly distinct. [Chrome Page Lifecycle](https://developer.chrome.com/docs/web-platform/page-lifecycle-api) · [Wang and Tahir](https://doi.org/10.1016/j.compedu.2020.103818)
3. **Inference — separate time from evaluation.** Show the remaining time clearly without task-obscuring movement. Keep points, streaks and ranking legible wherever the existing rules show them. Lead feedback with correctness and explanation. The evidence supports timing and speed as sources of stress for some students. It does not isolate the effects of Spark’s scores or streaks. [Wang and Tahir](https://doi.org/10.1016/j.compedu.2020.103818) · [Mentimeter quiz settings](https://help.mentimeter.com/en/articles/410463-how-to-create-a-quiz-competition)
4. **Inference — prioritize classroom interpretation.** On the teacher reveal, show the answer distribution, correct answer and explanation before the next action. Keep the timing controls and player count readable on a shared screen. [Wang and Tahir](https://doi.org/10.1016/j.compedu.2020.103818) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
5. **Assumption to test — celebration can help or distract.** Compare a short optional chime or success effect with quiet feedback. Ask whether it helps students recognize success or competes with speech. Test streak and rank presentation separately from sound. Competitor controls show these effects can be optional, but they do not establish a causal learning benefit. [Mentimeter quiz guide](https://help.mentimeter.com/en/articles/410463-how-to-create-a-quiz-competition)
6. **Inference — test Daylight in context.** Keep the approved palette and letter labels for the design phase. Verify each real color pairing, including selected and disabled states. Validate Malayalam wrapping, focus order and 200% zoom with actual quiz text. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Unicode South Asian scripts](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-12/)

## Open questions and field test

**Assumption to test.** Recruit two college lecturers, two tutors, two skills facilitators and six to eight learners. Include Malayalam-first and English-first readers, some shared phones, at least one low-memory device, and a participant who uses zoom or a screen reader. Start with adults and arrange appropriate consent before recruiting minors.

Run one practice lesson on Meet and one on Zoom. Have teachers sign in, open a quiz, share it in chat, interpret a reveal and find the CSV. Have students join by PIN and link, switch back to the call, return to an active question, submit, reconnect after a dropped connection, and explain their feedback. Compare quiet and standard feedback on separate rounds. Record completion, elapsed time to the first accepted answer, duplicate taps, rejoin success and any answer-state confusion. Treat these observations as formative, without claiming population-wide rates.

Still open for testing are actual browser contexts and phone memory profiles, network performance and data costs in target classes, Malayalam and Manglish preferences, whether ranks discourage participation, and how teachers judge the readability of the stage from a student phone.

## Server changes requested

No server changes are requested for this phase. Verify frontend recovery against the current server contract during the build. If a prototype needs a new state, include the missing state and the reason in the design review before proposing any server change.
