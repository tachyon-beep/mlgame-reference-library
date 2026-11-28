import { describe, expect, it } from 'vitest';
import { backoffDelay, BACKOFF_MAX_MS, CommandSlot, commandFrame, mergeEvents, seedLog, uuid } from './net.ts';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

describe('uuid (CLI-P3-4)', () => {
  it('uses randomUUID when present', () => {
    expect(uuid({ randomUUID: () => 'fixed', getRandomValues: (a: any) => a } as any)).toBe('fixed');
  });
  it('falls back to getRandomValues on insecure origins (randomUUID missing or throwing)', () => {
    let calls = 0;
    const grv = (a: any) => { calls++; for (let i = 0; i < a.length; i++) a[i] = (i * 37 + 11) & 0xff; return a; };
    expect(uuid({ getRandomValues: grv } as any)).toMatch(UUID);
    expect(uuid({ randomUUID: () => { throw new Error('insecure'); }, getRandomValues: grv } as any)).toMatch(UUID);
    expect(calls).toBe(2);
  });
  it('still produces a v4-shaped id with no crypto at all', () => {
    expect(uuid(undefined as any)).toMatch(UUID);
    const ids = new Set(Array.from({ length: 50 }, () => uuid({ getRandomValues: (a: any) => crypto.getRandomValues(a) } as any)));
    expect(ids.size).toBe(50);
  });
});

describe('backoffDelay (CLI-P3-3)', () => {
  it('grows exponentially from 500 ms and caps at 8 s', () => {
    const mid = () => 0.5; // no jitter
    expect([0, 1, 2, 3, 4, 5, 20].map((a) => backoffDelay(a, mid))).toEqual([500, 1000, 2000, 4000, 8000, 8000, 8000]);
  });
  it('adds ±25% jitter', () => {
    expect(backoffDelay(0, () => 0)).toBe(375);
    expect(backoffDelay(0, () => 0.999999)).toBe(625);
    expect(backoffDelay(9, () => 0.999999)).toBeLessThanOrEqual(BACKOFF_MAX_MS * 1.25);
  });
});

describe('CommandSlot: one in-flight command per seat (CLI-P1-1)', () => {
  const pass = { type: 'Pass' };
  const sent = () => { const c = new CommandSlot(); const f = c.send(pass, 14, 'c1'); return { c, f }; };

  it('frames the command with its commandId and expectedSeq', () => {
    const { f } = sent();
    expect(JSON.parse(f!)).toEqual({ type: 'command', commandId: 'c1', expectedSeq: 14, command: pass });
    expect(commandFrame({ commandId: 'x', command: pass, expectedSeq: undefined })).toContain('"commandId":"x"');
  });

  it('blocks a double-submit: the second send while in flight produces no frame', () => {
    const { c } = sent();
    expect(c.busy).toBe(true);
    expect(c.send({ type: 'PlaceOpeningSpecialist' }, 14, 'c2')).toBeNull();
    expect(c.pending!.commandId).toBe('c1');
  });

  it('settles on the dedupe reply tagged with our id, and frees the slot', () => {
    const { c } = sent();
    expect(c.onMessage({ type: 'events', commandId: 'c1', seq: 15, events: [] })).toBe(true);
    expect(c.busy).toBe(false);
    expect(c.send(pass, 15, 'c3')).not.toBeNull();
  });

  it('settles when a broadcast advances seq past expectedSeq, not on a same-seq frame', () => {
    const { c } = sent();
    expect(c.onMessage({ type: 'events', seq: 14, events: [] })).toBe(false);
    expect(c.busy).toBe(true);
    expect(c.onMessage({ type: 'events', seq: 15, events: [{ seq: 15 }] })).toBe(true);
    expect(c.busy).toBe(false);
  });

  it('settles on our error or an untagged error; ignores a reply tagged with another id', () => {
    const a = sent();
    expect(a.c.onMessage({ type: 'error', commandId: 'old', code: 'STALE_STATE', expectedSeq: 15 })).toBe(false);
    expect(a.c.busy).toBe(true);
    expect(a.c.onMessage({ type: 'error', commandId: 'c1', code: 'STALE_STATE', expectedSeq: 15, legal: [{ commandType: 'Pass', enabled: true }] })).toBe(true);
    // STALE_STATE is never auto-retried, even when the command type is still legal (double-apply guard).
    expect(a.c.busy).toBe(false);
    const b = sent();
    expect(b.c.onMessage({ type: 'error', code: 'INTERNAL_INVARIANT' })).toBe(true);
    expect(b.c.onMessage({ type: 'pong' })).toBe(false);
  });

  it('reconnect: resends the same frame only when welcome.seq equals expectedSeq', () => {
    const { c, f } = sent();
    expect(c.onWelcome(14)).toEqual({ resend: f });
    expect(c.busy).toBe(true);
    expect(c.onWelcome(15)).toEqual({ dropped: true });
    expect(c.busy).toBe(false);
    expect(c.onWelcome(15)).toEqual({});
  });

  it('STALE_STATE keeps the command for a user-confirmed retry with the SAME commandId and a fresh expectedSeq', () => {
    const { c } = sent();
    expect(c.onMessage({ type: 'error', commandId: 'c1', code: 'STALE_STATE', expectedSeq: 17 })).toBe(true);
    expect(c.busy).toBe(false);
    expect(c.dropped?.commandId).toBe('c1');
    const frame = JSON.parse(c.retry(17)!);
    expect(frame).toMatchObject({ type: 'command', commandId: 'c1', expectedSeq: 17, command: pass });
    expect(c.busy).toBe(true);
    expect(c.dropped).toBeUndefined();
    // Only one retry: a second STALE_STATE on the retry is not offered again.
    expect(c.onMessage({ type: 'error', commandId: 'c1', code: 'STALE_STATE', expectedSeq: 18 })).toBe(true);
    expect(c.dropped).toBeUndefined();
    expect(c.retry(18)).toBeNull();
  });

  it('a seq-advanced welcome sets the command aside for retry; a new command or discard forgets it', () => {
    const { c } = sent();
    expect(c.onWelcome(20)).toEqual({ dropped: true });
    expect(c.dropped?.commandId).toBe('c1');
    c.discard();
    expect(c.retry(20)).toBeNull();
    const again = sent();
    again.c.onWelcome(21);
    again.c.send(pass, 21, 'c9');
    expect(again.c.dropped).toBeUndefined();
  });

  it('abandon frees a slot whose reply never came', () => {
    const { c } = sent();
    c.abandon();
    expect(c.busy).toBe(false);
  });
});

describe('event log seeding (CLI-P2-1)', () => {
  it('seeds from the welcome snapshot log on a fresh load', () => {
    const state = { log: { seq: 3, events: [{ seq: 1, type: 'A' }, { seq: 2, type: 'B' }, { seq: 3, type: 'C' }] } };
    expect(seedLog(undefined, state).map((e) => e.seq)).toEqual([1, 2, 3]);
  });
  it('merges with rows already held on reconnect without duplicates, chronologically', () => {
    const state = { log: { events: [{ seq: 1 }, { seq: 2 }, { seq: 3 }, { seq: 4 }] } };
    expect(seedLog([{ seq: 3 }, { seq: 2 }], state).map((e) => e.seq)).toEqual([1, 2, 3, 4]);
    expect(seedLog([{ seq: 5 }], { log: { events: [{ seq: 4 }] } }).map((e) => e.seq)).toEqual([4, 5]);
  });
  it('tolerates a pre-start snapshot (state null)', () => {
    expect(seedLog(undefined, null)).toEqual([]);
    expect(mergeEvents([{ seq: 2 }, { nope: true }], [{ seq: 1 }]).map((e) => e.seq)).toEqual([1, 2]);
  });
});
