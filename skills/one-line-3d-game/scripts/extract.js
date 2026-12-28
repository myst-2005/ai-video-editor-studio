#!/usr/bin/env node
/* Recover game.js from a game HTML built by this skill (it is the last <script> in the file).
   node scripts/extract.js <game.html> [-o game.js] */
'use strict';
const fs = require('fs'), path = require('path');
const a = process.argv.slice(2);
if (!a.length) { console.error('usage: node extract.js <game.html> [-o game.js]'); process.exit(2); }
const html = fs.readFileSync(a[0], 'utf8');
const i = html.lastIndexOf('<script>'), j = html.lastIndexOf('</script>');
if (i < 0 || j < i || !/\bGame\s*\(/.test(html.slice(i, j))) { console.error('This HTML was not built by this skill (no Game({...}) script found).'); process.exit(1); }
const out = path.resolve(a.indexOf('-o') >= 0 ? a[a.indexOf('-o') + 1] : 'game.js');
fs.writeFileSync(out, html.slice(i + 8, j).replace(/<\\\/script/gi, '</script').replace(/<\\!--/g, '<!--'));
console.log('wrote ' + out);
