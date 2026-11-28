/** Deterministic seeded PRNG (sfc32) — used for all games. Seed is recorded in state/log. */
export interface Rng {
  next(): number;            // [0,1)
  int(maxExclusive: number): number;
}

function hashSeed(seed: string): [number, number, number, number] {
  // FNV-1a 32-bit four lanes; deterministic across platforms.
  let h = 2166136261 >>> 0;
  const out: number[] = [];
  for (let lane = 0; lane < 4; lane++) {
    let x = (h ^ (lane + 0x9e3779b9)) >>> 0;
    for (let i = 0; i < seed.length; i++) {
      x ^= seed.charCodeAt(i);
      x = Math.imul(x, 16777619);
      x = (x + lane * 0x85ebca6b) >>> 0;
    }
    out.push(x >>> 0);
  }
  return out as [number, number, number, number];
}

export function makeRng(seed: string): Rng {
  let [a, b, c, d] = hashSeed(seed);
  const nextUint = (): number => {
    const t = (((a + b) >>> 0) + d) >>> 0;
    d = (d + 1) >>> 0;
    a = b ^ (b >>> 9);
    b = (c + (c << 3)) >>> 0;
    c = ((c << 21) | (c >>> 11)) >>> 0;
    c = (c + t) >>> 0;
    return t >>> 0;
  };
  // Warm up
  for (let i = 0; i < 8; i++) nextUint();
  return {
    next: () => nextUint() / 0x100000000,
    int(maxExclusive: number): number {
      if (!Number.isInteger(maxExclusive) || maxExclusive <= 0) throw new Error('maxExclusive must be a positive integer');
      return Math.floor((nextUint() / 0x100000000) * maxExclusive);
    },
  };
}

/** Fisher-Yates, deterministic for a given RNG. */
export function shuffle<T>(items: readonly T[], rng: Rng): T[] {
  const out = items.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = rng.int(i + 1);
    const tmp = out[i]!;
    out[i] = out[j]!;
    out[j] = tmp;
  }
  return out;
}
