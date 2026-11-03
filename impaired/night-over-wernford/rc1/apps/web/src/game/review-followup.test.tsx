import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it } from 'vitest';
import { apply, card, committed, db, started } from '@rc1/testkit';
import { legalCommands, type GameState } from '@rc1/engine';
import { carriedMatchingSources, carriedSourceCapabilities, stunTargets, type CardData } from './model.ts';
import { makeGate } from './gate.ts';
import { HandCardActions } from './panels/DayPanel.tsx';

const data: CardData = { cards: db.cards, situations: db.situations, byId: Object.fromEntries([...db.cards, ...db.situations].map((d) => [d.id, d])) };

function upgradedGuard() {
  const s = committed(['tomas', 'bran']);
  s.covenant.holdings[0]!.upgrades = [{ capability: 'stealth', level: 1 }];
  const guard = { kind: 'grog' as const, id: 'guard', definitionId: 'greybanks-gatehouse-holding', rulesName: 'Guard', controller: 'troupe' as const, owner: 'troupe' as const, face: 'up' as const, isToken: true, capabilities: [{ capability: 'force', level: 1 }] };
  s.covenant.grogs.push(guard);
  s.night!.carried.push(guard.id);
  s.pending.attempt = { id: 'test-attempt', kind: 'challenge', situationId: s.night!.targetSituationId, stage: 'approach', routeId: 'A', leaderId: s.night!.party[0]!, step: 2, requirements: [{ capability: 'stealth', level: 1 }] };
  return { s, guard };
}

describe('review follow-up: upgraded grogs in client target lists', () => {
  it('offers an upgraded carried Guard as a suppression or Stun target matching Stealth', () => {
    const { s } = upgradedGuard();
    expect(carriedMatchingSources(data, s).map((p) => p.id)).toEqual(['guard']);
    expect(stunTargets(data, s).map((p) => p.id)).toEqual(['guard']);
  });

  it('offers capabilities from active matching holdings without changing the grog printed profile', () => {
    const { s, guard } = upgradedGuard();
    expect(carriedSourceCapabilities(data, guard, s)).toEqual(['force', 'stealth']);
    expect(guard.capabilities).toEqual([{ capability: 'force', level: 1 }]);
    s.covenant.holdings = [];
    expect(carriedSourceCapabilities(data, guard, s)).toEqual(['force']);
  });

  it('ignores reserve and other-controller holding upgrades', () => {
    const { s, guard } = upgradedGuard();
    s.reserve.push(s.covenant.holdings.pop()!);
    expect(carriedSourceCapabilities(data, guard, s)).toEqual(['force']);
    const foreign = structuredClone(s.reserve[0]!);
    foreign.controller = 'world';
    s.situations[0]!.zone.holding = foreign;
    expect(carriedSourceCapabilities(data, guard, s)).toEqual(['force']);
  });
});

function composerState(name: string): GameState {
  const s = apply(started(), { type: 'Pass' }, 'world');
  for (const holding of ['The Ferrymen', "The Pilgrims' Hostel", 'The Mercenary Hall']) {
    const def = db.cards.find((c) => c.family === 'holding' && c.rulesName === holding)!;
    s.covenant.holdings.push({ kind: 'holding', id: `h-${def.id}`, definitionId: def.id, rulesName: def.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true });
  }
  s.players.troupe.hand = [card(name).id];
  return s;
}

function renderComposer(s: GameState, name: string) {
  const legal = legalCommands({ data: db }, s, 'troupe').map((d) => ({ ...d, actor: d.actor ?? undefined }));
  return renderToStaticMarkup(createElement(HandCardActions, { state: s, seat: 'troupe', data, legal, gate: makeGate(s, 'troupe', legal), send: () => {}, cardId: card(name).id, index: 0, defaultSituationId: s.situations[0]!.id }));
}

describe('review follow-up: full-covenant card composer', () => {
  for (const name of ['Invitations to Unlikely Suppers', 'Friends at the Archive']) {
    it(`${name} offers a holding replacement when gaining at a full covenant`, () => {
      const s = composerState(name);
      const html = renderComposer(s, name);
      expect(html).toContain(`aria-label="${name} replace holding"`);
      for (const h of s.covenant.holdings) expect(html).toContain(`value="${h.id}"`);
      expect(html).toContain('holding to replace');
    });
  }

  it('does not request a replacement for automatic Enhance or a covenant with room', () => {
    expect(renderComposer(composerState('The Mercenary Hall'), 'The Mercenary Hall')).not.toContain('replace holding');
    const s = composerState('Invitations to Unlikely Suppers');
    s.covenant.holdings.pop();
    expect(renderComposer(s, 'Invitations to Unlikely Suppers')).not.toContain('replace holding');
  });

  it('lets a player keep all four holdings when the Plan would otherwise create a new one', () => {
    const html = renderComposer(composerState('Friends at the Archive'), 'Friends at the Archive');
    expect(html).toContain('keep current holdings');
    expect(html).not.toContain('<button disabled=');
  });
});
