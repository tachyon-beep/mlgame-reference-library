import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import WebSocket from 'ws';
import { startServer } from '../src/index.ts';

let port: number;
let close: () => Promise<void>;

beforeAll(async () => {
  const started = await startServer({ port: 0 });
  port = started.port;
  close = started.close;
});
afterAll(async () => { await close?.(); });

async function post(path: string, payload: unknown): Promise<{ status: number; body: any }> {
  const res = await fetch(`http://127.0.0.1:${port}${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) });
  return { status: res.status, body: await res.json() };
}

function nextMessage(ws: WebSocket, predicate: (data: any) => boolean, timeoutMs = 3000): Promise<any> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { ws.off('message', onMessage); reject(new Error('timeout waiting for message')); }, timeoutMs);
    function onMessage(raw: WebSocket.RawData): void {
      const data = JSON.parse(raw.toString());
      if (!predicate(data)) return;
      clearTimeout(timer); ws.off('message', onMessage); resolve(data);
    }
    ws.on('message', onMessage);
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
    expect(started.body.legal.some((d: any) => d.commandType === 'FinishOpeningPlacement')).toBe(true);
    expect(started.body.legal.some((d: any) => d.commandType === 'PlaceOpeningSpecialist')).toBe(false);
  });

  it('plays setup commands over the socket: place specialist then finish', async () => {
    const created = await post('/api/tables', { name: 'Host' });
    const joined = await post(`/api/tables/${created.body.gameId}/join`, { inviteCode: created.body.inviteCode, name: 'World' });
    await post(`/api/tables/${created.body.gameId}/start`, { token: created.body.token });
    const ws = new WebSocket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${joined.body.token}`);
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
    const ws = new WebSocket(`ws://127.0.0.1:${port}/api/tables/${created.body.gameId}/socket?token=${created.body.token}`);
    const welcome = await nextMessage(ws, (m) => m.type === 'welcome');
    ws.send(JSON.stringify({ type: 'command', command: { type: 'PlaceOpeningSpecialist', situationId: welcome.state.situations[0].id, profileId: 'bound-savant', face: 'up' } }));
    const err = await nextMessage(ws, (m) => m.type === 'error');
    expect(err.code).toBe('NOT_YOUR_TURN');
    ws.close();
  });
});

describe('dev table page', () => {
  it('serves the hot-seat table and exposes a health check', async () => {
    const page = await fetch(`http://127.0.0.1:${port}/`);
    expect(page.status).toBe(200);
    const html = await page.text();
    expect(html).toContain('Night Over Wernford');
    expect(html).toContain('Send command');
    const health = await (await fetch(`http://127.0.0.1:${port}/health`)).json();
    expect(health.ok).toBe(true);
    expect(health.specVersion).toBe('RC1.0.0');
  });
});
