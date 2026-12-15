// Shape of reels/<id>/script.json (written by Claude, approved by you)
// and public/reels/<id>/data.json (written by `npm run prep`).

export type Line = {
  /** Caption shown on screen. Wrap English words to highlight in *stars*. */
  text: string;
  /** What the voice should read, when it differs (numbers, years, short forms). */
  say?: string;
  /** ElevenLabs v3/v4 audio tag(s) put before this line, e.g. "[curious]". Not spoken, not shown. */
  tag?: string;
};

export type Visual =
  | {type: 'title'; kicker?: string; text: string; sub?: string}
  | {type: 'counter'; value: number; from?: number; prefix?: string; suffix?: string; label: string; icon?: string; decimals?: number}
  | {type: 'checklist'; title?: string; items: string[]; numbered?: boolean; tone?: 'ok' | 'danger'}
  | {type: 'chat'; name: string; messages: {from: 'them' | 'me'; text: string}[]}
  | {type: 'phone'; app: string; title: string; body: string; icon?: string; warning?: string}
  | {type: 'stamp'; text: string; tone?: 'danger' | 'ok' | 'brand'; icon?: string; sub?: string}
  | {type: 'icons'; title?: string; items: {icon: string; label: string; image?: string; credit?: string}[]}
  | {type: 'bars'; title?: string; suffix?: string; items: {label: string; value: number; highlight?: boolean}[]}
  | {type: 'cta'; text: string; sub?: string; handle?: string}
  // --- mixed-style visuals ---
  /** Big words slamming in, one phrase per entry. Last phrase gets the accent. */
  | {type: 'kinetic'; phrases: string[]; size?: number}
  /** Hand-drawn whiteboard diagram, drawn stroke by stroke. Steps land with the scene's lines. */
  | {type: 'doodle'; kind: 'money-loop' | 'chip-ai' | 'growth' | 'learn' | 'split'; labels?: Record<string, string>}
  /** Trading screen: ticker, candle chart (falling or rising), optional breaking-news bar. */
  | {type: 'ticker'; symbol: string; change: number; headline?: string; tag?: string; trend?: 'down' | 'up' | 'crash'}
  /** Boxes with money/goods flowing between them (circular financing). */
  | {type: 'flow'; a: FlowNode; b: FlowNode; top: string; bottom: string}
  /** A web of connected companies. */
  | {type: 'network'; center: string; nodes: string[]}
  /** Tiles falling one after another. */
  | {type: 'domino'; labels: string[]}
  /** Shock wave travelling from one place to another on a dotted globe. */
  | {type: 'globe'; from: string; to: string; caption?: string};

/** A box in a flow visual. image = file in public/ (logo shown on a white badge). */
export type FlowNode = {label: string; icon?: string; image?: string};

/** Photo or logo placed on top of a scene. x/y/w are pixels inside the 920x680 stage. */
export type SceneImage = {
  src: string; // file in public/, e.g. images/nvidia-logo.png
  x: number;
  y: number;
  w: number;
  /** card = logo on a white badge, photo = rounded photo with ring, plain = as is */
  style?: 'card' | 'photo' | 'plain';
  /** appear with this caption line of the scene (0-based) */
  at?: number;
  label?: string;
  credit?: string;
};

export type Scene = {
  label: string;
  /** brand (default) | paper | terminal | bold | pop — see src/looks.tsx */
  look?: 'brand' | 'paper' | 'terminal' | 'bold' | 'pop';
  visual: Visual;
  /** Real photos / logos on top of the visual (from Wikimedia Commons; credit them in sources.md). */
  images?: SceneImage[];
  lines: Line[];
};

export type ReelScript = {
  id: string;
  title: string;
  language: 'ml' | 'en';
  scenes: Scene[];
};

export type TimedLine = {scene: number; line: number; start: number; end: number};
export type TimedScene = {start: number; end: number};

export type ReelData = {
  script: ReelScript;
  audio: string; // path inside public/
  timing: {
    fps: number;
    durationInFrames: number;
    lines: TimedLine[];
    scenes: TimedScene[];
  };
  envelope: number[]; // voice loudness per frame, 0..1
};

export type ReelProps = {
  reelId: string;
  showSafeZones: boolean;
  data: ReelData | null;
};
