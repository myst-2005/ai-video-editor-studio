"""Rebrand: no MYST Edge. Warm museum look (charcoal, gold, cream), Playfair Display + Inter, Nazil end card."""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open("index.html", encoding="utf-8").read()


def sub(a, b, count=1):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, count)


sub("<title>The Monet Experiment · MYST Edge</title>", "<title>The Monet Experiment</title>")
sub("""    --navy: #0D0C2B; --purple: #7C3AED; --violet: #A78BFA; --blue: #3B5BFF;
    --white: #FFFFFF; --silver: #D9DBEA; --ink: #14132F; --red: #FF5A6A;""",
    """    --navy: #12100E; --purple: #C9963A; --violet: #E2B865; --blue: #C9A35A;
    --white: #F6EFE2; --silver: #CFC3AE; --ink: #1B1712; --red: #E4572E;""")
sub('font-family: "Poppins", sans-serif; color: var(--white);', 'font-family: "Inter", sans-serif; color: var(--white);')
sub("""    background: rgba(13, 12, 43, 0.58);
    -webkit-backdrop-filter: blur(22px) saturate(150%); backdrop-filter: blur(22px) saturate(150%);
    border: 1.5px solid rgba(255, 255, 255, 0.18); border-radius: 30px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.18);""",
    """    background: rgba(18, 16, 14, 0.62);
    -webkit-backdrop-filter: blur(20px) saturate(130%); backdrop-filter: blur(20px) saturate(130%);
    border: 1.5px solid rgba(226, 184, 101, 0.35); border-radius: 22px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 240, 210, 0.15);""")
sub(".glass.light { background: rgba(255, 255, 255, 0.86); color: var(--ink); border-color: rgba(255, 255, 255, 0.8); }",
    ".glass.light { background: rgba(246, 239, 226, 0.92); color: var(--ink); border-color: rgba(201, 150, 58, 0.6); }")
sub(".kicker { font-size: 30px; font-weight: 600; letter-spacing: 0.16em;", ".kicker { font-size: 30px; font-weight: 600; letter-spacing: 0.22em;")
sub(".big { font-size: 78px; font-weight: 800; line-height: 1.04; letter-spacing: -0.02em; }",
    '.big { font-family: "Playfair Display", serif; font-size: 82px; font-weight: 700; line-height: 1.04; letter-spacing: -0.01em; }')
sub(".mid { font-size: 54px; font-weight: 800; line-height: 1.08; letter-spacing: -0.01em; }",
    '.mid { font-family: "Playfair Display", serif; font-size: 58px; font-weight: 700; line-height: 1.1; letter-spacing: 0; }')
sub(".accent2 { color: #B79CFF; }", ".accent2 { color: #F0D9A8; font-style: italic; }")
sub(".bubble .who { display: block; font-size: 28px; font-weight: 600; letter-spacing: 0.1em; color: #6B6A8E;",
    ".bubble .who { display: block; font-size: 28px; font-weight: 600; letter-spacing: 0.1em; color: #6E6252;")
sub(".bubble .x { color: #D23B4C; }", ".bubble .x { color: #C2381B; }")
sub(".num { font-size: 64px; font-weight: 800; color: var(--violet); }",
    '.num { font-family: "Playfair Display", serif; font-size: 70px; font-weight: 700; font-style: italic; color: var(--violet); }')
sub(""".logo { position: absolute; left: 50%; top: 300px; width: 640px; margin-left: -320px; padding: 34px 40px 30px; text-align: center; }
  .logo img { width: 440px; display: block; margin: 0 auto 8px; }""",
    """.logo { position: absolute; left: 50%; top: 300px; width: 640px; margin-left: -320px; padding: 30px 40px 34px; text-align: center; }
  .wordmark { font-family: "Playfair Display", serif; font-style: italic; font-weight: 700; font-size: 150px; line-height: 1; color: var(--white); }
  .wordmark .dot { color: var(--violet); }
  .rule { width: 120px; height: 3px; background: var(--violet); margin: 14px auto 16px; border-radius: 2px; }""")
sub("""    <div class="glass logo" id="o-cta-logo"><img src="assets/img/logo.png" alt="MYST Edge"><div class="kicker">MYST EDGE</div></div>""",
    """    <div class="glass logo" id="o-cta-logo"><div class="wordmark">Nazil<span class="dot">.</span></div><div class="rule"></div><div class="kicker">AI · Psychology · Tech</div></div>""")
sub('style="margin-top:24px;background:#7C3AED;color:#fff;box-shadow:0 14px 34px rgba(124,58,237,.5)">FOLLOW FOR MORE</div>',
    'style="margin-top:24px;background:#E2B865;color:#12100E;box-shadow:0 14px 34px rgba(226,184,101,.4)">FOLLOW FOR MORE</div>')
open("index.html", "w", encoding="utf-8").write(s)
print("rebranded")
