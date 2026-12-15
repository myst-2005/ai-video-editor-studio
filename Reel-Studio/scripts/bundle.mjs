import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {selectComposition} from '@remotion/renderer';
import {ROOT} from './lib.mjs';

let serveUrl;
export const getBundle = async () => {
  if (!serveUrl) {
    process.stdout.write('  bundling project… ');
    serveUrl = await bundle({entryPoint: path.join(ROOT, 'src', 'index.ts'), publicDir: path.join(ROOT, 'public')});
    console.log('done');
  }
  return serveUrl;
};

export const getComposition = async (id, extraProps = {}) => {
  const url = await getBundle();
  const inputProps = {reelId: id, showSafeZones: false, data: null, ...extraProps};
  const composition = await selectComposition({serveUrl: url, id: `reel-${id}`, inputProps});
  return {url, composition, inputProps};
};
