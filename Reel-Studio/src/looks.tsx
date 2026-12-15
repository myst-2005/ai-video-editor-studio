// Scene "looks". A reel can switch look on every scene, so the video keeps changing every few seconds:
//   brand    – MYST navy/purple (default)
//   paper    – whiteboard: off-white board, marker doodles
//   terminal – dark trading screen: grid, green/red, mono type
//   bold     – full-bleed purple gradient for kinetic text slams
//   pop      – full-bleed yellow, black text (pattern interrupt)
import React, {createContext, useContext} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, GRADIENT} from './theme';

export type LookName = 'brand' | 'paper' | 'terminal' | 'bold' | 'pop';

export type Look = {
  name: LookName;
  text: string;
  muted: string;
  ink: string; // doodle / chart line colour
  accent: string;
  up: string;
  down: string;
  card: React.CSSProperties;
  captionShadow: string;
  light: boolean;
};

const darkCard: React.CSSProperties = {
  background: 'rgba(255,255,255,0.06)',
  border: `1.5px solid ${C.glassBorder}`,
  borderRadius: 36,
  boxShadow: '0 30px 80px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08)',
};

export const LOOKS: Record<LookName, Look> = {
  brand: {name: 'brand', text: C.white, muted: C.muted, ink: C.white, accent: C.violet, up: C.ok, down: C.danger, card: darkCard, captionShadow: '0 4px 24px rgba(0,0,0,0.45)', light: false},
  paper: {
    name: 'paper',
    text: '#1B1A2E',
    muted: '#5B5A70',
    ink: '#1B1A2E',
    accent: C.purple,
    up: '#159A5B',
    down: '#E0383E',
    card: {background: '#FFFFFF', border: '3px solid #1B1A2E', borderRadius: 28, boxShadow: '8px 8px 0 #1B1A2E'},
    captionShadow: 'none',
    light: true,
  },
  terminal: {
    name: 'terminal',
    text: '#E6F1EA',
    muted: '#7E9A8A',
    ink: '#3DFF8F',
    accent: '#3DFF8F',
    up: '#3DFF8F',
    down: '#FF3B4E',
    card: {background: 'rgba(10,20,14,0.85)', border: '1.5px solid rgba(61,255,143,0.35)', borderRadius: 14, boxShadow: '0 0 40px rgba(61,255,143,0.08)'},
    captionShadow: '0 3px 18px rgba(0,0,0,0.8)',
    light: false,
  },
  bold: {name: 'bold', text: C.white, muted: 'rgba(255,255,255,0.8)', ink: C.white, accent: '#FFD400', up: C.ok, down: '#FFD400', card: darkCard, captionShadow: '0 4px 24px rgba(20,0,60,0.45)', light: false},
  pop: {
    name: 'pop',
    text: '#0D0C2B',
    muted: '#3B3A55',
    ink: '#0D0C2B',
    accent: C.purple,
    up: '#0D0C2B',
    down: '#E0383E',
    card: {background: '#0D0C2B', color: '#FFD400', borderRadius: 28},
    captionShadow: 'none',
    light: true,
  },
};

const Ctx = createContext<Look>(LOOKS.brand);
export const LookProvider: React.FC<{look: Look; children: React.ReactNode}> = ({look, children}) => <Ctx.Provider value={look}>{children}</Ctx.Provider>;
export const useLook = () => useContext(Ctx);

const BrandBg: React.FC = () => {
  const f = useCurrentFrame();
  const a = Math.sin(f / 90) * 60;
  const b = Math.cos(f / 110) * 70;
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(620px 620px at ${200 + a}px ${420 + b}px, rgba(124,58,237,0.42), transparent 70%),
                       radial-gradient(700px 700px at ${900 - b}px ${1250 + a}px, rgba(59,91,255,0.30), transparent 70%)`,
        }}
      />
      <AbsoluteFill
        style={{
          opacity: 0.06,
          backgroundImage: 'linear-gradient(#fff 1px, transparent 1px), linear-gradient(90deg, #fff 1px, transparent 1px)',
          backgroundSize: '72px 72px',
          backgroundPosition: `0 ${(f * 0.4) % 72}px`,
        }}
      />
      <AbsoluteFill style={{background: 'radial-gradient(closest-side at 50% 45%, transparent 60%, rgba(5,4,20,0.65))'}} />
    </AbsoluteFill>
  );
};

const PaperBg: React.FC = () => (
  <AbsoluteFill style={{background: '#F6F4EE'}}>
    <AbsoluteFill style={{opacity: 0.5, backgroundImage: 'radial-gradient(#C9C5B8 1.6px, transparent 1.6px)', backgroundSize: '36px 36px'}} />
    <AbsoluteFill style={{background: 'radial-gradient(closest-side at 50% 45%, transparent 70%, rgba(120,110,80,0.12))'}} />
  </AbsoluteFill>
);

const TerminalBg: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#05080A'}}>
      <AbsoluteFill
        style={{
          opacity: 0.18,
          backgroundImage: 'linear-gradient(rgba(61,255,143,0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(61,255,143,0.5) 1px, transparent 1px)',
          backgroundSize: '90px 90px',
          backgroundPosition: `${(-f * 0.6) % 90}px 0`,
        }}
      />
      <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0 2px, transparent 2px 4px)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(closest-side at 50% 40%, rgba(61,255,143,0.07), transparent 80%)'}} />
    </AbsoluteFill>
  );
};

const BoldBg: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: GRADIENT}}>
      <AbsoluteFill
        style={{
          opacity: 0.14,
          backgroundImage: 'repeating-linear-gradient(-45deg, #fff 0 4px, transparent 4px 46px)',
          backgroundPosition: `${f * 2}px 0`,
        }}
      />
    </AbsoluteFill>
  );
};

const PopBg: React.FC = () => (
  <AbsoluteFill style={{background: '#FFD400'}}>
    <AbsoluteFill style={{opacity: 0.18, backgroundImage: 'radial-gradient(#0D0C2B 3px, transparent 3px)', backgroundSize: '28px 28px'}} />
  </AbsoluteFill>
);

export const LookBackground: React.FC<{name: LookName}> = ({name}) =>
  name === 'paper' ? <PaperBg /> : name === 'terminal' ? <TerminalBg /> : name === 'bold' ? <BoldBg /> : name === 'pop' ? <PopBg /> : <BrandBg />;
