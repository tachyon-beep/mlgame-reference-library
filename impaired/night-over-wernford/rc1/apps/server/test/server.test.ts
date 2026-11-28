import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import WebSocket from 'ws';
import { resetServerMemory, startServer } from '../src/index.ts';

let port: number;
let close: () => Promise<void>;
const testDataDir = mkdtempSync(join(tmpdir(), 'now-server-main-'));

beforeAll(async () => {
  // Like the other server suites: no per-save fsync (durable writes are covered in platform.test.ts) and no
  // rate limit. Synchronous fsyncs on a busy disk stalled the event loop for seconds and made the 3 s message
  // waits below flaky under load (R4 flake).
  const started = await startServer({ port: 0, dataDir: testDataDir, fsync: false, rateLimit: false });
  port = started.port;
  close = started.close;
});
afterAll(async () => { await close?.(); rmSync(testDataDir, { recursive: true, force: true }); });

async function post(path: string, payload: unknown): Promise<{ status: number; body: any }> {
  const res = await fetch(`http://127.0.0.1:${port}${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) });
  return { status: res.status, body: await res.json() };
}

/**
 * Wait for the next socket message matching `predicate`. Messages are buffered from the moment the socket is
 * created (see `track`), so a frame that arrives before the wait starts — e.g. coalesced in the same TCP chunk
 * as the previous one — is still found instead of being dropped and timing out.
 */
const inboxes = new WeakMap<WebSocket, { seen: any[]; waiters: { pred: (m: any) => boolean; resolve: (m: any) => void }[] }>();
function track(ws: WebSocket): WebSocket {
  const box = { seen: [] as any[], waiters: [] as { pred: (m: any) => boolean; resolve: (m: any) => void }[] };
  inboxes.set(ws, box);
  ws.on('message', (raw) => {
    const m = JSON.parse(raw.toString());
    const i = box.waiters.findIndex((w) => w.pred(m));
    if (i >= 0) box.waiters.splice(i, 1)[0]!.resolve(m); else box.seen.push(m);
  });
  return ws;
}
function socket(url: string): WebSocket { return track(new WebSocket(url)); }
function nextMessage(ws: WebSocket, predicate: (data: any) => boolean, timeoutMs = 5000): Promise<any> {
  const box = inboxes.get(ws);
  if (!box) throw new Error('socket not tracked: create it with socket()');
  return new Promise((resolve, reject) => {
    const j = box.seen.findIndex(predicate);
    if (j >= 0) { resolve(box.seen.splice(j, 1)[0]); return; }
    const waiter = { pred: predicate, resolve: (m: any) => { clearTimeout(timer); resolve(m); } };
    // A timed-out waiter is removed so it cannot swallow a later message meant for another wait.
    const timer = setTimeout(() => { box.waiters.splice(box.waiters.indexOf(waiter), 1); reject(new Error('timeout waiting for message')); }, timeoutMs);
    box.waiters.push(waiter);
  });
}

describe('dev server (M1)', () => {
  it('creates, joins and starts a game over the API', async () => {
    const created = await post('/api/tables', { name: 'Host' });
    expect(created.status).toBe(201);
    expect(created.body.inviteCode).toHaveLength(6);
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    expect(joined.status).toBe(200);
    expect(joined.body.seat).toBe('world');
    const started = await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    expect(started.status).toBe(200);
    expect(started.body.snapshot.phase.kind).toBe('setup');
    expect(started.body.snapshot.situations).toHaveLength(5);
    // Setup authority belongs to the World seat, not the host/Troupe.
    expect(started.body.legal.some((d: any) => d.commandType === 'FinishOpeningPlacement')).toBe(false);
    const worldState = await (await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}/state?token=${joined.body.token}`)).json();
    expect(worldState.legal.some((d: any) => d.commandType === 'FinishOpeningPlacement')).toBe(true);
    expect(worldState.legal.some((d: any) => d.commandType === 'PlaceOpeningSpecialist')).toBe(true);
  });

  it('plays setup commands over the socket: place specialist then finish', async () => {
    const created = await post('/api/tables', { name: 'Host' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${joined.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    expect(welcome.seat).toBe('world');
    const situationId = welcome.state.situations[0].id;
    ws.send(JSON.stringify({ type: 'command', command: { type: 'PlaceOpeningSpecialist', situationId, profileId: 'bound-savant', face: 'down' } }));
    const placed = await nextMessage(ws, (m) => m.type === 'events' && m.events.some((e: any) => e.type === 'SpecialistPlaced'));
    expect(placed.state.situations[0].zone.support.length).toBeGreaterThan(0);
    ws.send(JSON.stringify({ type: 'command', command: { type: 'FinishOpeningPlacement' } }));
    const finished = await nextMessage(ws, (m) => m.type === 'events' && m.events.some((e: any) => e.type === 'PhaseChanged'));
    expect(finished.state.phase.kind).toBe('day');
    expect(finished.state.players.troupe.resources.supplies).toBe(8);
    ws.close();
  });

  it('rejects an unauthorised setup command over the socket', async () => {
    const created = await post('/api/tables', { name: 'Host' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${created.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    ws.send(JSON.stringify({ type: 'command', command: { type: 'PlaceOpeningSpecialist', situationId: welcome.state.situations[0].id, profileId: 'bound-savant', face: 'up' } }));
    const err = await nextMessage(ws, (m) => m.type === 'error');
    expect(err.code).toBe('NOT_YOUR_TURN');
    ws.close();
  });
});

describe('dev table page', () => {
  it('serves the hot-seat table and exposes a health check', async () => {
    const page = await fetch(`http://127.0.0.1:${port}/dev`);
    const root = await fetch(`http://127.0.0.1:${port}/`);
    expect([200, 404]).toContain(root.status);
    expect(page.status).toBe(200);
    const html = await page.text();
    expect(html).toContain('Night Over Wernford');
    expect(html).toContain('Send command');
    const health = await (await fetch(`http://127.0.0.1:${port}/health`)).json();
    expect(health.ok).toBe(true);
    expect(health.specVersion).toBe('RC1.0.0');
  });
});

describe('multiplayer hardening: state, replay, spectators, persistence', () => {
  async function startedTable(allowSpectators = false) {
    const created = await post('/api/tables', { name: 'Host', allowSpectators });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    return { id: created.body.gameId, hostToken: created.body.token, worldToken: joined.body.token, invite: created.body.inviteCode };
  }

  it('serves a reconnect snapshot and filtered replay for a seat', async () => {
    const t = await startedTable();
    const state = await fetch(`http://127.0.0.1:${port}/api/tables/${t.id}/state?token=${t.hostToken}`).then(async (r) => ({ status: r.status, body: await r.json() }));
    expect(state.status).toBe(200);
    expect(state.body.state.phase.kind).toBe('setup');
    expect(state.body.legal.length).toBeGreaterThan(0);
    const replay = await fetch(`http://127.0.0.1:${port}/api/tables/${t.id}/replay?token=${t.hostToken}`).then(async (r) => ({ status: r.status, body: await r.json() }));
    expect(replay.status).toBe(200);
    expect(replay.body.events.length).toBeGreaterThan(0);
    expect(replay.body.finalState.phase.kind).toBe('setup');
    const bad = await fetch(`http://127.0.0.1:${port}/api/tables/${t.id}/state?token=nope`);
    expect(bad.status).toBe(403);
  });

  it('supports opt-in spectators with public-only projection and no commands', async () => {
    const t = await startedTable(true);
    const spec = await post(`/api/tables/${t.id}/spectate`, { name: 'Observer' });
    expect(spec.status).toBe(200);
    expect(spec.body.viewer).toBe('observer');
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${t.id}/socket?token=${spec.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    expect(welcome.seat).toBe('observer');
    expect(welcome.state.players.troupe.hand).toEqual([]);
    expect(welcome.legal).toEqual([]);
    ws.send(JSON.stringify({ type: 'command', command: { type: 'Pass' } }));
    const err = await nextMessage(ws, (m) => m.type === 'error');
    expect(err.code).toBe('ILLEGAL_COMMAND');
    ws.close();
  });

  it('refuses spectators when the table has them disabled', async () => {
    const t = await startedTable(false);
    const res = await post(`/api/tables/${t.id}/spectate`, {});
    expect(res.status).toBe(403);
  });
  // Real-reload persistence coverage lives in hardening.test.ts (A7): it wipes
  // in-memory state between restarts instead of reusing this module's Map.
});

describe('card data endpoint', () => {
  it('serves the public card and Situation database', async () => {
    const res = await fetch(`http://127.0.0.1:${port}/api/data`);
    expect(res.status).toBe(200);
    const data = await res.json();
    expect(data.cards.length).toBe(145);
    expect(data.situations.length).toBe(30);
    const seed = data.cards.find((c: any) => c.rulesName === 'Custodian Under Water');
    expect(seed).toBeTruthy();
  });
});

describe('turn timers', () => {
  it('auto-plays default actions and advances the cycle when time expires', async () => {
    const created = await post('/api/tables', { name: 'TimerHost', timerSeconds: 1 });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'TimerWorld' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    try {
    let last: any = null;
    const started = Date.now();
    while (Date.now() - started < 12_000) {
      const res = await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}/state?token=${created.body.token}`);
      last = await res.json();
      if (last.state?.meta.cycle >= 2 || last.state?.meta.status === 'ended') break;
      await new Promise((r) => setTimeout(r, 250));
    }
    expect(last.state).toBeTruthy();
    expect(last.deadlineAt === null || typeof last.deadlineAt === 'string').toBe(true);
    expect(last.state.meta.cycle >= 2 || last.state.meta.status === 'ended').toBe(true);
    } finally {
      // Stop the 1-second timer even if the assertions fail: otherwise it keeps auto-playing (and saving)
      // this game through every later test.
      resetServerMemory();
    }
  });
});

describe('seat reclaim', () => {
  it('issues reclaim codes and rotates the seat token', async () => {
    const created = await post('/api/tables', { name: 'Host' });
    expect(created.body.reclaimCode).toHaveLength(8);
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    expect(joined.body.reclaimCode).toHaveLength(8);
    const reclaimed = await post(`/api/tables/${created.body.gameId}/reclaim`, { seat: 'troupe', reclaimCode: created.body.reclaimCode });
    expect(reclaimed.status).toBe(200);
    expect(reclaimed.body.token).not.toBe(created.body.token);
    const oldToken = await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}/state?token=${created.body.token}`);
    expect(oldToken.status).toBe(403);
    const newToken = await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}/state?token=${reclaimed.body.token}`);
    expect(newToken.status).toBe(200);
    const bad = await post(`/api/tables/${created.body.gameId}/reclaim`, { seat: 'world', reclaimCode: 'NOPE1234' });
    expect(bad.status).toBe(403);
  });
});

describe('command integrity', () => {
  it('deduplicates commandIds and rejects stale expectedSeq', async () => {
    const created = await post('/api/tables', { name: 'IntegrityHost' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'IntegrityWorld' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    // Finish setup to reach Day using world's token.
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${joined.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    ws.send(JSON.stringify({ type: 'command', commandId: 'cmd-1', expectedSeq: welcome.seq, command: { type: 'FinishOpeningPlacement' } }));
    const finished = await nextMessage(ws, (m) => m.type === 'events' && m.events.some((e: any) => e.type === 'PhaseChanged'));
    expect(finished.state.phase.kind).toBe('day');
    // Duplicate the same commandId: no duplicate effect.
    ws.send(JSON.stringify({ type: 'command', commandId: 'cmd-1', expectedSeq: finished.seq, command: { type: 'FinishOpeningPlacement' } }));
    const dup = await nextMessage(ws, (m) => m.type === 'events' && m.commandId === 'cmd-1');
    expect(dup.events).toEqual([]);
    expect(dup.seq).toBe(finished.seq);
    // Stale sequence is rejected with a resync snapshot.
    ws.send(JSON.stringify({ type: 'command', commandId: 'cmd-2', expectedSeq: 1, command: { type: 'Pass' } }));
    const stale = await nextMessage(ws, (m) => m.type === 'error' && m.code === 'STALE_STATE');
    expect(stale.expectedSeq).toBeGreaterThan(1);
    expect(stale.state).toBeTruthy();
    ws.close();
  });
});


describe('server hardening', () => {
  it('does not expose the invite code on the public table endpoint', async () => {
    const created = await post('/api/tables', { name: 'PublicHost' });
    const table = await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}`).then((r) => r.json());
    expect(table.gameId).toBe(created.body.gameId);
    expect(table.inviteCode).toBeUndefined();
    expect(table.seats.troupe).toBe('PublicHost');
  });

  it('survives malformed WebSocket messages and keeps serving commands', async () => {
    const created = await post('/api/tables', { name: 'MalformedHost' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'MalformedWorld' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${joined.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    for (const raw of ['null', 'not json', '{"type":"command","command":{"type":"DayAction"}}', '{"type":"command","command":{"type":"NoSuchCommand"}}']) {
      const pending = nextMessage(ws, (m) => m.type === 'error');
      ws.send(raw);
      await pending;
    }
    const pong = nextMessage(ws, (m) => m.type === 'pong');
    ws.send(JSON.stringify({ type: 'command', command: { type: 'Ping' } }));
    expect((await pong).type).toBe('pong');
    const finishedPromise = nextMessage(ws, (m) => m.type === 'events' && m.events.some((e: any) => e.type === 'PhaseChanged'));
    ws.send(JSON.stringify({ type: 'command', commandId: 'survive-1', expectedSeq: welcome.seq, command: { type: 'FinishOpeningPlacement' } }));
    const finished = await finishedPromise;
    expect(finished.state.phase.kind).toBe('day');
    expect((await fetch(`http://127.0.0.1:${port}/health`)).status).toBe(200);
    ws.close();
  });

  it('rejects the host trying to finish the World setup window', async () => {
    const created = await post('/api/tables', { name: 'SetupHost' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'SetupWorld' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    const ws = socket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${created.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    ws.send(JSON.stringify({ type: 'command', commandId: 'host-finish', expectedSeq: welcome.seq, command: { type: 'FinishOpeningPlacement' } }));
    const rejected = await nextMessage(ws, (m) => m.type === 'error' && m.commandId === 'host-finish');
    expect(rejected.code).toBe('NOT_YOUR_TURN');
    const state = await (await fetch(`http://127.0.0.1:${port}/api/tables/${created.body.gameId}/state?token=${joined.body.token}`)).json();
    expect(state.state.phase.kind).toBe('setup');
    ws.close();
  });
});
