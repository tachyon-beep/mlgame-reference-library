/**
 * @rc1/testkit — vitest-free test support shared by engine tests and `tsx` scripts:
 * scenario helpers (`harness.ts`), the seeded random bot (`bot.ts`) and the state invariant
 * checker (`invariants.ts`). Vitest-only assertions live in `@rc1/testkit/vitest`.
 */
export * from './harness.ts';
export * from './bot.ts';
export * from './invariants.ts';
export * from './walk.ts';
