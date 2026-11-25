// Evaluate an expression in manual/manual.html under print media at page width, e.g. heights of programme pages:
//   node check/measure.mjs "Object.fromEntries([...document.querySelectorAll('.prog')].map(e=>[e.id,Math.round(e.getBoundingClientRect().height)]))"
// A programme page holds 964px (255mm).
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.woff2':'font/woff2','.jpg':'image/jpeg','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);const f=path.join(root,path.normalize(p));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end()}else{r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)}})}).listen(0);
const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:658,height:900}});
await pg.emulateMedia({media:'print'});
await pg.goto(`http://localhost:${srv.address().port}/manual/manual.html`,{waitUntil:'networkidle'}); await pg.waitForFunction('window.__ready===true');
console.log(JSON.stringify(await pg.evaluate(process.argv[2])));
await b.close(); srv.close();
