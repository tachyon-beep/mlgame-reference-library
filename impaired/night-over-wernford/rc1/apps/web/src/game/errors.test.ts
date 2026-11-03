import { describe, expect, it } from 'vitest';
import { friendlyError } from './errors.ts';

describe('friendlyError (UX-ERR-01)', () => {
  it('never shows a raw error code and keeps the engine message', () => {
    for (const code of ['ILLEGAL_COMMAND', 'ILLEGAL_TARGET', 'WRONG_PHASE', 'NOT_YOUR_TURN', 'BAD_REQUEST', 'INTERNAL_INVARIANT', 'UNKNOWN_COMMAND', 'RATE_LIMITED', 'SOMETHING_NEW']) {
      const text = friendlyError(code, 'That stage already has a seal');
      expect(text).not.toContain(code);
      expect(text).not.toMatch(/[A-Z]{3,}_[A-Z]{3,}/);
    }
    expect(friendlyError('ILLEGAL_COMMAND', 'That stage already has a seal.')).toBe("That move isn't allowed right now: That stage already has a seal. Nothing was spent — adjust your choice and try again.");
    expect(friendlyError('ILLEGAL_TARGET', 'That creature cannot Distil.')).toContain('Nothing was spent');
  });
});
