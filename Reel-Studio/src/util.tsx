import React from 'react';
import {icons, LucideProps} from 'lucide-react';
import {C, GRADIENT} from './theme';

/** Split "Don't trust *OTP* calls" into plain and highlighted parts. */
export const parseRich = (s: string): {text: string; hl: boolean}[] =>
  s.split(/(\*[^*]+\*)/g)
    .filter(Boolean)
    .map((p) => (p.startsWith('*') && p.endsWith('*') ? {text: p.slice(1, -1), hl: true} : {text: p, hl: false}));

export const plain = (s: string) => s.replace(/\*/g, '');

/** Highlighted word as a brand-gradient pill. */
export const Hl: React.FC<{children: React.ReactNode}> = ({children}) => (
  <span
    style={{
      background: GRADIENT,
      color: C.white,
      padding: '0 0.22em',
      borderRadius: '0.22em',
      boxDecorationBreak: 'clone',
      WebkitBoxDecorationBreak: 'clone',
    }}
  >
    {children}
  </span>
);

/** Rich text without per-word animation. */
export const Rich: React.FC<{text: string}> = ({text}) => (
  <>{parseRich(text).map((p, i) => (p.hl ? <Hl key={i}>{p.text}</Hl> : <React.Fragment key={i}>{p.text}</React.Fragment>))}</>
);

/** Lucide icon by name ("ShieldCheck", "Phone", ...). Emoji are not used inside videos. */
export const Icon: React.FC<{name?: string} & LucideProps> = ({name, ...rest}) => {
  const Cmp = (name && icons[name as keyof typeof icons]) || icons.Sparkles;
  return <Cmp strokeWidth={2} {...rest} />;
};

/**
 * When should item k of n appear inside a scene?
 * If the scene has at least n caption lines, item k lands with line k. Otherwise items spread evenly.
 */
export const revealAt = (k: number, n: number, lineStarts: number[], sceneLen: number) => {
  if (lineStarts.length >= n) return lineStarts[k];
  const span = Math.max(1, sceneLen * 0.75 - 10);
  return Math.round(8 + (span * k) / Math.max(1, n));
};
