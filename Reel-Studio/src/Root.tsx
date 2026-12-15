import React from 'react';
import {Composition, getStaticFiles, staticFile} from 'remotion';
import {Reel} from './Reel';
import {FPS, H, W} from './theme';
import {ReelData, ReelProps} from './types';

// One composition per prepared reel (public/reels/<id>/data.json), named reel-<id>.
const reelIds = () =>
  getStaticFiles()
    .map((f) => f.name.match(/^reels\/([a-z0-9-]+)\/data\.json$/))
    .filter((m): m is RegExpMatchArray => Boolean(m))
    .map((m) => m[1]);

export const RemotionRoot: React.FC = () => (
  <>
    {reelIds().map((id) => (
      <Composition
        key={id}
        id={`reel-${id}`}
        component={Reel}
        width={W}
        height={H}
        fps={FPS}
        durationInFrames={FPS * 60}
        defaultProps={{reelId: id, showSafeZones: false, data: null} as ReelProps}
        calculateMetadata={async ({props}) => {
          const data: ReelData = await fetch(staticFile(`reels/${props.reelId}/data.json`)).then((r) => r.json());
          return {durationInFrames: data.timing.durationInFrames, props: {...props, data}};
        }}
      />
    ))}
  </>
);
