// Compile design-system/tokens.json to build/tokens.css, laid out the way the Design System page compiles it
// (the page generates its own; this copy is what the manual and the local checks load), and check contrast in every theme.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const pkg = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const root = `${pkg}/design-system`;
const t = JSON.parse(fs.readFileSync(`${root}/tokens.json`, 'utf8'));
const themes = t.color.themes.map((x) => x.id);
const first = themes[0];
const colors = Object.fromEntries(t.color.tokens.map((c) => [c.name, c.value]));

const raw = (name, theme) => {
  const v = colors[name];
  if (v === undefined) throw new Error('missing colour token ' + name);
  return typeof v === 'string' ? v : (v[theme] ?? v[first]);
};
export const resolve = (name, theme, depth = 0) => {
  if (depth > 16) throw new Error('alias cycle at ' + name);
  const v = raw(name, theme);
  const m = /^\{(.+)\}$/.exec(v);
  return m ? resolve(m[1], theme, depth + 1) : v;
};
const cssVal = (v) => { const m = /^\{(.+)\}$/.exec(v); return m ? `var(--${m[1]})` : v; };

// ---- validate names
const nameRe = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$/;
const seen = new Set();
for (const fam of Object.keys(t)) {
  if (fam === 'type' || !t[fam] || !Array.isArray(t[fam].tokens)) continue;
  for (const tok of t[fam].tokens) {
    if (!nameRe.test(tok.name)) throw new Error('bad name ' + tok.name);
    if (seen.has(tok.name)) throw new Error('duplicate name ' + tok.name);
    seen.add(tok.name);
    if (!tok.usage) throw new Error('no usage on ' + tok.name);
  }
}
for (const c of t.color.tokens) for (const th of themes) {
  const v = resolve(c.name, th);
  if (!/^#[0-9a-f]{6}$/.test(v)) throw new Error(`bad colour ${c.name}/${th}: ${v}`);
}

// ---- css
let css = `/* ${t.name} — generated from tokens.json */\n`;
const themeBlock = (th) => {
  let s = '';
  for (const c of t.color.tokens) s += `  --${c.name}: ${cssVal(raw(c.name, th))};\n`;
  for (const sh of t.shadow?.tokens ?? []) s += `  --${sh.name}: ${typeof sh.value === 'string' ? sh.value : (sh.value[th] ?? sh.value[first])};\n`;
  return s;
};
css += `:root, [data-theme="${first}"] {\n${themeBlock(first)}}\n`;
for (const th of themes.slice(1)) css += `[data-theme="${th}"] {\n${themeBlock(th)}}\n`;
css += ':root {\n';
for (const fam of Object.keys(t)) {
  if (['color', 'type', 'shadow', 'name', 'version'].includes(fam)) continue;
  for (const tok of t[fam].tokens) css += `  --${tok.name}: ${tok.value};\n`;
}
for (const [k, v] of Object.entries(t.type.families)) css += `  --font-${k}: ${v};\n`;
css += '}\n';
for (const g of t.type.groups) for (const s of g.styles) {
  css += `.${s.name} { font-family: var(--font-${s.family ?? g.family}); font-size: ${s.fontSize}; line-height: ${s.lineHeight};`;
  if (s.fontWeight) css += ` font-weight: ${s.fontWeight};`;
  if (s.letterSpacing) css += ` letter-spacing: ${s.letterSpacing};`;
  if (s.fontStyle) css += ` font-style: ${s.fontStyle};`;
  if (s.opticalSize) css += ` font-variation-settings: 'opsz' ${s.opticalSize};`;
  css += ' }\n';
}
for (const f of t.type.fonts) {
  css += `@font-face { font-family: "${f.family}"; src: url("../design-system/${f.file}") format("woff2"); font-weight: ${f.weight}; font-style: ${f.style ?? 'normal'}; }\n`;
}
fs.mkdirSync(`${pkg}/build`, { recursive: true });
fs.writeFileSync(`${pkg}/build/tokens.css`, css);

// ---- contrast
const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const lum = (h) => { const n = parseInt(h.slice(1), 16); return 0.2126 * lin(n >> 16) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255); };
export const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
const lstar = (h) => { const y = lum(h); return y > 0.008856 ? 116 * Math.cbrt(y) - 16 : 903.3 * y; };

const grounds = ['paper', 'paper-card', 'paper-shade'];
const pairs = [
  ['ink', grounds, 4.5], ['ink-soft', grounds, 4.5], ['ink-faint', grounds, 4.5],
  ['rule-strong', grounds, 3], ['crew', grounds, 4.5], ['tally', grounds, 4.5], ['lantern-ink', grounds, 4.5],
  ['focus', grounds, 3], ['world', grounds, 3],
  ['on-world', ['world'], 4.5], ['on-crew', ['crew'], 4.5], ['on-lantern', ['lantern'], 4.5], ['on-tally', ['tally'], 4.5],
  ['glow', ['night'], 4.5], ['lantern', ['night'], 3],
  ['on-dial-1', ['dial-1'], 4.5], ['on-dial-2', ['dial-2'], 4.5], ['on-dial-3', ['dial-3'], 4.5], ['on-dial-4', ['dial-4'], 4.5], ['on-dial-5', ['dial-5'], 4.5],
  ['ink', ['dial-1', 'dial-2', 'dial-3', 'dial-4', 'dial-5'], 0], // keyline on fills: informational
];
let fails = 0;
const rows = [];
for (const th of themes) for (const [fg, bgs, min] of pairs) for (const bg of bgs) {
  const r = ratio(resolve(fg, th), resolve(bg, th));
  const ok = r >= min;
  if (!ok) fails++;
  rows.push(`${ok ? 'ok  ' : 'FAIL'} ${th.padEnd(6)} ${fg.padEnd(12)} on ${bg.padEnd(12)} ${r.toFixed(2)} (min ${min})`);
}
if (process.argv.includes('--verbose')) console.log(rows.join('\n'));
else console.log(rows.filter((r) => r.startsWith('FAIL')).join('\n') || 'all declared pairs pass');
for (const th of themes) console.log(th, 'dial L*:', [1, 2, 3, 4, 5].map((n) => Math.round(lstar(resolve('dial-' + n, th)))).join(' → '),
  '| seats L*: world', Math.round(lstar(resolve('world', th))), 'crew', Math.round(lstar(resolve('crew', th))), 'tally', Math.round(lstar(resolve('tally', th))));
console.log(`${seen.size} tokens outside type, ${t.type.groups.reduce((n, g) => n + g.styles.length, 0)} type styles; ${fails} contrast failures`);
process.exitCode = fails ? 1 : 0;
