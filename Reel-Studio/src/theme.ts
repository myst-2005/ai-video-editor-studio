// MYST Edge brand + Instagram layout rules. Edit here, every reel picks it up.

export const W = 1080;
export const H = 1920;
export const FPS = 30;

// Brand colours (from the MYST Edge letterhead skill).
export const C = {
  navy: '#0D0C2B',
  navy2: '#16134A',
  purple: '#7C3AED',
  violet: '#8B5CF6',
  blue: '#3B5BFF',
  white: '#FFFFFF',
  silver: '#C9CCE8',
  muted: 'rgba(235,236,255,0.68)',
  glass: 'rgba(255,255,255,0.06)',
  glassBorder: 'rgba(255,255,255,0.14)',
  danger: '#FF4D6D',
  ok: '#2DD4A0',
  amber: '#FFC24B',
};

export const GRADIENT = `linear-gradient(100deg, ${C.purple} 0%, ${C.violet} 45%, ${C.blue} 100%)`;

// Presenter shown in the bottom-left circle. Put a photo at public/brand/presenter.png
// (square, face centred; a plain or removed background looks best).
export const PRESENTER = {
  show: false, // name tag + photo circle at the bottom-left
  name: 'Nazil',
  role: 'MYST Edge',
};

// Instagram Reels UI covers these areas. Nothing important goes inside them.
export const SAFE = {
  top: 180,
  bottom: 400, // y > 1520 is covered by caption/username UI
  right: 130, // x > 950 is covered by like/comment/share buttons ...
  rightFromY: 980, // ... from this y downwards
};

// Layout boxes (all inside the safe area).
export const LAYOUT = {
  header: {top: 196, left: 80, right: 80, height: 64},
  stage: {top: 290, left: 80, width: 920, height: 680},
  captions: {top: 1030, left: 80, width: 870, height: 250},
  presenter: {cx: 175, cy: 1405, d: 180},
};
