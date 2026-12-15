import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {LAYOUT, PRESENTER} from '../theme';
import {useLook} from '../looks';
import {FONT} from '../fonts';
import {Hl, parseRich, plain} from '../util';
import {ReelData} from '../types';

// Long lines get smaller so every caption fits (max 3 lines).
const sizeFor = (s: string) => {
  const n = plain(s).length;
  if (n <= 18) return 78;
  if (n <= 30) return 66;
  if (n <= 44) return 56;
  if (n <= 62) return 50;
  return 44;
};

export const Captions: React.FC<{data: ReelData}> = ({data}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const tl =data.timing.lines.find((l) => f >= l.start && f < l.end);
  if (!tl) return null;
  const line = data.script.scenes[tl.scene].lines[tl.line];
  const local = f - tl.start;

  // Word-by-word entrance, 2 frames apart.
  let w = 0;
  const parts = parseRich(line.text).map((p, pi) => {
    const words = p.text.split(/(\s+)/);
    const inner = words.map((word, wi) => {
      if (/^\s+$/.test(word) || word === '') return <React.Fragment key={wi}>{word}</React.Fragment>;
      const s = spring({frame: local - w++ * 2, fps, config: {damping: 16, stiffness: 180}});
      const style: React.CSSProperties = {display: 'inline-block', opacity: s, transform: `translateY(${(1 - s) * 18}px) scale(${0.92 + s * 0.08})`};
      return p.hl ? (
        <span key={wi} style={style}><Hl>{word}</Hl></span>
      ) : (
        <span key={wi} style={style}>{word}</span>
      );
    });
    return <React.Fragment key={pi}>{inner}</React.Fragment>;
  });

  const {top, left, width} = LAYOUT.captions;
  const height = PRESENTER.show ? LAYOUT.captions.height : 420; // more room when there is no name tag
  return (
    <div style={{position: 'absolute', top, left, width, height, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: sizeFor(line.text),
          lineHeight: 1.32,
          color: look.text,
          textAlign: 'center',
          textShadow: look.captionShadow,
          display: '-webkit-box',
          WebkitLineClamp: 4,
          WebkitBoxOrient: 'vertical',
          overflow: 'hidden',
          padding: '6px 0',
        }}
      >
        {parts}
      </div>
    </div>
  );
};
