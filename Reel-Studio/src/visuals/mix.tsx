// Mixed-style visuals: kinetic text, whiteboard doodles, trading terminal, money flows,
// company web, dominoes and a globe shock wave. All colours come from the scene look.
import React from 'react';
import {Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {LAYOUT} from '../theme';
import {DISPLAY, FONT, HAND, MONO} from '../fonts';
import {useLook} from '../looks';
import {Icon, parseRich, revealAt} from '../util';
import {Center, Sfx, VP} from './index';

const W = LAYOUT.stage.width; // 920
const HH = LAYOUT.stage.height; // 680
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** 0→1 progress between two frames. */
const prog = (f: number, at: number, dur: number) => interpolate(f, [at, at + dur], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});

/** Draw an SVG path stroke by stroke. */
const Draw: React.FC<{d: string; at: number; dur?: number; color: string; width?: number; dash?: string}> = ({d, at, dur = 14, color, width = 7, dash}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, dur);
  if (p <= 0) return null;
  return dash ? (
    <path d={d} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeDasharray={dash} opacity={p} />
  ) : (
    <path d={d} pathLength={1} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1 1" strokeDashoffset={1 - p} />
  );
};

/** Text that pops in at a frame. */
const Pop: React.FC<{at: number; x: number; y: number; children: React.ReactNode; size?: number; color: string; font?: string; anchor?: 'middle' | 'start' | 'end'; weight?: number}> = ({
  at, x, y, children, size = 52, color, font = HAND, anchor = 'middle', weight = 700,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - at, fps, config: {damping: 11, stiffness: 180}});
  if (f < at) return null;
  return (
    <text x={x} y={y} textAnchor={anchor} fontFamily={font} fontSize={size} fontWeight={weight} fill={color} style={{transformBox: 'fill-box', transformOrigin: 'center', transform: `scale(${s})`}}>
      {children}
    </text>
  );
};

const arrowHead = (x: number, y: number, angleDeg: number, len = 26) => {
  const a = (angleDeg * Math.PI) / 180;
  const p1 = [x - len * Math.cos(a - 0.5), y - len * Math.sin(a - 0.5)];
  const p2 = [x - len * Math.cos(a + 0.5), y - len * Math.sin(a + 0.5)];
  return `M ${p1[0]} ${p1[1]} L ${x} ${y} L ${p2[0]} ${p2[1]}`;
};

const person = (cx: number, cy: number) => `M ${cx} ${cy - 70} m -34 0 a 34 34 0 1 0 68 0 a 34 34 0 1 0 -68 0 M ${cx - 62} ${cy + 70} Q ${cx - 60} ${cy - 22} ${cx} ${cy - 24} Q ${cx + 60} ${cy - 22} ${cx + 62} ${cy + 70}`;

// ---------------------------------------------------------------- kinetic
export const Kinetic: React.FC<VP<'kinetic'>> = ({v, sceneLen, lineStarts}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const n = v.phrases.length;
  const starts = v.phrases.map((_, k) => (lineStarts.length >= n ? lineStarts[k] : Math.round((k * Math.min(sceneLen * 0.6, 60)) / Math.max(1, n))));
  return (
    <Center gap={6}>
      {v.phrases.map((ph, k) => {
        const at = starts[k];
        const s = spring({frame: f - at, fps, config: {damping: 12, stiffness: 210, mass: 0.7}});
        const len = [...ph.replace(/\*/g, '')].length;
        const size = v.size ?? (len <= 7 ? 190 : len <= 12 ? 140 : len <= 18 ? 104 : 80);
        const last = k === n - 1;
        return (
          <div
            key={k}
            style={{
              fontFamily: DISPLAY,
              fontSize: size,
              lineHeight: 1.08,
              textTransform: 'uppercase',
              textAlign: 'center',
              color: look.text,
              opacity: f < at ? 0 : Math.min(1, s * 1.5),
              transform: `scale(${interpolate(s, [0, 1], [2.3, 1])}) rotate(${interpolate(s, [0, 1], [k % 2 ? 8 : -8, k % 2 ? 1.5 : -1.5])}deg)`,
              maxWidth: W,
            }}
          >
            <Sfx at={at} src="sfx/thump.wav" volume={0.22} />
            {parseRich(ph).map((p, i) =>
              p.hl || (last && !ph.includes('*')) ? (
                <span key={i} style={{color: look.name === 'pop' ? look.text : look.accent, background: look.name === 'pop' ? 'transparent' : undefined, textDecoration: look.name === 'pop' ? 'underline' : undefined, textDecorationThickness: 10}}>
                  {p.text}
                </span>
              ) : (
                <React.Fragment key={i}>{p.text}</React.Fragment>
              ),
            )}
          </div>
        );
      })}
    </Center>
  );
};

// ---------------------------------------------------------------- doodle
export const Doodle: React.FC<VP<'doodle'>> = ({v, sceneLen, lineStarts}) => {
  const look = useLook();
  const L = (k: string, d: string) => v.labels?.[k] ?? d;
  const ink = look.ink;
  const acc = look.accent;
  const green = look.up;
  const red = look.down;

  let steps = 3;
  let body: (at: (k: number) => number) => React.ReactNode = () => null;

  if (v.kind === 'money-loop') {
    steps = 5;
    body = (at) => (
      <>
        <Draw d={person(200, 380)} at={at(0)} color={ink} />
        <Pop at={at(0) + 10} x={200} y={500} color={ink}>{L('me', 'ME')}</Pop>
        <Draw d={person(720, 380)} at={at(0) + 6} color={ink} />
        <Pop at={at(0) + 16} x={720} y={500} color={ink}>{L('you', 'YOU')}</Pop>
        {/* money over the top */}
        <Draw d="M 250 230 Q 460 70 670 230" at={at(1)} color={green} width={8} />
        <Draw d={arrowHead(670, 230, 40)} at={at(1) + 12} color={green} width={8} />
        <Pop at={at(1) + 8} x={460} y={130} size={72} color={green}>{L('money', '₹ ₹ ₹')}</Pop>
        {/* the business */}
        <Draw d="M 800 260 L 800 170 L 860 120 L 920 170 L 920 260 Z M 840 260 L 840 215 L 880 215 L 880 260" at={at(2)} color={acc} width={6} />
        <Pop at={at(2) + 10} x={860} y={300} size={40} color={acc}>{L('shop', 'BUSINESS')}</Pop>
        {/* buying back from me */}
        <Draw d="M 670 560 Q 460 690 250 560" at={at(3)} color={red} width={8} />
        <Draw d={arrowHead(250, 560, 215)} at={at(3) + 12} color={red} width={8} />
        <Pop at={at(3) + 8} x={460} y={660} size={46} color={red}>{L('buy', 'buys products from ME')}</Pop>
        {/* both "growing" */}
        <Draw d="M 120 300 L 120 200 M 95 225 L 120 195 L 145 225" at={at(4)} color={green} width={8} />
        <Draw d="M 640 300 L 640 200 M 615 225 L 640 195 L 665 225" at={at(4) + 4} color={green} width={8} />
        <Pop at={at(4) + 10} x={460} y={400} size={110} color={acc}>?</Pop>
      </>
    );
  } else if (v.kind === 'chip-ai') {
    steps = 3;
    const pins = Array.from({length: 5}, (_, i) => 250 + i * 40)
      .map((y) => `M 110 ${y} L 140 ${y} M 340 ${y} L 370 ${y}`)
      .join(' ') + ' ' + Array.from({length: 5}, (_, i) => 160 + i * 40).map((x) => `M ${x} 200 L ${x} 230 M ${x} 410 L ${x} 440`).join(' ');
    body = (at) => (
      <>
        <Draw d="M 140 230 L 340 230 L 340 410 L 140 410 Z" at={at(0)} color={ink} width={8} />
        <Draw d={pins} at={at(0) + 8} color={ink} width={6} dur={10} />
        <Draw d="M 185 275 L 295 275 L 295 365 L 185 365 Z" at={at(0) + 14} color={acc} width={6} />
        <Pop at={at(0) + 18} x={240} y={500} size={48} color={ink}>{L('chip', 'GPU chip')}</Pop>
        <Draw d="M 410 320 Q 500 280 580 320" at={at(1)} color={acc} width={8} />
        <Draw d={arrowHead(580, 320, 25)} at={at(1) + 10} color={acc} width={8} />
        <Draw d="M 640 400 Q 600 400 600 350 Q 600 300 650 300 Q 660 240 730 250 Q 790 220 830 280 Q 890 290 880 350 Q 880 400 830 400 Z" at={at(2)} color={ink} width={8} />
        <Pop at={at(2) + 12} x={740} y={365} size={56} color={acc}>{L('ai', 'AI')}</Pop>
        <Pop at={at(2) + 16} x={740} y={480} size={44} color={ink}>{L('tools', 'ChatGPT & co.')}</Pop>
      </>
    );
  } else if (v.kind === 'learn') {
    // iceberg: technology is the visible tip, business + finance are underneath
    steps = 3;
    body = (at) => (
      <>
        <Draw d="M 40 250 Q 200 235 460 250 Q 720 265 880 250" at={at(0)} color={look.name === 'paper' ? '#3B82F6' : acc} width={6} />
        <Draw d="M 330 250 L 410 110 L 470 160 L 530 90 L 590 250" at={at(0) + 6} color={ink} width={8} />
        <Pop at={at(0) + 14} x={460} y={70} size={54} color={ink}>{L('tip', 'TECHNOLOGY')}</Pop>
        <Draw d="M 330 250 L 170 420 L 250 600 L 460 660 L 690 590 L 760 420 L 590 250" at={at(1)} color={ink} width={8} dur={20} />
        <Pop at={at(1) + 16} x={460} y={400} size={62} color={acc}>{L('mid', 'BUSINESS')}</Pop>
        <Pop at={at(2)} x={460} y={530} size={62} color={green}>{L('deep', 'FINANCE')}</Pop>
      </>
    );
  } else if (v.kind === 'split') {
    // a stack of share certificates, cut in half, halves pushed apart
    steps = 3;
    const sheet = (x: number, y: number) => `M ${x} ${y} L ${x + 300} ${y} L ${x + 300} ${y + 70} L ${x} ${y + 70} Z`;
    body = (at) => (
      <>
        <Pop at={at(0)} x={460} y={110} size={46} color={red}>{L('note', 'HYPOTHETICAL')}</Pop>
        <Draw d={sheet(310, 380)} at={at(0)} color={ink} width={7} />
        <Draw d={sheet(320, 300)} at={at(0) + 5} color={ink} width={7} />
        <Draw d={sheet(330, 220)} at={at(0) + 10} color={ink} width={7} />
        <Pop at={at(0) + 14} x={480} y={270} size={50} color={acc}>{L('stack', 'SHARES')}</Pop>
        <Draw d="M 460 170 L 460 500" at={at(1)} color={red} width={6} dash="18 14" />
        <Draw d="M 380 560 L 200 560" at={at(2)} color={ink} width={8} />
        <Draw d={arrowHead(200, 560, 180)} at={at(2) + 8} color={ink} width={8} />
        <Draw d="M 540 560 L 720 560" at={at(2)} color={ink} width={8} />
        <Draw d={arrowHead(720, 560, 0)} at={at(2) + 8} color={ink} width={8} />
        <Pop at={at(2) + 10} x={150} y={620} size={64} color={acc}>{L('left', '50%')}</Pop>
        <Pop at={at(2) + 14} x={770} y={620} size={64} color={acc}>{L('right', '50%')}</Pop>
      </>
    );
  } else {
    steps = 2;
    body = (at) => (
      <>
        <Draw d="M 140 560 L 140 160 M 140 560 L 800 560" at={at(0)} color={ink} />
        <Draw d="M 160 520 L 320 450 L 470 470 L 620 330 L 780 220" at={at(1)} color={green} width={9} />
        <Draw d={arrowHead(780, 220, -35)} at={at(1) + 14} color={green} width={9} />
      </>
    );
  }

  const at = (k: number) => revealAt(k, steps, lineStarts, sceneLen);
  return (
    <svg width={W} height={HH} viewBox="-10 40 940 680" style={{overflow: 'visible'}}>
      {body(at)}
    </svg>
  );
};

// ---------------------------------------------------------------- ticker
const rand = (i: number) => {
  const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

export const Ticker: React.FC<VP<'ticker'>> = ({v, sceneLen}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const N = 26;
  const trend = v.trend ?? (v.change < 0 ? 'down' : 'up');
  // deterministic price series
  const closes: number[] = [];
  let p = 100;
  for (let i = 0; i < N; i++) {
    const late = i > N * 0.68;
    const drift = trend === 'up' ? 0.9 : late ? (trend === 'crash' ? -4.2 : -2.4) : 0.35;
    p += drift + (rand(i) - 0.5) * 3.2;
    closes.push(p);
  }
  const min = Math.min(...closes) - 4;
  const max = Math.max(...closes) + 4;
  const cw = 860 / N;
  const y = (val: number) => 40 + ((max - val) / (max - min)) * 320;
  const shown = Math.floor(interpolate(f, [4, Math.min(sceneLen * 0.7, 70)], [0, N], clamp));
  const ch = v.change * prog(f, 4, Math.min(sceneLen * 0.7, 70));
  const col = v.change < 0 ? look.down : look.up;
  const blink = Math.floor(f / 8) % 2 === 0;
  const bar = spring({frame: f - 14, fps, config: {damping: 16}});

  return (
    <div style={{width: W, height: HH, fontFamily: MONO, color: look.text, display: 'flex', flexDirection: 'column', gap: 18, justifyContent: 'center'}}>
      <div style={{...look.card, padding: '22px 28px', display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
        <div>
          <div style={{fontSize: 24, color: look.muted, letterSpacing: '0.2em'}}>NASDAQ</div>
          <div style={{fontSize: 74, fontWeight: 800, letterSpacing: '0.04em'}}>{v.symbol}</div>
        </div>
        <div style={{fontSize: 78, fontWeight: 800, color: col, display: 'flex', alignItems: 'center', gap: 10, opacity: f > 4 && !blink && Math.abs(ch - v.change) < 0.05 ? 0.55 : 1}}>
          {v.change < 0 ? '▼' : '▲'} {Math.abs(ch).toFixed(1)}%
        </div>
      </div>
      <div style={{...look.card, padding: 14, height: 380, position: 'relative'}}>
        <svg width={880} height={370}>
          {[0, 1, 2, 3].map((g) => (
            <line key={g} x1={0} x2={880} y1={40 + g * 107} y2={40 + g * 107} stroke={look.muted} strokeOpacity={0.25} strokeDasharray="4 8" />
          ))}
          {closes.slice(0, shown).map((c, i) => {
            const o = i === 0 ? 100 : closes[i - 1];
            const up = c >= o;
            const hi = Math.max(o, c) + rand(i + 50) * 3;
            const lo = Math.min(o, c) - rand(i + 90) * 3;
            const x = 10 + i * cw + cw / 2;
            const k = i === shown - 1 ? prog(f, 4 + (i * (Math.min(sceneLen * 0.7, 70) - 4)) / N, 4) : 1;
            return (
              <g key={i} opacity={k}>
                <line x1={x} x2={x} y1={y(hi)} y2={y(lo)} stroke={up ? look.up : look.down} strokeWidth={3} />
                <rect x={x - cw * 0.32} width={cw * 0.64} y={y(Math.max(o, c))} height={Math.max(3, Math.abs(y(o) - y(c)))} fill={up ? look.up : look.down} rx={2} />
              </g>
            );
          })}
        </svg>
      </div>
      {v.headline && (
        <div style={{display: 'flex', alignItems: 'stretch', transform: `translateX(${(1 - bar) * -1000}px)`, borderRadius: 10, overflow: 'hidden', fontFamily: FONT}}>
          <div style={{background: look.down, color: '#fff', fontWeight: 800, fontSize: 30, padding: '14px 20px', letterSpacing: '0.08em', whiteSpace: 'nowrap'}}>{v.tag ?? 'BREAKING'}</div>
          <div style={{background: '#fff', color: '#0D0C2B', fontWeight: 700, fontSize: 32, padding: '14px 22px', flex: 1, whiteSpace: 'nowrap', overflow: 'hidden'}}>{v.headline}</div>
        </div>
      )}
      <Sfx at={14} src="sfx/tick.wav" volume={0.25} />
    </div>
  );
};

// ---------------------------------------------------------------- flow
const bez = (t: number, p0: number[], p1: number[], p2: number[]) => [
  (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
  (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1],
];

export const Flow: React.FC<VP<'flow'>> = ({v, sceneLen, lineStarts}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const tTop = revealAt(0, 2, lineStarts, sceneLen) + 10;
  const tBot = Math.max(tTop + 24, revealAt(1, 2, lineStarts, sceneLen) + 6);
  const box = (x: number, node: {label: string; icon?: string; image?: string}, at: number) => {
    const s = spring({frame: f - at, fps, config: {damping: 12}});
    return (
      <div
        style={{
          ...look.card,
          position: 'absolute',
          left: x,
          top: 250,
          width: 280,
          height: 200,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 12,
          transform: `scale(${s})`,
          color: look.text,
        }}
      >
        {node.image ? (
          <div style={{background: '#FFFFFF', borderRadius: 16, padding: '12px 16px', width: 220, height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Img src={staticFile(node.image)} style={{maxWidth: '100%', maxHeight: '100%', objectFit: 'contain'}} />
          </div>
        ) : (
          <Icon name={node.icon ?? 'Building2'} size={70} color={look.accent} />
        )}
        <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 40, letterSpacing: '0.04em'}}>{node.label}</div>
      </div>
    );
  };
  const A1 = [320, 240], C1 = [460, 40], B1 = [600, 240];
  const A2 = [600, 460], C2 = [460, 660], B2 = [320, 460];
  const particles = (p0: number[], p1: number[], p2: number[], start: number, color: string, glyph: string) =>
    f < start + 12
      ? null
      : Array.from({length: 4}, (_, i) => {
          const t = ((f - start - 12) / 40 + i / 4) % 1;
          const [x, y] = bez(t, p0, p1, p2);
          return (
            <text key={i} x={x} y={y + 14} textAnchor="middle" fontFamily={MONO} fontWeight={800} fontSize={38} fill={color}>
              {glyph}
            </text>
          );
        });
  const loop = prog(f, tBot + 18, 16);
  return (
    <div style={{width: W, height: HH, position: 'relative'}}>
      <svg width={W} height={HH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        <Draw d={`M ${A1[0]} ${A1[1]} Q ${C1[0]} ${C1[1]} ${B1[0]} ${B1[1]}`} at={tTop} color={look.up} width={7} />
        <Draw d={arrowHead(B1[0], B1[1], 50)} at={tTop + 12} color={look.up} width={7} />
        <Draw d={`M ${A2[0]} ${A2[1]} Q ${C2[0]} ${C2[1]} ${B2[0]} ${B2[1]}`} at={tBot} color={look.accent} width={7} />
        <Draw d={arrowHead(B2[0], B2[1], 230)} at={tBot + 12} color={look.accent} width={7} />
        {particles(A1, C1, B1, tTop, look.up, '$')}
        {particles(A2, C2, B2, tBot, look.accent, '▣')}
      </svg>
      {box(30, v.a, 0)}
      {box(610, v.b, 6)}
      <div style={{position: 'absolute', top: 40, width: W, textAlign: 'center', fontFamily: MONO, fontWeight: 800, fontSize: 40, color: look.up, opacity: prog(f, tTop + 6, 8)}}>{v.top}</div>
      <div style={{position: 'absolute', top: 600, width: W, textAlign: 'center', fontFamily: MONO, fontWeight: 800, fontSize: 36, color: look.accent, opacity: prog(f, tBot + 6, 8)}}>{v.bottom}</div>
      <div style={{position: 'absolute', left: W / 2 - 50, top: 300, width: 100, height: 100, opacity: loop, transform: `rotate(${f * 6}deg) scale(${loop})`}}>
        <Icon name="RefreshCw" size={100} color={look.text} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- network
export const Network: React.FC<VP<'network'>> = ({v}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const cx = W / 2, cy = HH / 2, R = 270;
  const pts = v.nodes.map((_, i) => {
    const a = (i / v.nodes.length) * Math.PI * 2 - Math.PI / 2;
    return [cx + R * Math.cos(a) * 1.05, cy + R * Math.sin(a) * 0.92];
  });
  const edges: [number[], number[], number][] = [];
  pts.forEach((p, i) => edges.push([[cx, cy], p, 6 + i * 4]));
  pts.forEach((p, i) => edges.push([p, pts[(i + 1) % pts.length], 30 + i * 3]));
  pts.forEach((p, i) => i % 2 === 0 && edges.push([p, pts[(i + 3) % pts.length], 44 + i * 3]));
  return (
    <div style={{width: W, height: HH, position: 'relative'}}>
      <svg width={W} height={HH} style={{position: 'absolute', inset: 0}}>
        {edges.map(([a, b, at], i) => (
          <g key={i}>
            <Draw d={`M ${a[0]} ${a[1]} L ${b[0]} ${b[1]}`} at={at} dur={10} color={look.accent} width={3} />
            {f > at + 10 && (() => {
              const t = ((f - at) / 30 + i * 0.17) % 1;
              return <circle cx={a[0] + (b[0] - a[0]) * t} cy={a[1] + (b[1] - a[1]) * t} r={7} fill={look.up} />;
            })()}
          </g>
        ))}
      </svg>
      {[[cx, cy, v.center, 0, true] as const, ...pts.map((p, i) => [p[0], p[1], v.nodes[i], 4 + i * 4, false] as const)].map(([x, y, label, at, main], i) => {
        const s = spring({frame: f - at, fps, config: {damping: 11}});
        return (
          <div
            key={i}
            style={{
              ...look.card,
              position: 'absolute',
              left: x - (main ? 130 : 105),
              top: y - (main ? 50 : 38),
              width: main ? 260 : 210,
              height: main ? 100 : 76,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: MONO,
              fontWeight: 800,
              fontSize: main ? 40 : 28,
              color: main ? look.accent : look.text,
              transform: `scale(${s})`,
              borderRadius: 16,
              textAlign: 'center',
            }}
          >
            {label}
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- domino
export const Domino: React.FC<VP<'domino'>> = ({v}) => {
  const f = useCurrentFrame();
  const look = useLook();
  const n = v.labels.length;
  const gap = Math.min(150, 680 / n);
  const tileW = gap * 0.62;
  const start = 14;
  const step = 9;
  return (
    <div style={{width: W, height: HH, position: 'relative'}}>
      <div style={{position: 'absolute', left: 20, right: 20, top: 560, height: 6, borderRadius: 3, background: look.muted, opacity: 0.5}} />
      {v.labels.map((lab, i) => {
        const t0 = start + i * step;
        const ang = interpolate(f, [t0, t0 + 12], [0, i === n - 1 ? 72 : 62], {...clamp, easing: Easing.in(Easing.quad)});
        const nudge = interpolate(f, [start - 8, start], [0, 6], clamp);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: 30 + i * gap,
              top: 230,
              width: tileW,
              height: 330,
              transformOrigin: 'bottom right',
              transform: `rotate(${i === 0 ? Math.max(ang, nudge) : ang}deg)`,
              background: look.name === 'pop' ? '#0D0C2B' : look.name === 'paper' ? '#FFFFFF' : '#151340',
              border: `4px solid ${look.name === 'paper' ? look.ink : look.accent}`,
              borderRadius: 14,
              boxShadow: '6px 6px 0 rgba(0,0,0,0.25)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Sfx at={t0 + 11} src="sfx/thump.wav" volume={0.14} />
            <div
              style={{
                fontFamily: MONO,
                fontWeight: 800,
                fontSize: Math.min(40, tileW * 0.42, 470 / Math.max(1, lab.length)),
                color: look.name === 'pop' ? '#FFD400' : look.name === 'paper' ? look.ink : '#fff',
                writingMode: 'vertical-rl',
                whiteSpace: 'nowrap',
                transform: 'rotate(180deg)',
                letterSpacing: '0.08em',
              }}
            >
              {lab}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- globe
export const Globe: React.FC<VP<'globe'>> = ({v}) => {
  const f = useCurrentFrame();
  const look = useLook();
  const cx = W / 2, cy = 330, R = 260;
  const spin = f * 0.8;
  const from = [cx - 150, cy - 70];
  const to = [cx + 160, cy + 20];
  const arc = 14;
  const hit = arc + 18;
  return (
    <div style={{width: W, height: HH, position: 'relative'}}>
      <svg width={W} height={HH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={look.accent} strokeWidth={4} opacity={0.9} />
        {[-60, -30, 0, 30, 60].map((lat) => {
          const yy = cy + R * Math.sin((lat * Math.PI) / 180);
          const rx = R * Math.cos((lat * Math.PI) / 180);
          return <ellipse key={lat} cx={cx} cy={yy} rx={rx} ry={rx * 0.12} fill="none" stroke={look.accent} strokeOpacity={0.35} strokeWidth={2} />;
        })}
        {[0, 30, 60, 90, 120, 150].map((lon) => {
          const rx = Math.abs(R * Math.cos(((lon + spin) * Math.PI) / 180));
          return <ellipse key={lon} cx={cx} cy={cy} rx={rx} ry={R} fill="none" stroke={look.accent} strokeOpacity={0.35} strokeWidth={2} />;
        })}
        <Draw d={`M ${from[0]} ${from[1]} Q ${cx} ${cy - 260} ${to[0]} ${to[1]}`} at={arc} dur={16} color={look.down} width={6} />
        {[0, 1, 2].map((k) => {
          const t = f - hit - k * 12;
          if (t < 0) return null;
          const r = (t % 36) * 4;
          return <circle key={k} cx={to[0]} cy={to[1]} r={r} fill="none" stroke={look.down} strokeWidth={5} opacity={1 - (t % 36) / 36} />;
        })}
        <circle cx={from[0]} cy={from[1]} r={14} fill={look.down} />
        <circle cx={to[0]} cy={to[1]} r={14} fill={look.down} opacity={f > hit ? 1 : 0.3} />
      </svg>
      <div style={{position: 'absolute', left: from[0] - 200, top: from[1] - 80, width: 200, textAlign: 'right', fontFamily: MONO, fontWeight: 800, fontSize: 40, color: look.text}}>{v.from}</div>
      <div style={{position: 'absolute', left: to[0] + 24, top: to[1] + 10, fontFamily: MONO, fontWeight: 800, fontSize: 40, color: look.text, opacity: f > hit ? 1 : 0.3}}>{v.to}</div>
      {v.caption && (
        <div style={{position: 'absolute', top: 618, width: W, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 40, color: look.muted, opacity: prog(f, hit, 10)}}>
          {v.caption}
        </div>
      )}
      <Sfx at={hit} src="sfx/thump.wav" volume={0.3} />
    </div>
  );
};
