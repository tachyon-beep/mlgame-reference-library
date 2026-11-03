import { describe, expect, it } from 'vitest';
import { VECTORS } from './vectors/registry.ts';
import { attempt, committed, expectRejected, openRoute } from './vectors/harness.ts';

describe('executable specification vectors', () => {
  it('registry is non-empty and IDs are unique', () => {
    expect(VECTORS.length).toBeGreaterThan(0);
    expect(new Set(VECTORS.map((v) => v.id)).size).toBe(VECTORS.length);
  });
  for (const vector of VECTORS) {
    it(`${vector.id} — ${vector.title}`, () => {
      expect(() => vector.run()).not.toThrow();
    });
  }
});

describe('vector harness helpers', () => {
  it('openRoute honours a World seal on the current stage', () => {
    const s = committed();
    const before = openRoute(s).route;
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    sit.seals = [{ stage: s.night!.stage, route: before }];
    const after = openRoute(s).route;
    expect(after).not.toBe(before);
    expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: before, leaderId: s.night!.party[0]! } }, 'troupe'), 'ILLEGAL_COMMAND', 'Route is sealed');
  });
});
