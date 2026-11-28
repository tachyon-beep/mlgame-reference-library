/** Vitest-only assertion helpers (import from `@rc1/testkit/vitest`). */
import { expect } from 'vitest';
import type { CommandError, ReduceResult } from '@rc1/engine';

/**
 * Assert a command was rejected for a specific reason: the machine-readable code is mandatory, and an optional
 * message substring/pattern pins which rule fired (codes alone are coarse — most refusals are ILLEGAL_COMMAND).
 */
export function expectRejected(
  result: ReduceResult,
  code: CommandError['code'],
  message?: string | RegExp,
): asserts result is Extract<ReduceResult, { ok: false }> {
  expect(result.ok ? 'accepted' : result.error.code, result.ok ? 'command was accepted' : result.error.message).toBe(code);
  if (!result.ok && message !== undefined) {
    if (typeof message === 'string') expect(result.error.message).toContain(message);
    else expect(result.error.message).toMatch(message);
  }
}
