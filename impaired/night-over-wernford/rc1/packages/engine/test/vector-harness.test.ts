import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { VECTORS } from './vectors/registry.ts';
import { attempt, committed, openRoute } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';

describe('executable specification vectors', () => {
  it('registry is non-empty and IDs are unique', () => {
    expect(VECTORS.length).toBeGreaterThan(0);
    expect(new Set(VECTORS.map((v) => v.id)).size).toBe(VECTORS.length);
  });
  it('every vector ID is a conforming spec ID defined in systems/testing/vectors (HOLD-V09b)', () => {
    const FORMAT = /^(V-CORE-\d{3}|AFT-VEC-\d{3}|SCORE-VEC-\d{3}|SETUP-VEC-\d{3}|CRE-V\d{2}|HOLD-V\d{2}|INTEL-V\d{2})$/;
    const dir = new URL('../../../systems/testing/vectors/', import.meta.url);
    const spec = readdirSync(dir).filter((f) => f.endsWith('.md')).map((f) => readFileSync(new URL(f, dir), 'utf8')).join('\n');
    const defined = new Set(spec.match(/\b(?:V-CORE|AFT-VEC|SCORE-VEC|SETUP-VEC|CRE-V|HOLD-V|INTEL-V)-?\d+\b/g) ?? []);
    expect(VECTORS.map((v) => v.id).filter((id) => !FORMAT.test(id))).toEqual([]);
    expect(VECTORS.map((v) => v.id).filter((id) => !defined.has(id))).toEqual([]);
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
