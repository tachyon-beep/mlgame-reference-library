// Horizontal overflow check on manual/manual.html (print media, page width). Chromium shrinks the WHOLE document when
// anything is wider than the page, so this must report n = 0 before a build is trusted.
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.woff2':'font/woff2','.jpg':'image/jpeg','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);const f=path.join(root,path.normalize(p));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end()}else{r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)}})});
await new Promise((resolve, reject) => srv.once('error', reject).listen(0, '127.0.0.1', resolve));
const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:658,height:900}});
await pg.emulateMedia({media:'print'});
await pg.goto(`http://127.0.0.1:${srv.address().port}/manual/manual.html`,{waitUntil:'networkidle'}); await pg.waitForFunction('window.__ready===true');
const res=await pg.evaluate(()=>{const W=document.documentElement.clientWidth; const out=[]; for(const el of document.querySelectorAll('body *')){const r=el.getBoundingClientRect(); if(r.right>W+1&&r.width>0&&!el.closest('.cover')){out.push((el.className&&el.className.baseVal===undefined?String(el.className).slice(0,50):el.tagName)+' right='+Math.round(r.right)+' w='+Math.round(r.width)+' in '+(el.closest('section')?.id||''));} } return {W, sw:document.documentElement.scrollWidth, n:out.length, first:[...new Set(out)].slice(0,12)}});
console.log(JSON.stringify(res,null,1)); await b.close(); srv.close();

if (res.n) process.exitCode = 1;
