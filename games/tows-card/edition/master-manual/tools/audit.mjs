// Contrast audit of what the previews actually paint, in every theme:
// every text node and glyph against the background it sits on, and every meaning-carrying border against its surround.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

import { fileURLToPath } from 'node:url';
const base = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const comp = `${base}/design-system/components`;
const themes = JSON.parse(fs.readFileSync(`${base}/design-system/tokens.json`, 'utf8')).color.themes.map((t) => t.id);
const names = fs.readdirSync(comp).filter((d) => fs.existsSync(`${comp}/${d}/preview.html`));
const mime = { '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
const pre = `<link rel="stylesheet" href="/build/tokens.css"><link rel="stylesheet" href="/design-system/components/bundle.css">
<script src="/design-system/components/lib/react.production.min.js"></script><script src="/design-system/components/lib/react-dom.production.min.js"></script><script src="/design-system/components/bundle.js"></script>`;
const srv = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  const blob = /^\/_blob\/([0-9a-f]+)$/.exec(u.pathname);
  if (blob) { const map = JSON.parse(fs.readFileSync(base + '/tools/blobs.json', 'utf8')); if (map[blob[1]]) u.pathname = map[blob[1]]; }
  const m = /^\/harness\/([A-Za-z]+)\/([a-z]+)$/.exec(u.pathname);
  if (m) {
    const html = fs.readFileSync(`${comp}/${m[1]}/preview.html`, 'utf8').replace('<html lang="en">', `<html lang="en" data-theme="${m[2]}">`).replace('<head>', '<head>' + pre);
    res.writeHead(200, { 'content-type': 'text/html' }); res.end(html); return;
  }
  fs.readFile(path.join(base, decodeURIComponent(u.pathname)), (e, d) => { if (e) { res.writeHead(404); res.end(); } else { res.writeHead(200, { 'content-type': mime[path.extname(u.pathname)] || 'application/octet-stream' }); res.end(d); } });
}).listen(0);

const inPage = () => {
  const parse = (c) => { const m = /rgba?\(([^)]+)\)/.exec(c); if (!m) return null; const p = m[1].split(/[ ,/]+/).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
  const lum = (c) => 0.2126 * lin(c.r) + 0.7152 * lin(c.g) + 0.0722 * lin(c.b);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const over = (top, under) => ({ r: top.r * top.a + under.r * (1 - top.a), g: top.g * top.a + under.g * (1 - top.a), b: top.b * top.a + under.b * (1 - top.a), a: 1 });
  const bgOf = (el, skipSelf = false) => {
    let n = skipSelf ? el.parentElement : el;
    const layers = [];
    while (n) {
      if (n.classList && n.classList.contains('tows-dial__cell')) { const c = parse(getComputedStyle(n, '::before').backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a === 1) break; } }
      const c = parse(getComputedStyle(n).backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a === 1) break; }
      n = n.parentElement;
    }
    let out = { r: 255, g: 255, b: 255, a: 1 };
    for (const l of layers.reverse()) out = over(l, out);
    return out;
  };
  const where = (el) => { const cls = (el.getAttribute('class') || el.tagName).split(' ').filter((c) => c.startsWith('tows-')).slice(0, 2).join('.'); const host = el.closest('.tows-card, .tows-panel, .tows-token, .tows-stamp, .tows-callout, .tows-host'); return (host && host !== el ? (host.getAttribute('class') || '').split(' ').filter((c) => c.startsWith('tows-')).slice(0, 2).join('.') + ' > ' : '') + (cls || el.tagName.toLowerCase()); };
  const fails = []; let checked = 0, min = 99;
  const note = (kind, el, r, need, extra) => { checked++; if (r < min) min = r; if (r < need) fails.push(`${kind} ${r.toFixed(2)} < ${need}  ${where(el)}  ${extra}`); };
  // text
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode; if (!t.nodeValue.trim()) continue;
    const el = t.parentElement; if (!el || seen.has(el) || el.closest('script,style')) continue; seen.add(el);
    const cs = getComputedStyle(el); const fg = parse(cs.color); if (!fg) continue;
    const bg = bgOf(el); const size = parseFloat(cs.fontSize); const bold = +cs.fontWeight >= 700;
    const need = size >= 24 || (size >= 18.66 && bold) ? 3 : 4.5;
    note('text', el, ratio(over(fg, bg), bg), need, JSON.stringify(t.nodeValue.trim().slice(0, 28)) + ' ' + cs.color + ' on ' + JSON.stringify(bg));
  }
  // glyphs
  for (const g of document.querySelectorAll('svg.tows-glyph')) {
    const fg = parse(getComputedStyle(g).color); const bg = bgOf(g);
    note('glyph', g, ratio(over(fg, bg), bg), 3, getComputedStyle(g).color);
  }
  // borders that are the only edge of a thing
  for (const el of document.querySelectorAll('.tows-cap, .tows-track__cell, .tows-token, .tows-stamp, .tows-pip, .tows-card__cost, .tows-dial__cell')) {
    const cs = getComputedStyle(el); if (parseFloat(cs.borderTopWidth) === 0) continue;
    const bc = parse(cs.borderTopColor); const outside = bgOf(el, true);
    const own = parse(cs.backgroundColor); const fill = own && own.a > 0 ? over(own, outside) : null;
    // a filled thing is told from its surround by its fill or its border, whichever is stronger
    const r = Math.max(ratio(over(bc, outside), outside), fill ? ratio(fill, outside) : 0);
    note('edge', el, r, 3, cs.borderTopColor + ' on ' + JSON.stringify(outside));
  }
  return { checked, min, fails };
};

const b = await chromium.launch();
let total = 0, bad = 0; const mins = [];
for (const theme of themes) {
  for (const name of names) {
    const marker = fs.readFileSync(`${comp}/${name}/preview.html`, 'utf8').split('\n')[0];
    const width = +(/width=(\d+)/.exec(marker)?.[1] ?? 960), height = +(/height=(\d+)/.exec(marker)?.[1] ?? 120);
    const pg = await b.newPage({ viewport: { width, height } });
    await pg.goto(`http://localhost:${srv.address().port}/harness/${name}/${theme}`, { waitUntil: 'networkidle' });
    await pg.evaluate(() => document.fonts.ready);
    const r = await pg.evaluate(inPage);
    total += r.checked; bad += r.fails.length; mins.push([r.min.toFixed(2), theme, name]);
    if (r.fails.length) console.log(`!! ${theme} ${name}: ${r.fails.length} of ${r.checked}\n   ` + [...new Set(r.fails)].slice(0, 8).join('\n   '));
    await pg.close();
  }
}
await b.close(); srv.close();
console.log("lowest ratios:", mins.sort((a, b) => a[0] - b[0]).slice(0, 6).map((m) => m.join(" ")).join(" · "));
console.log(`${total} painted pairs checked across ${names.length} previews × ${themes.length} themes; ${bad} below the floor`);
process.exitCode = bad ? 1 : 0;
