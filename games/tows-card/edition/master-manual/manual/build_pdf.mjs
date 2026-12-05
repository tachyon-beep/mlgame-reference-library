// Build the master manual: book.json + the design system -> manual/manual.html -> PDF.
//
//   node manual/build_pdf.mjs            paper ground  -> manual/out/tows-card-<serial>-<stamp>-rulebook.pdf
//   node manual/build_pdf.mjs --white    white ground  -> manual/out/tows-card-<serial>-<stamp>-rulebook-print.pdf
//
// The book is rendered in passes. Each pass prints a PDF with a probe page of links to every anchor, reads back
// which page each anchor landed on (pagemap.py), and feeds those numbers into the contents, the indexes and every
// "p. 12" in the text, until nothing moves. The last pass prints without the probe.
//
// Debugging: ONLY=<chapter-id>[,<chapter-id>] prints just those chapters to manual/out/debug.pdf in one pass;
//            CSS='<rules>' appends rules to the page for that run.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const here = path.dirname(fileURLToPath(import.meta.url));   // manual/
const root = path.dirname(here);                             // the package
const out = `${here}/out`;
fs.mkdirSync(out, { recursive: true });
if (!fs.existsSync(`${root}/build/tokens.css`)) { console.error('build/tokens.css is missing: run  node tools/tokens.mjs  first'); process.exit(1); }
const book = JSON.parse(fs.readFileSync(`${root}/build/book.json`, 'utf8'));
const PYTHON = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const ground = process.argv.includes('--white') ? 'white' : 'paper';
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const EXTRA_CSS = process.env.CSS || '';
const INK = '#1c1a17', SOFT = '#4a443a', PAPER = ground === 'white' ? '#ffffff' : '#f2ecdf';

// every anchor a reference or an index entry can point at
const anchors = new Set(['contents', ...Object.keys(book.plates).map((n) => 'plate-' + String(n).padStart(2, '0'))]);
for (const ch of book.chapters) {
  anchors.add(ch.id);
  for (const b of ch.blocks) {
    if (b.id) anchors.add(b.id);
    if (b.items) for (const it of b.items) { if (it.id) anchors.add(it.id); if (it.anchor_id) anchors.add(it.anchor_id); }
  }
}
for (const e of book.index) anchors.add(e.a);

const margin = (name, right) => `
@page ${name} {
  @top-left { content: "CHANNEL 47 / BELLWEATHER BASIN"; }
  @top-right { content: "${right.toUpperCase().replace(/"/g, '')}"; }
}`;
const pageCss = `
@page { size: 210mm 297mm; margin: 22mm 18mm 20mm; background: ${PAPER};
  @top-left { content: "CHANNEL 47 / BELLWEATHER BASIN"; font: 600 9px/1.2 "Atkinson Hyperlegible Mono", monospace; letter-spacing: 0.14em; color: ${SOFT}; vertical-align: bottom; padding-bottom: 4px; border-bottom: 1px solid ${INK}; margin-bottom: 6mm; }
  @top-right { content: "CONTENTS"; font: 600 9px/1.2 "Atkinson Hyperlegible Mono", monospace; letter-spacing: 0.14em; color: ${SOFT}; vertical-align: bottom; padding-bottom: 4px; border-bottom: 1px solid ${INK}; margin-bottom: 6mm; }
  @bottom-left { content: "${book.meta.date.toUpperCase()} / ${book.meta.rev.toUpperCase()}"; font: 600 9px/1.2 "Atkinson Hyperlegible Mono", monospace; letter-spacing: 0.14em; color: ${SOFT}; vertical-align: top; padding-top: 4px; border-top: 1px solid ${INK}; margin-top: 6mm; }
  @bottom-right { content: counter(page); font: 700 11px/1.2 "Atkinson Hyperlegible Mono", monospace; color: ${INK}; vertical-align: top; padding-top: 3px; border-top: 1px solid ${INK}; margin-top: 6mm; }
}
@page cover { margin: 0; @top-left { content: none; border: 0; } @top-right { content: none; border: 0; } @bottom-left { content: none; border: 0; } @bottom-right { content: none; border: 0; } }
${book.chapters.filter((c) => c.id !== 'using-this-book').map((c) => margin('p-' + c.id, c.running)).join('\n')}
${ground === 'white' ? ':root, [data-theme="paper"] { --paper: #ffffff; --paper-card: #ffffff; }' : ''}
`;

const html = (pages, probe) => `<!doctype html>
<html lang="en-GB" data-theme="paper">
<head>
<meta charset="utf-8">
<title>${book.meta.pdf_title || 'The One Who Stayed: Comprehensive Rulebook'}</title>
<link rel="stylesheet" href="../build/tokens.css">
<link rel="stylesheet" href="../design-system/components/bundle.css">
<link rel="stylesheet" href="manual.css">
<style>${pageCss}${EXTRA_CSS}</style>
</head>
<body>
<div id="book"></div>
<script src="../design-system/components/lib/react.production.min.js"></script>
<script src="../design-system/components/lib/react-dom.production.min.js"></script>
<script src="../design-system/components/bundle.js"></script>
<script>window.BOOK = ${JSON.stringify(book).replace(/</g, '\\u003c')}; window.PAGES = ${JSON.stringify(pages)}; window.PROBE = ${probe ? JSON.stringify([...anchors]) : 'null'};</script>
<script src="manual.js"></script>
</body>
</html>`;

const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.png': 'image/png' };
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  const file = path.join(root, path.normalize(p));
  if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); res.end('nf'); } else { res.writeHead(200, { 'content-type': mime[path.extname(file)] || 'application/octet-stream' }); res.end(d); } });
});
await new Promise((resolve, reject) => srv.once('error', reject).listen(0, '127.0.0.1', resolve));
const url = `http://127.0.0.1:${srv.address().port}/manual/manual.html`;

const browser = await chromium.launch();
async function render(pages, probe, file) {
  fs.writeFileSync(`${here}/manual.html`, html(pages, probe));
  const pg = await browser.newPage();
  const errs = [];
  pg.on('pageerror', (e) => errs.push(String(e)));
  pg.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  pg.on('response', (r) => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  await pg.goto(url, { waitUntil: 'networkidle' });
  await pg.waitForFunction('window.__ready === true', null, { timeout: 60000 });
  if (errs.length) throw new Error(errs.join('\n'));
  // cards and panels that would lose text
  const clipped = await pg.evaluate(() => [...document.querySelectorAll('.tows-card, .tows-panel')].filter((el) => el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1).map((el) => (el.querySelector('h3')?.textContent ?? '?') + ' ' + el.scrollHeight + '>' + el.clientHeight));
  const grown = await pg.evaluate(() => [...document.querySelectorAll('.book-card .tows-card, .book-piece .tows-card')].filter((el) => { const min = parseFloat(getComputedStyle(el).minHeight); return el.offsetHeight > min + 1; }).map((el) => (el.closest('[id]')?.id ?? '?') + ' +' + Math.round((el.offsetHeight - parseFloat(getComputedStyle(el).minHeight)) / 3.78) + 'mm'));
  await pg.pdf({ path: file, preferCSSPageSize: true, printBackground: true, outline: !probe, tagged: !probe });
  await pg.close();
  return { clipped, grown };
}
const readPages = (file) => JSON.parse(execFileSync(PYTHON, [`${here}/pagemap.py`, file], { encoding: 'utf8' }));

let pages = {};
let info;
if (ONLY) {
  pages = fs.existsSync(`${out}/pages.json`) ? JSON.parse(fs.readFileSync(`${out}/pages.json`, 'utf8')) : {};   // page numbers from the last full build, if any
  book.chapters = book.chapters.filter((c) => ONLY.includes(c.id) || c.id === 'using-this-book');
  await render(pages, false, `${out}/debug.pdf`);
  console.log('wrote debug.pdf'); await browser.close(); srv.close(); process.exit(0);
}
for (let pass = 1; pass <= 4; pass++) {
  info = await render(pages, true, `${out}/probe.pdf`);
  const next = readPages(`${out}/probe.pdf`);
  const changed = Object.keys(next).filter((k) => next[k] !== pages[k]).length;
  console.log(`pass ${pass}: ${Object.keys(next).length} anchors located, ${changed} changed`);
  pages = next;
  if (!Object.keys(next).length) throw new Error('No anchor pages resolved');
  if (!changed) break;
  if (pass === 4) throw new Error('Page references did not converge');
}
fs.writeFileSync(`${out}/pages.json`, JSON.stringify(pages, null, 1));
// Named <name>-<serial>-<UTC time>-<part>; `npm run release` sets TOWS_STAMP once for the whole build.
const stamp = process.env.TOWS_STAMP || new Date().toISOString().replace(/[-:]/g, '').slice(0, 13) + 'Z';
const final = `${out}/tows-card-${book.meta.serial || '0002'}-${stamp}-rulebook${ground === 'white' ? '-print' : ''}.pdf`;
info = await render(pages, false, final);
if (info.clipped.length) throw new Error('Clipped panels: ' + info.clipped.join(', '));
console.log('clipped:', info.clipped.length ? info.clipped : 'none');
console.log('taller than life size:', info.grown.length ? info.grown.join(', ') : 'none');
console.log('wrote', final, Math.round(fs.statSync(final).size / 1024) + ' KB');
await browser.close(); srv.close();
