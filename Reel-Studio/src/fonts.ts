import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {loadFont as loadMalayalam} from '@remotion/google-fonts/NotoSansMalayalam';
import {loadFont as loadCaveat} from '@remotion/google-fonts/Caveat';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';

// Poppins = MYST Edge brand font (Latin). Malayalam glyphs fall back to Noto Sans Malayalam.
const poppins = loadPoppins('normal', {weights: ['400', '600', '700', '800'], subsets: ['latin']});
const malayalam = loadMalayalam('normal', {weights: ['400', '600', '700', '800'], subsets: ['malayalam']});
const caveat = loadCaveat('normal', {weights: ['700'], subsets: ['latin']});
const mono = loadMono('normal', {weights: ['500', '800'], subsets: ['latin']});
const anton = loadAnton('normal', {weights: ['400'], subsets: ['latin']});

export const FONT = `${poppins.fontFamily}, ${malayalam.fontFamily}, sans-serif`;
/** Hand-written marker look (whiteboard scenes). */
export const HAND = `${caveat.fontFamily}, ${malayalam.fontFamily}, cursive`;
/** Trading-terminal look. */
export const MONO = `${mono.fontFamily}, ${malayalam.fontFamily}, monospace`;
/** Tall condensed display for kinetic slams. */
export const DISPLAY = `${anton.fontFamily}, ${malayalam.fontFamily}, sans-serif`;
