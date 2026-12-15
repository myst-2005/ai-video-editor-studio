"""Generate the native OpenMotion/HyperFrames source for the SPARK reel into om/.
usage: python -I tools/build.py        (writes om/index.html + om/compositions/*.html)
"""
import pathlib, json

ROOT = pathlib.Path(__file__).resolve().parent.parent
OM = ROOT / "om"
(OM / "compositions").mkdir(parents=True, exist_ok=True)

A = "assets/imported/"
# Namitha takes (ElevenLabs YC7kIECPG5vM2RiP22Rd, eleven_v3, atempo 1.12) — Nazil ids kept in tools/build_nazil.py
VO = ["bfd0e30f-925b-4aab-9963-a4559ece6972", "857b4ac8-c27c-42ba-a56d-5f9d11da069d",
      "78f4e3f3-ebd2-4baf-a9d5-775e533a8ff7", "e8a7f5b4-0851-45a2-afe5-8c1a1cfa6daa",
      "0270ca26-7b75-4c07-82c5-3efb5b1cf341", "df57ed65-530a-4387-b462-1ee131f8d9c4",
      "f4530d07-b06b-47e8-abc1-8e392977a4b5", "7e62daf5-4acc-4281-a163-97392cd6e0b9",
      "f86e3353-67a5-446a-a2db-88c9d54d0453"]
VO_START = [0.4, 5.5, 9.3, 14.7, 17.9, 20.4, 28.0, 32.9, 38.0]
VO_DUR = [4.8, 3.44, 5.04, 2.4, 1.84, 7.12, 4.4, 4.32, 4.08]
MUSIC = "24c77413-9b18-433c-95da-a8fc443efdeb"
SFX = {"pop": "bd86bbad-dec0-425a-aef2-2ffff95e668e", "mute": "97e01352-cb4d-4983-8439-a220af596d22",
       "whoosh": "daaac393-2075-4e3a-8b1a-bf4c26912c43", "tap": "fa246f64-c3c3-4972-9670-520f36a5e33b",
       "rise": "aee90d6c-1463-4872-8745-9bdeb3aa14a1", "ding": "731558c5-9f1b-41a8-b51b-baa7a6f5bd1a",
       "spark": "3f2ea6bc-2521-41f2-97f6-3809b4be82dd"}
SFX_DUR = {"pop": 0.6, "mute": 1.48, "whoosh": 0.8, "tap": 0.48, "rise": 1.6, "ding": 1.0, "spark": 1.36}
# (name, abs start, volume)
SFX_CUES = [("pop", 6.36, 0.5), ("pop", 6.6, 0.45), ("mute", 8.45, 0.6), ("whoosh", 16.05, 0.45),
            ("spark", 18.5, 0.6), ("whoosh", 20.35, 0.35), ("pop", 23.15, 0.4),
            ("tap", 25.8, 0.6), ("tap", 26.1, 0.6), ("tap", 26.45, 0.6), ("pop", 26.6, 0.45),
            ("whoosh", 27.95, 0.35), ("rise", 29.3, 0.4), ("ding", 31.0, 0.5),
            ("pop", 32.95, 0.45), ("pop", 36.35, 0.4), ("whoosh", 37.95, 0.35), ("ding", 41.4, 0.4)]
TOTAL = 44.5
SCENES = [("problem", 0.0, 17.9), ("reveal", 17.9, 2.5), ("how", 20.4, 7.6),
          ("results", 28.0, 10.0), ("ending", 38.0, 6.5)]

FONTS = """
    @font-face { font-family: "Instrument Serif"; src: url("fonts/InstrumentSerif-Regular.ttf") format("truetype"); font-weight: 400; font-style: normal; }
    @font-face { font-family: "Instrument Serif"; src: url("fonts/InstrumentSerif-Italic.ttf") format("truetype"); font-weight: 400; font-style: italic; }
    @font-face { font-family: "Source Sans 3"; src: url("fonts/SourceSans3-Variable.ttf") format("truetype"); font-weight: 200 900; font-style: normal; }"""

TOKENS = """
    #root {
      --bg: #171D1E; --deep: #102426; --card: #1E2729; --card2: #233033; --line: #34413F;
      --text: #EBF0EC; --muted: #A9BDB7; --mint: #A1E6CD; --ink: #102426;
      --peach: #F0B58D; --bar: #79B98A; --track: #2F3B3C; --live: #FF8A7A;
      position: absolute; inset: 0; overflow: hidden;
      font-family: "Source Sans 3", sans-serif; color: var(--text);
    }
    #root .serif { font-family: "Instrument Serif", serif; font-weight: 400; letter-spacing: -0.01em; }
    #root .abs { position: absolute; }"""

_hf = [0]
def hf(prefix):
    return ""


def scene(cid, w_style, body, script):
    return f"""<template>
  <style>{FONTS}
{TOKENS}
{w_style}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" {hf(cid)}>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

MUTE_SVG = ('<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 11 5.7M19 11a7 7 0 0 1-.6 2.8"/>'
            '<path d="M12 18v3"/><path d="M3 3l18 18"/></svg>')
MIC_SVG = ('<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor" stroke-width="2" '
           'stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/></svg>')

# ---------------------------------------------------------------- scene 1: problem (0–17.9)
INITIALS = ["AR", "FN", "JM", "SK", "AV", "NS", "RM", "HB", "MT", "DK", "AJ", "LS", "VP", "SR", "NK",
            "AF", "GM", "RS", "TJ", "IK", "PA", "SV", "MR", "KA", "BN", "AS", "YM", "ZH", "EP", "CJ"]
YES = {8: 6.36, 21: 6.6}          # tile index -> time "Yes ma'am"
QMARKS = [(3, 10.9), (14, 11.0), (26, 11.1), (6, 12.0), (17, 12.1), (29, 12.2), (1, 13.3), (11, 13.4), (24, 13.5)]
GX, GY, TW, TH, GAP = 90, 752, 140, 92, 12
CX, CY = 540, 900                 # convergence point = reveal dot


def tile_pos(i):
    r, c = divmod(i, 6)
    return GX + c * (TW + GAP), GY + r * (TH + 10)


def build_problem():
    tiles = []
    for i, ini in enumerate(INITIALS):
        x, y = tile_pos(i)
        yes = (f'\n        <div class="p-yes" data-layout-allow-overflow id="p-yes{i}" {hf("problem")}>Yes ma\'am</div>' if i in YES else "")
        tiles.append(f"""      <div class="p-tile abs" id="p-t{i}" style="left:{x}px;top:{y}px" {hf("problem")}>
        <span class="p-ini" data-layout-ignore {hf("problem")}>{ini}</span>
        <span class="p-mute" id="p-m{i}" {hf("problem")}></span>
        <span class="p-q" id="p-q{i}" data-layout-ignore {hf("problem")}>?</span>{yes}
      </div>""")
    body = f"""    <!-- ===== SCENE 1 · PROBLEM: the online class goes quiet ===== -->
    <div class="p-meta abs" id="p-meta" {hf("problem")}><span class="p-live" {hf("problem")}></span>LIVE · Class 8 Science · Online class<span class="p-incall" {hf("problem")}>32 in call</span></div>

    <!-- headline lines (one per voice line) -->
    <div class="p-hook abs serif" data-layout-allow-overlap id="p-hook1" {hf("problem")}>“Ellarkkum manassilaayo?”</div>
    <div class="p-sub abs" id="p-hook1en" {hf("problem")}>Did everyone understand?</div>
    <div class="p-hook abs serif" data-layout-allow-overlap id="p-hook2" {hf("problem")}>Aa silence-inte artham?</div>
    <div class="p-hook abs serif" data-layout-allow-overlap id="p-hook3" {hf("problem")}>Ariyathe… next topic.</div>

    <!-- teacher tile -->
    <div class="p-teacher abs" id="p-teacher" {hf("problem")}>
      <div class="p-ring" id="p-ring" {hf("problem")}></div>
      <div class="p-avatar serif" id="p-avatar" {hf("problem")}>AT</div>
      <div class="p-name" {hf("problem")}><span class="p-mic" id="p-mic" {hf("problem")}>{MIC_SVG}</span>Anitha teacher</div>
      <div class="p-count" id="p-count" {hf("problem")}><b {hf("problem")}>2</b> / 32 replied</div>
      <div class="p-next" id="p-next" {hf("problem")}>Next topic →</div>
    </div>

    <!-- 30 student tiles -->
{chr(10).join(tiles)}

    <!-- what the silence could mean -->
    <div class="p-qpanel abs" id="p-qpanel" {hf("problem")}></div>
    <div class="p-qline abs serif" data-layout-allow-overlap id="p-ql1" style="top:770px" {hf("problem")}>Manassilaayo?</div>
    <div class="p-qline abs serif" data-layout-allow-overlap id="p-ql2" style="top:925px" {hf("problem")}>Confused aano?</div>
    <div class="p-qline abs serif" data-layout-allow-overlap id="p-ql3" style="top:1080px" {hf("problem")}>Chodikkan madiyaano?</div>

    <!-- the seed that becomes the spark -->
    <div class="p-dot abs" id="p-dot" {hf("problem")}></div>"""

    style = f"""
    #p-meta {{ left: 90px; top: 292px; width: 900px; font-size: 28px; color: var(--muted); letter-spacing: 0.02em; display: flex; align-items: center; }}
    .p-live {{ width: 14px; height: 14px; border-radius: 50%; background: var(--live); margin-right: 14px; }}
    .p-incall {{ margin-left: auto; }}
    .p-hook {{ left: 90px; top: 326px; width: 900px; font-size: 86px; line-height: 1.0; opacity: 0; }}
    #p-hook1 {{ opacity: 1; }}
    .p-sub {{ left: 92px; top: 418px; font-size: 30px; font-style: italic; color: var(--muted); }}
    .p-teacher {{ left: 90px; top: 478px; width: 900px; height: 252px; border-radius: 22px; background: var(--card2);
                 border: 3px solid var(--line); overflow: hidden; }}
    .p-avatar {{ position: absolute; left: 385px; top: 36px; width: 130px; height: 130px; border-radius: 50%;
                 background: var(--peach); color: var(--ink); font-size: 64px; display: flex; align-items: center; justify-content: center; }}
    .p-ring {{ position: absolute; left: 375px; top: 26px; width: 150px; height: 150px; border-radius: 50%; border: 4px solid var(--mint); opacity: 0; }}
    .p-name {{ position: absolute; left: 24px; bottom: 20px; font-size: 28px; font-weight: 600; display: flex; align-items: center; gap: 8px; }}
    .p-mic {{ color: var(--mint); display: flex; }}
    .p-count {{ position: absolute; right: 22px; top: 20px; padding: 8px 18px; border-radius: 999px; background: var(--deep);
                border: 2px solid var(--line); font-size: 28px; color: var(--muted); opacity: 0; }}
    .p-count b {{ color: var(--mint); }}
    .p-next {{ position: absolute; right: 22px; bottom: 18px; padding: 10px 22px; border-radius: 8px; background: var(--mint);
               color: var(--ink); font-size: 30px; font-weight: 700; opacity: 0; }}
    .p-tile {{ width: {TW}px; height: {TH}px; border-radius: 14px; background: var(--card); border: 2px solid var(--line);
               display: flex; align-items: center; justify-content: center; }}
    .p-ini {{ font-size: 34px; font-weight: 600; color: var(--muted); }}
    .p-mute {{ position: absolute; right: 8px; bottom: 6px; width: 30px; height: 30px; opacity: 0;
               background: url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%23FF8A7A%27 stroke-width=%272%27 stroke-linecap=%27round%27%3E%3Crect x=%279%27 y=%273%27 width=%276%27 height=%2711%27 rx=%273%27/%3E%3Cpath d=%27M5 11a7 7 0 0 0 11 5.7M19 11a7 7 0 0 1-.6 2.8M12 18v3M3 3l18 18%27/%3E%3C/svg%3E") center / contain no-repeat; }}
    .p-q {{ position: absolute; left: 10px; top: 2px; font-family: "Instrument Serif", serif; font-size: 52px; color: var(--peach); opacity: 0; }}
    .p-yes {{ position: absolute; left: 50%; top: -30px; white-space: nowrap; padding: 6px 14px; border-radius: 10px; background: var(--mint);
              color: var(--ink); font-size: 28px; font-weight: 700; opacity: 0; }}
    .p-qpanel {{ left: 70px; top: 740px; width: 940px; height: 524px; border-radius: 28px; background: rgba(16,36,38,0.94); opacity: 0; }}
    .p-qline {{ left: 90px; width: 900px; text-align: center; font-size: 104px; line-height: 1.1; opacity: 0; }}
    .p-dot {{ left: {CX - 14}px; top: {CY - 14}px; width: 28px; height: 28px; border-radius: 50%; background: var(--mint);
              box-shadow: 0 0 40px 12px rgba(161,230,205,0.55); opacity: 0; }}"""

    yes_js = "\n".join(
        f"""    tl.fromTo("#p-t{i}", {{ borderColor: "#34413F" }}, {{ borderColor: "#A1E6CD", duration: 0.2 }}, {t});
    tl.fromTo("#p-yes{i}", {{ opacity: 0, xPercent: -50, y: 16, scale: 0.7 }}, {{ opacity: 1, xPercent: -50, y: 0, scale: 1, duration: 0.35, ease: "back.out(2.2)" }}, {t});
    tl.to("#p-yes{i}", {{ opacity: 0, duration: 0.3 }}, 8.3);""" for i, t in YES.items())
    others = [i for i in range(30) if i not in YES]
    mute_js = "\n".join(
        f'    tl.fromTo("#p-m{i}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }}, {8.45 + k * 0.025:.3f});'
        for k, i in enumerate(others))
    q_js = "\n".join(
        f'    tl.fromTo("#p-q{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {t});' for i, t in QMARKS)
    conv_js = "\n".join(
        f'    tl.to("#p-t{i}", {{ x: {CX - (tile_pos(i)[0] + TW / 2):.0f}, y: {CY - (tile_pos(i)[1] + TH / 2):.0f}, scale: 0.12, opacity: 0, duration: 1.05, ease: "power3.in" }}, {16.25 + (abs(i % 6 - 2.5) + abs(i // 6 - 2)) * 0.03:.3f});'
        for i in range(30))
    dim = json.dumps([f"#p-t{i}" for i in others])
    script = f"""    const DIM = {dim};
    // --- hook on frame 0; teacher speaks 0.4–5.2
    tl.fromTo("#p-hook1", {{ opacity: 1, y: 0 }}, {{ opacity: 1, y: 0, duration: 0.01 }}, 0);
    tl.fromTo("#p-ring", {{ opacity: 0, scale: 1 }}, {{ opacity: 0.9, scale: 1.08, duration: 0.45, repeat: 9, yoyo: true, ease: "sine.inOut" }}, 0.4);
    tl.to("#p-ring", {{ opacity: 0, duration: 0.3 }}, 5.0);
    tl.fromTo("#p-teacher", {{ borderColor: "#34413F" }}, {{ borderColor: "#A1E6CD", duration: 0.3 }}, 3.9);
    tl.to("#p-teacher", {{ borderColor: "#34413F", duration: 0.4 }}, 5.2);
    tl.fromTo("#p-hook1", {{ scale: 1 }}, {{ scale: 1.04, transformOrigin: "left center", duration: 0.5, ease: "power2.out", immediateRender: false }}, 4.0);
    // --- two answer, thirty mute
{yes_js}
    tl.fromTo("#p-count", {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, 7.0);
    tl.to(DIM, {{ opacity: 0.4, duration: 0.6, stagger: 0.012 }}, 8.45);
    tl.to("#p-mic", {{ color: "#FF8A7A", duration: 0.3 }}, 8.45);
{mute_js}
    // --- what does the silence mean
    tl.to(["#p-hook1", "#p-hook1en"], {{ opacity: 0, y: -20, duration: 0.35 }}, 9.25);
    tl.fromTo("#p-hook2", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 9.4);
    tl.fromTo("#p-qpanel", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 10.4);
{q_js}
    tl.fromTo("#p-ql1", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, 10.8);
    tl.to("#p-ql1", {{ opacity: 0.35, duration: 0.3 }}, 11.85);
    tl.fromTo("#p-ql2", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, 11.9);
    tl.to("#p-ql2", {{ opacity: 0.35, duration: 0.3 }}, 13.05);
    tl.fromTo("#p-ql3", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, 13.1);
    // --- she moves on: everything collapses into one dot
    tl.to(["#p-hook2", "#p-qpanel", "#p-ql1", "#p-ql2", "#p-ql3"], {{ opacity: 0, duration: 0.35 }}, 14.55);
    tl.fromTo("#p-hook3", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 14.75);
    tl.fromTo("#p-next", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }}, 15.75);
    tl.to("#p-teacher", {{ x: -1100, duration: 0.6, ease: "power3.in" }}, 16.05);
    tl.to("#p-teacher", {{ opacity: 0, duration: 0.05 }}, 16.62);
    tl.to(["#p-meta", "#p-hook3"], {{ opacity: 0, duration: 0.4 }}, 16.6);
{conv_js}
    tl.fromTo("#p-dot", {{ opacity: 0, scale: 0.2 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }}, 17.05);
    tl.to("#p-dot", {{ scale: 0.8, duration: 0.32, ease: "sine.inOut" }}, 17.56);"""
    return scene("problem", style, body, script)


# ---------------------------------------------------------------- scene 2: reveal (17.9–20.4)
def build_reveal():
    rays = "\n".join(f'    <div class="r-ray abs" id="r-ray{k}" style="transform: rotate({k * 45}deg)" {hf("reveal")}><i {hf("reveal")}></i></div>' for k in range(8))
    letters = "".join(f'<span class="r-l" {hf("reveal")}>{ch}</span>' for ch in "S.P.A.R.K.")
    body = f"""    <!-- ===== SCENE 2 · REVEAL: the dot sparks into the product name ===== -->
    <div class="r-dot abs" id="r-dot" {hf("reveal")}></div>
    <div class="r-ringw abs" id="r-ringw" {hf("reveal")}></div>
{rays}
    <div class="r-word abs serif" id="r-word" {hf("reveal")}>{letters}</div>
    <div class="r-by abs" id="r-by" {hf("reveal")}>by <b {hf("reveal")}>edge</b></div>
    <div class="r-acr abs" id="r-acr" {hf("reveal")}><b {hf("reveal")}>S</b>tudent <b {hf("reveal")}>P</b>articipation <b {hf("reveal")}>A</b>nd <b {hf("reveal")}>R</b>eal-time <b {hf("reveal")}>K</b>nowledge</div>"""
    style = f"""
    .r-dot {{ left: {CX - 14}px; top: {CY - 14}px; width: 28px; height: 28px; border-radius: 50%; background: var(--mint);
              box-shadow: 0 0 40px 12px rgba(161,230,205,0.55); }}
    .r-ringw {{ left: {CX - 60}px; top: {CY - 60}px; width: 120px; height: 120px; border-radius: 50%; border: 3px solid var(--mint); opacity: 0; }}
    .r-ray {{ left: {CX - 2}px; top: {CY - 160}px; width: 4px; height: 160px; transform-origin: 2px 160px; }}
    .r-ray i {{ display: block; width: 4px; height: 70px; border-radius: 4px; background: var(--mint); opacity: 0; }}
    .r-word {{ left: 0; top: 770px; width: 1080px; text-align: center; font-size: 200px; line-height: 1; white-space: nowrap; }}
    .r-l {{ display: inline-block; opacity: 0; }}
    .r-by {{ left: 0; top: 990px; width: 1080px; text-align: center; font-size: 46px; color: var(--muted); letter-spacing: 0.06em; opacity: 0; }}
    .r-by b {{ color: var(--text); font-weight: 700; letter-spacing: 0; }}
    .r-acr {{ left: 90px; top: 1100px; width: 900px; text-align: center; font-size: 36px; line-height: 1.35; color: var(--muted); opacity: 0; }}
    .r-acr b {{ color: var(--mint); font-weight: 800; }}"""
    script = """    // dot holds, then bursts at 0.6 (abs 18.5) as the voice says "Spark"
    tl.fromTo("#r-dot", { scale: 0.8, opacity: 1 }, { scale: 1.25, duration: 0.5, ease: "sine.inOut" }, 0);
    tl.to("#r-dot", { scale: 4, opacity: 0, duration: 0.35, ease: "power2.out" }, 0.6);
    tl.fromTo("#r-ringw", { scale: 0.2, opacity: 1 }, { scale: 9, opacity: 0, duration: 0.9, ease: "power2.out" }, 0.6);
    tl.fromTo(".r-ray i", { opacity: 1, y: 110 }, { opacity: 0, y: -120, duration: 0.6, ease: "power3.out" }, 0.62);
    tl.fromTo(".r-l", { opacity: 0, y: 60, rotationX: -70 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.45, stagger: 0.045, ease: "back.out(1.7)" }, 0.78);
    tl.fromTo("#r-by", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, 1.4);
    tl.fromTo("#r-acr", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, 1.25);
    tl.to(["#r-word", "#r-by", "#r-acr"], { y: -40, opacity: 0, duration: 0.25, ease: "power2.in" }, 2.25);"""
    return scene("reveal", style, body, script)


LOCKUP = '<div class="lock abs" id="{p}-lock" {h}><span class="serif lock-w" {h2}>S.P.A.R.K.</span><span class="lock-by" {h3}>by <b {h4}>edge</b></span></div>'
LOCK_STYLE = """
    .lock { left: 90px; top: 228px; display: flex; align-items: baseline; gap: 14px; }
    .lock-w { font-size: 50px; }
    .lock-by { font-size: 28px; color: var(--muted); letter-spacing: 0.08em; text-transform: uppercase; }
    .lock-by b { color: var(--text); text-transform: none; letter-spacing: 0; font-size: 28px; }
    .h { left: 90px; top: 300px; width: 900px; font-size: 64px; line-height: 1.04; opacity: 0; }"""


def lockup(p):
    return LOCKUP.format(p=p, h=hf(p), h2=hf(p), h3=hf(p), h4=hf(p))


# ---------------------------------------------------------------- scene 3: how (20.4–28.0)
def build_how():
    digits = "".join(f'<span class="w-d" {hf("how")}>{d}</span>' for d in "482913")
    phones = []
    taps = [("A", 5.4), ("B", 5.7), ("A", 6.05)]
    for k in range(3):
        btns = "".join(
            f'<div class="w-btn" id="w-b{k}{o}" {hf("how")}><b {hf("how")}>{o}</b>{lbl}</div>'
            for o, lbl in (("A", "Leaf"), ("B", "Root"), ("C", "Stem")))
        phones.append(f"""    <div class="w-phone abs" data-layout-ignore id="w-ph{k}" style="left:{90 + k * 315}px" {hf("how")}>
      <div class="w-notch" {hf("how")}></div>
      <div class="w-qn" {hf("how")}>Question 1 of 5</div>
      <div class="w-qt serif" {hf("how")}>Which part of a plant absorbs light?</div>
      {btns}
      <div class="w-tapc" id="w-tap{k}" style="left:100px;top:{153 + {"A": 0, "B": 1, "C": 2}[taps[k][0]] * 68}px" {hf("how")}></div>
      <div class="w-sent" id="w-sent{k}" {hf("how")}>Answer sent ✓</div>
    </div>""")
    travel = "\n".join(f'    <div class="w-fly abs" id="w-fly{k}" {hf("how")}></div>' for k in range(3))
    body = f"""    <!-- ===== SCENE 3 · HOW: PIN → phones → answers, no account ===== -->
    <div class="h abs serif" id="w-h1" {hf("how")}>Class-inte naduvil, oru quick live quiz.</div>
    <div class="h abs serif" id="w-h2" {hf("how")}>PIN share cheythaal mathi.</div>
    <div class="h abs serif" id="w-h3" {hf("how")}>Students phone-il answer cheyyum.</div>

    <!-- teacher's screen -->
    <div class="w-screen abs" id="w-screen" {hf("how")}>
      <div class="w-lbl" {hf("how")}><span class="w-live" {hf("how")}></span>Live quiz · Class 8 Science</div>
      <div class="w-join" {hf("how")}>Join with PIN</div>
      <div class="w-pin" id="w-pin" {hf("how")}>{digits}</div>
      <div class="w-share" id="w-share" {hf("how")}>Shared in class chat ✓</div>
    </div>

{travel}
{chr(10).join(phones)}
    <div class="w-tag abs" id="w-tag" {hf("how")}>No account needed</div>"""
    style = LOCK_STYLE + """
    .w-screen { left: 90px; top: 462px; width: 900px; height: 340px; border-radius: 22px; background: var(--card);
                border: 2px solid var(--line); padding: 34px 44px; opacity: 0; }
    .w-lbl { font-size: 28px; color: var(--muted); display: flex; align-items: center; }
    .w-live { width: 12px; height: 12px; border-radius: 50%; background: var(--mint); margin-right: 12px; }
    .w-join { margin-top: 20px; font-size: 30px; font-weight: 700; color: var(--mint); letter-spacing: 0.04em; text-transform: uppercase; }
    .w-pin { margin-top: 6px; font-size: 150px; font-weight: 700; letter-spacing: 0.06em; line-height: 1; white-space: nowrap; }
    .w-d { display: inline-block; opacity: 0; }
    .w-d:nth-child(3) { margin-right: 40px; }
    .w-share { position: absolute; right: 30px; top: 28px; padding: 8px 18px; border-radius: 8px; background: var(--deep);
               border: 2px solid var(--mint); color: var(--mint); font-size: 28px; font-weight: 700; opacity: 0; }
    .w-phone { top: 850px; width: 270px; height: 400px; border-radius: 36px; background: #0E1617; border: 3px solid #3E4B4C;
               padding: 44px 18px 18px; opacity: 0; overflow: hidden; }
    .w-notch { position: absolute; left: 95px; top: 12px; width: 80px; height: 14px; border-radius: 8px; background: #2A3536; }
    .w-qn { font-size: 22px; color: var(--muted); }
    .w-qt { margin: 6px 0 14px; font-size: 32px; line-height: 1.05; }
    .w-btn { position: relative; height: 58px; margin-bottom: 10px; border-radius: 10px; border: 2px solid var(--line); background: var(--card2);
             display: flex; align-items: center; gap: 12px; padding: 0 14px; font-size: 28px; font-weight: 600; }
    .w-btn b { width: 36px; height: 36px; border-radius: 8px; background: var(--deep); color: var(--mint); font-size: 22px;
               display: flex; align-items: center; justify-content: center; }
    .w-tapc { position: absolute; width: 70px; height: 70px; border-radius: 50%; background: rgba(161,230,205,0.45); opacity: 0; }
    .w-sent { position: absolute; left: 18px; right: 18px; bottom: 18px; text-align: center; padding: 10px 0; border-radius: 10px;
              background: var(--mint); color: var(--ink); font-size: 26px; font-weight: 700; opacity: 0; }
    .w-fly { left: 520px; top: 690px; width: 22px; height: 22px; border-radius: 50%; background: var(--mint);
             box-shadow: 0 0 24px 6px rgba(161,230,205,0.6); opacity: 0; }
    .w-tag { left: 50%; top: 796px; padding: 14px 32px; border-radius: 999px; background: var(--mint); color: var(--ink);
             font-size: 40px; font-weight: 800; white-space: nowrap; opacity: 0; box-shadow: 0 10px 40px rgba(0,0,0,0.45); }"""
    btn_y = {"A": 0, "B": 1, "C": 2}
    tap_js = []
    for k, (o, t) in enumerate(taps):
        # tap circle sits over the chosen button (button top = 44 + 18(qn) + ~104(qt) offsets measured ≈ 170 + idx*78)
        ty = 172 + btn_y[o] * 78
        tap_js.append(f"""    tl.fromTo("#w-tap{k}", {{ opacity: 0.9, scale: 0.3 }}, {{ opacity: 0, scale: 2.2, duration: 0.45, ease: "power2.out" }}, {t});
    tl.fromTo("#w-b{k}{o}", {{ backgroundColor: "#233033", borderColor: "#34413F", color: "#EBF0EC" }}, {{ backgroundColor: "#A1E6CD", borderColor: "#A1E6CD", color: "#102426", duration: 0.15 }}, {t});
    tl.fromTo("#w-sent{k}", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }}, {t + 0.25:.2f});""")
    fly_js = "\n".join(
        f'    tl.fromTo("#w-fly{k}", {{ opacity: 0, x: 0, y: 0, scale: 0.6 }}, {{ opacity: 1, x: {[-306, 9, 324][k]}, y: 300, scale: 1, duration: 0.55, ease: "power2.inOut" }}, {4.25 + k * 0.08:.2f});\n'
        f'    tl.to("#w-fly{k}", {{ opacity: 0, duration: 0.2 }}, {4.8 + k * 0.08:.2f});' for k in range(3))
    script = f"""    tl.fromTo("#w-h1", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.15);
    tl.fromTo("#w-screen", {{ opacity: 0, y: 50, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out" }}, 0.3);
    // PIN digits flip in as "PIN" is spoken (abs 23.18)
    tl.to("#w-h1", {{ opacity: 0, y: -16, duration: 0.3 }}, 2.55);
    tl.fromTo("#w-h2", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 2.7);
    tl.fromTo(".w-d", {{ opacity: 0, y: 40, rotationX: -80 }}, {{ opacity: 1, y: 0, rotationX: 0, duration: 0.35, stagger: 0.07, ease: "back.out(1.8)" }}, 2.72);
    tl.fromTo("#w-share", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, 3.3);
    // screen lifts, phones rise, PIN travels to phones (abs 24.7)
    tl.to("#w-h2", {{ opacity: 0, y: -16, duration: 0.3 }}, 4.15);
    tl.fromTo("#w-h3", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 4.3);
    tl.to("#w-screen", {{ scale: 0.86, y: -30, transformOrigin: "50% 0%", duration: 0.6, ease: "power2.inOut" }}, 4.2);
    tl.fromTo(".w-phone", {{ opacity: 0, y: 260 }}, {{ opacity: 1, y: 0, duration: 0.6, stagger: 0.09, ease: "power3.out" }}, 4.3);
{fly_js}
    // taps on "answer" (abs 25.8)
{chr(10).join(tap_js)}
    // "account onnum venda" (abs 26.56)
    tl.fromTo("#w-tag", {{ opacity: 0, xPercent: -50, scale: 0.6, y: 20 }}, {{ opacity: 1, xPercent: -50, scale: 1, y: 0, duration: 0.4, ease: "back.out(2.4)" }}, 6.15);
    tl.to(["#w-h3", "#w-screen", ".w-phone", "#w-tag"], {{ opacity: 0, y: -30, duration: 0.35, stagger: 0.03, ease: "power2.in" }}, 7.2);"""
    return scene("how", style, body, script)


# ---------------------------------------------------------------- scene 4: results (28.0–38.0)
ROWS = [("A", "Leaf", 19, True), ("B", "Root", 11, False), ("C", "Stem", 2, False)]


def build_results():
    rows = []
    for o, lbl, n, ok in ROWS:
        rows.append(f"""      <div class="s-row" id="s-row{o}" {hf("results")}>
        <div class="s-rl" {hf("results")}><span {hf("results")}>{o} · {lbl}</span>{'<span class="s-ok" id="s-ok" ' + hf("results") + '>✓</span>' if ok else ''}<span class="s-tag" id="s-tag{o}" {hf("results")}>Common mistake</span><span class="s-n" id="s-n{o}" {hf("results")}>0</span></div>
        <div class="s-track" {hf("results")}><div class="s-bar" id="s-bar{o}" {hf("results")}></div></div>
      </div>""")
    body = f"""    <!-- ===== SCENE 4 · RESULTS: see how the class answered, fix the mistake ===== -->
    <div class="h abs serif" id="s-h1" {hf("results")}>Class engane answer cheythu? Udane kaanaam.</div>
    <div class="h abs serif" id="s-h2" {hf("results")}>Pathinonnu perkku ore thettu?</div>
    <div class="h abs serif" id="s-h3" {hf("results")}>Topic fresh aayirikkumbol thanne explain cheyyaam.</div>

    <div class="s-card abs" id="s-card" {hf("results")}>
      <div class="s-top" {hf("results")}><span {hf("results")}>Live results · Question 1</span><span class="s-cnt" {hf("results")}><b id="s-cnt" {hf("results")}>0</b> / 32 answered</span></div>
      <div class="s-q serif" {hf("results")}>Which part of a plant absorbs light?</div>
{chr(10).join(rows)}
    </div>

    <div class="s-call abs" id="s-call" {hf("results")}>
      <div class="s-call-l" {hf("results")}>Anitha teacher · explaining now</div>
      <div class="s-call-t" {hf("results")}>Roots take in water. <b {hf("results")}>Leaves catch the light.</b></div>
    </div>"""
    style = LOCK_STYLE + """
    #s-h1 { font-size: 64px; } #s-h3 { font-size: 58px; }
    .s-card { left: 90px; top: 512px; width: 900px; border-radius: 22px; background: var(--card); border: 2px solid var(--line);
              padding: 40px 44px 30px; opacity: 0; }
    .s-top { display: flex; justify-content: space-between; font-size: 28px; color: var(--muted); }
    .s-cnt b { color: var(--mint); }
    .s-q { margin: 18px 0 26px; font-size: 58px; line-height: 1.02; }
    .s-row { position: relative; margin: 0 -18px 14px; padding: 14px 18px 18px; border-radius: 14px; }
    .s-rl { display: flex; align-items: center; gap: 12px; font-size: 36px; font-weight: 700; margin-bottom: 12px; }
    .s-ok { color: var(--mint); font-size: 40px; opacity: 0; }
    .s-tag { font-size: 28px; font-weight: 700; padding: 4px 12px; border-radius: 8px; background: var(--peach); color: var(--ink); opacity: 0; }
    .s-n { margin-left: auto; font-size: 40px; font-variant-numeric: tabular-nums; }
    .s-track { height: 18px; border-radius: 9px; background: var(--track); overflow: hidden; }
    .s-bar { width: 100%; height: 100%; border-radius: 9px; background: var(--bar); transform-origin: 0 50%; }
    .s-call { left: 90px; top: 1112px; width: 900px; padding: 24px 30px; border-radius: 18px; background: var(--deep);
              border-left: 8px solid var(--peach); opacity: 0; }
    .s-call-l { font-size: 28px; color: var(--peach); font-weight: 700; letter-spacing: 0.02em; }
    .s-call-t { margin-top: 6px; font-size: 38px; line-height: 1.2; }
    .s-call-t b { color: var(--mint); }"""
    bars = []
    for k, (o, lbl, n, ok) in enumerate(ROWS):
        bars.append(f"""    tl.fromTo("#s-bar{o}", {{ scaleX: 0 }}, {{ scaleX: {n / 32:.4f}, duration: 1.1, ease: "power3.out" }}, {1.8 + k * 0.08:.2f});
    tl.fromTo(nB{o}, {{ v: 0 }}, {{ v: {n}, duration: 1.1, ease: "power3.out", immediateRender: false, onUpdate: () => {{ document.getElementById("s-n{o}").textContent = Math.round(nB{o}.v); }} }}, {1.8 + k * 0.08:.2f});""")
    script = f"""    const nC = {{ v: 0 }}, nBA = {{ v: 0 }}, nBB = {{ v: 0 }}, nBC = {{ v: 0 }};
    tl.fromTo("#s-h1", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.15);
    tl.fromTo("#s-card", {{ opacity: 0, y: 60, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out" }}, 0.25);
    // answers arrive 0.4–1.8, bars grow 1.8–3.0 on "answer" (abs 30.06)
    tl.fromTo(nC, {{ v: 0 }}, {{ v: 32, duration: 1.4, ease: "power1.inOut", onUpdate: () => {{ document.getElementById("s-cnt").textContent = Math.round(nC.v); }} }}, 0.4);
{chr(10).join(bars)}
    tl.fromTo("#s-ok", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(3)" }}, 3.0);
    // "pathinonnu perkku ore thettu" (abs 33.0)
    tl.to("#s-h1", {{ opacity: 0, y: -16, duration: 0.3 }}, 4.75);
    tl.fromTo("#s-h2", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 4.9);
    tl.to(["#s-rowA", "#s-rowC"], {{ opacity: 0.4, duration: 0.4 }}, 4.95);
    tl.fromTo("#s-rowB", {{ backgroundColor: "rgba(240,181,141,0)" }}, {{ backgroundColor: "rgba(240,181,141,0.14)", duration: 0.4 }}, 4.95);
    tl.fromTo("#s-barB", {{ backgroundColor: "#79B98A" }}, {{ backgroundColor: "#F0B58D", duration: 0.4 }}, 4.95);
    tl.fromTo("#s-tagB", {{ opacity: 0, x: -10 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "back.out(2)" }}, 5.05);
    tl.fromTo("#s-card", {{ scale: 1 }}, {{ scale: 1.02, duration: 0.5, ease: "power2.out", immediateRender: false }}, 4.95);
    // "topic fresh … explain" (abs 35.2–36.4)
    tl.to("#s-h2", {{ opacity: 0, y: -16, duration: 0.3 }}, 6.85);
    tl.fromTo("#s-h3", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 7.0);
    tl.to("#s-card", {{ y: -14, scale: 1, duration: 0.6, ease: "power2.inOut" }}, 7.3);
    tl.fromTo("#s-call", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, 7.7);
    tl.to(["#s-h3", "#s-card", "#s-call"], {{ opacity: 0, y: -30, duration: 0.35, stagger: 0.03, ease: "power2.in" }}, 9.62);"""
    return scene("results", style, body, script)


# ---------------------------------------------------------------- scene 5: ending (38.0–44.5)
def build_ending():
    words = ["Give", "every", "student", "a", "way", "to", "answer."]
    w = " ".join(f'<span class="e-w" {hf("ending")}>{x}</span>' for x in words)
    body = f"""    <!-- ===== SCENE 5 · END: tagline + CTA ===== -->
    <div class="e-lock abs" id="e-lock" {hf("ending")}><span class="serif e-word" {hf("ending")}>S.P.A.R.K.</span><span class="e-by" {hf("ending")}>by <b {hf("ending")}>edge</b></span></div>
    <div class="e-tag abs serif" id="e-tag" {hf("ending")}>{w}</div>
    <div class="e-cta abs" id="e-cta" {hf("ending")}>
      <span class="e-btn e-pri" {hf("ending")}>Host a quiz</span>
      <span class="e-btn e-sec" {hf("ending")}>Join with a PIN</span>
    </div>
    <div class="e-url abs" id="e-url" {hf("ending")}>spark.myst.international</div>"""
    style = """
    .e-lock { left: 0; top: 310px; width: 1080px; display: flex; flex-direction: column; align-items: center; }
    .e-word { font-size: 150px; line-height: 1; }
    .e-by { margin-top: 10px; font-size: 34px; color: var(--muted); letter-spacing: 0.08em; text-transform: uppercase; }
    .e-by b { color: var(--text); text-transform: none; letter-spacing: 0; font-size: 40px; }
    .e-tag { left: 90px; top: 640px; width: 900px; font-size: 128px; line-height: 0.98; }
    .e-w { display: inline-block; opacity: 0; }
    .e-cta { left: 90px; top: 1050px; display: flex; gap: 20px; opacity: 0; }
    .e-btn { padding: 22px 36px; border-radius: 8px; font-size: 36px; font-weight: 700; }
    .e-pri { background: var(--mint); color: var(--ink); }
    .e-sec { border: 2px solid var(--line); background: var(--card2); color: var(--text); }
    .e-url { left: 90px; top: 1176px; font-size: 52px; font-weight: 700; color: var(--mint); letter-spacing: 0.01em; opacity: 0; }"""
    script = """    tl.fromTo("#e-lock", { opacity: 0, y: 30, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out" }, 0.05);
    // words land with the voice (ini ella student-num answer cheyyaan oru vazhi: abs 39.6–41.9)
    tl.fromTo(".e-w", { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.45, stagger: 0.27, ease: "power3.out" }, 1.45);
    tl.fromTo("#e-cta", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.8)" }, 3.4);
    tl.fromTo("#e-url", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 3.7);
    tl.fromTo(".e-pri", { scale: 1 }, { scale: 1.06, duration: 0.35, repeat: 3, yoyo: true, ease: "sine.inOut" }, 4.4);"""
    return scene("ending", style, body, script)


# ---------------------------------------------------------------- root
def build_index():
    hosts = "\n".join(f"""      <div id="{cid}" class="clip" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"
           data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics"
           data-width="1080" data-height="1920" {hf("main")}></div>""" for cid, st, du in SCENES)
    vo = "\n".join(f"""      <audio id="vo{i + 1}" class="clip" src="{A}{VO[i]}.mp3" data-start="{VO_START[i]}" data-duration="{VO_DUR[i]}"
             data-track-index="10" data-volume="1" {hf("main")}></audio>""" for i in range(9))
    sfx = "\n".join(f"""      <audio id="sfx{k + 1}-{n}" class="clip" src="{A}{SFX[n]}.mp3" data-start="{t}" data-duration="{SFX_DUR[n]}"
             data-track-index="{12 + k % 2}" data-volume="{v}" {hf("main")}></audio>""" for k, (n, t, v) in enumerate(SFX_CUES))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>S.P.A.R.K. by edge — 45s reel</title>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; background: #171D1E; }}
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
    #bg {{ position: absolute; inset: 0; background: #171D1E; }}
    #glow {{ position: absolute; left: -200px; top: 300px; width: 1480px; height: 1480px; border-radius: 50%;
             background: radial-gradient(closest-side, rgba(161,230,205,0.10), rgba(161,230,205,0.03) 55%, rgba(23,29,30,0) 100%); }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30" {hf("main")}>
    <!-- background: deep charcoal with a slow mint glow (brighter after the reveal) -->
    <div id="bg" {hf("main")}></div>
    <div id="glow" {hf("main")}></div>

    <!-- scenes -->
{hosts}

    <!-- voiceover: Namitha (ElevenLabs), Manglish, one clip per line -->
{vo}

    <!-- music bed: hushed until the reveal; offset so its lift lands on the reveal -->
      <audio id="music" class="clip" src="{A}{MUSIC}.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11"
             data-volume="0.32" data-fade-out="1.5" {hf("main")}></audio>

    <!-- sound effects -->
{sfx}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#glow", {{ opacity: 0.35, x: 0, y: 0 }}, {{ opacity: 0.35, x: 0, y: 0, duration: 0.01 }}, 0);
    tl.to("#glow", {{ opacity: 0.15, y: 200, duration: 8, ease: "sine.inOut" }}, 8.5);
    tl.to("#glow", {{ opacity: 1, y: -120, duration: 1.2, ease: "power2.out" }}, 18.4);
    tl.to("#glow", {{ x: 160, y: 60, duration: 19, ease: "sine.inOut" }}, 19.6);
    tl.to("#glow", {{ x: 0, y: -60, opacity: 0.8, duration: 5.5, ease: "sine.inOut" }}, 38.6);
    window.__timelines["main"] = tl;
  </script>
</body>
</html>
"""


if __name__ == "__main__":
    files = {"compositions/problem.html": build_problem(), "compositions/reveal.html": build_reveal(),
             "compositions/how.html": build_how(), "compositions/results.html": build_results(),
             "compositions/ending.html": build_ending(), "index.html": build_index()}
    import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import retime
    files = retime.apply(files, SCENES)
    for p, c in files.items():
        (OM / p).write_text(c, encoding="utf-8")
    hj = {"name": "S.P.A.R.K. by edge — 45s reel", "entry": "index.html", "width": 1080, "height": 1920, "fps": 30, "duration": retime.NEW_TOTAL}
    (OM / "hyperframes.json").write_text(json.dumps(hj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", ", ".join(files))
