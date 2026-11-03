import { request } from 'node:http';
import { connect } from 'node:net';
import { rmSync } from 'node:fs';
import { startServer } from '../../apps/server/src/index.ts';

const dataDir = new URL('./tmp-data/', import.meta.url).pathname;
rmSync(dataDir, { recursive: true, force: true });

function raw(port: number, payload: string): Promise<string> {
  return new Promise((res) => {
    const s = connect(port, '127.0.0.1', () => s.write(payload));
    let out = '';
    s.on('data', (d) => { out += d.toString(); });
    s.on('error', (e: any) => res('SOCKET_ERR ' + e.code));
    setTimeout(() => { s.destroy(); res(out || 'NO_RESPONSE'); }, 400);
  });
}
function health(port: number): Promise<string> {
  return new Promise((res) => {
    const req = request({ host: '127.0.0.1', port, path: '/health', method: 'GET' }, (r) => {
      let b = ''; r.on('data', (d) => b += d); r.on('end', () => res(`${r.statusCode} ${b}`));
    });
    req.on('error', (e: any) => res('HEALTH_ERR ' + e.code));
    req.end();
  });
}
const { port, close } = await startServer({ port: 0, host: '127.0.0.1', dataDir });
console.log('server port', port, 'health:', await health(port));

// Variant A: malformed absolute-form request target that fails WHATWG URL parsing.
const a = await raw(port, 'GET http://[bad HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n');
console.log('A raw:', JSON.stringify(a.slice(0, 120)));
console.log('A health after:', await health(port));

// Variant B: websocket upgrade with invalid Host header.
const b = await raw(port, 'GET /api/tables/x/socket?token=y HTTP/1.1\r\nHost: [bad\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n\r\n');
console.log('B raw:', JSON.stringify(b.slice(0, 120)));
console.log('B health after:', await health(port));

// Variant C: invalid percent-encoded path in normal GET.
const c = await raw(port, 'GET /%E0%A4%A HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n');
console.log('C raw:', JSON.stringify(c.slice(0, 120)));
console.log('C health after:', await health(port));
await close();
rmSync(dataDir, { recursive: true, force: true });
console.log('done');
