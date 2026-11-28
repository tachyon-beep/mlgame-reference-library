/** The invariant checker must flag each class of corruption (and stay quiet on sound states). */
import { describe, expect, it } from 'vitest';
import type { GameState } from '@rc1/engine';
import { apply, checkInvariants, committed, db, fresh, openRoute, started } from '../src/index.ts';

const rules = (s: GameState, prev?: GameState) => [...new Set(checkInvariants(s, prev, { db }).map((v) => v.rule))];
const mutated = (base: GameState, f: (s: GameState) => void) => { const s = structuredClone(base); f(s); return s; };

function inAttempt(): GameState {
  const s = committed();
  const { route } = openRoute(s);
  return apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: s.night!.party[0]! } }, 'troupe');
}

describe('checkInvariants', () => {
  const day = started();
  const night = inAttempt();

  it('accepts sound states (setup, Day, mid-attempt)', () => {
    expect(rules(fresh())).toEqual([]);
    expect(rules(structuredClone(day))).toEqual([]);
    expect(rules(night)).toEqual([]);
  });

  it('card conservation: a card appearing, vanishing or changing owner', () => {
    expect(rules(mutated(day, (s) => { s.players.troupe.hand.push(s.players.troupe.hand[0]!); }))).toEqual(['card-conservation']);
    expect(rules(mutated(day, (s) => { s.players.world.deck.pop(); }))).toEqual(['card-conservation']);
    expect(rules(mutated(day, (s) => { s.players.world.discard.push(s.players.troupe.deck.pop()!); }))).toEqual(['card-conservation']);
    // Moving a card between zones of its owner conserves it.
    expect(rules(mutated(day, (s) => { s.players.troupe.discard.push(s.players.troupe.deck.pop()!); }))).toEqual([]);
    // A token leaving play is not a card; a non-token crew member going to the discard is conserved.
    expect(rules(mutated(day, (s) => { const c = s.players.troupe.creatures.pop()!; s.players.troupe.discard.push(c.definitionId); }))).toEqual([]);
  });

  it('revealedHand ⊆ hand unless hidden Dusk discards are pending', () => {
    const bad = mutated(day, (s) => { s.players.world.revealedHand = ['not-in-hand']; });
    expect(rules(bad)).toEqual(['revealed-hand']);
    expect(rules(mutated(bad, (s) => { s.pending.dusk = { submitted: { troupe: true, world: true }, revealedAfter: { world: [] } }; s.phase = { kind: 'dusk', stage: 'discard' }; }))).not.toContain('revealed-hand');
  });

  it('resource bounds', () => {
    expect(rules(mutated(day, (s) => { s.players.troupe.resources.supplies = 13; }))).toEqual(['resources']);
    expect(rules(mutated(day, (s) => { s.players.troupe.resources.vis = 4; }))).toEqual(['resources']);
    expect(rules(mutated(day, (s) => { s.players.troupe.resources.intelBySituation.s1 = 3; }))).toEqual(['resources']);
    expect(rules(mutated(day, (s) => { s.players.world.resources.responses = -1; }))).toEqual(['resources']);
    expect(rules(mutated(day, (s) => { s.players.world.resources.dayActions = 3; }))).toEqual(['resources']);
  });

  it('creature bounds', () => {
    expect(rules(mutated(day, (s) => { s.players.troupe.creatures[0]!.effort = 3; }))).toEqual(['creature']);
    expect(rules(mutated(day, (s) => { const p = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!; p.strain = 3; }))).toEqual(['creature']);
    expect(rules(mutated(day, (s) => { const p = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!; p.strain = 3; p.broken = true; }))).toEqual([]);
    expect(rules(mutated(day, (s) => { const p = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!; p.strain = 3; delete p.broken; }))).toEqual(['creature']);
    // The effort bound follows the ref's recorded printed effort when present.
    expect(rules(mutated(day, (s) => { const c = s.players.troupe.creatures[0]!; c.printedEffort = 1; c.effort = 2; }))).toEqual(['creature']);
  });

  it('requirement clauses: at most 3, levels 1..3, one clause per capability', () => {
    expect(rules(mutated(night, (s) => { s.pending.attempt!.requirements = [{ capability: 'lore', level: 4 }]; }))).toEqual(['requirements']);
    expect(rules(mutated(night, (s) => { s.pending.attempt!.requirements = ['lore', 'force', 'magic', 'stealth'].map((capability) => ({ capability, level: 1 })); }))).toEqual(['requirements']);
    expect(rules(mutated(night, (s) => { s.pending.attempt!.requirements = [{ capability: 'lore', level: 1 }, { capability: 'lore', level: 2 }]; }))).toEqual(['requirements']);
  });

  it('unique ids', () => {
    expect(rules(mutated(day, (s) => { const sit = s.situations.find((x) => x.zone.support.length && x.zone.support.length < 4)!; sit.zone.support.push({ ...sit.zone.support[0]! }); }))).toEqual(['unique-ids']);
  });

  it('event log: seq bookkeeping, append-only, no aliasing of live state', () => {
    expect(rules(mutated(day, (s) => { s.log.seq += 1; }))).toEqual(['event-seq']);
    const twice = mutated(day, (s) => { for (let i = 0; i < 2; i++) { s.log.events.push({ type: 'DuskStarted', payload: {}, visibility: 'public', seq: s.log.seq }); s.log.seq += 1; } });
    expect(rules(twice, structuredClone(day))).toEqual(['event-singleton']);
    const prev = structuredClone(day);
    expect(rules(mutated(day, (s) => { s.log.events[0]!.payload = { changed: true }; }), prev)).toEqual(['event-log']);
    expect(rules(mutated(day, (s) => { s.log.events.push({ type: 'X', payload: { hand: s.players.troupe.hand }, visibility: 'public', seq: s.log.seq }); s.log.seq += 1; }))).toEqual(['event-log']);
  });

  it('phase consistency', () => {
    expect(rules(mutated(day, (s) => { s.meta.status = 'ended'; }))).toEqual(['phase']);
    expect(rules(mutated(day, (s) => { s.activeSeat = null; }))).toEqual(['phase']);
  });

  it('rejects overlapping attempt and Night-action Reply windows', () => {
    expect(rules(mutated(night, (s) => {
      s.pending.nightAction = { kind: 'regroup', personId: s.night!.party[0]! };
    }))).toContain('phase');
  });
});
