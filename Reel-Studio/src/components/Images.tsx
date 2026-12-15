// Real photos and logos placed on top of a scene (scene.images in script.json).
import React from 'react';
import {Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {SceneImage} from '../types';
import {useLook} from '../looks';
import {FONT} from '../fonts';

export const ImageBadge: React.FC<{img: SceneImage; at: number}> = ({img, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const s = spring({frame: f - at, fps, config: {damping: 12, stiffness: 170}});
  if (f < at) return null;
  const style = img.style ?? 'card';
  const wrap: React.CSSProperties =
    style === 'card'
      ? {background: '#FFFFFF', borderRadius: 22, padding: 16, boxShadow: '0 14px 40px rgba(0,0,0,0.35)', border: look.light ? `3px solid ${look.ink}` : 'none'}
      : style === 'photo'
        ? {borderRadius: 28, overflow: 'hidden', border: `5px solid ${look.accent}`, boxShadow: `0 0 40px ${look.accent}66`}
        : {};
  return (
    <div
      style={{
        position: 'absolute',
        left: img.x,
        top: img.y,
        width: img.w,
        transform: `scale(${s}) rotate(${(1 - s) * -6}deg)`,
        opacity: Math.min(1, s * 1.5),
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 8,
      }}
    >
      <div style={{...wrap, width: '100%', boxSizing: 'border-box', position: 'relative'}}>
        <Img src={staticFile(img.src)} style={{width: '100%', height: 'auto', display: 'block'}} />
        {img.credit && (
          <div style={{position: 'absolute', right: 6, bottom: 4, fontFamily: FONT, fontSize: 14, color: '#fff', textShadow: '0 1px 3px #000', opacity: 0.85}}>{img.credit}</div>
        )}
      </div>
      {img.label && <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 30, color: look.text, textAlign: 'center'}}>{img.label}</div>}
    </div>
  );
};

/** Scene image layer; each image lands with its caption line. */
export const SceneImages: React.FC<{images: SceneImage[]; lineStarts: number[]}> = ({images, lineStarts}) => (
  <>
    {images.map((img, i) => (
      <ImageBadge key={i} img={img} at={(lineStarts[img.at ?? 0] ?? 0) + 6 + i * 3} />
    ))}
  </>
);
