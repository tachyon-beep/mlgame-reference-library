import { describe, expect, it } from 'vitest';
import { describeEvent } from './describe.ts';
import { fallbackGate, makeGate } from './gate.ts';
import {
  attemptReplyOptions, dayPlanNeeds, dispersableTargets, intelItemsAt, myPreparedPlans, resolveSituationId,
  worldRewardProblem, type CardData, carriedMatchingSources, situationKeywords,
} from './model.ts';

const data: CardData = {
  cards: [], situations: [],
  byId: {
    'sit-a': { id: 'sit-a', name: 'The Levy' },
    'sit-b': { id: 'sit-b', name: 'Open Tables' },
    'reply-card': { id: 'reply-card', rulesName: 'Hold the Result', window: { kind: 'reply' }, cost: 1 },
    'interv-card': { id: 'interv-card', rulesName: 'Measure Twice', window: { kind: 'intervention' } },
    'bound-savant': { id: 'bound-savant', rulesName: 'Bound Savant', family: 'specialist' },
  },
};

function piece(id: string, extra: Record<string, unknown> = {}) {
  return { id, kind: 'specialist', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world', face: 'up', ...extra };
}

function baseState(): any {
  return {
    meta: { status: 'playing', cycle: 1 },
    phase: { kind: 'day', actionsLeft: { troupe: 4, world: 4 } },
    activeSeat: 'troupe',
    situations: [
      { id: 's1', definitionId: 'sit-a', position: 1, live: true, seals: [], attached: [], zone: { powerSlot: null, support: [], holding: null } },
      { id: 's2', definitionId: 'sit-b', position: 2, live: true, seals: [], attached: [], zone: { powerSlot: null, support: [piece('spec-1'), piece('spec-2', { face: 'down', definitionId: 'hidden', rulesName: 'Hidden' })], holding: null } },
    ],
    reserve: [], equipment: [], covenant: { holdings: [], grogs: [] },
    players: {
      troupe: { hand: ['reply-card'], creatures: [], resources: { supplies: 8, intelBySituation: { s2: 1 } }, preparedPlans: [{ instanceId: 'plan-t1', cardId: 'reply-card', mode: 'placed', situationId: 's1', marker: 1, knownIdentity: false }] },
      world: { hand: [], creatures: [], resources: { supplies: 8, responses: 1 }, dailySteerUsed: false, preparedPlans: [{ instanceId: 'plan-w1', cardId: 'hidden', mode: 'placed', situationId: 's2', marker: 1, knownIdentity: false }] },
    },
    pending: {},
  };
}

describe('client view-model', () => {
  it('D1: Disperse targets come from every live Situation, not the Night target', () => {
    const groups = dispersableTargets(data, baseState());
    expect(groups.map((g) => g.situationId)).toEqual(['s2']);
    expect(groups[0]!.items.map((i) => i.id)).toEqual(['spec-1', 'spec-2']);
    expect(groups[0]!.items[1]!.name).toBe('a face-down piece');
  });

  it('D2: Reclaim lists the viewing seat\'s own prepared Plans', () => {
    const s = baseState();
    expect(myPreparedPlans(s, 'world').map((p) => p.instanceId)).toEqual(['plan-w1']);
    expect(myPreparedPlans(s, 'troupe').map((p) => p.instanceId)).toEqual(['plan-t1']);
    expect(myPreparedPlans(s, 'observer')).toEqual([]);
  });

  it('D3: Intel Situation and its item list resolve to the same Situation', () => {
    const s = baseState();
    const sit = resolveSituationId(s, '', 's2');
    expect(sit).toBe('s2');
    expect(intelItemsAt(data, s, sit).map((i) => i.id)).toEqual(['spec-2', 'plan-w1']);
    expect(resolveSituationId(s, 'departed', undefined)).toBe('s1');
  });

  it('D5: step 3 Reply options only offer prepared Plans at the active Situation', () => {
    const s = baseState();
    s.phase = { kind: 'night' };
    s.pending.attempt = { situationId: 's2', step: 3 };
    expect(attemptReplyOptions(data, s).map((o) => o.value)).toEqual(['reply-card']);
    s.pending.attempt.situationId = 's1';
    expect(attemptReplyOptions(data, s).map((o) => o.value)).toEqual(['plan-t1', 'reply-card']);
  });

  it('D5: Day-only Plan composer derives required choices from primitives', () => {
    expect(dayPlanNeeds({ behaviour: { primitives: [{ type: 'createHolding', choice: ['A', 'B'], destination: 'liveZoneEmptyHoldingSlot' }] } })).toMatchObject({ holdingNames: ['A', 'B'], holdingZone: true });
    expect(dayPlanNeeds({ behaviour: { primitives: [{ type: 'enhanceHolding', options: [{ capability: 'choiceForceOrLore' }] }] } })).toMatchObject({ enhanceHolding: true, enhanceCapabilities: ['force', 'lore'] });
    expect(dayPlanNeeds({ behaviour: { primitives: [{ type: 'reveal', count: 2 }] } }).revealCount).toBe(2);
  });

  it('D5: World reward placement must fill free zones before the reserve', () => {
    const s = baseState();
    expect(worldRewardProblem(s, ['r1'], [null])).toMatch(/free live zone/);
    expect(worldRewardProblem(s, ['r1', 'r2'], ['s1', 's1'])).toMatch(/share/);
    expect(worldRewardProblem(s, ['r1', 'r2'], ['s1', 's2'])).toBeNull();
    expect(worldRewardProblem(s, ['r1', 'r2', 'r3'], ['s1', 's2', null])).toBeNull();
  });

  it('D4: controls are gated by seat, phase and active seat', () => {
    const s = baseState();
    expect(fallbackGate(s, 'world', 'Pass')).toMatchObject({ enabled: false, reason: 'Not your turn.' });
    expect(fallbackGate(s, 'troupe', 'DayAction:Disperse').enabled).toBe(true);
    s.activeSeat = 'world';
    expect(fallbackGate(s, 'world', 'DayAction:Disperse')).toMatchObject({ enabled: false, reason: 'A Troupe action.' });
    expect(fallbackGate(s, 'world', 'DayAction:HireGrog').enabled).toBe(true);
    s.phase = { kind: 'setup' }; s.pending.setup = { placementsLeft: 3 };
    expect(fallbackGate(s, 'troupe', 'FinishOpeningPlacement').enabled).toBe(false);
    expect(fallbackGate(s, 'world', 'PlaceOpeningSpecialist').enabled).toBe(true);
    s.phase = { kind: 'night' }; s.pending.attempt = { step: '2b' };
    expect(fallbackGate(s, 'world', 'ResolveForcedChoice').enabled).toBe(false);
    expect(fallbackGate(s, 'troupe', 'ResolveForcedChoice').enabled).toBe(true);
    s.pending.attempt = { step: 5 };
    expect(fallbackGate(s, 'world', 'AllocateSources').enabled).toBe(false);
    s.phase = { kind: 'aftermath' }; s.pending.attempt = null; s.aftermath = { step: 1 };
    expect(fallbackGate(s, 'troupe', 'AftermathChoice:endStep1').enabled).toBe(false);
    expect(fallbackGate(s, 'world', 'AftermathChoice:endStep1').enabled).toBe(true);
    s.phase = { kind: 'dawn', stage: 'refill' };
    expect(fallbackGate(s, 'troupe', 'ChooseDawnRefill').enabled).toBe(false);
  });

  it('D4: legal descriptors narrow the fallback and carry their reason', () => {
    const s = baseState();
    const gate = makeGate(s, 'troupe', [{ commandType: 'DayAction:Disperse', enabled: false, reason: 'Disperse costs 3 Supplies.' }]);
    expect(gate('DayAction:Disperse')).toEqual({ enabled: false, reason: 'Disperse costs 3 Supplies.' });
    expect(gate('Pass').enabled).toBe(true);
    expect(makeGate(s, 'troupe', [], false)('Pass').enabled).toBe(false);
  });

  it('D7: event log resolves ids to printed names and never shows raw ids', () => {
    const s = baseState();
    const line = describeEvent({ type: 'PlanPrepared', payload: { seat: 'troupe', situationId: 's2', marker: 1 } }, { data, state: s });
    expect(line).toBe('Plan Prepared — Troupe prepared Plan #1 at Open Tables.');
    const dispersed = describeEvent({ type: 'PieceDispersed', payload: { targetId: 'spec-1', definitionId: 'bound-savant' } }, { data, state: s });
    expect(dispersed).toBe('Piece Dispersed — Bound Savant dispersed.');
    const unknown = describeEvent({ type: 'SomethingNew', payload: { situationId: 's1', pieceId: 'spec-1', amount: 2 } }, { data, state: s });
    expect(unknown).toBe('Something New — amount 2');
    expect(describeEvent({ type: 'RefillChosen', payload: { queueCardId: 'sit-a', situationId: 's-new-1' } }, { data, state: s })).not.toMatch(/s-new|sit-a/);
  });
});

describe('Night intervention pickers (C2 review)', () => {
  const d: CardData = {
    cards: [], situations: [],
    byId: {
      tower: { id: 'tower', positions: [{}, { panelEffect: { grantsKeyword: 'Arcane' } }, { panelEffect: { grantsKeyword: 'Arcane' } }, { panelEffect: { removesKeyword: 'Arcane' } }] },
      kit: { id: 'kit', rulesName: 'Quiet Passage Kit', behaviour: { primitives: [{ type: 'toolProfile', contribution: [{ capability: 'stealth', level: 2 }] }] } },
      letters: { id: 'letters', rulesName: 'Letters of Safe Conduct', behaviour: { primitives: [{ type: 'toolProfile', contribution: [{ capability: 'influence', level: 2 }] }] } },
    },
  };
  it('reads the cumulative Arcane keyword from the current panel', () => {
    expect(situationKeywords(d, { definitionId: 'tower', position: 1 }).has('Arcane')).toBe(false);
    expect(situationKeywords(d, { definitionId: 'tower', position: 2 }).has('Arcane')).toBe(true);
    expect(situationKeywords(d, { definitionId: 'tower', position: 4 }).has('Arcane')).toBe(false);
  });
  it('offers only carried, unused tools matching the route as suppression targets', () => {
    const state: any = {
      night: { carried: ['t1', 't2', 't3'] },
      equipment: [
        { id: 't1', kind: 'tool', definitionId: 'kit', used: false },
        { id: 't2', kind: 'tool', definitionId: 'letters', used: false },
        { id: 't3', kind: 'tool', definitionId: 'kit', used: true },
        { id: 't4', kind: 'tool', definitionId: 'kit', used: false },
      ],
      covenant: { grogs: [] },
      pending: { attempt: { requirements: [{ capability: 'stealth', level: 2 }] } },
      situations: [],
    };
    expect(carriedMatchingSources(d, state).map((x) => x.id)).toEqual(['t1']);
  });
});
