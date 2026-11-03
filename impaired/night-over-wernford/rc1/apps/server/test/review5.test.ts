// Round-5 server fixes (CODE-REVIEW-2 §3.2/§3.3/§4.4: NEW-1 … NEW-11). Own module instance: restarts freely.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { chmodSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { connect as netConnect } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import WebSocket from 'ws';
import { CardDatabase } from '@rc1/data';
import { makeContext, reduce, replay, replayHash, SPEC_VERSION, type Command, type GameState, type ReplayStep, type Seat } from '@rc1/engine';
import { walk } from '@rc1/testkit';
import {
  canonicalCommand, DATA_HASH, defaultCommandFor, MAX_COMMAND_BYTES, rawTableRecordForTests, replaysRunForTests, resetServerMemory,
  slowConsumerClosesForTests, startServer, tableRecordForTests, timerDefaultFor, type TableRecord,
} from '../src/index.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);

let dir: string;
let port: number;
let server: Awaited<ReturnType<typeof startServer>>['server'];
let close: (() => Promise<void>) | undefined;
type Opts = Parameters<typeof startServer>[0];
async function boot(opts: Opts = {}): Promise<void> {
  await close?.();
  resetServerMemory();
  const started = await startServer({ port: 0, dataDir: dir, rateLimit: false, fsync: false, allowTestSeed: true, ...opts });
  port = started.port;
  server = started.server;
  close = started.close;
}
beforeAll(async () => { dir = mkdtempSync(join(tmpdir(), 'now-server-r5-')); await boot(); });
afterAll(async () => { await close?.(); rmSync(dir, { recursive: true, force: true }); });

const base = () => `http://127.0.0.1:${port}`;
async function post(path: string, payload: unknown): Promise<{ status: number; body: any }> {
  const res = await fetch(`${base()}${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) });
  return { status: res.status, body: await res.json().catch(() => null) };
}
function connect(id: string, token: string, opts: WebSocket.ClientOptions = {}) {
  const ws = new WebSocket(`ws://127.0.0.1:${port}/api/tables/${id}/socket?token=${token}`, opts);
  const seen: any[] = [];
  const waiters: { pred: (m: any) => boolean; resolve: (m: any) => void }[] = [];
  ws.on('message', (raw) => {
    const m = JSON.parse(raw.toString());
    const i = waiters.findIndex((w) => w.pred(m));
    if (i >= 0) waiters.splice(i, 1)[0]!.resolve(m); else seen.push(m);
  });
  ws.on('error', () => { /* asserted via close */ });
  const closed = new Promise<number>((r) => ws.on('close', (code) => r(code)));
  const next = (pred: (m: any) => boolean, ms = 5000) => new Promise<any>((resolve, reject) => {
    const j = seen.findIndex(pred);
    if (j >= 0) return resolve(seen.splice(j, 1)[0]);
    const waiter = { pred, resolve: (m: any) => { clearTimeout(timer); resolve(m); } };
    const timer = setTimeout(() => { waiters.splice(waiters.indexOf(waiter), 1); reject(new Error('timeout waiting for message')); }, ms);
    waiters.push(waiter);
  });
  return { ws, next, closed, seen };
}
async function table(extra: Record<string, unknown> = {}, seed?: string) {
  const created = await post('/api/tables', { name: 'Host', ...extra });
  const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
  const started = await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token, ...(seed ? { seed } : {}) });
  return { id: created.body.gameId as string, troupe: created.body.token as string, world: joined.body.token as string, started };
}
const fileOf = (id: string) => join(dir, `${id}.json`);
const readDisk = (id: string): TableRecord => JSON.parse(readFileSync(fileOf(id), 'utf8'));
const fake = (state: GameState) => ({ id: 'fixture', seed: 'fixture', state, timerSeconds: 60 }) as unknown as TableRecord;

/** A version-2 table file built from a walked prefix (replays to `state`). */
function recordFrom(id: string, setup: { gameId: string; seed: string }, steps: ReplayStep[], state: GameState): TableRecord {
  return {
    id, inviteCode: 'ABCDEF', createdAt: new Date().toISOString(),
    seats: { troupe: { name: 'T', token: `t-${id}`.padEnd(36, 'a'), reclaimCode: 'AAAAAAAA' }, world: { name: 'W', token: `w-${id}`.padEnd(36, 'b'), reclaimCode: 'BBBBBBBB' } },
    state, schemaVersion: 2, engine: { specVersion: SPEC_VERSION, dataHash: DATA_HASH },
    setup: { ...setup, players: { troupe: 'T', world: 'W' } },
    commands: steps.map((s, i) => ({ seq: i + 1, actor: s.actor as Seat, command: s.command, source: 'player' as const, at: new Date(0).toISOString() })),
    allowSpectators: false, spectatorTokens: [], timerSeconds: 60, deadlineAt: null,
  };
}

describe('NEW-1: timer default for the Night-action Reply window', () => {
  // The first seeded walk that reaches a Reconnoitre/Regroup Reply window with no beat left (engine/bot changes move it).
  const lastBeat = (s: GameState) => s.phase.kind === 'night' && !s.pending.attempt && !!s.pending.nightAction && s.night!.beatsRemaining === 0;
  let walkSeed = 'timer-walk-1';
  let w = walk({ seed: walkSeed, botSeed: 1, maxCommands: 400 });
  for (let i = 2; i <= 40 && !w.states.some(lastBeat); i++) { walkSeed = `timer-walk-${i}`; w = walk({ seed: walkSeed, botSeed: i, maxCommands: 400 }); }

  it('chooses DeclineReply while a Reconnoitre/Regroup Reply is pending (even with no beat left)', () => {
    const windows = w.states.filter((s) => s.phase.kind === 'night' && !s.pending.attempt && s.pending.nightAction);
    expect(windows.length).toBeGreaterThan(0);
    expect(windows.some((s) => s.night!.beatsRemaining === 0)).toBe(true); // the reviewed stall case is covered
    for (const s of windows) {
      expect(defaultCommandFor(fake(s))).toEqual({ seat: 'troupe', command: { type: 'DeclineReply' } });
      expect(reduce(ctx, s, { type: 'DeclineReply' }, 'troupe').ok).toBe(true);
    }
  });

  it('never leaves a state without a timer default while a DEC-GAME-07 decline is legal', () => {
    const declines: { seat: Seat; command: Command }[] = [
      { seat: 'troupe', command: { type: 'DeclineReply' } }, { seat: 'world', command: { type: 'DeclineIntervention' } }, { seat: 'troupe', command: { type: 'FinishStep1bIntel' } },
    ];
    let windows = 0;
    for (const s of w.states) {
      const chosen = timerDefaultFor(fake(s));
      if (chosen) expect(reduce(ctx, s, chosen.command, chosen.seat === 'spectator' ? undefined : chosen.seat).ok).toBe(true);
      if (declines.some((d) => reduce(ctx, s, d.command, d.seat).ok)) { windows += 1; expect(chosen).not.toBeNull(); }
    }
    expect(windows).toBeGreaterThan(5);
  });

  it('arms a deadline after a restart at the last-beat Reply window', async () => {
    const i = w.states.findIndex(lastBeat);
    const rec = recordFrom('r5-gap', { gameId: 'inv-1', seed: walkSeed }, w.steps.slice(0, i), w.states[i]!);
    writeFileSync(fileOf(rec.id), JSON.stringify(rec));
    await boot();
    const loaded = tableRecordForTests(rec.id)!;
    expect(loaded.legacy).toBeUndefined();
    expect(loaded.deadlineAt).toEqual(expect.any(String));
    rmSync(fileOf(rec.id));
  }, 30_000);
});

describe('NEW-2: command size cap and normalised command log', () => {
  it('refuses a command over 4 KB without logging it, and persists accepted commands without unknown keys', async () => {
    const t = await table({}, 'r5-size');
    const c = connect(t.id, t.world);
    await c.next((m) => m.type === 'welcome');
    c.ws.send(JSON.stringify({ type: 'command', commandId: 'big', command: { type: 'FinishOpeningPlacement', pad: 'x'.repeat(MAX_COMMAND_BYTES) } }));
    const err = await c.next((m) => m.type === 'error' && m.commandId === 'big');
    expect(err.code).toBe('BAD_REQUEST');
    expect(err.message).toMatch(/too large/);
    expect(readDisk(t.id).commands).toEqual([]);
    // Unknown keys (DEC-ENGINE-19 tolerates them) are dropped from the log; the replay is unaffected.
    c.ws.send(JSON.stringify({ type: 'command', commandId: 'pad', command: { type: 'FinishOpeningPlacement', pad: 'y'.repeat(3000), nested: { a: 1 } } }));
    await c.next((m) => m.type === 'events');
    c.ws.close();
    const rec = readDisk(t.id);
    expect(rec.commands!.map((x) => x.command)).toEqual([{ type: 'FinishOpeningPlacement' }]);
    expect(JSON.stringify(rec.commands).length).toBeLessThan(400);
    await boot();
    expect(tableRecordForTests(t.id)!.legacy).toBeUndefined();
  }, 30_000);

  it('canonicalCommand strips nested unknown keys but keeps free-form choices, and only when the outcome is identical', () => {
    const w = walk({ seed: 'r5-canon', botSeed: 3, maxCommands: 300 });
    let stripped = 0;
    for (const [i, step] of w.steps.entries()) {
      const prior = w.states[i]!;
      const cmd = step.command as any;
      const padded: any = { ...cmd, junk: 1, ...(cmd.action ? { action: { ...cmd.action, junk: 'z' } } : {}), ...(cmd.choices ? { choices: { ...cmd.choices, extra: 'kept' } } : {}) };
      const r = reduce(ctx, prior, padded, step.actor);
      if (!r.ok) continue; // a choices key may matter to the engine
      const canon = canonicalCommand(prior, padded, step.actor as Seat, r.state) as any;
      const again = reduce(ctx, prior, canon, step.actor);
      expect(again.ok).toBe(true);
      if (again.ok) expect(replayHash(again.state)).toBe(replayHash(r.state));
      if (canon !== padded) {
        stripped += 1;
        expect(canon.junk).toBeUndefined();
        if (canon.action) expect(canon.action.junk).toBeUndefined();
        if (cmd.choices) expect(canon.choices.extra).toBe('kept');
      }
    }
    expect(stripped).toBeGreaterThan(50);
  });
});

describe('NEW-3 / NEW-9: boot verification', () => {
  it('verifies games in progress at boot and finished games on first access; an edited log forces a replay', async () => {
    const done = walk({ seed: 'r5-ended', botSeed: 4, maxCommands: 2000 });
    expect(done.states.at(-1)!.meta.status).toBe('ended');
    const ended = recordFrom('r5-ended', { gameId: 'inv-4', seed: 'r5-ended' }, done.steps, done.states.at(-1)!);
    writeFileSync(fileOf(ended.id), JSON.stringify(ended));
    const live = await table({}, 'r5-live');
    const r0 = replaysRunForTests();
    await boot();
    expect(replaysRunForTests()).toBe(r0); // the live table's verdict is cached; the finished one is deferred
    expect(rawTableRecordForTests(ended.id)!.verifyPending).toBe(true);
    expect((await fetch(`${base()}/api/tables/${ended.id}`)).status).toBe(200);
    expect(replaysRunForTests()).toBe(r0 + 1);
    expect(tableRecordForTests(ended.id)!.legacy).toBeUndefined();
    // NEW-9: same length, same state, edited body ⇒ the cached verdict is not reused.
    const rec = readDisk(live.id);
    expect(rec.verified?.logHash).toMatch(/^[0-9a-f]{64}$/);
    rec.commands = [{ seq: 1, actor: 'world', command: { type: 'Pass' }, source: 'player', at: new Date().toISOString() }];
    rec.verified!.commands = 1;
    writeFileSync(fileOf(live.id), JSON.stringify(rec));
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    try {
      const r1 = replaysRunForTests();
      await boot();
      expect(replaysRunForTests()).toBe(r1 + 1);
      expect(tableRecordForTests(live.id)!.legacy).toBe(true);
    } finally { warn.mockRestore(); }
    rmSync(fileOf(live.id)); rmSync(`${fileOf(live.id)}.bak`, { force: true }); rmSync(fileOf(ended.id));
    await boot();
  }, 120_000);
});

describe('NEW-4 / NEW-11: WebSocket backpressure, message budget, HTTP timeouts', () => {
  it('closes a non-reading consumer with 1013 instead of buffering without bound', async () => {
    await boot({ maxBufferedBytes: 256 * 1024, wsRateLimit: false });
    const t = await table({}, 'r5-slow');
    const c = connect(t.id, t.troupe, { perMessageDeflate: false });
    await c.next((m) => m.type === 'welcome');
    const raw = (c.ws as any)._socket as import('node:net').Socket;
    raw.pause(); // stop reading: every reply now piles up in kernel buffers, then in the server's queue
    const before = slowConsumerClosesForTests();
    const stale = JSON.stringify({ type: 'command', expectedSeq: 999_999, command: { type: 'Pass' } }); // STALE_STATE carries a full snapshot
    for (let i = 0; i < 4000 && slowConsumerClosesForTests() === before; i++) {
      c.ws.send(stale);
      if (i % 50 === 49) await new Promise((r) => setTimeout(r, 5));
    }
    expect(slowConsumerClosesForTests()).toBe(before + 1);
    raw.resume();
    expect(await c.closed).toBe(1013);
    expect((await fetch(`${base()}/health`)).status).toBe(200);
    await boot();
  }, 60_000);

  it('rate-limits inbound messages per socket (RATE_LIMITED, then 1008)', async () => {
    await boot({ wsRateLimit: { capacity: 5, refillPerSecond: 0.001 } });
    const t = await table({}, 'r5-rate');
    const c = connect(t.id, t.troupe);
    await c.next((m) => m.type === 'welcome');
    for (let i = 0; i < 5; i++) c.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    for (let i = 0; i < 5; i++) await c.next((m) => m.type === 'pong');
    c.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    expect((await c.next((m) => m.type === 'error')).code).toBe('RATE_LIMITED');
    for (let i = 0; i < 10; i++) c.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    expect(await c.closed).toBe(1008);
    await boot();
  }, 30_000);

  it('bounds HTTP header/request time', () => {
    expect(server.headersTimeout).toBe(10_000);
    expect(server.requestTimeout).toBe(30_000);
  });
});

describe('NEW-5 … NEW-8: /api/data, file modes, body types, observer Ping, /spectate body', () => {
  it('/api/data: ETag + 304, gzip when accepted', async () => {
    const plain = await fetch(`${base()}/api/data`, { headers: { 'accept-encoding': 'identity' } });
    const etag = plain.headers.get('etag');
    expect(etag).toMatch(/^"[\w-]+"$/);
    const data = await plain.json();
    expect(data.cards.length).toBeGreaterThan(0);
    expect((await fetch(`${base()}/api/data`, { headers: { 'if-none-match': etag! } })).status).toBe(304);
    // Raw socket so nothing decodes for us.
    const gz = await new Promise<Buffer>((resolve, reject) => {
      const sock = netConnect(port, '127.0.0.1', () => sock.write('GET /api/data HTTP/1.1\r\nHost: x\r\nAccept-Encoding: gzip, deflate\r\nConnection: close\r\n\r\n'));
      const chunks: Buffer[] = [];
      sock.on('data', (d) => chunks.push(d)); sock.on('end', () => resolve(Buffer.concat(chunks))); sock.on('error', reject);
    });
    const split = gz.indexOf('\r\n\r\n');
    expect(gz.subarray(0, split).toString()).toMatch(/content-encoding: gzip/i);
    expect(JSON.parse(gunzipSync(gz.subarray(split + 4)).toString())).toEqual(data);
  });

  it.skipIf(process.platform === 'win32')('table files are 0600 and the data directory 0700', async () => {
    const t = await table({}, 'r5-modes');
    expect(statSync(fileOf(t.id)).mode & 0o777).toBe(0o600);
    expect(statSync(dir).mode & 0o777).toBe(0o700);
    // Tightening never adds owner bits: an operator's read-only directory stays read-only.
    chmodSync(dir, 0o555);
    try {
      await boot();
      expect(statSync(dir).mode & 0o777).toBe(0o500);
    } finally { chmodSync(dir, 0o700); }
    await boot();
  });

  it('rejects mistyped create fields instead of coercing them', async () => {
    expect((await post('/api/tables', { allowSpectators: 'false' })).status).toBe(400);
    for (const timerSeconds of ['2.9', 2.9, -1, 301, '30']) expect((await post('/api/tables', { timerSeconds })).status).toBe(400);
    expect((await post('/api/tables', { name: 7 })).status).toBe(400);
    const ok = await post('/api/tables', { name: 'H', allowSpectators: false, timerSeconds: 30 });
    expect(ok.status).toBe(201);
    expect((await fetch(`${base()}/api/tables/${ok.body.gameId}`).then((r) => r.json())).allowSpectators).toBe(false);
  });

  it('observer Ping gets pong; other observer messages ILLEGAL_COMMAND; /spectate over 1 MB is 413', async () => {
    const t = await table({ allowSpectators: true }, 'r5-obs');
    const big = await fetch(`${base()}/api/tables/${t.id}/spectate`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ pad: 'x'.repeat(1_100_000) }) }).catch(() => null);
    if (big) expect(big.status).toBe(413);
    const s = await post(`/api/tables/${t.id}/spectate`, {});
    expect(s.status).toBe(200);
    const o = connect(t.id, s.body.token);
    await o.next((m) => m.type === 'welcome');
    o.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    await o.next((m) => m.type === 'pong');
    o.ws.send(JSON.stringify({ type: 'command', command: { type: 'Pass' } }));
    expect((await o.next((m) => m.type === 'error')).code).toBe('ILLEGAL_COMMAND');
    o.ws.close();
  });
});
