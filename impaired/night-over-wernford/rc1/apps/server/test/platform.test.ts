// Sprint-1 platform work (ENHANCEMENTS-2026-11 Track B1–B3): command log + table versioning,
// deployability (HOST, TRUST_PROXY), robustness (heartbeat, fsync/.bak, deflate, headers, test seed).
// Own module instance: restarts the server freely with different options.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { appendFileSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { join, resolve } from 'node:path';
import type { IncomingMessage } from 'node:http';
import WebSocket from 'ws';
import { CardDatabase } from '@rc1/data';
import { makeContext, reduce, replay, replayHash, SPEC_VERSION, type GameState, type ReplayStep } from '@rc1/engine';
import { candidates, rng } from '@rc1/testkit';
import { BUILD_HASH_DIRS, clientIp, computeBuildHash, contentSecurityPolicy, DATA_HASH, replaysRunForTests, resetServerMemory, SCHEMA_VERSION, startServer, tableRecordForTests, type TableRecord } from '../src/index.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);

let dir: string;
let port: number;
let close: (() => Promise<void>) | undefined;
type Opts = Parameters<typeof startServer>[0];
async function boot(opts: Opts = {}): Promise<void> {
  await close?.();
  resetServerMemory();
  const started = await startServer({ port: 0, dataDir: dir, rateLimit: false, fsync: false, allowTestSeed: true, ...opts });
  port = started.port;
  close = started.close;
}
beforeAll(async () => { dir = mkdtempSync(join(tmpdir(), 'now-server-platform-')); await boot(); });
afterAll(async () => { await close?.(); rmSync(dir, { recursive: true, force: true }); });

const base = () => `http://127.0.0.1:${port}`;
async function post(path: string, payload: unknown, headers: Record<string, string> = {}): Promise<{ status: number; body: any }> {
  const res = await fetch(`${base()}${path}`, { method: 'POST', headers: { 'content-type': 'application/json', ...headers }, body: JSON.stringify(payload) });
  return { status: res.status, body: await res.json().catch(() => null) };
}
async function getJson(path: string): Promise<{ status: number; body: any }> {
  const res = await fetch(`${base()}${path}`);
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
  const opened = new Promise<void>((r) => ws.on('open', () => r()));
  const next = (pred: (m: any) => boolean, ms = 5000) => new Promise<any>((resolve, reject) => {
    const j = seen.findIndex(pred);
    if (j >= 0) return resolve(seen.splice(j, 1)[0]);
    const waiter = { pred, resolve: (m: any) => { clearTimeout(timer); resolve(m); } };
    // A timed-out waiter is removed so it cannot swallow a later message meant for another wait.
    const timer = setTimeout(() => { waiters.splice(waiters.indexOf(waiter), 1); reject(new Error('timeout waiting for message')); }, ms);
    waiters.push(waiter);
  });
  return { ws, next, closed, opened };
}

async function table(extra: Record<string, unknown> = {}, seed?: string) {
  const created = await post('/api/tables', { name: 'Host', ...extra });
  const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
  const started = await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token, ...(seed ? { seed } : {}) });
  return { id: created.body.gameId as string, troupe: created.body.token as string, world: joined.body.token as string, started };
}
const fileOf = (id: string) => join(dir, `${id}.json`);
const readDisk = (id: string): TableRecord => JSON.parse(readFileSync(fileOf(id), 'utf8'));
const stepsOf = (rec: TableRecord) => rec.commands!.map((c) => ({ command: c.command, actor: c.actor! }) as ReplayStep);

/** Play a seeded bot game over the real sockets; the bot picks moves from the server's full state. */
async function playBotGame(t: { id: string; troupe: string; world: string }, botSeed: number, maxCommands = 400): Promise<number> {
  const socks = { troupe: connect(t.id, t.troupe), world: connect(t.id, t.world) };
  await socks.troupe.next((m) => m.type === 'welcome');
  await socks.world.next((m) => m.type === 'welcome');
  const rand = rng(botSeed);
  let sent = 0;
  while (sent < maxCommands) {
    const state = tableRecordForTests(t.id)!.state as GameState;
    if (state.meta.status === 'ended') break;
    const pick = candidates(rand, state).slice(0, 80).find((c) => reduce(ctx, state, c.command, c.seat).ok);
    if (!pick) throw new Error(`bot stuck at ${JSON.stringify(state.phase)}`);
    const commandId = `bot-${sent}`;
    socks[pick.seat].ws.send(JSON.stringify({ type: 'command', commandId, expectedSeq: state.log.seq, command: pick.command }));
    const logged = tableRecordForTests(t.id)!.commands!.length;
    const refused = socks[pick.seat].next((m) => m.type === 'error' && m.commandId === commandId, 10_000).then((e) => { throw new Error(`server refused bot command ${pick.command.type}: ${e.code} ${e.message}`); }, () => {});
    // Some commands emit no events (seq unchanged), so wait on the log itself.
    const applied = (async () => { while (tableRecordForTests(t.id)!.commands!.length === logged) await new Promise((r) => setTimeout(r, 2)); })();
    await Promise.race([applied, refused]);
    sent++;
  }
  socks.troupe.ws.close(); socks.world.ws.close();
  return sent;
}

describe('B1: command log + table versioning', () => {
  let game: Awaited<ReturnType<typeof table>>;
  let sent = 0;

  it('a full bot game is logged and its record rebuilds to an identical replayHash, also after a reload', async () => {
    game = await table({}, 'hidden-seed-alpha');
    expect(game.started.status).toBe(200);
    sent = await playBotGame(game, 1);
    const rec = readDisk(game.id);
    expect(rec.state!.meta.status).toBe('ended');
    expect(rec.schemaVersion).toBe(SCHEMA_VERSION);
    expect(rec.engine).toMatchObject({ specVersion: SPEC_VERSION, dataHash: DATA_HASH });
    expect(rec.setup).toEqual({ gameId: game.id, seed: 'hidden-seed-alpha', players: { troupe: 'Host', world: 'World' } });
    expect(rec.commands).toHaveLength(sent);
    expect(rec.commands!.map((c) => c.seq)).toEqual(rec.commands!.map((_, i) => i + 1));
    expect(rec.commands!.every((c) => c.source === 'player' && (c.actor === 'troupe' || c.actor === 'world') && !Number.isNaN(Date.parse(c.at)))).toBe(true);
    // Compact file, no duplicated event array, no runtime-only verdict.
    const raw = readFileSync(fileOf(game.id), 'utf8');
    expect(raw).not.toMatch(/\n\s/);
    expect(rec).not.toHaveProperty('events');
    expect(rec).not.toHaveProperty('legacy');
    if (process.env.PLATFORM_DEBUG) console.log(`full game: ${sent} commands, ${statSync(fileOf(game.id)).size} bytes`);
    const rebuilt = replay(db, rec.setup!, stepsOf(rec));
    expect(replayHash(JSON.parse(JSON.stringify(rebuilt.state)))).toBe(replayHash(rec.state!));
    await boot();
    const loaded = tableRecordForTests(game.id)!;
    expect(loaded.legacy).toBeUndefined();
    expect(replayHash(loaded.state!)).toBe(replayHash(rec.state!));
    // /replay still serves the projected log from state.log (the removed `events` array was never needed).
    const r = await getJson(`/api/tables/${game.id}/replay?token=${game.troupe}`);
    expect(r.body.events.length).toBeGreaterThan(sent);
    expect(r.body.legacy).toBeUndefined();
  }, 120_000);

  it('load skips the replay when the cached verdict still matches; a changed engine stamp re-verifies', async () => {
    const before = replaysRunForTests();
    await boot();
    expect(replaysRunForTests()).toBe(before); // every table on disk was saved (and so verified) by this build
    const rec = readDisk(game.id);
    expect(rec.verified).toMatchObject({ commands: sent, stateHash: replayHash(rec.state!) });
    rec.verified!.key = 'RC0.9|old-data|old-sha';
    writeFileSync(fileOf(game.id), JSON.stringify(rec));
    await boot();
    // NEW-3 (R5): a finished game is not replayed at boot; its check runs on first access.
    expect(replaysRunForTests()).toBe(before);
    expect(tableRecordForTests(game.id)!.legacy).toBeUndefined();
    expect(replaysRunForTests()).toBe(before + 1);
  }, 30_000);

  it('the cache key is a source content hash: a changed engine build re-verifies; no hash ⇒ no cache (DEC-STACK-11)', async () => {
    await boot({ buildHash: 'build-A' });
    // A save under build-A records a key built from the build hash (not gitSha).
    const keyA = `${SPEC_VERSION}|${DATA_HASH}|build-A`;
    const fresh = await table({}, 'build-a-seed');
    expect(readDisk(fresh.id).verified?.key).toBe(keyA);
    const rec = readDisk(game.id);
    writeFileSync(fileOf(game.id), JSON.stringify({ ...rec, verified: { ...rec.verified!, key: keyA } }));
    const r0 = replaysRunForTests();
    await boot({ buildHash: 'build-A' });
    expect(replaysRunForTests()).toBe(r0); // same build: every verdict trusted
    // Same spec, data and (empty) gitSha, but different engine bytes ⇒ different build hash ⇒ replay.
    await boot({ buildHash: 'build-B' });
    expect(replaysRunForTests()).toBe(r0 + 1); // the live table at boot (NEW-3)…
    expect(tableRecordForTests(game.id)!.legacy).toBeUndefined();
    expect(replaysRunForTests()).toBe(r0 + 2); // …and the finished one on first access
    // Uncomputable hash: a matching-looking verdict is never trusted, and saves write none.
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    try {
      await boot({ buildHash: null });
      tableRecordForTests(game.id); // the finished game verifies on first access (NEW-3)
      const r1 = replaysRunForTests();
      expect(r1).toBeGreaterThanOrEqual(r0 + 4); // nothing trusted, even build-B's fresh verdicts
      await boot({ buildHash: null });
      tableRecordForTests(game.id);
      expect(replaysRunForTests() - r1).toBe(r1 - (r0 + 2)); // replays again on every load
      const t = await table({}, 'nohash-seed');
      expect(t.started.status).toBe(200);
      expect(readDisk(t.id).verified).toBeUndefined();
    } finally { warn.mockRestore(); }
    await boot(); // back to the computed hash
  }, 30_000);

  it('computeBuildHash changes when one engine source byte changes, and is undefined when a source dir is missing', () => {
    const repo = resolve(fileURLToPath(new URL('../../..', import.meta.url)));
    const copy = mkdtempSync(join(tmpdir(), 'now-buildhash-'));
    try {
      for (const d of BUILD_HASH_DIRS) cpSync(join(repo, d), join(copy, d), { recursive: true });
      const h1 = computeBuildHash(copy);
      expect(h1).toMatch(/^[0-9a-f]{64}$/);
      expect(computeBuildHash(copy)).toBe(h1); // deterministic
      expect(computeBuildHash(repo)).toMatch(/^[0-9a-f]{64}$/);
      appendFileSync(join(copy, 'packages/engine/src/reduce.ts'), ' ');
      const h2 = computeBuildHash(copy);
      expect(h2).not.toBe(h1);
      const dataFile = join(copy, 'packages/data/data', 'situations.json');
      if (existsSync(dataFile)) { appendFileSync(dataFile, '\n'); expect(computeBuildHash(copy)).not.toBe(h2); }
      rmSync(join(copy, 'packages/engine/src'), { recursive: true });
      expect(computeBuildHash(copy)).toBeUndefined();
    } finally { rmSync(copy, { recursive: true, force: true }); }
  });

  it('a tampered record loads as legacy: viewable, but commands are rejected with LEGACY_TABLE', async () => {
    const t = await table({ allowSpectators: true }, 'tamper-seed');
    const w = connect(t.id, t.world);
    await w.next((m) => m.type === 'welcome');
    w.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    await w.next((m) => m.type === 'events');
    w.ws.close();
    const rec = readDisk(t.id);
    expect(rec.commands).toHaveLength(1);
    rec.state!.players.troupe.score += 5; // the stored state no longer matches its command log
    writeFileSync(fileOf(t.id), JSON.stringify(rec));
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    try { await boot(); } finally { warn.mockRestore(); }
    const loaded = tableRecordForTests(t.id)!;
    expect(loaded.legacy).toBe(true);
    expect(loaded.legacyReason).toMatch(/does not reproduce/);
    const s = await getJson(`/api/tables/${t.id}/state?token=${t.world}`);
    expect(s.status).toBe(200);
    expect(s.body.legacy).toBe(true);
    expect(s.body.state.players.troupe.score).toBe(rec.state!.players.troupe.score);
    expect(s.body.legal).toEqual([]);
    expect((await getJson(`/api/tables/${t.id}/replay?token=${t.troupe}`)).body.legacy).toBe(true);
    expect((await getJson(`/api/tables/${t.id}`)).body.legacy).toBe(true);
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(200);
    const again = connect(t.id, t.troupe);
    const welcome = await again.next((m) => m.type === 'welcome');
    expect(welcome.legacy).toBe(true);
    expect(welcome.legal).toEqual([]);
    again.ws.send(JSON.stringify({ type: 'command', commandId: 'x1', command: { type: 'DayAction', action: { kind: 'GainSupplies' } } }));
    const err = await again.next((m) => m.type === 'error');
    expect(err).toMatchObject({ code: 'LEGACY_TABLE', commandId: 'x1' });
    again.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    await again.next((m) => m.type === 'pong');
    again.ws.close();
    // A log that fails to replay at all (illegal step) is legacy too, as is a schema from the future.
    const broken = readDisk(t.id);
    broken.commands = [{ seq: 1, actor: 'troupe', command: { type: 'FinishOpeningPlacement' }, source: 'player', at: new Date().toISOString() }];
    writeFileSync(fileOf(t.id), JSON.stringify(broken));
    const future = { ...readDisk(game.id), id: 'future-table', schemaVersion: SCHEMA_VERSION + 1 };
    writeFileSync(fileOf('future-table'), JSON.stringify(future));
    const warn2 = vi.spyOn(console, 'warn').mockImplementation(() => {});
    try { await boot(); } finally { warn2.mockRestore(); }
    expect(tableRecordForTests(t.id)!.legacyReason).toMatch(/does not replay/);
    expect(tableRecordForTests('future-table')!.legacyReason).toMatch(/newer than this server/);
    rmSync(fileOf('future-table'));
  }, 60_000);

  it('version-1 tables: lobby upgraded, in-progress keeps working unlogged, finished is legacy', async () => {
    const live = await table();
    const v1 = (id: string, mutate: (r: any) => void) => {
      const r: any = readDisk(id);
      delete r.schemaVersion; delete r.engine; delete r.setup; delete r.commands;
      r.events = [];
      mutate(r);
      writeFileSync(fileOf(r.id), JSON.stringify(r, null, 2));
      return r;
    };
    v1(live.id, () => {});
    v1(game.id, (r) => { r.id = 'v1-ended'; });
    const lobby = await post('/api/tables', { name: 'Old' });
    v1(lobby.body.gameId, () => {});
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    try { await boot(); } finally { warn.mockRestore(); }
    expect(tableRecordForTests('v1-ended')!.legacy).toBe(true);
    const inProgress = tableRecordForTests(live.id)!;
    expect(inProgress.legacy).toBeUndefined();
    expect(inProgress.schemaVersion).toBeUndefined();
    const w = connect(live.id, live.world);
    await w.next((m) => m.type === 'welcome');
    w.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    expect((await w.next((m) => m.type === 'events')).state.phase.kind).toBe('day');
    w.ws.close();
    expect(readDisk(live.id).commands).toBeUndefined();
    // The lobby table is upgraded and logs from its start.
    expect(tableRecordForTests(lobby.body.gameId)!.schemaVersion).toBe(SCHEMA_VERSION);
    const joined = await post(`/api/tables/${lobby.body.gameId}/join`, { inviteCode: lobby.body.inviteCode });
    expect((await post(`/api/tables/${lobby.body.gameId}/start`, { token: lobby.body.token })).status).toBe(200);
    const ws = connect(lobby.body.gameId, joined.body.token);
    await ws.next((m) => m.type === 'welcome');
    ws.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    await ws.next((m) => m.type === 'events');
    ws.ws.close();
    const up = readDisk(lobby.body.gameId);
    expect(up.schemaVersion).toBe(SCHEMA_VERSION);
    expect(up.commands!.map((c) => c.command.type)).toEqual(['FinishOpeningPlacement']);
    rmSync(fileOf('v1-ended'));
  }, 30_000);

  it('timer defaults are logged with source "timer" and replay cleanly', async () => {
    const t = await table({ timerSeconds: 1 }, 'timer-seed');
    const deadline = Date.now() + 5000;
    while (!(tableRecordForTests(t.id)!.commands ?? []).length && Date.now() < deadline) await new Promise((r) => setTimeout(r, 100));
    const rec = readDisk(t.id);
    expect(rec.commands![0]).toMatchObject({ seq: 1, actor: 'world', source: 'timer', command: { type: 'FinishOpeningPlacement' } });
    await boot();
    expect(tableRecordForTests(t.id)!.legacy).toBeUndefined();
    rmSync(fileOf(t.id)); rmSync(`${fileOf(t.id)}.bak`, { force: true });
    await boot();
  }, 20_000);
});

describe('B2: deployability', () => {
  it('TRUST_PROXY: only the hop the trusted proxy appended keys the rate limit', async () => {
    const req = (xff: string | undefined) => ({ headers: xff === undefined ? {} : { 'x-forwarded-for': xff }, socket: { remoteAddress: '10.0.0.1' } }) as unknown as IncomingMessage;
    expect(clientIp(req('1.1.1.1'), false)).toBe('10.0.0.1');
    expect(clientIp(req('1.1.1.1'), true)).toBe('1.1.1.1');
    expect(clientIp(req('6.6.6.6, 2.2.2.2'), true)).toBe('2.2.2.2');
    expect(clientIp(req(undefined), true)).toBe('10.0.0.1');
    expect(clientIp(req(' , '), true)).toBe('10.0.0.1');
    await boot({ trustProxy: true, rateLimit: { capacity: 2, refillPerSecond: 0.001 } });
    const as = (ip: string) => post('/api/tables', { name: 'P' }, { 'x-forwarded-for': ip });
    expect((await as('9.9.9.1')).status).toBe(201);
    expect((await as('spoof-a, 9.9.9.1')).status).toBe(201);
    expect((await as('spoof-b, 9.9.9.1')).status).toBe(429); // spoofed left entries do not get a fresh bucket
    expect((await as('9.9.9.2')).status).toBe(201);
    await boot({ trustProxy: false, rateLimit: { capacity: 2, refillPerSecond: 0.001 } });
    expect((await as('9.9.9.3')).status).toBe(201);
    expect((await as('9.9.9.4')).status).toBe(201);
    expect((await as('9.9.9.5')).status).toBe(429); // without TRUST_PROXY the header is ignored
    await boot();
  });

  it('entrypoint honours HOST', async () => {
    const entry = fileURLToPath(new URL('../src/index.ts', import.meta.url));
    const tsx = fileURLToPath(new URL('../../../node_modules/.bin/tsx', import.meta.url));
    const dataDir = mkdtempSync(join(tmpdir(), 'now-server-host-'));
    try {
      const out = await new Promise<string>((resolve) => {
        const child = spawn(tsx, [entry], { env: { ...process.env, DATA_DIR: dataDir, PORT: '0', HOST: '0.0.0.0' }, stdio: ['ignore', 'pipe', 'pipe'] });
        let text = '';
        const onData = (d: Buffer) => { text += d.toString(); if (/listening on/.test(text)) child.kill('SIGTERM'); };
        child.stdout.on('data', onData); child.stderr.on('data', onData);
        child.on('exit', () => resolve(text));
      });
      expect(out).toMatch(/listening on http:\/\/0\.0\.0\.0:\d+/);
    } finally { rmSync(dataDir, { recursive: true, force: true }); }
  }, 30_000);
});

describe('B3: robustness', () => {
  it('heartbeat terminates sockets that miss a pong; dead observers stop counting toward the cap', { timeout: 20_000 }, async () => {
    // Sockets that never pong are terminated 1–2 intervals after connecting; the interval leaves room to fill the cap under load.
    await boot({ heartbeatMs: 1500 });
    const t = await table({ allowSpectators: true });
    const live = connect(t.id, t.world);
    await live.next((m) => m.type === 'welcome');
    const tokens = (await Promise.all(Array.from({ length: 20 }, () => post(`/api/tables/${t.id}/spectate`, {})))).map((r) => r.body.token as string);
    const dead = tokens.map((tok) => connect(t.id, tok, { autoPong: false }));
    await Promise.all(dead.map((c) => c.next((m) => m.type === 'welcome')));
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(409);
    await Promise.all(dead.map((c) => c.closed));
    await new Promise((r) => setTimeout(r, 50));
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(200);
    // The responsive socket survived several heartbeats and still works.
    expect(live.ws.readyState).toBe(WebSocket.OPEN);
    live.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    expect((await live.next((m) => m.type === 'events')).state.phase.kind).toBe('day');
    live.ws.close();
    await boot();
  });

  it('save() keeps the previous file as .bak (durable mode); the loader falls back to it loudly', async () => {
    await boot({ fsync: true });
    const t = await table();
    const before = readDisk(t.id);
    const w = connect(t.id, t.world);
    await w.next((m) => m.type === 'welcome');
    w.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    await w.next((m) => m.type === 'events');
    w.ws.close();
    const bak = JSON.parse(readFileSync(`${fileOf(t.id)}.bak`, 'utf8')) as TableRecord;
    expect(bak.state!.log.seq).toBe(before.state!.log.seq);
    expect(readDisk(t.id).state!.phase.kind).toBe('day');
    expect(existsSync(`${fileOf(t.id)}.tmp`)).toBe(false);
    writeFileSync(fileOf(t.id), '{"truncated');
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    try {
      await boot();
      expect(err.mock.calls.some((a) => String(a[0]).includes('RECOVERED FROM BACKUP'))).toBe(true);
    } finally { err.mockRestore(); }
    const recovered = tableRecordForTests(t.id)!;
    expect(recovered.state!.phase.kind).toBe('setup'); // one change behind, but loaded and verified
    expect(recovered.legacy).toBeUndefined();
    expect(readDisk(t.id).state!.phase.kind).toBe('setup'); // main file restored from the backup
    // An orphaned .bak (main missing) is loaded as well, without a misleading read error; stale temp files are removed.
    rmSync(fileOf(t.id));
    writeFileSync(`${fileOf(t.id)}.tmp`, '{"half-written');
    const err2 = vi.spyOn(console, 'error').mockImplementation(() => {});
    try {
      await boot();
      expect(err2.mock.calls.some((a) => String(a[0]).includes('is missing; loading its backup'))).toBe(true);
      expect(err2.mock.calls.some((a) => a.some((x) => String(x).includes('ENOENT')))).toBe(false);
    } finally { err2.mockRestore(); }
    expect(tableRecordForTests(t.id)).toBeDefined();
    expect(existsSync(`${fileOf(t.id)}.tmp`)).toBe(false);
  });

  it('negotiates permessage-deflate and compresses state frames', async () => {
    const t = await table();
    const sizes: Record<string, number> = {};
    for (const deflate of [true, false]) {
      const c = connect(t.id, t.troupe, { perMessageDeflate: deflate });
      const welcome = await c.next((m) => m.type === 'welcome');
      expect(c.ws.extensions).toBe(deflate ? 'permessage-deflate' : '');
      expect(welcome.state).toBeTruthy();
      sizes[String(deflate)] = (c.ws as any)._socket.bytesRead;
      c.ws.close();
    }
    if (process.env.PLATFORM_DEBUG) console.log('welcome bytes on the wire', sizes);
    expect(sizes.true!).toBeLessThan(sizes.false! / 3);
  });

  it('security headers on HTML, immutable caching for hashed assets', async () => {
    const dist = mkdtempSync(join(tmpdir(), 'now-dist-'));
    try {
      mkdirSync(join(dist, 'assets'));
      writeFileSync(join(dist, 'index.html'), '<!doctype html><script type="module" crossorigin src="/assets/index-AbC123.js"></script><div id="root"></div>');
      writeFileSync(join(dist, 'assets', 'index-AbC123.js'), 'console.log(1)');
      await boot({ webDistDir: dist });
      for (const path of ['/', '/index.html']) {
        const res = await fetch(`${base()}${path}`);
        expect(res.status).toBe(200);
        const csp = res.headers.get('content-security-policy')!;
        expect(csp).toContain("script-src 'self'");
        expect(csp).not.toMatch(/script-src[^;]*unsafe/);
        expect(csp).toContain("frame-ancestors 'none'");
        expect(csp).toContain("connect-src 'self'");
        expect(res.headers.get('x-content-type-options')).toBe('nosniff');
        expect(res.headers.get('referrer-policy')).toBe('no-referrer');
        expect(res.headers.get('cache-control')).toBe('no-cache');
      }
      const asset = await fetch(`${base()}/assets/index-AbC123.js`);
      expect(asset.headers.get('cache-control')).toBe('public, max-age=31536000, immutable');
      expect(asset.headers.get('x-content-type-options')).toBe('nosniff');
      expect((await fetch(`${base()}/assets/missing.js`)).status).toBe(404);
      // Inline scripts (the /dev page) are allowed by hash, not by 'unsafe-inline'.
      const dev = await fetch(`${base()}/dev`);
      const inline = readFileSync(fileURLToPath(new URL('../../web/public/index.html', import.meta.url)), 'utf8');
      expect(dev.headers.get('content-security-policy')).toBe(contentSecurityPolicy(inline));
      expect(dev.headers.get('content-security-policy')).toMatch(/script-src 'self' 'sha256-[A-Za-z0-9+/=]+'/);
      expect((await fetch(`${base()}/health`)).headers.get('x-content-type-options')).toBe('nosniff');
    } finally { rmSync(dist, { recursive: true, force: true }); }
  });

  it('/start accepts a seed only when ALLOW_TEST_SEED is enabled', async () => {
    await boot({ allowTestSeed: false });
    const refused = await table({}, 'chosen-seed');
    expect(refused.started.status).toBe(400);
    expect(tableRecordForTests(refused.id)!.state).toBeNull();
    await boot({ allowTestSeed: true });
    const ok = await table({}, 'chosen-seed');
    expect(ok.started.status).toBe(200);
    expect(tableRecordForTests(ok.id)!.state!.meta.seed).toBe('chosen-seed');
    expect((await post(`/api/tables/${refused.id}/start`, { token: refused.troupe, seed: 7 })).status).toBe(400);
    expect((await getJson('/health')).body).toMatchObject({ ok: true, specVersion: SPEC_VERSION, schemaVersion: SCHEMA_VERSION });
  });
});
