import { describe, expect, it } from 'vitest';
import { legalCommands, replayHash, type Command, type GameState } from '../src/index.ts';
import { apply, attempt, card, committed, db, started } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { activeSit, carryTool, declare, exactly, placeWorldGrog } from './scenario.ts';

describe('review follow-up: Night action windows cannot overlap', () => {
  for (const pending of ['Reconnoitre', 'Regroup'] as const) {
    it(`rejects every new Night action while ${pending} awaits a Reply, without changing effort or beats`, () => {
      let s = committed();
      placeWorldGrog(s, 'The Common Hall', 'anchor-grog');
      const personId = s.night!.party[0]!;
      s = apply(s, { type: 'NightAction', action: pending === 'Reconnoitre'
        ? { kind: pending, personId, mode: 'intel' } : { kind: pending, personId } }, 'troupe');
      const hash = replayHash(s);
      const commands: Command[] = [
        { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: personId } },
        { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'anchor-grog', leaderId: personId, grogPair: { a: 'lore', b: 'force' } } },
        { type: 'NightAction', action: { kind: 'Reconnoitre', personId, mode: 'intel' } },
        { type: 'NightAction', action: { kind: 'Regroup', personId } },
        { type: 'NightAction', action: { kind: 'Withdraw', personId } },
      ];
      for (const command of commands) {
        expectRejected(attempt(s, command, 'troupe'), 'ILLEGAL_COMMAND', 'Finish the current Night action first.');
        expect(replayHash(s)).toBe(hash);
      }
      const next = apply(s, { type: 'DeclineReply' }, 'troupe');
      expect(next.pending.nightAction).toBeNull();
      expect(next.players.troupe.creatures.find((c) => c.id === personId)!.effort).toBe(pending === 'Reconnoitre' ? 1 : 2);
      expect(next.night!.beatsRemaining).toBe(5);
    });
  }
});

describe('review follow-up: Barred tools applies to Challenges, never anchors', () => {
  const withWrit = (s: GameState) => {
    const def = card('Writ of Personal Attendance');
    activeSit(s).attached.push({ kind: 'attachedPermanent', id: 'writ', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: activeSit(s).id });
  };
  const allocation = (s: GameState) => apply(apply(s, { type: 'DeclineIntervention' }, 'world'), { type: 'DeclineReply' }, 'troupe');

  for (const restriction of ['Writ', 'Court panel'] as const) {
    it(`${restriction} allows a carried tool to contribute to an anchor`, () => {
      const s = allocation(declare({ stage: restriction === 'Writ' ? 'approach' : 'securing', anchorPair: { a: 'lore', b: 'force' }, leader: 'bran' }, (x) => {
        carryTool(x, 'Field Concordance');
        if (restriction === 'Writ') withWrit(x);
        else Object.assign(activeSit(x), { definitionId: 'court-where-borrowed-wonders-fail', position: 3 });
      }));
      const next = apply(s, { type: 'AllocateSources', leaderCapability: 'force', externalId: 'test-tool', externalCapability: 'lore' }, 'troupe');
      expect(activeSit(next).zone.support.some((p) => p.id === 'anchor-grog')).toBe(false);
      expect(next.equipment.find((p) => p.id === 'test-tool')!.used).toBe(true);
    });
  }

  it('Writ still refuses a tool at an Approach Challenge', () => {
    const s = allocation(declare({ stage: 'approach', route: exactly('lore 2') }, (x) => { carryTool(x, 'Field Concordance'); withWrit(x); }));
    expectRejected(attempt(s, { type: 'AllocateSources', externalId: 'test-tool', externalCapability: 'lore' }, 'troupe'), 'ILLEGAL_TARGET', 'Tools and carried grogs are barred');
  });
});

function fullCovenant(planName: string): GameState {
  let s = apply(started(), { type: 'Pass' }, 'world');
  for (const name of ['The Ferrymen', "The Pilgrims' Hostel", 'The Mercenary Hall']) {
    const def = db.cards.find((c) => c.family === 'holding' && c.rulesName === name)!;
    s.covenant.holdings.push({ kind: 'holding', id: `holding-${def.id}`, definitionId: def.id, rulesName: def.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true });
  }
  const id = card(planName).id;
  if (!s.players.troupe.hand.includes(id)) {
    const i = s.players.troupe.deck.indexOf(id);
    expect(i).toBeGreaterThanOrEqual(0);
    s.players.troupe.deck.splice(i, 1);
    s.players.troupe.hand.push(id);
  }
  return s;
}

describe('review follow-up: card-granted holdings can replace a full covenant holding', () => {
  for (const name of ['Invitations to Unlikely Suppers', 'Friends at the Archive']) {
    it(`${name} replaces only the chosen holding and discards the resolving Plan`, () => {
      const s = fullCovenant(name);
      const [keep, drop] = s.covenant.holdings;
      const next = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card(name).id, choices: { mode: 'create', holdingName: 'The Salvage Yard', discardHoldingId: drop!.id } } }, 'troupe');
      expect(next.covenant.holdings).toHaveLength(4);
      expect(next.covenant.holdings.some((h) => h.id === keep!.id)).toBe(true);
      expect(next.covenant.holdings.some((h) => h.id === drop!.id)).toBe(false);
      expect(next.covenant.holdings.map((h) => h.rulesName)).toContain(name === 'Invitations to Unlikely Suppers' ? 'The Salvage Yard' : 'Friends at the Archive');
      expect(next.players.troupe.discard).toContain(card(name).id);
      expect(next.players.troupe.discard).not.toContain(drop!.definitionId); // a holding token ceases; it is not a deck card
      const events = next.log.events.slice(s.log.events.length);
      expect(events.filter((e) => e.type === 'HoldingDiscarded').map((e) => e.payload.holdingId)).toEqual([drop!.id]);
      expect(events.findIndex((e) => e.type === 'HoldingDiscarded')).toBeLessThan(events.findIndex((e) => e.type === 'HoldingGained'));
    });
  }

  it('rejects an invalid replacement without paying or discarding the Plan', () => {
    const s = fullCovenant('Invitations to Unlikely Suppers');
    const before = replayHash(s);
    expectRejected(attempt(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card('Invitations to Unlikely Suppers').id, choices: { holdingName: 'The Salvage Yard', discardHoldingId: 'not-your-holding' } } }, 'troupe'), 'ILLEGAL_COMMAND', 'Choose one of your covenant holdings to discard.');
    expect(replayHash(s)).toBe(before);
  });

  it('does not discard a holding when the Plan enhances instead', () => {
    const s = fullCovenant('The Mercenary Hall');
    const next = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card('The Mercenary Hall').id, choices: { mode: 'enhance', capability: 'force', discardHoldingId: s.covenant.holdings[0]!.id } } }, 'troupe');
    expect(next.covenant.holdings.map((h) => h.id)).toEqual(s.covenant.holdings.map((h) => h.id));
    expect(next.covenant.holdings.find((h) => h.rulesName === 'The Mercenary Hall')!.upgrades).toEqual([{ capability: 'force', level: 3 }]);
  });

  it('allows keeping the current holdings and declining the new holding while paying for the Plan', () => {
    const s = fullCovenant('Invitations to Unlikely Suppers');
    const next = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card('Invitations to Unlikely Suppers').id, choices: { holdingName: 'The Salvage Yard' } } }, 'troupe');
    expect(next.covenant.holdings).toEqual(s.covenant.holdings);
    expect(s.players.troupe.resources.supplies - next.players.troupe.resources.supplies).toBe(3);
    expect(next.players.troupe.discard).toContain(card('Invitations to Unlikely Suppers').id);
    expect(next.log.events.slice(s.log.events.length).map((e) => e.type)).toContain('HoldingGainDeclined');
    expect(next.log.events.slice(s.log.events.length).map((e) => e.type)).not.toContain('HoldingGained');
  });

  it('legalCommands enables a full-covenant gain with a valid replacement example', () => {
    const s = fullCovenant('Invitations to Unlikely Suppers');
    const option = (legalCommands({ data: db }, s, 'troupe').find((d) => d.commandType === 'DayAction:PlayDayPlan')!.input!.options as { key: string; example: Command }[]).find((o) => o.key === card('Invitations to Unlikely Suppers').id);
    expect(option).toBeDefined();
    expect(option!.example).toMatchObject({ action: { choices: { discardHoldingId: expect.any(String) } } });
    expect(attempt(s, option!.example, 'troupe').ok).toBe(true);
  });
});
