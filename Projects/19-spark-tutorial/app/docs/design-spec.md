# Spark by edge · Daylight design specification

5 December 2026 · Phase 2 review

## Layout and identity

Spark helps a teacher ask a question, see what the class understood, and continue the lesson. Use one centered join action on the homepage and distinct layouts for the phone, teacher workspace, and shared stage. Use the lowercase Sora 800 **spark** wordmark with a marigold four-point glint, followed by the Slate **by edge** lockup. Use “Spark” in running copy. Put “Student Participation And Real-time Knowledge” on the home footer only. Use the Spark icon in the manifest, favicon and social image.

The [research brief](research-brief.md) motivates full questions on phones, explicit recovery, optional effects, and legible stage reveals. These are design decisions for review. The existing quiz rules, API routes, events, and server files form the build baseline.

## Design tokens

| Role | Token and verified solid-color pairing |
|---|---|
| Background and surface | Mist `#F7F6FF`, White `#FFFFFF`. Ink `#16143A` reaches 16.38:1 and 17.57:1 respectively. |
| Selected | Lavender `#EEEBFF` with Ink, 15.03:1. Add a check or outline where the state affects an action. |
| Secondary text | Slate `#5A5880` on Mist, 6.23:1. Essential instructions use Ink and sit near their controls. |
| Primary | Violet `#5B3FE0` with White, 6.50:1. Pressed Violet `#4A2FC9`. Use a 3 px Violet focus ring with a 3 px gap. |
| Edges and accent | Divider `#E2DFF5` is decorative. Use `#716C9B` for interactive boundaries on White, 4.86:1. Arc `#CFC7FF` and Marigold `#F5A524` are decorative. |
| Correct | `#0F7A50` on `#E3F6EC`, 4.76:1. Pair with ✓ and “Correct”. |
| Not quite | Keep `#C8334F` for the icon or accent. Use Ink for result copy on `#FDE8EC`. The proposed red text on its tint misses 4.5:1 at 4.44:1. |
| Notice | Ink on `#FFE7A8`, 14.43:1. Use for temporary connection and availability notices. |
| Phone answer tiles | A Violet with White, 6.50:1. B `#0E7C86` with White, 4.95:1. C Marigold with Ink, 8.61:1, and `#C98410` border, 3.09:1 against White. D `#C2367A` with White, 5.12:1. All use letters A–D and a visible state marker. |
| Shared-stage answers | Use Ink on flat White or Lavender. Place answer colors beside the letter as a decorative swatch. This keeps the approved colors and meets 7:1 for stage text. Use Ink for stage status copy as well. |

Contrast ratios are calculations for the stated opaque colors. Recheck actual hover, disabled, focus, layered and adjacent states during implementation. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

| Context | Type and sizing |
|---|---|
| Student phone, 360 CSS px | 16 px page gutter, 16–18 px controls, 22–24 px questions, 28 px feedback heading. Answer tiles are at least 64 px tall and grow for wrapped text. At 200% zoom, allow vertical scrolling and preserve every control. |
| Teacher workspace | Fluid content up to 1120 px, editor up to 880 px. Use 32 px screen headings, 22 px section headings and 16–18 px body and controls. |
| Shared stage, 1280×720 | 44–56 px questions, 24 px minimum for labels and controls, 96–120 px lobby PIN. Use short on-screen labels and a safe bottom margin for call controls. Allow scrolling at zoom or when unusually long quiz content exceeds the normal stage. |

Use Sora 700/800 for headings and Anek Latin or Anek Malayalam for body, with Noto Sans Malayalam as fallback. Use 1.65 line height for Malayalam blocks and tabular figures for PINs, timers and scores. Use spacing of 4, 8, 12, 16, 24 and 32 px. Controls use 12 px radii, cards 20 px. Surfaces use borders and a restrained shadow only where an overlay needs separation.

## Components and states

| Component | Behavior |
|---|---|
| Buttons | Primary Violet, secondary White with boundary, destructive labeled in red. Hover strengthens surface, pressed deepens fill, focus draws the Violet ring, disabled stays readable. Loading disables duplicate submission and updates the label or status. On success or failure, restore the action and announce the result. Minimum 48 px target. |
| Inputs | White, permanent label, visible boundary. Hover emphasizes boundary. Focus uses the same ring. Disabled uses a muted surface. Errors retain typed values, add text linked to the field, and focus the first invalid field on submit. |
| Answer tiles | Letter and text remain visible through default, hover, focus, pressed and disabled states. Selection adds a visible marker. Pending is “Sending answer…”. Success is “Answer sent”. On an unconfirmed send, use “Couldn’t confirm your answer” and reflect the latest server state. |
| Chips and cards | Status chips use text with a tint. Selected controls add a check or border. Cards organize related information. Interactive cards use named controls with visible focus. Loading replaces only the affected content. Empty cards point to one useful action. |
| Toasts and connection bar | Announce routine updates politely. Keep actionable failures inline. “Reconnecting…” persists until the client reconnects. “Back online” appears briefly only after connection recovery. |
| Timer and progress | Show tabular time and current question number. Use text for “Paused” and “Time’s up”. Announce 10 s and 5 s once per question and avoid per-second live announcements. Time state follows the existing clock event. |

## Screen wireframes

Each sketch shows the first viewport. The action in square brackets is interactive. State text below each sketch is intended UI copy or build guidance.

### Home and PIN entry

```text
spark by edge                                  [Host a quiz]

                       Join a live quiz
              Enter the PIN from your teacher.
                         Game PIN
                         [ 000000 ]
                        [ Join quiz ]

         Student Participation And Real-time Knowledge
```

**Primary:** Join quiz. A valid six-digit PIN advances to the student join screen. Empty or invalid input shows “Enter a 6-digit PIN.” Teacher entry stays in the header. The student can complete PIN entry while the server wakes. Show server availability on the next screen.

### Teacher sign-in

```text
spark by edge                         [Student? Join with a PIN]
                        Teacher sign-in
                       [Google button]
                              or
                    Email       [        ]
                    Password    [        ]
                   [ Sign in with email ]
                      [Create an account]
```

**Primary:** Google’s official outline button, first and at least 200 px wide on a flat White card. Render to available card width within the provider’s supported limit and keep the personalized account chooser visible. If Google is unavailable, keep email usable. “Signing in…” is pending. Put server errors near the form. Put the student link above the card on phones.

### Teacher sign-up

```text
                   Create a teacher account
                       [Google button]
                              or
                    Name     [          ]
                    Email    [          ]
                    Password [          ]
                       [Create account]
                       [Back to sign-in]
```

**Primary:** Create account or use Google. Show “Creating account…” while pending. Keep name and email visible when validation fails. On reconnect, let the teacher try again if the result is unknown.

### Teacher library

```text
spark by edge                                     [Sign out]
Your quizzes                             [New quiz] [Generate with AI]
Photosynthesis · 5 questions              [Host] [Edit] [Delete]
```

**Primary:** Host on a quiz row. Empty state uses “Create your first quiz” with New quiz. Loading says “Loading quizzes…”. A loading failure shows “Couldn’t load your quizzes” with Retry. Keep delete confirmation before the existing action.

### AI quiz form

```text
[Quizzes]                      Generate a quiz
Topic [                         ]
Lesson notes [                  ]
Learner level [ ]   Difficulty [ ]   Language [ ]
Questions [ ]
[Generate draft]
```

**Primary:** Generate draft. Preserve the existing mode, limits and languages. “Generating draft…” leaves input visible. If AI is unavailable, explain that state in the form and link to New quiz. Retry retains the prompt.

### Editor and AI draft review

```text
[Quizzes]                 5 questions          [Add question] [Save quiz]
Quiz title [                                          ]
Question 1                        [20 sec] [Move up] [Remove]
Question text [                                       ]
[A] [Answer text]                         [B ✓] [Answer text]
[C] [Optional answer]                     [D]   [Optional answer]
Explanation [                                          ]
```

**Primary:** Save quiz. Draft review uses the same editor with “Review the draft before saving.” Keep question order, time, explanation and correct answer editable. Stack option fields on narrow screens. Keep changes in the existing draft state on save failure or reconnect. Empty or invalid questions point to the relevant field.

### Host lobby

```text
spark       Photosynthesis                         [End game]
Join at the address shown below                    [QR]
123 456                                            [Copy invite]
12 joined
[Players and existing remove controls]              [Start · Space]
```

**Primary:** Start. Before anyone joins show “Waiting for students” and disable Start. Copy invite confirms success or leaves the selectable link. Failed host creation stays in the library. On resume, show only the lobby state confirmed by the server.

### Get-ready

```text
Question 2 of 5                                   [End game]
                         Get ready
                             3
                     Question preview for host
```

**Primary:** Wait for the existing automatic transition. Use a stable number layout and an accessible “Get ready” announcement. A reconnect waits for the next state the server sends.

### Host question

```text
Question 2 of 5                 10 s                8 of 12 answered
                     Which part absorbs light?
[A  Leaf]                                      [B  Root]
[C  Stem]                                      [D  Flower]
[Pause]                      [+15 s]           [Show answer · Space]
```

**Primary:** Show answer. Preserve Pause and +15 s and their existing shortcuts. A paused clock reads “Paused” and Pause becomes Resume. Counts show only the received aggregate. Connection loss shows a notice and waits for restored state.

### Host reveal

```text
Question 2 of 5                                   [Next · Space]
                         67% correct
✓ A  Leaf              ███████████   8
  B  Root              ████          3    Common mistake
  C  Stem              █             1
  D  Flower                          0
Explanation
```

**Primary:** Next, or “Leaderboard” when the existing cadence calls for it. Keep the existing response-count sorting and common-mistake behavior. With no answers show “No answers received.” If no explanation was authored, preserve the rest of the reveal layout.

### Leaderboard

```text
After question 3 of 5                           [Next question · Space]
                              Leaderboard
1   Player name                                          2,780
2   Player name                                          2,600
…   Up to the top five
```

**Primary:** Next question. Preserve visible ranks and scores where the app sends them. Empty data shows “No scores yet”. On reconnect, use the available reveal and leaderboard data.

### Host final

```text
Quiz finished                                  [Back to quizzes]
                           Final standings
               2nd             1st             3rd
               Name            Name            Name
               Score           Score           Score
             [Download results CSV]
```

**Primary:** Download results CSV. Keep the existing row fields and escaping. If the CSV can’t be prepared, surface “Couldn’t prepare the results file.” The final view remains usable with animation off.

### Student join

```text
spark by edge
Join your class
Game PIN [123456] [Edit]
Name or nickname [                 ]
[Join quiz]
```

**Primary:** Join quiz. A PIN from a link stays visible and can be corrected. “Joining…” precedes the acknowledgement. Invalid PIN and duplicate name display the server message as text. If a restore attempt fails, show this form with a clear next action.

### Student waiting

```text
You’re in, Anu
12 joined
Waiting for your teacher to start.
[Existing reactions where available]
```

**Primary:** Wait. Show “Reconnecting…” while offline. Display “Back online” after recovery without implying a room was restored until join succeeds.

### Student question

```text
Question 2 of 5                  10 s
Which part absorbs light?
[A  Leaf                         ]
[B  Root                         ]
[C  Stem                         ]
[D  Flower                       ]
```

**Primary:** Pick an answer. Stack full-width tiles and preserve A–D and 1–4 shortcuts. Announce the question once. If time closes before delivery, wait for the authoritative outcome.

### Student answer sent

```text
✓ Answer sent
Your answer
A  Leaf
Waiting for the reveal.
```

**Primary:** Wait. Pending copy is “Sending answer…”. An unconfirmed answer gets a distinct message. On reconnect, a confirmed locked state shows “Answer sent” even if the choice itself is unavailable.

### Student feedback

```text
✓ Correct!         ✕ Not quite         Time’s up
+960 points        Correct answer      No answer this time.
Explanation        Your answer         Correct answer
                   Explanation         Explanation
          2 of 3 correct so far · Current score
```

**Primary:** Read the result while waiting for the next question. Use neutral styling for timeout. Show explanation when provided and render private progress, rank and streak only where supplied by the existing experience. If the result arrives after reconnection, give it the same text announcement without replaying effects.

### Student final

```text
Quiz finished
Your score
2,780 points
Rank and podium where available
[Back to Spark]
```

**Primary:** Back to Spark. Show the received score and rank. No fabricated score if the result is unavailable. If the host ends the room, show the existing ended state with a safe way back.

## Motion, sound and haptics

Use CSS motion on transform and opacity only. Question text renders immediately without motion. Audio remains synthesized and activation-gated. Quiet and Calm controls should be easy to find before class.

| Trigger | Motion | Sound and haptic |
|---|---|---|
| Enter a view | Controls may fade in over 140 ms, ease-out. Keep question text static. | Silent. |
| Tap or press | 80 ms scale response, ease-out. | Optional quiet click, up to 80 ms. No vibration for routine navigation. |
| Countdown and time milestones | Update digits with stable positioning. | Optional short ticks, up to 100 ms, after activation. Matching visual and spoken state. |
| Accepted answer | One check mark appears, with optional 120 ms fade. | Soft Spark chime, up to 180 ms. Short optional vibration on supported phones after activation. |
| Correct reveal | One optional 300 ms celebration on the screen, transform and opacity only. | One quiet Spark chime, up to 320 ms. No added vibration. |
| Not quite, timeout, disconnect | Stable text and status marker. | Silent, with no celebration. |
| Leaderboard and final | Static scores by default, one optional 300 ms final celebration. | Optional 320 ms chime once. Host music defaults off and remains user-controlled. |

With reduced motion, skip visual animation, confetti and count-up. In Calm mode, also silence effects and music and disable vibration. Apply these checks before starting JS effects, and stop an active effect if the setting changes. Restore or replay events quietly.

## Build and verification

Work on a new branch with reviewable steps. Keep vanilla HTML, CSS and JS and preserve every existing event, payload, route and rule. Group interface strings for a later native Malayalam translation. Use the existing sound controls and local preferences as integration points. Screenshot every specified screen during the build.

Verify a 1280×720 host and three 360×800 student tabs through join, late join, tab closure, recovery, wrong answer, timeout, reveal, leaderboard and final. Check 360×640 and 200% zoom for reachable controls. Run mobile Lighthouse on student join with accessibility ≥95 and performance ≥85. Check the ≤150 KB transfer budget excluding fonts. Profile reveal and feedback under 4× CPU throttling and Slow 4G for tasks over 50 ms. Check focus, TalkBack or a comparable screen reader, paused timing, CSV parity, quiet recovery and Calm mode. Record observed outcomes and regressions in the build report.

## Server changes requested

- Persistent final-room recovery and the exact submitted answer after reopening would require server state the current reconnect payload does not always provide. The frontend will describe only the confirmed state during this build.
- Teacher reporting beyond the existing standings and CSV would require additional server data and a separate decision.

This document is the Phase 2 approval deliverable.
