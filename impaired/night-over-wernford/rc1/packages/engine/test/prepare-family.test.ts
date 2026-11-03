import { describe, expect, it } from 'vitest';
import { attempt, card, started } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { legalCommands, makeContext } from '../src/index.ts';
import { db } from '@rc1/testkit';

describe('PreparePlan accepts only Plans', () => {
  it('refuses to prepare a World power (powers are deployed)', () => {
    const s = started();
    const power = card('The Workshop That Never Closes');
    s.players.world.hand.push(power.id);
    s.players.world.resources.supplies = 10;
    expect(s.activeSeat).toBe('world');
    const r = attempt(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: power.id, situationId: s.situations[0]!.id } }, 'world');
    expectRejected(r, 'ILLEGAL_COMMAND', 'Only Plans can be prepared');
  });

  it('legalCommands never offers a power as a PreparePlan option', () => {
    const s = started();
    const power = card('The Workshop That Never Closes');
    s.players.world.hand.push(power.id);
    s.players.world.resources.supplies = 10;
    const prep = legalCommands(makeContext(db), s, 'world').find((d) => d.commandType === 'DayAction:PreparePlan');
    const keys = JSON.stringify(prep?.input ?? {});
    expect(keys.includes(power.id)).toBe(false);
  });
});
