// Round-2 server hardening regressions (OPEN-ISSUES-R2 Batch A: A1–A7).
// This file runs in its own module instance, so it may restart the server and
// reset in-memory state without disturbing server.test.ts.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { connect as netConnect, createServer as netCreateServer } from 'node:net';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import WebSocket from 'ws';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, type GameEvent } from '@rc1/engine';
import { defaultCommandFor, outboundEvents, parsePort, resetServerMemory, startServer, tableRecordForTests, type TableRecord } from '../src/index.ts';

let dir: string;
let port: number;
let close: () => Promise<void>;

async function boot(opts: Parameters<typeof startServer>[0] = {}): Promise<void> {
  // fsync off for speed here (slow on some dev disks); platform.test.ts covers durable saves.
  const started = await startServer({ port: 0, dataDir: dir, rateLimit: false, fsync: false, ...opts });
  port = started.port;
  close = started.close;
}
/** Real reload: stop, forget everything in memory, start again from the data dir. */
async function restart(opts: Parameters<typeof startServer>[0] = {}): Promise<void> {
  await close();
  resetServerMemory();
  await boot(opts);
}

beforeAll(async () => { dir = mkdtempSync(join(tmpdir(), 'now-server-hardening-')); await boot(); });
afterAll(async () => { await close?.(); rmSync(dir, { recursive: true, force: true }); });

const base = () => `http://127.0.0.1:${port}`;
async function post(path: string, payload: unknown): Promise<{ status: number; body: any }> {
  const res = await fetch(`${base()}${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: typeof payload === 'string' ? payload : JSON.stringify(payload) });
  return { status: res.status, body: await res.json().catch(() => null) };
}
async function getJson(path: string): Promise<any> { return (await fetch(`${base()}${path}`)).json(); }

function connect(id: string, token: string): { ws: WebSocket; next: (pred: (m: any) => boolean, ms?: number) => Promise<any>; closed: Promise<number> } {
  const ws = new WebSocket(`ws://127.0.0.1:${port}/api/tables/${id}/socket?token=${token}`);
  const seen: any[] = [];
  const waiters: { pred: (m: any) => boolean; resolve: (m: any) => void }[] = [];
  ws.on('message', (raw) => {
    const m = JSON.parse(raw.toString());
    const i = waiters.findIndex((w) => w.pred(m));
    if (i >= 0) waiters.splice(i, 1)[0]!.resolve(m); else seen.push(m);
  });
  ws.on('error', () => { /* tests assert on close codes */ });
  const closed = new Promise<number>((r) => ws.on('close', (code) => r(code)));
  const next = (pred: (m: any) => boolean, ms = 3000) => new Promise<any>((resolve, reject) => {
    const j = seen.findIndex(pred);
    if (j >= 0) return resolve(seen.splice(j, 1)[0]);
    const waiter = { pred, resolve: (m: any) => { clearTimeout(timer); resolve(m); } };
    // A timed-out waiter is removed so it cannot swallow a later message meant for another wait.
    const timer = setTimeout(() => { waiters.splice(waiters.indexOf(waiter), 1); reject(new Error('timeout waiting for message')); }, ms);
    waiters.push(waiter);
  });
  return { ws, next, closed };
}

async function table(extra: Record<string, unknown> = {}) {
  const created = await post('/api/tables', { name: 'Host', ...extra });
  const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
  const started = await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
  return { id: created.body.gameId as string, troupe: created.body.token as string, world: joined.body.token as string, troupeReclaim: created.body.reclaimCode, worldReclaim: joined.body.reclaimCode, started: started.body };
}

describe('A1: oversized WebSocket frame', () => {
  it('closes the offending socket without crashing the process', async () => {
    const t = await table();
    const c = connect(t.id, t.world);
    await c.next((m) => m.type === 'welcome');
    c.ws.send('x'.repeat(1_100_000));
    const code = await c.closed;
    expect(code).not.toBe(1000);
    expect((await fetch(`${base()}/health`)).status).toBe(200);
    // The table is still playable from a fresh socket.
    const d = connect(t.id, t.world);
    await d.next((m) => m.type === 'welcome');
    d.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    const done = await d.next((m) => m.type === 'events');
    expect(done.state.phase.kind).toBe('day');
    d.ws.close();
  });
});

describe('A2: outbound events use the engine sanitiser', () => {
  const db = CardDatabase.load();
  const ctx = makeContext(db);
  it('redacts hidden-piece identities, drops server and other-seat events', () => {
    const { state } = createGame(ctx, { gameId: 'g-a2', seed: 'seed-a2', players: { troupe: 'T', world: 'W' } });
    const sit = state.situations.find((s) => s.zone.support.length)!;
    const piece = sit.zone.support[0]!;
    piece.face = 'down';
    piece.controller = 'world';
    const events: GameEvent[] = [
      { type: 'Probe', payload: { tokenId: piece.id, definitionId: piece.definitionId }, visibility: 'public', seq: 900 },
      { type: 'ServerOnly', payload: { seed: 'seed-a2' }, visibility: 'server', seq: 901 },
      { type: 'WorldPrivate', payload: { cardId: 'x' }, visibility: { seat: 'world' }, seq: 902 },
    ];
    const troupe = outboundEvents(state, 'troupe', events);
    expect(troupe.map((e) => e.type)).toEqual(['Probe']);
    expect(troupe[0]!.payload.definitionId).toBe('hidden');
    expect(outboundEvents(state, 'observer', events)[0]!.payload.definitionId).toBe('hidden');
    const world = outboundEvents(state, 'world', events);
    expect(world.map((e) => e.type)).toEqual(['Probe', 'WorldPrivate']);
    expect(world[0]!.payload.definitionId).toBe(piece.definitionId);
    // Raw events are untouched (projection works on a copy).
    expect(events[0]!.payload.definitionId).toBe(piece.definitionId);
  });

  it('serves /replay as the engine-projected log for each viewer', async () => {
    const t = await table();
    const r = await getJson(`/api/tables/${t.id}/replay?token=${t.troupe}`);
    expect(r.events).toEqual(r.finalState.log.events);
    expect(r.events.some((e: any) => e.visibility === 'server')).toBe(false);
    expect(JSON.stringify(r.events)).not.toMatch(/"seed"/);
  });
});

describe('A3: reclaim deauthorises old-token sockets', () => {
  it('closes the old socket and refuses its commands', async () => {
    const t = await table();
    const old = connect(t.id, t.world);
    await old.next((m) => m.type === 'welcome');
    const rc = await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: t.worldReclaim });
    expect(rc.status).toBe(200);
    const notice = await old.next((m) => m.type === 'error');
    expect(notice.code).toBe('SEAT_RECLAIMED');
    expect(await old.closed).toBe(4001);
    expect((await fetch(`${base()}/api/tables/${t.id}/state?token=${t.world}`)).status).toBe(403);
    // Reconnecting with the old token is refused at upgrade.
    const stale = connect(t.id, t.world);
    expect(await stale.closed).not.toBe(1000);
    const s = await getJson(`/api/tables/${t.id}/state?token=${rc.body.token}`);
    expect(s.state.phase.kind).toBe('setup');
    // The new token works.
    const fresh = connect(t.id, rc.body.token);
    await fresh.next((m) => m.type === 'welcome');
    fresh.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    expect((await fresh.next((m) => m.type === 'events')).state.phase.kind).toBe('day');
    fresh.ws.close();
  });
});

describe('A4: timers', () => {
  it('broadcasts the fresh deadline and includes deadlineAt in welcome', async () => {
    const t = await table({ timerSeconds: 60 });
    expect(typeof t.started.deadlineAt).toBe('string');
    const c = connect(t.id, t.world);
    const welcome = await c.next((m) => m.type === 'welcome');
    expect(welcome.deadlineAt).toBe(t.started.deadlineAt);
    await new Promise((r) => setTimeout(r, 20));
    c.ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    const ev = await c.next((m) => m.type === 'events');
    const s = await getJson(`/api/tables/${t.id}/state?token=${t.world}`);
    expect(typeof ev.deadlineAt).toBe('string');
    expect(ev.deadlineAt).toBe(s.deadlineAt);
    expect(Date.parse(ev.deadlineAt)).toBeGreaterThan(Date.parse(welcome.deadlineAt));
    const spectate = await table({ timerSeconds: 60, allowSpectators: true });
    const sp = await post(`/api/tables/${spectate.id}/spectate`, {});
    const obs = connect(spectate.id, sp.body.token);
    expect(typeof (await obs.next((m) => m.type === 'welcome')).deadlineAt).toBe('string');
    obs.ws.close();
    c.ws.close();
  });

  it('re-arms timers after a restart', async () => {
    const t = await table({ timerSeconds: 60 });
    await restart();
    const s = await getJson(`/api/tables/${t.id}/state?token=${t.troupe}`);
    expect(typeof s.deadlineAt).toBe('string');
    expect(Date.parse(s.deadlineAt)).toBeGreaterThan(Date.now());
  });

  it('never auto-makes strategic choices; Dusk discards are seeded-random, not first N', () => {
    const rec = (state: any): TableRecord => ({ id: 'x', inviteCode: 'X', createdAt: '', seats: { troupe: null, world: null }, state, seed: 's' });
    const night = (attempt: any) => ({ meta: { status: 'active', gameId: 'x' }, phase: { kind: 'night' }, night: { party: [] }, pending: { attempt }, players: { troupe: { creatures: [] } }, log: { seq: 1 } });
    expect(defaultCommandFor(rec(night({ step: '2b', intervention: { forcedOptions: [{ id: 'a' }] } })))).toBeNull();
    expect(defaultCommandFor(rec(night({ step: 5, leaderId: 'p' })))).toBeNull();
    expect(defaultCommandFor(rec(night({ step: 7 })))).toBeNull();
    expect(defaultCommandFor(rec(night({ step: 2 })))?.command.type).toBe('DeclineIntervention');
    expect(defaultCommandFor(rec(night({ step: 3 })))?.command.type).toBe('DeclineReply');
    const aftermath = (decision: any) => ({ meta: { status: 'active' }, phase: { kind: 'aftermath' }, aftermath: { step: 2, decision }, log: { seq: 1 } });
    expect(defaultCommandFor(rec(aftermath({ kind: 'cap', cap: 3, candidates: [{ id: 'a', amount: 2 }] })))).toBeNull();
    expect(defaultCommandFor(rec(aftermath({ kind: 'sacrifice', situations: ['s1', 's2'], count: 1 })))).toBeNull();
    expect(defaultCommandFor(rec(aftermath({ kind: 'worldRewards', rewards: ['r'] })))).toBeNull();
    expect(defaultCommandFor(rec(aftermath({ kind: 'troupeReward', rewardDefinitionId: 'r' })))?.command).toEqual({ type: 'AftermathChoice', choice: { kind: 'troupeReward' } });
    const hand = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9'];
    const picks = new Set<string>();
    for (let seq = 1; seq <= 12; seq++) {
      const dusk = { meta: { status: 'active', gameId: 'x' }, phase: { kind: 'dusk', stage: 'discard' }, pending: { dusk: { submitted: { troupe: false, world: false } } }, players: { world: { hand: ['w1'] }, troupe: { hand } }, log: { seq } };
      const cmd: any = defaultCommandFor(rec(dusk))!.command;
      expect(cmd.type).toBe('SubmitDiscards');
      expect(cmd.cardIds).toHaveLength(2);
      expect(new Set(cmd.cardIds).size).toBe(2);
      for (const id of cmd.cardIds) expect(hand).toContain(id);
      // Deterministic for the same seed + seq.
      expect((defaultCommandFor(rec(dusk))!.command as any).cardIds).toEqual(cmd.cardIds);
      picks.add(cmd.cardIds.slice().sort().join(','));
    }
    expect(picks.size).toBeGreaterThan(1);
    expect([...picks].every((p) => p === 'c1,c2')).toBe(false);
    // Dawn refill: seeded-random between the two offered queue cards, not always the first.
    const refills = new Set<string>();
    for (let seq = 1; seq <= 12; seq++) {
      const dawn = { meta: { status: 'active', gameId: 'x' }, phase: { kind: 'dawn', stage: 'refill' }, queue: ['q1', 'q2', 'q3'], pending: {}, log: { seq } };
      const cmd: any = defaultCommandFor(rec(dawn))!.command;
      expect(['q1', 'q2']).toContain(cmd.queueCardId);
      expect((defaultCommandFor(rec(dawn))!.command as any).queueCardId).toBe(cmd.queueCardId);
      refills.add(cmd.queueCardId);
    }
    expect(refills.size).toBe(2);
  });
});

describe('A5: dedupe, failed saves, invalid JSON, corrupt files', () => {
  it('keys dedupe by seat + commandId and rejects a reused id with a different command', async () => {
    const t = await table();
    const w = connect(t.id, t.world);
    await w.next((m) => m.type === 'welcome');
    w.ws.send(JSON.stringify({ type: 'command', commandId: 'c-1', command: { type: 'FinishOpeningPlacement' } }));
    const applied = await w.next((m) => m.type === 'events' && m.events.length > 0);
    // Same id + same body: idempotent replay.
    w.ws.send(JSON.stringify({ type: 'command', commandId: 'c-1', command: { type: 'FinishOpeningPlacement' } }));
    const dup = await w.next((m) => m.type === 'events' && m.commandId === 'c-1');
    expect(dup.events).toEqual([]);
    expect(dup.seq).toBe(applied.seq);
    // Same id + different body: rejected.
    w.ws.send(JSON.stringify({ type: 'command', commandId: 'c-1', command: { type: 'Pass' } }));
    const reused = await w.next((m) => m.type === 'error' && m.commandId === 'c-1');
    expect(reused.code).toBe('BAD_REQUEST');
    // The other seat's id space is separate: troupe 'c-1' is processed, not deduped.
    const tr = connect(t.id, t.troupe);
    await tr.next((m) => m.type === 'welcome');
    tr.ws.send(JSON.stringify({ type: 'command', commandId: 'c-1', command: { type: 'FinishOpeningPlacement' } }));
    const other = await tr.next((m) => m.commandId === 'c-1');
    expect(other.type).toBe('error');
    expect(other.code).not.toBe('BAD_REQUEST');
    w.ws.close(); tr.ws.close();
  });

  it('a non-object or untyped command is BAD_REQUEST (envelope), never INTERNAL_INVARIANT; a typed malformed one is ILLEGAL_COMMAND', async () => {
    const t = await table();
    const w = connect(t.id, t.world);
    await w.next((m) => m.type === 'welcome');
    for (const command of [null, 5, 'Ping', [], { type: 7 }, {}]) {
      w.ws.send(JSON.stringify({ type: 'command', command }));
      const err = await w.next((m) => m.type === 'error');
      expect(err.code).toBe('BAD_REQUEST');
    }
    w.ws.send(JSON.stringify({ type: 'command', command: { type: 'DayAction', action: 3 } }));
    expect((await w.next((m) => m.type === 'error')).code).toBe('ILLEGAL_COMMAND');
    // The socket is still usable.
    w.ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    await w.next((m) => m.type === 'pong');
    w.ws.close();
  });

  it('returns 400 for an invalid JSON body', async () => {
    const before = (await getJson('/health')).tables;
    const res = await post('/api/tables', '{not json');
    expect(res.status).toBe(400);
    expect((await post('/api/tables', '[1,2]')).status).toBe(400);
    expect((await getJson('/health')).tables).toBe(before);
  });

  it('logs corrupt persisted files loudly on load', async () => {
    writeFileSync(join(dir, 'corrupt-table.json'), '{ this is not json');
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    try {
      await restart();
      expect(spy.mock.calls.some((args) => String(args[0]).includes('PERSISTENCE ERROR') && String(args[0]).includes('corrupt-table.json'))).toBe(true);
    } finally {
      spy.mockRestore();
      rmSync(join(dir, 'corrupt-table.json'), { force: true });
    }
  });
});

describe('A6: rate limiting and spectator cap', () => {
  it('throttles lobby mutations per IP and caps spectators per table', async () => {
    await restart({ rateLimit: { capacity: 3, refillPerSecond: 0.001 } });
    const statuses: number[] = [];
    for (let i = 0; i < 5; i++) statuses.push((await post('/api/tables', { name: `R${i}` })).status);
    expect(statuses.slice(0, 3)).toEqual([201, 201, 201]);
    expect(statuses.slice(3)).toEqual([429, 429]);
    for (let i = 0; i < 5; i++) await post('/api/tables/nope/reclaim', { seat: 'troupe', reclaimCode: 'X' });
    expect((await post('/api/tables/nope/reclaim', { seat: 'troupe', reclaimCode: 'X' })).status).toBe(429);
    await restart({ rateLimit: false });
    const t = await table({ allowSpectators: true });
    // Issued-but-unused tokens never lock spectators out: they are bounded and evicted.
    const tokens: string[] = [];
    for (let i = 0; i < 60; i++) {
      const r = await post(`/api/tables/${t.id}/spectate`, {});
      expect(r.status).toBe(200);
      tokens.push(r.body.token);
    }
    expect(tableRecordForTests(t.id)!.spectatorTokens!.length).toBeLessThanOrEqual(50);
    // The cap is on concurrently connected observers.
    const live = tokens.slice(-21);
    const sockets = [];
    for (const tok of live.slice(0, 20)) { const c = connect(t.id, tok); await c.next((m) => m.type === 'welcome'); sockets.push(c); }
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(409);
    const extra = connect(t.id, live[20]!);
    expect(await extra.closed).toBe(1013);
    sockets[0]!.ws.close();
    await sockets[0]!.closed;
    await new Promise((r) => setTimeout(r, 50));
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(200);
    for (const c of sockets.slice(1)) c.ws.close();
  });
});

/** Write a raw HTTP request on a TCP socket; resolves with whatever came back before close/timeout. */
function rawRequest(payload: string, ms = 400): Promise<string> {
  return new Promise((resolve) => {
    const s = netConnect(port, '127.0.0.1', () => s.write(payload));
    let out = '';
    let done = false;
    const finish = () => { if (!done) { done = true; s.destroy(); resolve(out); } };
    s.on('data', (d) => { out += d.toString(); });
    s.on('error', finish);
    s.on('close', finish);
    setTimeout(finish, ms);
  });
}
const healthy = async () => (await fetch(`${base()}/health`)).status;

describe('R3 SRV-P0-1: malformed requests never kill the process', () => {
  const upgradeHeaders = 'Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n';
  it('HTTP: malformed request target gets 400; malformed Host is ignored', async () => {
    const a = await rawRequest('GET http://[bad HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n');
    expect(a).toMatch(/^HTTP\/1\.1 400/);
    expect(await healthy()).toBe(200);
    const b = await rawRequest('GET /health HTTP/1.1\r\nHost: [bad\r\nConnection: close\r\n\r\n');
    expect(b).toMatch(/^HTTP\/1\.1 200/);
    const c = await rawRequest('GET /%E0%A4%A HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n');
    expect(c).toMatch(/^HTTP\/1\.1 404/);
    expect(await healthy()).toBe(200);
  });
  it('WebSocket upgrade: malformed Host and malformed target are survived', async () => {
    const t = await table();
    // Malformed Host on a valid table/token: the Host header is not used, so the upgrade succeeds.
    const ok = await rawRequest(`GET /api/tables/${t.id}/socket?token=${t.world} HTTP/1.1\r\nHost: [bad\r\n${upgradeHeaders}\r\n`);
    expect(ok).toMatch(/^HTTP\/1\.1 101/);
    expect(await healthy()).toBe(200);
    const unknown = await rawRequest(`GET /api/tables/x/socket?token=y HTTP/1.1\r\nHost: [bad\r\n${upgradeHeaders}\r\n`);
    expect(unknown).toBe('');
    const target = await rawRequest(`GET http://[bad/api/tables/${t.id}/socket HTTP/1.1\r\nHost: x\r\n${upgradeHeaders}\r\n`);
    expect(target).not.toMatch(/101/);
    expect(await healthy()).toBe(200);
  });
});

describe('R3 SRV-P3-4: token-bearing responses are not cacheable and carry no wildcard CORS', () => {
  it('sends Cache-Control: no-store and no access-control-allow-origin', async () => {
    const created = await fetch(`${base()}/api/tables`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{}' });
    const body = await created.json();
    const state = await fetch(`${base()}/api/tables/${body.gameId}/state?token=${body.token}`);
    const replay = await fetch(`${base()}/api/tables/${body.gameId}/replay?token=${body.token}`);
    const reclaim = await fetch(`${base()}/api/tables/${body.gameId}/reclaim`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ seat: 'troupe', reclaimCode: body.reclaimCode }) });
    for (const r of [created, state, replay, reclaim]) {
      expect(r.headers.get('cache-control')).toBe('no-store');
      expect(r.headers.get('access-control-allow-origin')).toBeNull();
    }
  });
});

describe('R3 SRV-P1-1: reclaim codes are single-use and rotate', () => {
  it('returns a fresh reclaim code; the old one stops working, the new one works', async () => {
    const t = await table();
    const first = await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: t.worldReclaim });
    expect(first.status).toBe(200);
    expect(first.body.reclaimCode).toMatch(/^[0-9A-F]{8}$/);
    expect(first.body.reclaimCode).not.toBe(t.worldReclaim);
    expect((await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: t.worldReclaim })).status).toBe(403);
    const second = await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: first.body.reclaimCode });
    expect(second.status).toBe(200);
    expect(second.body.reclaimCode).not.toBe(first.body.reclaimCode);
    // The rotated code is persisted (survives a real reload).
    await restart();
    expect((await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: first.body.reclaimCode })).status).toBe(403);
    expect((await post(`/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: second.body.reclaimCode })).status).toBe(200);
  });
});

describe('R3 SRV-P3-5 / DAT-P1-2: startup failures reject instead of crashing', () => {
  it('rejects startServer on EADDRINUSE and on an invalid port', async () => {
    const blocker = netCreateServer();
    await new Promise<void>((r) => blocker.listen(0, '127.0.0.1', () => r()));
    const busy = (blocker.address() as { port: number }).port;
    try {
      await expect(startServer({ port: busy, dataDir: dir, rateLimit: false })).rejects.toMatchObject({ code: 'EADDRINUSE' });
    } finally { await new Promise((r) => blocker.close(r)); }
    await expect(startServer({ port: 70000, dataDir: dir, rateLimit: false })).rejects.toThrow(/invalid port/);
    await expect(startServer({ port: 1.5, dataDir: dir, rateLimit: false })).rejects.toThrow(/invalid port/);
    expect(parsePort(undefined)).toBe(3000);
    expect(parsePort('8080')).toBe(8080);
    for (const bad of ['abc', '-1', '65536', '80x', '1e3']) expect(parsePort(bad)).toBeUndefined();
    expect(await healthy()).toBe(200);
    // startServer reloaded tables from disk; restart for a clean, consistent in-memory state.
    await restart();
  });

  it('a rejected start leaves module state alone (no data-dir switch, no table load, no timers)', async () => {
    const other = mkdtempSync(join(tmpdir(), 'now-server-other-'));
    try {
      writeFileSync(join(other, 'ghost.json'), JSON.stringify({ id: 'ghost-table', inviteCode: 'GHOST1', createdAt: new Date().toISOString(), seats: { troupe: null, world: null }, state: null, events: [] }));
      const blocker = netCreateServer();
      await new Promise<void>((r) => blocker.listen(0, '127.0.0.1', () => r()));
      const busy = (blocker.address() as { port: number }).port;
      try {
        await expect(startServer({ port: busy, dataDir: other, rateLimit: false })).rejects.toMatchObject({ code: 'EADDRINUSE' });
      } finally { await new Promise((r) => blocker.close(r)); }
      const failing = () => ({ ok: false, checks: [], errors: ['bad'] });
      await expect(startServer({ port: 0, dataDir: other, rateLimit: false, validateData: failing })).rejects.toThrow(/data validation failed/);
      expect(tableRecordForTests('ghost-table')).toBeUndefined();
      // New tables still persist to the running server's data dir, not the rejected one.
      const created = await post('/api/tables', { name: 'Host' });
      expect(created.status).toBe(201);
      expect(existsSync(join(dir, `${created.body.gameId}.json`))).toBe(true);
      expect(existsSync(join(other, `${created.body.gameId}.json`))).toBe(false);
    } finally { rmSync(other, { recursive: true, force: true }); }
  });

  it('refuses to start when data validation fails', async () => {
    const failing = () => ({ ok: false, checks: [{ name: 'unique card ids', ok: false }], errors: ['unique card ids'] });
    await expect(startServer({ port: 0, dataDir: dir, rateLimit: false, validateData: failing })).rejects.toThrow(/data validation failed[\s\S]*unique card ids/);
    expect(await healthy()).toBe(200);
  });

  it('entrypoint: invalid PORT exits non-zero; SIGTERM closes gracefully', async () => {
    const entry = fileURLToPath(new URL('../src/index.ts', import.meta.url));
    const tsx = fileURLToPath(new URL('../../../node_modules/.bin/tsx', import.meta.url));
    const dataDir = mkdtempSync(join(tmpdir(), 'now-server-entry-'));
    const run = (env: Record<string, string>, onOut?: (text: string, kill: () => void) => void) => new Promise<{ code: number | null; out: string }>((resolve) => {
      const child = spawn(tsx, [entry], { env: { ...process.env, DATA_DIR: dataDir, ...env }, stdio: ['ignore', 'pipe', 'pipe'] });
      let out = '';
      const onData = (d: Buffer) => { out += d.toString(); onOut?.(out, () => child.kill('SIGTERM')); };
      child.stdout.on('data', onData);
      child.stderr.on('data', onData);
      child.on('exit', (code) => resolve({ code, out }));
    });
    try {
      const bad = await run({ PORT: 'abc' });
      expect(bad.code).toBe(1);
      expect(bad.out).toMatch(/invalid PORT/);
      let signalled = false;
      const term = await run({ PORT: '0' }, (text, kill) => { if (!signalled && /listening on/.test(text)) { signalled = true; kill(); } });
      expect(term.out).toMatch(/SIGTERM received/);
      expect(term.code).toBe(0);
    } finally { rmSync(dataDir, { recursive: true, force: true }); }
  }, 30_000);
});

describe('A7: persistence is a real reload from disk', () => {
  it('restores a started game (state, seq, seats) after memory is wiped', async () => {
    const t = await table();
    const w = connect(t.id, t.world);
    await w.next((m) => m.type === 'welcome');
    w.ws.send(JSON.stringify({ type: 'command', commandId: 'p-1', command: { type: 'FinishOpeningPlacement' } }));
    const after = await w.next((m) => m.type === 'events');
    w.ws.close();
    resetServerMemory();
    expect((await fetch(`${base()}/api/tables/${t.id}`)).status).toBe(404);
    await restart();
    const s = await getJson(`/api/tables/${t.id}/state?token=${t.world}`);
    expect(s.seq).toBe(after.seq);
    expect(s.state.phase.kind).toBe('day');
    // Dedupe history survives the reload.
    const again = connect(t.id, t.world);
    await again.next((m) => m.type === 'welcome');
    again.ws.send(JSON.stringify({ type: 'command', commandId: 'p-1', command: { type: 'FinishOpeningPlacement' } }));
    expect((await again.next((m) => m.commandId === 'p-1')).events).toEqual([]);
    again.ws.close();
  });

  it('close() does not hang while clients are connected', async () => {
    const t = await table();
    const c = connect(t.id, t.world);
    await c.next((m) => m.type === 'welcome');
    await restart(); // close() must terminate the live socket rather than wait for it
    expect(await c.closed).not.toBe(1000);
  }, 5000);

  // ORDERING: the save-failure tests below replace the data dir with a plain
  // file to force save() to fail, then restore an EMPTY dir. Every table
  // persisted so far is deleted from disk (memory is untouched), so any test
  // that restarts the server must run before these. Keep them last.
  async function withBrokenDisk<T>(fn: () => Promise<T>): Promise<T> {
    rmSync(dir, { recursive: true, force: true });
    writeFileSync(dir, 'not a directory');
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    try { return await fn(); } finally {
      spy.mockRestore();
      rmSync(dir, { force: true });
      mkdirSync(dir, { recursive: true });
    }
  }

  it('does not keep a table in memory when its creation could not be persisted', async () => {
    const before = (await getJson('/health')).tables;
    const res = await withBrokenDisk(() => post('/api/tables', { name: 'NoDisk' }));
    expect(res.status).toBe(500);
    expect((await getJson('/health')).tables).toBe(before);
  });

  it('rolls back a join whose save failed, so the seat can be retried', async () => {
    const created = await post('/api/tables', { name: 'JoinHost' });
    const failed = await withBrokenDisk(() => post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'W' }));
    expect(failed.status).toBe(500);
    expect(tableRecordForTests(created.body.gameId)!.seats.world).toBeNull();
    const retry = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'W' });
    expect(retry.status).toBe(200);
  });

  it('rolls back a spectator token whose save failed', async () => {
    const t = await table({ allowSpectators: true });
    const before = [...(tableRecordForTests(t.id)!.spectatorTokens ?? [])];
    const failed = await withBrokenDisk(() => post(`/api/tables/${t.id}/spectate`, {}));
    expect(failed.status).toBe(500);
    expect(tableRecordForTests(t.id)!.spectatorTokens ?? []).toEqual(before);
    expect((await post(`/api/tables/${t.id}/spectate`, {})).status).toBe(200);
  });
});
