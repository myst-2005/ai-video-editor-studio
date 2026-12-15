// Anti Mid design kit: fonts, colour tokens, flat garment illustrations, brand mark.
const FONT_DIR = "file:///C:/Users/muham/.claude/skills/launch-video/engine/node_modules/@fontsource";
(function fonts() {
  let css = "";
  for (const w of [400, 500, 600, 700, 800, 900])
    css += `@font-face{font-family:"Inter Tight";font-weight:${w};src:url(${FONT_DIR}/inter-tight/files/inter-tight-latin-${w}-normal.woff2) format("woff2");}`;
  css += `@font-face{font-family:"Instrument Serif";font-style:italic;src:url(${FONT_DIR}/instrument-serif/files/instrument-serif-latin-400-italic.woff2) format("woff2");}`;
  css += `@font-face{font-family:"Instrument Serif";font-style:normal;src:url(${FONT_DIR}/instrument-serif/files/instrument-serif-latin-400-normal.woff2) format("woff2");}`;
  const s = document.createElement("style"); s.textContent = css; document.head.appendChild(s);
})();

const C = {
  bg: "#0C0B12", surf: "#17151F", surf2: "#221F2D", line: "rgba(255,255,255,.08)",
  text: "#F4F2FA", muted: "#9C97B0", violet: "#7B4DFF", violet2: "#A58BFF", lime: "#D7FF3E", coral: "#FF6B5B",
};

// shade a hex colour (amt < 0 darker, > 0 lighter)
function shade(hex, amt) {
  const n = parseInt(hex.slice(1), 16);
  let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const f = (v) => Math.max(0, Math.min(255, Math.round(amt < 0 ? v * (1 + amt) : v + (255 - v) * amt)));
  return "#" + [f(r), f(g), f(b)].map((v) => v.toString(16).padStart(2, "0")).join("");
}

const G = {
  shirt: (c) => `<path d="M36 12 L22 18 L7 36 L17 47 L26 39 L26 92 L74 92 L74 39 L83 47 L93 36 L78 18 L64 12 Q50 20 36 12Z" fill="${c}"/>
    <path d="M36 12 L50 27 L42 33 Z M64 12 L50 27 L58 33Z" fill="${shade(c, -0.18)}"/>
    <line x1="50" y1="27" x2="50" y2="92" stroke="${shade(c, -0.2)}" stroke-width="1.4"/>
    ${[40, 52, 64, 76].map((y) => `<circle cx="53" cy="${y}" r="1.4" fill="${shade(c, -0.3)}"/>`).join("")}
    <path d="M26 39 L26 92" stroke="${shade(c, -0.12)}" stroke-width="1"/>`,
  tee: (c) => `<path d="M37 12 L20 18 L8 33 L19 42 L27 36 L27 92 L73 92 L73 36 L81 42 L92 33 L80 18 L63 12 Q50 22 37 12Z" fill="${c}"/>
    <path d="M37 12 Q50 24 63 12 Q50 17 37 12Z" fill="${shade(c, -0.2)}"/>`,
  trousers: (c) => `<path d="M29 10 L71 10 L75 93 L56 93 L50 36 L44 93 L25 93 Z" fill="${c}"/>
    <rect x="29" y="10" width="42" height="7" fill="${shade(c, -0.16)}"/>
    <line x1="50" y1="17" x2="50" y2="34" stroke="${shade(c, -0.25)}" stroke-width="1.2"/>
    <path d="M36 17 Q36 26 30 28 M64 17 Q64 26 70 28" stroke="${shade(c, -0.2)}" stroke-width="1.2" fill="none"/>`,
  jeans: (c) => `<path d="M29 10 L71 10 L74 93 L56 93 L50 38 L44 93 L26 93 Z" fill="${c}"/>
    <rect x="29" y="10" width="42" height="7" fill="${shade(c, -0.15)}"/>
    <path d="M33 17 Q34 27 44 28 M67 17 Q66 27 56 28" stroke="#E7B45A" stroke-width="1.1" fill="none" stroke-dasharray="2 1.5"/>
    <path d="M30 60 L44 60 M56 60 L72 60" stroke="${shade(c, 0.15)}" stroke-width="0.8" opacity=".5"/>`,
  kurta: (c) => `<path d="M38 10 L23 16 L12 44 L21 48 L28 30 L27 95 L73 95 L72 30 L79 48 L88 44 L77 16 L62 10 Q50 14 38 10Z" fill="${c}"/>
    <rect x="44" y="8" width="12" height="5" rx="1.5" fill="${shade(c, -0.2)}"/>
    <line x1="50" y1="13" x2="50" y2="40" stroke="${shade(c, -0.25)}" stroke-width="1.3"/>
    <path d="M27 82 L73 82" stroke="${shade(c, -0.15)}" stroke-width="2"/>`,
  blazer: (c) => `<path d="M36 10 L20 17 L8 40 L16 90 L27 90 L28 42 L28 93 L72 93 L72 42 L73 90 L84 90 L92 40 L80 17 L64 10 Z" fill="${c}"/>
    <path d="M36 10 L50 52 L40 40 L32 22Z M64 10 L50 52 L60 40 L68 22Z" fill="${shade(c, -0.22)}"/>
    <path d="M42 12 L50 50 L58 12 Q50 16 42 12Z" fill="#F4F2FA"/>
    <circle cx="50" cy="62" r="1.8" fill="${shade(c, -0.35)}"/><circle cx="50" cy="72" r="1.8" fill="${shade(c, -0.35)}"/>`,
  dress: (c) => `<path d="M40 8 L36 30 L22 92 L78 92 L64 30 L60 8 Q50 16 40 8Z" fill="${c}"/>
    <path d="M36 30 Q50 36 64 30 L63 35 Q50 41 37 35Z" fill="${shade(c, -0.2)}"/>`,
  sneakers: (c) => `<path d="M8 64 Q9 45 24 43 L38 40 Q46 54 62 54 L84 57 Q93 60 93 68 L93 72 L8 72Z" fill="${c}"/>
    <rect x="6" y="70" width="89" height="9" rx="4.5" fill="${shade(c === "#FFFFFF" || c === "#F4F2FA" ? "#E9E6F2" : "#FFFFFF", 0)}" stroke="${shade("#E9E6F2", -0.15)}" stroke-width="0.8"/>
    <path d="M30 46 L44 52 M27 51 L41 56 M24 56 L38 60" stroke="${shade(c, -0.3)}" stroke-width="1.6" stroke-linecap="round"/>
    <path d="M60 58 Q72 60 80 66" stroke="${shade(c, -0.15)}" stroke-width="2" fill="none"/>`,
  loafers: (c) => `<path d="M8 66 Q8 54 22 52 L48 50 Q62 50 76 54 Q92 58 93 68 L93 72 L8 72Z" fill="${c}"/>
    <rect x="6" y="70" width="89" height="7" rx="3" fill="${shade(c, -0.45)}"/>
    <path d="M44 52 Q58 58 74 55" stroke="${shade(c, -0.3)}" stroke-width="2.4" fill="none"/>
    <rect x="52" y="54" width="10" height="3" rx="1.5" fill="#D9B45A"/>`,
  perfume: (c) => `<rect x="44" y="22" width="12" height="9" fill="#CFCBDA"/>
    <rect x="38" y="8" width="24" height="15" rx="3" fill="#2A2733"/>
    <rect x="27" y="30" width="46" height="60" rx="10" fill="${c}" opacity=".92"/>
    <rect x="31" y="34" width="9" height="50" rx="4" fill="#fff" opacity=".28"/>
    <rect x="38" y="56" width="24" height="14" rx="2" fill="#fff" opacity=".85"/>
    <text x="50" y="66" font-family="Instrument Serif" font-style="italic" font-size="9" text-anchor="middle" fill="#222">eau</text>`,
  sunscreen: (c) => `<path d="M32 10 L68 10 L66 72 L34 72Z" fill="${c}"/>
    <rect x="31" y="72" width="38" height="18" rx="3" fill="#2A2733"/>
    <rect x="32" y="6" width="36" height="6" rx="2" fill="${shade(c, -0.15)}"/>
    <text x="50" y="40" font-family="Inter Tight" font-weight="800" font-size="11" text-anchor="middle" fill="#222">SPF</text>
    <text x="50" y="53" font-family="Inter Tight" font-weight="800" font-size="13" text-anchor="middle" fill="#222">50</text>`,
  serum: (c) => `<rect x="40" y="8" width="20" height="16" rx="6" fill="#2A2733"/>
    <rect x="45" y="22" width="10" height="8" fill="#CFCBDA"/>
    <rect x="31" y="29" width="38" height="62" rx="7" fill="${c}"/>
    <rect x="37" y="48" width="26" height="22" rx="2" fill="#fff" opacity=".85"/>
    <text x="50" y="62" font-family="Inter Tight" font-weight="700" font-size="7" text-anchor="middle" fill="#222">SERUM</text>`,
  watch: (c) => `<rect x="38" y="4" width="24" height="30" rx="5" fill="${shade(c, -0.25)}"/>
    <rect x="38" y="66" width="24" height="30" rx="5" fill="${shade(c, -0.25)}"/>
    <circle cx="50" cy="50" r="22" fill="#D9D5E3"/><circle cx="50" cy="50" r="18" fill="${c}"/>
    <line x1="50" y1="50" x2="50" y2="38" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
    <line x1="50" y1="50" x2="59" y2="54" stroke="#fff" stroke-width="2" stroke-linecap="round"/>`,
  shades: (c) => `<path d="M8 40 L92 40" stroke="${c}" stroke-width="4"/>
    <path d="M12 40 L44 40 Q44 62 28 62 Q12 62 12 44Z" fill="${c}"/>
    <path d="M56 40 L88 40 Q88 62 72 62 Q56 62 56 44Z" fill="${c}"/>
    <path d="M18 45 L26 45" stroke="#fff" stroke-width="2" opacity=".4"/><path d="M62 45 L70 45" stroke="#fff" stroke-width="2" opacity=".4"/>`,
  bag: (c) => `<path d="M34 34 Q34 14 50 14 Q66 14 66 34" stroke="${shade(c, -0.25)}" stroke-width="4" fill="none"/>
    <rect x="18" y="32" width="64" height="56" rx="8" fill="${c}"/>
    <rect x="44" y="44" width="12" height="7" rx="2" fill="#D9B45A"/>`,
};

function garment(kind, color, size = 100) {
  return `<svg viewBox="0 0 100 100" width="${size}" height="${size}" xmlns="http://www.w3.org/2000/svg">${G[kind](color)}</svg>`;
}

// Brand mark: "not equal" sign (anti-mid) in a violet squircle.
function mark(size = 64, bg = C.violet) {
  return `<svg viewBox="0 0 100 100" width="${size}" height="${size}" xmlns="http://www.w3.org/2000/svg">
    <rect x="0" y="0" width="100" height="100" rx="28" fill="${bg}"/>
    <rect x="24" y="36" width="52" height="9" rx="4.5" fill="#fff"/>
    <rect x="24" y="55" width="52" height="9" rx="4.5" fill="#fff"/>
    <rect x="45.5" y="18" width="9" height="64" rx="4.5" fill="${C.lime}" transform="rotate(30 50 50)"/>
  </svg>`;
}

function wordmark(px = 40, color = C.text) {
  return `<span style="font:800 ${px}px 'Inter Tight';letter-spacing:-.05em;color:${color};white-space:nowrap">anti<span style="position:relative;margin-left:.18em;color:${color}">mid<span style="position:absolute;left:-.06em;right:-.06em;top:54%;height:.13em;background:${C.lime};border-radius:.1em;transform:rotate(-8deg)"></span></span></span>`;
}
