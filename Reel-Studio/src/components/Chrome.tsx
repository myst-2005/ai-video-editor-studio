// Always-on layers: header (logo + scene label), presenter circle, scene wipe, safe-zone overlay.
import React from 'react';
import {AbsoluteFill, Img, getStaticFiles, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, GRADIENT, H, LAYOUT, PRESENTER, SAFE, W} from '../theme';
import {FONT} from '../fonts';
import {useLook} from '../looks';

export const Header: React.FC<{label: string}> = ({label}) => {
  const look = useLook();
  const {top, left, right, height} = LAYOUT.header;
  return (
    <div style={{position: 'absolute', top, left, right, height, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
      <div style={{height, display: 'flex', alignItems: 'center', padding: look.light ? '0 18px' : 0, borderRadius: 18, background: look.light ? C.navy : 'transparent'}}>
        <Img src={staticFile('brand/logo.png')} style={{height: look.light ? height - 14 : height, width: 'auto'}} />
      </div>
      <div
        style={{
          fontFamily: FONT,
          fontWeight: 600,
          fontSize: 26,
          letterSpacing: '0.14em',
          textTransform: 'uppercase',
          color: look.light ? look.text : C.silver,
          padding: '10px 22px',
          borderRadius: 999,
          border: `1.5px solid ${look.light ? look.text : C.glassBorder}`,
          background: look.light ? 'rgba(255,255,255,0.6)' : C.glass,
        }}
      >
        {label}
      </div>
    </div>
  );
};

const hasPhoto = () => getStaticFiles().some((f) => f.name === 'brand/presenter.png');

/** Presenter photo in a ring that pulses with the loudness of the voice. */
export const Presenter: React.FC<{envelope: number[]}> = ({envelope}) => {
  const f = useCurrentFrame();
  const look = useLook();
  const e = envelope[Math.min(f, envelope.length - 1)] ?? 0;
  const {cx, cy, d} = LAYOUT.presenter;
  const ring = d + 22 + e * 26;
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: cx - ring / 2,
          top: cy - ring / 2,
          width: ring,
          height: ring,
          borderRadius: '50%',
          background: `conic-gradient(from ${f * 3}deg, ${C.purple}, ${C.blue}, ${C.violet}, ${C.purple})`,
          boxShadow: `0 0 ${20 + e * 60}px rgba(124,58,237,${0.35 + e * 0.5})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: cx - d / 2,
          top: cy - d / 2,
          width: d,
          height: d,
          borderRadius: '50%',
          overflow: 'hidden',
          background: C.navy2,
          border: `6px solid ${C.navy}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {hasPhoto() ? (
          <Img src={staticFile('brand/presenter.png')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        ) : (
          <span style={{fontFamily: FONT, fontWeight: 800, fontSize: 84, color: C.white}}>{PRESENTER.name[0]}</span>
        )}
      </div>
      <div style={{position: 'absolute', left: cx + d / 2 + 34, top: cy - 52, fontFamily: FONT}}>
        <div style={{fontWeight: 700, fontSize: 40, color: look.text}}>{PRESENTER.name}</div>
        <div
          style={{
            fontWeight: 700,
            fontSize: 26,
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            ...(look.light || look.name === 'bold'
              ? {color: look.name === 'bold' ? '#FFD400' : C.purple}
              : {background: GRADIENT, WebkitBackgroundClip: 'text', color: 'transparent'}),
          }}
        >
          {PRESENTER.role}
        </div>
      </div>
    </>
  );
};

/** Diagonal colour bar that sweeps across on a scene cut (first ~8 frames of a scene). */
export const Wipe: React.FC<{color: string}> = ({color}) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, 8], [-0.2, 1.4], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  if (f > 8) return null;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
      <div style={{position: 'absolute', top: -400, left: x * W - 500, width: 260, height: H + 800, background: color, transform: 'rotate(14deg)', opacity: 0.9}} />
    </AbsoluteFill>
  );
};

/** Red overlay over areas Instagram covers. Only used for frame checks. */
export const SafeZones: React.FC = () => {
  const z: React.CSSProperties = {position: 'absolute', background: 'rgba(255,0,60,0.28)', border: '2px dashed rgba(255,80,110,0.9)'};
  const t: React.CSSProperties = {fontFamily: 'monospace', fontSize: 22, color: '#fff', padding: 8};
  return (
    <AbsoluteFill>
      <div style={{...z, left: 0, top: 0, width: W, height: SAFE.top}}><div style={t}>top {SAFE.top}px</div></div>
      <div style={{...z, left: 0, top: H - SAFE.bottom, width: W, height: SAFE.bottom}}><div style={t}>bottom {SAFE.bottom}px</div></div>
      <div style={{...z, left: W - SAFE.right, top: SAFE.rightFromY, width: SAFE.right, height: H - SAFE.bottom - SAFE.rightFromY}}>
        <div style={t}>btns</div>
      </div>
    </AbsoluteFill>
  );
};
