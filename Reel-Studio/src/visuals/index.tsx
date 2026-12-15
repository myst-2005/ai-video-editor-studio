// Scene visuals. Each one explains the line being spoken (counter, checklist, chat, phone, stamp, ...).
// Add a new type here + in types.ts, then Claude can use it in script.json.
import React from 'react';
import {Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {C, GRADIENT, LAYOUT} from '../theme';
import {FONT} from '../fonts';
import {Icon, Rich, parseRich, revealAt} from '../util';
import {Visual} from '../types';
import {useLook} from '../looks';
import {Kinetic, Doodle, Ticker, Flow, Network, Domino, Globe} from './mix';

export type VP<T extends Visual['type']> = {v: Extract<Visual, {type: T}>; sceneLen: number; lineStarts: number[]};

const W = LAYOUT.stage.width;
const HH = LAYOUT.stage.height;

export const Center: React.FC<{children: React.ReactNode; gap?: number}> = ({children, gap = 28}) => {
  const look = useLook();
  return (
    <div style={{width: W, height: HH, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap, fontFamily: FONT, color: look.text}}>
      {children}
    </div>
  );
};


const useSpring = (delay = 0, damping = 14) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - delay, fps, config: {damping, stiffness: 150}});
};

export const Sfx: React.FC<{at: number; src: string; volume?: number}> = ({at, src, volume = 0.3}) => (
  <Sequence from={Math.max(0, at)} durationInFrames={20} layout="none">
    <Audio src={staticFile(src)} volume={volume} />
  </Sequence>
);

const Kicker: React.FC<{text: string}> = ({text}) => (
  <div style={{fontSize: 30, fontWeight: 600, letterSpacing: '0.18em', textTransform: 'uppercase', color: C.silver}}>{text}</div>
);

// ---------- title ----------
const Title: React.FC<VP<'title'>> = ({v}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = [...v.text.replace(/\*/g, '')].length;
  const size = n <= 16 ? 124 : n <= 28 ? 104 : n <= 44 ? 86 : 72;
  let w = 0;
  return (
    <Center>
      {v.kicker && <div style={{opacity: useSpring(0)}}><Kicker text={v.kicker} /></div>}
      <div style={{fontSize: size, fontWeight: 800, lineHeight: 1.12, textAlign: 'center', letterSpacing: '-0.02em', maxWidth: W}}>
        {parseRich(v.text).map((p, i) => (
          <React.Fragment key={i}>
            {p.text.split(/(\s+)/).map((word, wi) => {
              if (/^\s*$/.test(word)) return word;
              const s = spring({frame: f - 3 - w++ * 3, fps, config: {damping: 13, stiffness: 160}});
              const grad: React.CSSProperties = p.hl
                ? {background: GRADIENT, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', textShadow: 'none'}
                : {};
              return (
                <span key={wi} style={{display: 'inline-block', opacity: s, transform: `translateY(${(1 - s) * 40}px)`, filter: `blur(${(1 - s) * 8}px)`, ...grad}}>
                  {word}
                </span>
              );
            })}
          </React.Fragment>
        ))}
      </div>
      {v.sub && <div style={{fontSize: 40, color: C.muted, textAlign: 'center', opacity: useSpring(14)}}><Rich text={v.sub} /></div>}
    </Center>
  );
};

// ---------- counter ----------
const Counter: React.FC<VP<'counter'>> = ({v}) => {
  const card = useLook().card;
  const f = useCurrentFrame();
  const t = interpolate(f, [4, 40], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const val = (v.from ?? 0) + (v.value - (v.from ?? 0)) * t;
  const txt = val.toLocaleString('en-IN', {minimumFractionDigits: v.decimals ?? 0, maximumFractionDigits: v.decimals ?? 0});
  const pop = useSpring(0, 10);
  const full = `${v.prefix ?? ''}${txt}${v.suffix ?? ''}`;
  const size = full.length <= 6 ? 230 : full.length <= 10 ? 170 : 124;
  return (
    <Center gap={18}>
      {v.icon && (
        <div style={{...card, width: 150, height: 150, borderRadius: 44, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop})`}}>
          <Icon name={v.icon} size={80} color={C.white} />
        </div>
      )}
      <div
        style={{
          fontSize: size,
          fontWeight: 800,
          letterSpacing: '-0.03em',
          lineHeight: 1,
          background: GRADIENT,
          WebkitBackgroundClip: 'text',
          color: 'transparent',
          filter: 'drop-shadow(0 0 40px rgba(124,58,237,0.55))',
          transform: `scale(${0.85 + pop * 0.15})`,
          fontVariantNumeric: 'tabular-nums',
        }}
      >
        {full}
      </div>
      <div style={{fontSize: 46, fontWeight: 600, textAlign: 'center', opacity: useSpring(10), maxWidth: 860}}>
        <Rich text={v.label} />
      </div>
    </Center>
  );
};

// ---------- checklist ----------
const Checklist: React.FC<VP<'checklist'>> = ({v, sceneLen, lineStarts}) => {
  const card = useLook().card;
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = v.items.length;
  const tone = v.tone === 'danger' ? C.danger : C.ok;
  const rowH = Math.min(118, (HH - (v.title ? 110 : 20)) / n);
  return (
    <Center gap={18}>
      {v.title && <div style={{fontSize: 52, fontWeight: 800, marginBottom: 8}}><Rich text={v.title} /></div>}
      {v.items.map((it, k) => {
        const at = revealAt(k, n, lineStarts, sceneLen);
        const s = spring({frame: f - at, fps, config: {damping: 15, stiffness: 160}});
        const tick = spring({frame: f - at - 8, fps, config: {damping: 12}});
        return (
          <div
            key={k}
            style={{
              ...card,
              borderRadius: 26,
              width: 860,
              height: rowH - 16,
              display: 'flex',
              alignItems: 'center',
              gap: 26,
              padding: '0 32px',
              opacity: s,
              transform: `translateX(${(1 - s) * -60}px)`,
            }}
          >
            <Sfx at={at + 8} src="sfx/tick.wav" volume={0.25} />
            <div
              style={{
                width: 60,
                height: 60,
                flexShrink: 0,
                borderRadius: v.numbered ? 18 : '50%',
                background: tick > 0.5 ? tone : 'transparent',
                border: `3px solid ${tone}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 32,
                fontWeight: 800,
                transform: `scale(${0.8 + tick * 0.2})`,
              }}
            >
              {v.numbered ? k + 1 : <Icon name={v.tone === 'danger' ? 'X' : 'Check'} size={38} color={C.navy} strokeWidth={3.5} style={{opacity: tick}} />}
            </div>
            <div style={{fontSize: Math.min(44, rowH * 0.42), fontWeight: 600, lineHeight: 1.2}}>
              <Rich text={it} />
            </div>
          </div>
        );
      })}
    </Center>
  );
};

// ---------- phone frame (shared by chat + phone) ----------
const PhoneFrame: React.FC<{children: React.ReactNode; header?: React.ReactNode}> = ({children, header}) => {
  const s = useSpring(0, 16);
  return (
    <div
      style={{
        width: 420,
        height: 660,
        borderRadius: 64,
        border: '10px solid #2A2850',
        background: 'linear-gradient(180deg, #1B1846, #0F0D2E)',
        boxShadow: '0 40px 100px rgba(0,0,0,0.5), 0 0 0 2px rgba(255,255,255,0.08)',
        overflow: 'hidden',
        position: 'relative',
        transform: `translateY(${(1 - s) * 120}px) rotate(${(1 - s) * -6}deg)`,
        opacity: s,
      }}
    >
      <div style={{position: 'absolute', top: 14, left: '50%', marginLeft: -60, width: 120, height: 30, borderRadius: 20, background: '#000'}} />
      {header}
      <div style={{position: 'absolute', top: header ? 150 : 70, left: 20, right: 20, bottom: 20}}>{children}</div>
    </div>
  );
};

const Chat: React.FC<VP<'chat'>> = ({v, sceneLen, lineStarts}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = v.messages.length;
  return (
    <Center>
      <PhoneFrame
        header={
          <div style={{position: 'absolute', top: 62, left: 0, right: 0, height: 74, display: 'flex', alignItems: 'center', gap: 16, padding: '0 26px', borderBottom: '1px solid rgba(255,255,255,0.1)'}}>
            <div style={{width: 52, height: 52, borderRadius: '50%', background: '#3A3670', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Icon name="User" size={30} color={C.silver} />
            </div>
            <div style={{fontSize: 28, fontWeight: 700}}>{v.name}</div>
          </div>
        }
      >
        <div style={{display: 'flex', flexDirection: 'column', gap: 14, justifyContent: 'flex-end', height: '100%'}}>
          {v.messages.map((m, k) => {
            const at = revealAt(k, n, lineStarts, sceneLen) + 6;
            const s = spring({frame: f - at, fps, config: {damping: 14, stiffness: 170}});
            if (f < at) return null;
            const me = m.from === 'me';
            return (
              <div
                key={k}
                style={{
                  alignSelf: me ? 'flex-end' : 'flex-start',
                  maxWidth: '82%',
                  padding: '14px 20px',
                  borderRadius: 24,
                  borderBottomRightRadius: me ? 6 : 24,
                  borderBottomLeftRadius: me ? 24 : 6,
                  background: me ? GRADIENT : '#2E2A62',
                  fontSize: 25,
                  lineHeight: 1.3,
                  transform: `scale(${s})`,
                  transformOrigin: me ? 'bottom right' : 'bottom left',
                }}
              >
                <Sfx at={at} src="sfx/tick.wav" volume={0.18} />
                <Rich text={m.text} />
              </div>
            );
          })}
        </div>
      </PhoneFrame>
    </Center>
  );
};

const Phone: React.FC<VP<'phone'>> = ({v}) => {
  const f = useCurrentFrame();
  const n = useSpring(14, 13);
  const warn = useSpring(40, 12);
  return (
    <Center>
      <PhoneFrame>
        <div style={{textAlign: 'center', marginTop: 10, fontSize: 92, fontWeight: 300, letterSpacing: '-0.02em'}}>9:41</div>
        <div style={{textAlign: 'center', fontSize: 22, color: C.muted}}>Notification</div>
        <div
          style={{
            marginTop: 40,
            padding: 22,
            borderRadius: 26,
            background: 'rgba(255,255,255,0.13)',
            backdropFilter: 'blur(10px)',
            transform: `translateY(${(1 - n) * -260}px)`,
            opacity: n,
          }}
        >
          <div style={{display: 'flex', alignItems: 'center', gap: 12, fontSize: 20, color: C.silver, textTransform: 'uppercase', letterSpacing: '0.08em'}}>
            <div style={{width: 36, height: 36, borderRadius: 10, background: GRADIENT, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Icon name={v.icon ?? 'Bell'} size={22} color="#fff" />
            </div>
            {v.app}
          </div>
          <div style={{fontSize: 32, fontWeight: 700, marginTop: 12}}>{v.title}</div>
          <div style={{fontSize: 27, color: C.muted, marginTop: 6, lineHeight: 1.3}}>{v.body}</div>
        </div>
        {v.warning && f > 40 && (
          <div
            style={{
              marginTop: 26,
              padding: '16px 18px',
              borderRadius: 20,
              background: 'rgba(255,77,109,0.16)',
              border: `2px solid ${C.danger}`,
              color: '#FFD0D9',
              fontSize: 23,
              fontWeight: 600,
              display: 'flex',
              gap: 12,
              alignItems: 'center',
              transform: `scale(${warn})`,
            }}
          >
            <Icon name="TriangleAlert" size={30} color={C.danger} />
            {v.warning}
          </div>
        )}
      </PhoneFrame>
      <Sfx at={14} src="sfx/tick.wav" volume={0.25} />
    </Center>
  );
};

// ---------- stamp ----------
const Stamp: React.FC<VP<'stamp'>> = ({v}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const col = v.tone === 'danger' ? C.danger : v.tone === 'ok' ? C.ok : C.violet;
  const s = spring({frame: f - 8, fps, config: {damping: 9, stiffness: 220, mass: 0.6}});
  const scale = interpolate(s, [0, 1], [2.4, 1]);
  return (
    <Center gap={34}>
      {v.icon && <Icon name={v.icon} size={150} color={col} style={{opacity: useSpring(0), filter: `drop-shadow(0 0 30px ${col})`}} />}
      <div
        style={{
          fontSize: v.text.length > 14 ? 70 : v.text.length > 9 ? 84 : 104,
          fontWeight: 800,
          letterSpacing: '0.04em',
          textTransform: 'uppercase',
          color: col,
          border: `8px solid ${col}`,
          borderRadius: 24,
          padding: '14px 40px',
          transform: `rotate(-6deg) scale(${f < 8 ? 2.4 : scale})`,
          opacity: f < 8 ? 0 : Math.min(1, s * 2),
          textAlign: 'center',
          maxWidth: 880,
          boxShadow: `0 0 50px ${col}55, inset 0 0 30px ${col}33`,
        }}
      >
        {v.text}
      </div>
      {v.sub && <div style={{fontSize: 40, color: C.muted, textAlign: 'center', opacity: useSpring(22)}}><Rich text={v.sub} /></div>}
      <Sfx at={10} src="sfx/thump.wav" volume={0.45} />
    </Center>
  );
};

// ---------- icons grid ----------
const Icons: React.FC<VP<'icons'>> = ({v, sceneLen, lineStarts}) => {
  const card = useLook().card;
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = v.items.length;
  const cols = n <= 2 ? n : n === 4 ? 2 : 3;
  const size = cols === 3 ? 270 : 360;
  return (
    <Center>
      {v.title && <div style={{fontSize: 52, fontWeight: 800, textAlign: 'center'}}><Rich text={v.title} /></div>}
      <div style={{display: 'grid', gridTemplateColumns: `repeat(${cols}, ${size}px)`, gap: 26}}>
        {v.items.map((it, k) => {
          const at = revealAt(k, n, lineStarts, sceneLen);
          const s = spring({frame: f - at, fps, config: {damping: 12, stiffness: 160}});
          return (
            <div
              key={k}
              style={{...card, height: size * 0.82, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 18, transform: `scale(${s})`, opacity: s}}
            >
              {it.image ? (
                <div style={{position: 'relative', width: size * 0.56, height: size * 0.56, borderRadius: 28, overflow: 'hidden', border: `4px solid ${C.violet}`, boxShadow: '0 10px 40px rgba(124,58,237,0.5)'}}>
                  <Img src={staticFile(it.image)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 20%'}} />
                  {it.credit && <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, fontSize: 12, color: '#fff', background: 'rgba(0,0,0,0.45)', textAlign: 'center', padding: '2px 0'}}>{it.credit}</div>}
                </div>
              ) : (
                <div style={{width: 110, height: 110, borderRadius: 32, background: GRADIENT, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 40px rgba(124,58,237,0.5)'}}>
                  <Icon name={it.icon} size={62} color="#fff" />
                </div>
              )}
              <div style={{fontSize: 34, fontWeight: 600, textAlign: 'center', padding: '0 14px', lineHeight: 1.2}}>{it.label}</div>
            </div>
          );
        })}
      </div>
    </Center>
  );
};

// ---------- bars ----------
const Bars: React.FC<VP<'bars'>> = ({v, sceneLen, lineStarts}) => {
  const f = useCurrentFrame();
  const max = Math.max(...v.items.map((i) => i.value));
  const n = v.items.length;
  return (
    <Center gap={30}>
      {v.title && <div style={{fontSize: 50, fontWeight: 800, textAlign: 'center'}}><Rich text={v.title} /></div>}
      {v.items.map((it, k) => {
        const at = revealAt(k, n, lineStarts, sceneLen);
        const t = interpolate(f, [at, at + 24], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
        return (
          <div key={k} style={{width: 860}}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 36, fontWeight: 600, marginBottom: 10, opacity: Math.min(1, t * 3)}}>
              <span>{it.label}</span>
              <span style={{fontVariantNumeric: 'tabular-nums'}}>
                {Math.round(it.value * t).toLocaleString('en-IN')}
                {v.suffix ?? ''}
              </span>
            </div>
            <div style={{height: 46, borderRadius: 23, background: 'rgba(255,255,255,0.08)', overflow: 'hidden'}}>
              <div
                style={{
                  width: `${(it.value / max) * 100 * t}%`,
                  height: '100%',
                  borderRadius: 23,
                  background: it.highlight ? GRADIENT : 'rgba(201,204,232,0.45)',
                  boxShadow: it.highlight ? '0 0 30px rgba(124,58,237,0.6)' : undefined,
                }}
              />
            </div>
          </div>
        );
      })}
    </Center>
  );
};

// ---------- CTA ----------
const Cta: React.FC<VP<'cta'>> = ({v}) => {
  const card = useLook().card;
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const logo = useSpring(0, 12);
  return (
    <Center gap={34}>
      <Img src={staticFile('brand/logo.png')} style={{width: 520, transform: `scale(${0.7 + logo * 0.3})`, opacity: logo, filter: 'drop-shadow(0 0 40px rgba(124,58,237,0.6))'}} />
      <div style={{fontSize: 72, fontWeight: 800, textAlign: 'center', opacity: useSpring(8)}}><Rich text={v.text} /></div>
      {v.sub && <div style={{fontSize: 40, color: C.muted, textAlign: 'center', opacity: useSpring(14)}}><Rich text={v.sub} /></div>}
      <div style={{display: 'flex', gap: 40, marginTop: 10}}>
        {['Heart', 'Send', 'Bookmark', 'UserPlus'].map((ic, k) => {
          const s = spring({frame: f - 18 - k * 5, fps, config: {damping: 9, stiffness: 200}});
          return (
            <div key={ic} style={{...card, width: 120, height: 120, borderRadius: 34, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${s}) translateY(${Math.sin((f - k * 8) / 8) * 4}px)`}}>
              <Icon name={ic} size={56} color={k === 0 ? C.danger : C.white} />
            </div>
          );
        })}
      </div>
      {v.handle && <div style={{fontSize: 36, fontWeight: 600, color: C.silver, opacity: useSpring(30)}}>{v.handle}</div>}
    </Center>
  );
};

export const VisualView: React.FC<{v: Visual; sceneLen: number; lineStarts: number[]}> = ({v, sceneLen, lineStarts}) => {
  const p = {sceneLen, lineStarts} as const;
  switch (v.type) {
    case 'title': return <Title v={v} {...p} />;
    case 'counter': return <Counter v={v} {...p} />;
    case 'checklist': return <Checklist v={v} {...p} />;
    case 'chat': return <Chat v={v} {...p} />;
    case 'phone': return <Phone v={v} {...p} />;
    case 'stamp': return <Stamp v={v} {...p} />;
    case 'icons': return <Icons v={v} {...p} />;
    case 'bars': return <Bars v={v} {...p} />;
    case 'cta': return <Cta v={v} {...p} />;
    case 'kinetic': return <Kinetic v={v} {...p} />;
    case 'doodle': return <Doodle v={v} {...p} />;
    case 'ticker': return <Ticker v={v} {...p} />;
    case 'flow': return <Flow v={v} {...p} />;
    case 'network': return <Network v={v} {...p} />;
    case 'domino': return <Domino v={v} {...p} />;
    case 'globe': return <Globe v={v} {...p} />;
  }
};
