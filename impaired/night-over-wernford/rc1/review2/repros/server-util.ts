/**
 * Shared harness for the server/protocol review repros (review2/repros/server-*.ts).
 * Read-only with respect to the repo: every server runs from a temp `DATA_DIR` and an
 * ephemeral/34xx port. Run with `npx tsx review2/repros/server-<name>.ts`.
 */
import { spawn, type ChildProcess } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { connect as netConnect, type Socket } from 'node:net';
import { createHash, randomBytes } from 'node:crypto';
import WebSocket from 'ws';
import { startServer } from '../../apps/server/src/index.ts';

export const HERE = resolve(import.meta.dirname);
export const REPO = resolve(HERE, '../..');

export function tmpDataDir(tag: string): string { return mkdtempSync(join(tmpdir(), `now-srv-${tag}-`)); }
export function dropDir(dir: string): void { try { rmSync(dir, { recursive: true, force: true }); } catch { /* ignore */ } }
export const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

export interface Running { stop: () => Promise<void>; port: number; dataDir: string; base: string }

/** In-process server on an ephemeral port + a fresh temp data dir. */
export async function boot(opts: Record<string, unknown> = {}): Promise<Running & { server: unknown }> {
  const dataDir = tmpDataDir('inproc');
  const started = await startServer({ port: 0, host: '127.0.0.1', dataDir, fsync: false, rateLimit: false, allowTestSeed: true, ...opts });
  return {
    server: started.server, port: started.port, dataDir, base: `http://127.0.0.1:${started.port}`,
    stop: async () => { await started.close(); dropDir(dataDir); },
  };
}

export interface ChildServer { proc: ChildProcess; port: number; dataDir: string; base: string; exit: Promise<number | null>; stderr: () => string; stdout: () => string; kill: (sig?: NodeJS.Signals) => Promise<void> }
/** Real entrypoint server (`apps/server/src/index.ts`) in a child process, for crash/restart probes. */
export async function bootChild(port: number, dataDir = tmpDataDir('child'), env: Record<string, string> = {}): Promise<ChildServer> {
  let err = ''; let out = '';
  const proc = spawn(process.execPath, ['--import', 'tsx', join(REPO, 'apps/server/src/index.ts')], {
    cwd: REPO,
    env: { ...process.env, PORT: String(port), HOST: '127.0.0.1', DATA_DIR: dataDir, RATE_LIMIT: 'off', FSYNC: 'off', ALLOW_TEST_SEED: '1', ...env },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  proc.stdout!.on('data', (d) => { out += d; });
  proc.stderr!.on('data', (d) => { err += d; });
  const exit = new Promise<number | null>((r) => proc.once('exit', (code) => r(code)));
  const child: ChildServer = { proc, port, dataDir, base: `http://127.0.0.1:${port}`, exit, stderr: () => err, stdout: () => out,
    kill: async (sig = 'SIGTERM') => { if (proc.exitCode === null) proc.kill(sig); await Promise.race([exit, sleep(8000)]); } };
  const ok = await waitHealth(child.base, 20_000);
  if (!ok) { await child.kill('SIGKILL'); throw new Error(`child server did not become healthy on :${port}\nSTDOUT:${out}\nSTDERR:${err}`); }
  return child;
}
export async function waitHealth(base: string, ms = 15_000): Promise<boolean> {
  const until = Date.now() + ms;
  while (Date.now() < until) {
    try { const r = await fetch(`${base}/health`); if (r.ok) return true; } catch { /* not up yet */ }
    await sleep(50);
  }
  return false;
}
export async function healthAlive(base: string): Promise<{ alive: boolean; body?: unknown; error?: string }> {
  try { const r = await fetch(`${base}/health`, { signal: AbortSignal.timeout(2000) }); return { alive: r.ok, body: await r.json() }; }
  catch (e) { return { alive: false, error: e instanceof Error ? e.message : String(e) }; }
}

export interface PostResult { status: number; body: any; headers: Headers }
export async function post(base: string, path: string, payload: unknown = {}, headers: Record<string, string> = {}): Promise<PostResult> {
  const res = await fetch(`${base}${path}`, { method: 'POST', headers: { 'content-type': 'application/json', ...headers }, body: typeof payload === 'string' ? payload : JSON.stringify(payload) });
  const text = await res.text();
  let body: any = null; try { body = JSON.parse(text); } catch { body = text; }
  return { status: res.status, body, headers: res.headers };
}
export async function getJson(base: string, path: string): Promise<PostResult> {
  const res = await fetch(`${base}${path}`);
  const text = await res.text();
  let body: any = null; try { body = JSON.parse(text); } catch { body = text; }
  return { status: res.status, body, headers: res.headers };
}

export interface Table { id: string; troupe: string; world: string; troupeReclaim: string; worldReclaim: string; invite: string }
export async function newTable(base: string, opts: { name?: string; allowSpectators?: boolean; timerSeconds?: number; seed?: string } = {}): Promise<Table> {
  const created = await post(base, '/api/tables', { name: opts.name ?? 'Troupe', allowSpectators: opts.allowSpectators ?? false, timerSeconds: opts.timerSeconds ?? 0 });
  if (created.status !== 201) throw new Error(`create failed: ${created.status} ${JSON.stringify(created.body)}`);
  const joined = await post(base, `/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
  if (joined.status !== 200) throw new Error(`join failed: ${joined.status} ${JSON.stringify(joined.body)}`);
  const started = await post(base, `/api/tables/${created.body.gameId}/start`, { token: created.body.token, ...(opts.seed ? { seed: opts.seed } : {}) });
  if (started.status !== 200) throw new Error(`start failed: ${started.status} ${JSON.stringify(started.body)}`);
  return { id: created.body.gameId, troupe: created.body.token, world: joined.body.token, troupeReclaim: created.body.reclaimCode, worldReclaim: joined.body.reclaimCode, invite: created.body.inviteCode };
}
export async function newLobbyTable(base: string, opts: { allowSpectators?: boolean; timerSeconds?: number } = {}): Promise<{ id: string; troupe: string; invite: string; reclaimCode: string }> {
  const created = await post(base, '/api/tables', { name: 'Host', allowSpectators: opts.allowSpectators ?? false, timerSeconds: opts.timerSeconds ?? 0 });
  if (created.status !== 201) throw new Error(`create failed: ${created.status} ${JSON.stringify(created.body)}`);
  return { id: created.body.gameId, troupe: created.body.token, invite: created.body.inviteCode, reclaimCode: created.body.reclaimCode };
}

export interface WsClient { ws: WebSocket; send: (m: unknown) => void; next: (pred: (m: any) => boolean, ms?: number) => Promise<any>; closed: Promise<number>; close: () => void; all: any[]; opened: Promise<void> }
export async function connect(base: string, id: string, token: string): Promise<WsClient> {
  const ws = new WebSocket(`${base.replace('http', 'ws')}/api/tables/${id}/socket?token=${token}`);
  const all: any[] = []; const seen: any[] = [];
  const waiters: { pred: (m: any) => boolean; resolve: (m: any) => void }[] = [];
  ws.on('message', (raw) => {
    let m: any; try { m = JSON.parse(raw.toString()); } catch { m = { unparseable: raw.toString() }; }
    all.push(m);
    const i = waiters.findIndex((w) => w.pred(m));
    if (i >= 0) waiters.splice(i, 1)[0]!.resolve(m); else seen.push(m);
  });
  ws.on('error', () => { /* close assertions below */ });
  const closed = new Promise<number>((r) => ws.once('close', (code) => r(code)));
  const opened = new Promise<void>((r) => ws.once('open', () => r()));
  const next = (pred: (m: any) => boolean, ms = 5000) => new Promise<any>((res, rej) => {
    const j = seen.findIndex(pred);
    if (j >= 0) return res(seen.splice(j, 1)[0]);
    const t = setTimeout(() => rej(new Error('timeout waiting for ws message')), ms);
    waiters.push({ pred, resolve: (m) => { clearTimeout(t); res(m); } });
  });
  return { ws, all, opened, closed, next, send: (m) => ws.send(JSON.stringify(m)), close: () => ws.close() };
}

// ---------- raw TCP helpers (malformed HTTP / WS frames) ----------
export interface RawResult { data: string; raw: Buffer; closed: boolean; error?: string }
export function rawTcp(port: number, payload: Buffer | string, opts: { waitMs?: number; host?: string } = {}): Promise<RawResult> {
  return new Promise((res) => {
    const sock = netConnect({ port, host: opts.host ?? '127.0.0.1' });
    const chunks: Buffer[] = [];
    let closed = false; let error: string | undefined;
    const finish = () => res({ data: Buffer.concat(chunks).toString('latin1'), raw: Buffer.concat(chunks), closed, error });
    sock.on('connect', () => sock.write(payload));
    sock.on('data', (d) => chunks.push(d));
    sock.on('close', () => { closed = true; });
    sock.on('error', (e) => { error = e.message; });
    setTimeout(() => { sock.destroy(); finish(); }, opts.waitMs ?? 400);
  });
}

/** Upgrade a raw TCP socket to WebSocket (valid handshake); resolves once the 101 line is read or on error. */
export async function rawUpgrade(port: number, path: string, opts: { host?: string; key?: string } = {}): Promise<{ sock: Socket; status: string; rest: Buffer; error?: string }> {
  const key = opts.key ?? randomBytes(16).toString('base64');
  const host = opts.host ?? `127.0.0.1:${port}`;
  const req = `GET ${path} HTTP/1.1\r\nHost: ${host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ${key}\r\nSec-WebSocket-Version: 13\r\n\r\n`;
  return new Promise((resolvePromise) => {
    const sock = netConnect({ port, host: '127.0.0.1' });
    let buf = Buffer.alloc(0); let done = false;
    const finish = (error?: string) => { if (done) return; done = true; resolvePromise({ sock, status: line, rest: body, error }); };
    let line = ''; let body = Buffer.alloc(0);
    sock.on('connect', () => sock.write(req));
    sock.on('data', (d) => {
      buf = Buffer.concat([buf, d]);
      const idx = buf.indexOf('\r\n\r\n');
      if (idx >= 0 && !line) { line = buf.subarray(0, idx).toString('latin1').split('\r\n')[0] ?? ''; body = buf.subarray(idx + 4); finish(); }
    });
    sock.on('error', (e) => finish(e.message));
    sock.on('close', () => finish('closed before handshake response'));
    setTimeout(() => finish('timeout'), 3000);
  });
}
/** ws client-frame builders (client frames MUST be masked). */
export function clientFrame(opcode: number, payload: Buffer, opts: { rsv1?: boolean; mask?: boolean } = {}): Buffer {
  const mask = opts.mask ?? true;
  const len = payload.length;
  let header: Buffer;
  const b0 = 0x80 | (opts.rsv1 ? 0x40 : 0) | (opcode & 0x0f);
  if (len < 126) header = Buffer.from([b0, (mask ? 0x80 : 0) | len]);
  else if (len < 65536) { header = Buffer.alloc(4); header[0] = b0; header[1] = (mask ? 0x80 : 0) | 126; header.writeUInt16BE(len, 2); }
  else { header = Buffer.alloc(10); header[0] = b0; header[1] = (mask ? 0x80 : 0) | 127; header.writeBigUInt64BE(BigInt(len), 2); }
  if (!mask) return Buffer.concat([header, payload]);
  const key = randomBytes(4);
  const masked = Buffer.from(payload);
  for (let i = 0; i < masked.length; i++) masked[i] = masked[i]! ^ key[i % 4]!;
  return Buffer.concat([header, key, masked]);
}
export const textFrame = (obj: unknown, opts: { rsv1?: boolean } = {}) => clientFrame(0x1, Buffer.from(JSON.stringify(obj)), opts);
export const sha256 = (s: string) => createHash('sha256').update(s).digest('hex');
export const b = (x: unknown) => JSON.stringify(x);
export function report(section: string, data: Record<string, unknown>): void {
  console.log(`\n### ${section}`);
  for (const [k, v] of Object.entries(data)) console.log(`  ${k}: ${typeof v === 'string' ? v : JSON.stringify(v)}`);
}
