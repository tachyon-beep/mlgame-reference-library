import { describe, expect, it } from 'vitest';
import { VECTORS } from './vectors/registry.ts';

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
