import { describe, expect, it } from 'vitest';
import { legalValues, makeGate, paramGate, type LegalDescriptor } from './gate.ts';

const seal = (complete: boolean): LegalDescriptor[] => [{
  commandType: 'DayAction:SealRoute', enabled: true,
  input: {
    dims: ['situationId', 'stage', 'route'],
    payloads: [{ situationId: 's1', stage: 'undertaking', route: 'A' }],
    rejected: [{ payload: { situationId: 's1', stage: 'approach', route: 'A' }, reason: 'That stage already has a seal.' }],
    payloadsComplete: complete,
  },
}];

describe('per-parameter gating (N1, D1, D2)', () => {
  it('a complete enumeration disables a rejected combination with the engine reason', () => {
    expect(paramGate(seal(true), 'DayAction:SealRoute', { situationId: 's1', stage: 'approach', route: 'A' })).toEqual({ enabled: false, reason: 'That stage already has a seal.' });
    expect(paramGate(seal(true), 'DayAction:SealRoute', { situationId: 's1', stage: 'undertaking', route: 'A' }).enabled).toBe(true);
    expect(paramGate(seal(true), 'DayAction:SealRoute', { situationId: 's1', stage: 'securing', route: 'B' })).toEqual({ enabled: false, reason: 'That choice is not legal right now.' });
    expect([...legalValues(seal(true), 'DayAction:SealRoute', 'stage', { situationId: 's1' })!]).toEqual(['undertaking']);
  });

  it('an incomplete enumeration uses a rejection only when every dimension is chosen, and never disables an unlisted value', () => {
    // Partial choice matching a rejection: not trusted (an unprobed completion may be legal).
    expect(paramGate(seal(false), 'DayAction:SealRoute', { situationId: 's1', stage: 'approach' }).enabled).toBe(true);
    expect(paramGate(seal(false), 'DayAction:SealRoute', { situationId: 's1', stage: 'approach', route: '' }).enabled).toBe(true);
    // Fully chosen and listed as rejected: the engine said no to exactly this.
    expect(paramGate(seal(false), 'DayAction:SealRoute', { situationId: 's1', stage: 'approach', route: 'A' }).enabled).toBe(false);
    // Unprobed value: allowed (the server stays authoritative).
    expect(paramGate(seal(false), 'DayAction:SealRoute', { situationId: 's1', stage: 'securing', route: 'B' }).enabled).toBe(true);
    expect(legalValues(seal(false), 'DayAction:SealRoute', 'stage')).toBeUndefined();
  });

  it('option keys are not treated as exhaustive when the enumeration is incomplete', () => {
    const relocate = (complete: boolean): LegalDescriptor[] => [{ commandType: 'DayAction:RelocatePiece', enabled: true, input: { options: [{ key: 'res-1', example: {} }], dims: ['pieceId', 'destinationSituationId'], payloads: [], rejected: [], payloadsComplete: complete } }];
    const state = { phase: { kind: 'day' }, activeSeat: 'world', meta: { status: 'playing' } };
    expect(makeGate(state, 'world', relocate(true))('DayAction:RelocatePiece', 'res-49').enabled).toBe(false);
    expect(makeGate(state, 'world', relocate(false))('DayAction:RelocatePiece', 'res-49').enabled).toBe(true);
    expect(makeGate(state, 'world', relocate(false))('DayAction:RelocatePiece', 'res-1').enabled).toBe(true);
  });
});

describe('retryGate (DEC-GAME-10)', () => {
  it('offers a retry only while the refreshed descriptors still accept the command', async () => {
    const { retryGate } = await import('./gate.ts');
    const cmd = { type: 'DayAction', action: { kind: 'SealRoute', situationId: 's1', stage: 'undertaking', route: 'A' } };
    expect(retryGate(seal(true), cmd).enabled).toBe(true);
    expect(retryGate(seal(true), { ...cmd, action: { ...cmd.action, stage: 'approach' } })).toEqual({ enabled: false, reason: 'That stage already has a seal.' });
    expect(retryGate([{ commandType: 'DayAction:SealRoute', enabled: false, reason: 'Wait for your turn.' }], cmd)).toEqual({ enabled: false, reason: 'Wait for your turn.' });
    expect(retryGate([{ commandType: 'Pass', enabled: true }], cmd).enabled).toBe(false);
    expect(retryGate(undefined, cmd).enabled).toBe(true);
  });
});
