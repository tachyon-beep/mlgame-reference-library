// Render every preview (and the cover) headless in each theme, the way the Design System page frames them:
// tokens.css, bundle.css, the libraries and bundle.js preloaded, <html data-theme>.
// usage: node render.mjs [Name ...] [--scale=2]
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

import { fileURLToPath } from 'node:url';
const base = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const comp = `${base}/design-system/components`;
const out = `${base}/build/shots`;
fs.mkdirSync(out, { recursive: true });
const args = process.argv.slice(2);
const scale = +(args.find((a) => a.startsWith('--scale='))?.split('=')[1] ?? 1);
const only = args.filter((a) => !a.startsWith('--'));
const themes = JSON.parse(fs.readFileSync(`${base}/design-system/tokens.json`, 'utf8')).color.themes.map((t) => t.id);
const names = fs.readdirSync(comp).filter((d) => fs.existsSync(`${comp}/${d}/preview.html`)).filter((d) => !only.length || only.includes(d));

const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.png': 'image/png' };
const pre = `<link rel="stylesheet" href="/build/tokens.css"><link rel="stylesheet" href="/design-system/components/bundle.css">
<script src="/design-system/components/lib/react.production.min.js"></script><script src="/design-system/components/lib/react-dom.production.min.js"></script><script src="/design-system/components/bundle.js"></script>`;
const srv = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  const blob = /^\/_blob\/([0-9a-f]+)$/.exec(u.pathname);
  if (blob) { const map = JSON.parse(fs.readFileSync(base + '/tools/blobs.json', 'utf8')); if (map[blob[1]]) u.pathname = map[blob[1]]; }
  const m = /^\/harness\/([A-Za-z]+)\/([a-z]+)$/.exec(u.pathname);
  if (m) {
    let html = fs.readFileSync(`${comp}/${m[1]}/preview.html`, 'utf8');
    html = html.replace('<html lang="en">', `<html lang="en" data-theme="${m[2]}">`).replace('<head>', '<head>' + pre);
    res.writeHead(200, { 'content-type': 'text/html' }); res.end(html); return;
  }
  const p = path.join(base, decodeURIComponent(u.pathname));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end('nf'); } else { res.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); res.end(d); } });
}).listen(0);
const port = srv.address().port;

const b = await chromium.launch();
let bad = 0;
for (const name of names) {
  const marker = fs.readFileSync(`${comp}/${name}/preview.html`, 'utf8').split('\n')[0];
  const height = +(/height=(\d+)/.exec(marker)?.[1] ?? 120);
  const width = +(/width=(\d+)/.exec(marker)?.[1] ?? 960);
  for (const theme of themes) {
    const pg = await b.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
    const errs = [];
    pg.on('pageerror', (e) => errs.push(String(e)));
    pg.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
    pg.on('requestfailed', (r) => errs.push('failed ' + r.url()));
    pg.on('response', (r) => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
    await pg.goto(`http://localhost:${port}/harness/${name}/${theme}`, { waitUntil: 'networkidle' });
    await pg.evaluate(() => document.fonts.ready);
    const info = await pg.evaluate(() => ({
      h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth,
      text: document.body.innerText.trim().length, nodes: document.body.querySelectorAll('*').length,
      fonts: [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family).filter((v, i, a) => a.indexOf(v) === i).join(', '),
      clipped: [...document.querySelectorAll('.tows-card, .tows-panel')].filter((el) => el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1).map((el) => (el.querySelector('h3')?.textContent ?? el.className) + ' ' + el.scrollHeight + '>' + el.clientHeight + ' ' + el.scrollWidth + '>' + el.clientWidth),
    }));
    await pg.screenshot({ path: `${out}/${name}-${theme}.png` });
    const flags = [];
    if (errs.length) flags.push('ERR ' + errs.join(' | '));
    if (info.nodes < 3) flags.push('BLANK');
    if (info.h > height + 1) flags.push(`taller than marker: ${info.h} > ${height}`);
    if (info.w > width + 1) flags.push(`wider than marker: ${info.w} > ${width}`);
    if (info.clipped.length) flags.push('CLIPPED ' + info.clipped.join('; '));
    if (flags.length) bad++;
    if (theme === themes[0] || flags.length) console.log(`${flags.length ? '!!' : 'ok'} ${name.padEnd(15)} ${theme.padEnd(6)} ${width}x${height} doc ${info.w}x${info.h} nodes ${info.nodes}${theme === themes[0] ? ' fonts[' + info.fonts + ']' : ''} ${flags.join(' · ')}`);
    await pg.close();
  }
}
await b.close(); srv.close();
console.log(bad ? `${bad} problem render(s)` : 'all previews render clean');
process.exitCode = bad ? 1 : 0;
