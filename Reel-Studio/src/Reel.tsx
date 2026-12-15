import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig, spring} from 'remotion';
import {C, LAYOUT, PRESENTER} from './theme';
import {ReelProps} from './types';
import {Header, Presenter, SafeZones, Wipe} from './components/Chrome';
import {Captions} from './components/Captions';
import {VisualView} from './visuals';
import {SceneImages} from './components/Images';
import {FONT} from './fonts';
import {LOOKS, LookBackground, LookName, LookProvider} from './looks';

const Stage: React.FC<{children: React.ReactNode; len: number}> = ({children, len}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 18, stiffness: 160}});
  const out = interpolate(f, [len - 5, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const {top, left, width, height} = LAYOUT.stage;
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left,
        width,
        height,
        opacity: Math.min(s * 1.4, out),
        transform: `translateY(${(1 - s) * 50}px) scale(${0.94 + s * 0.06})`,
        filter: `blur(${(1 - s) * 8 + (1 - out) * 8}px)`,
      }}
    >
      {children}
    </div>
  );
};

const WIPE: Record<LookName, string> = {brand: C.purple, paper: '#1B1A2E', terminal: '#3DFF8F', bold: '#FFD400', pop: C.purple};

export const Reel: React.FC<ReelProps> = ({data, showSafeZones}) => {
  const f = useCurrentFrame();
  if (!data) {
    return (
      <AbsoluteFill style={{background: C.navy, color: C.white, fontFamily: FONT, fontSize: 40, alignItems: 'center', justifyContent: 'center'}}>
        Run npm run prep first
      </AbsoluteFill>
    );
  }
  const {script, timing, envelope} = data;
  const sceneIdx = Math.max(0, timing.scenes.findIndex((s) => f >= s.start && f < s.end));
  const lookOf = (i: number) => LOOKS[(script.scenes[i].look ?? 'brand') as LookName];
  const look = lookOf(sceneIdx);

  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <LookBackground name={look.name} />
      <Audio src={staticFile(data.audio)} />

      {timing.scenes.map((s, i) => {
        const len = s.end - s.start;
        const lineStarts = timing.lines.filter((l) => l.scene === i).map((l) => l.start - s.start);
        return (
          <Sequence key={i} from={s.start} durationInFrames={len} layout="none">
            <LookProvider look={lookOf(i)}>
              <Stage len={len}>
                <VisualView v={script.scenes[i].visual} sceneLen={len} lineStarts={lineStarts} />
                {script.scenes[i].images && <SceneImages images={script.scenes[i].images!} lineStarts={lineStarts} />}
              </Stage>
            </LookProvider>
          </Sequence>
        );
      })}

      {/* Whoosh on every scene cut, peaking on the cut, mixed under the voice. */}
      {timing.scenes.slice(1).map((s, i) => (
        <Sequence key={`w${i}`} from={Math.max(0, s.start - 9)} durationInFrames={18} layout="none">
          <Audio src={staticFile('sfx/whoosh.wav')} volume={0.28} />
        </Sequence>
      ))}

      <LookProvider look={look}>
        <Header label={script.scenes[sceneIdx].label} />
        <Captions data={data} />
        {PRESENTER.show && <Presenter envelope={envelope} />}
      </LookProvider>

      {/* Colour wipe when the look changes between scenes. */}
      {timing.scenes.slice(1).map((s, i) =>
        lookOf(i + 1).name !== lookOf(i).name ? (
          <Sequence key={`x${i}`} from={s.start} durationInFrames={9} layout="none">
            <Wipe color={WIPE[lookOf(i + 1).name]} />
          </Sequence>
        ) : null,
      )}
      {showSafeZones && <SafeZones />}
    </AbsoluteFill>
  );
};
