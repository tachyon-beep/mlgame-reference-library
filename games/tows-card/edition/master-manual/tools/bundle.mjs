// Build design-system/components/bundle.js and the SVG assets from the sources under design-system/components/src.
// bundle.css is written by hand and is not generated.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire(import.meta.url);
const esbuild = require('esbuild');

const pkg = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const root = `${pkg}/design-system`;
const src = `${root}/components/src`;
const INK = '#1c1a17';

// ---- assets from glyph data
const { GLYPHS } = await import(pathToFileURL(`${src}/glyphs.js`).href);
const groups = {};
for (const [name, g] of Object.entries(GLYPHS)) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="${INK}" fill-rule="${g.rule ?? 'evenodd'}"><title>${g.label}</title>${g.body.replaceAll('currentColor', INK)}</svg>\n`;
  const dir = `${root}/assets/${g.group}`;
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(`${dir}/${name}.svg`, svg);
  (groups[g.group] ??= []).push({ name, ...g });
}
fs.mkdirSync(`${pkg}/build`, { recursive: true });
fs.writeFileSync(`${pkg}/build/glyph-groups.json`, JSON.stringify(groups, null, 1));

// ---- bundle
const NAMES = ['Glyph', 'Capability', 'Route', 'Dial', 'Stamp', 'Token', 'Track', 'Card', 'FriendCard', 'Piece', 'ProgrammePanel', 'PhaseStrip', 'Wordmark', 'Slugline', 'Callout', 'HostLine', 'Plate', 'Chapter', 'Prose', 'Endings', 'IndexList'];
if (fs.existsSync(`${src}/index.jsx`)) {
  const out = await esbuild.build({
    entryPoints: [`${src}/index.jsx`], bundle: true, format: 'iife', write: false, minify: false, target: 'es2019',
    jsxFactory: 'h', jsxFragment: 'Fragment', charset: 'utf8', legalComments: 'none',
    absWorkingDir: root,   // so the path comments esbuild leaves in the bundle do not depend on where this is run from
  });
  let js = out.outputFiles[0].text;
  if (/<\/script|<!--/i.test(js)) throw new Error('bundle holds a literal </script or <!--');
  const header = `/* @ds-bundle: ${JSON.stringify({ format: 4, namespace: 'TOWS', components: NAMES.map((name) => ({ name })) })} */\n`;
  fs.writeFileSync(`${root}/components/bundle.js`, header + js);
  console.log('bundle.js', (header + js).length, 'bytes; bundle.css', fs.statSync(`${root}/components/bundle.css`).size, 'bytes');
}
console.log(Object.entries(groups).map(([k, v]) => `${k}: ${v.length}`).join(' · '));
