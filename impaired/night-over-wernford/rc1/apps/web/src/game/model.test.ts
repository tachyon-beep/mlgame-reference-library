import { describe, expect, it } from 'vitest';
import { describeEvent } from './describe.ts';
import { fallbackGate, legalExample, makeGate } from './gate.ts';
import {
  allocationExternals, attachmentHosts, enhanceTargets, routeCapabilities, stunTargets,
  attemptReplyOptions, dayPlanNeeds, dispersableTargets, intelItemsAt, myPreparedPlans, resolveSituationId,
  worldRewardProblem, type CardData, carriedMatchingSources, situationKeywords,
  nightCommittedPeople, nightLeaders, reconnoitrePeople,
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

  it('D4: legal descriptors are authoritative and carry their reason', () => {
    const s = baseState();
    const legal = [
      { commandType: 'DayAction:Disperse', enabled: false, reason: 'Disperse costs 3 Supplies.' },
      { commandType: 'Pass', enabled: true },
      { commandType: 'DayAction:DeployCard', enabled: true, input: { example: { type: 'DayAction', action: { kind: 'DeployCard', cardId: 'a' } }, options: [{ key: 'a', example: { type: 'DayAction', action: { kind: 'DeployCard', cardId: 'a' } } }] } },
    ];
    const gate = makeGate(s, 'troupe', legal);
    expect(gate('DayAction:Disperse')).toEqual({ enabled: false, reason: 'Disperse costs 3 Supplies.' });
    expect(gate('Pass').enabled).toBe(true);
    // A command the engine did not list is disabled, even if the seat rules would allow it.
    expect(gate('DayAction:GainSupplies')).toEqual({ enabled: false, reason: 'Not available right now.' });
    // Grouped descriptors gate individual cards by option key.
    expect(gate('DayAction:DeployCard', 'a').enabled).toBe(true);
    expect(gate('DayAction:DeployCard', 'b')).toMatchObject({ enabled: false });
    expect(legalExample(legal, 'DayAction:DeployCard', 'a').action.cardId).toBe('a');
    expect(makeGate(s, 'troupe', legal, false)('Pass').enabled).toBe(false);
    expect(makeGate(s, 'observer', legal)('Pass').enabled).toBe(false);
  });

  it('D4: seat rules apply only when no descriptors arrived', () => {
    const s = baseState();
    expect(makeGate(s, 'troupe', undefined)('DayAction:GainSupplies').enabled).toBe(true);
    expect(makeGate(s, 'troupe', [])('DayAction:GainSupplies').enabled).toBe(true);
    expect(makeGate(s, 'world', undefined)('Pass')).toMatchObject({ enabled: false, reason: 'Not your turn.' });
  });

  it('face-down PowerDeployed names no card unless the owner\'s projection has it', () => {
    const s = baseState();
    expect(describeEvent({ type: 'PowerDeployed', payload: { situationId: 's1', powerId: 'pw-9', face: 'down' } }, { data, state: s }))
      .toBe('Power Deployed — A face-down power was deployed at The Levy.');
    s.situations[0].zone.powerSlot = { id: 'pw-9', kind: 'power', face: 'down', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world' };
    expect(describeEvent({ type: 'PowerDeployed', payload: { situationId: 's1', powerId: 'pw-9', face: 'down' } }, { data, state: s }))
      .toBe('Power Deployed — A face-down power (Bound Savant) was deployed at The Levy.');
    expect(describeEvent({ type: 'PowerDeployed', payload: { situationId: 's1', powerId: 'pw-9', face: 'up', definitionId: 'bound-savant' } }, { data, state: s }))
      .toBe('Power Deployed — Bound Savant deployed at The Levy.');
  });

  it('Enhance targets list both controllers\' holdings, labelled by controller', () => {
    const s = baseState();
    s.covenant.holdings = [{ id: 'h-t', rulesName: 'Mill', controller: 'troupe' }];
    s.situations[1].zone.holding = { id: 'h-w', rulesName: 'Mill', controller: 'world' };
    s.situations[0].zone.holding = { id: 'h-x', rulesName: 'Tavern', controller: 'world' };
    const any = { behaviour: { primitives: [{ type: 'enhanceHolding', holdingName: 'anyHolding' }] } };
    expect(enhanceTargets(data, s, any, 'troupe').map((h) => h.name)).toEqual(['Mill (yours, covenant)', 'Tavern (World, The Levy)', 'Mill (World, Open Tables)']);
    const mill = { behaviour: { primitives: [{ type: 'enhanceHolding', holdingName: 'Mill' }] } };
    expect(enhanceTargets(data, s, mill, 'world').map((h) => h.id)).toEqual(['h-t', 'h-w']);
    expect(enhanceTargets(data, s, mill, 'world')[0]!.name).toBe('Mill (Troupe, covenant)');
  });

  it('Enhance targets drop holdings no printed option can apply to (Training: raise Force or Lore from 1–2)', () => {
    const d: CardData = { ...data, byId: { ...data.byId,
      'h-guard': { id: 'h-guard', grogProfile: { options: [{ capability: 'force', level: 1 }] } },
      'h-ghost': { id: 'h-ghost', grogProfile: { options: [{ capability: 'magic', level: 3 }] } },
    } };
    const s = baseState();
    s.covenant.holdings = [
      { id: 'a', definitionId: 'h-guard', rulesName: 'Gatehouse', controller: 'troupe' },
      { id: 'b', definitionId: 'h-ghost', rulesName: 'Supper', controller: 'troupe' },
      { id: 'c', definitionId: 'h-guard', rulesName: 'Gatehouse', controller: 'troupe', upgrades: [{ capability: 'force', level: 3 }] },
    ];
    const training = { behaviour: { primitives: [{ type: 'enhanceHolding', target: 'anyHolding', options: [{ op: 'raise', capability: 'choiceForceOrLore', from: [1, 2], by: 1, max: 3 }] }] } };
    expect(enhanceTargets(d, s, training, 'troupe').map((h) => h.id)).toEqual(['a']);
    // An addAlternative option accepts a holding whose profile lacks the capability.
    const addMagic = { behaviour: { primitives: [{ type: 'enhanceHolding', holdingName: 'anyHolding', options: [{ op: 'addAlternative', capability: 'magic', level: 1 }] }] } };
    expect(enhanceTargets(d, s, addMagic, 'troupe').map((h) => h.id)).toEqual(['a', 'c']);
  });

  it('Standing Arrangements hosts are Failing Market Situations while one is live', () => {
    const d: CardData = { ...data, byId: { ...data.byId, 'sit-b': { id: 'sit-b', name: 'Open Tables', district: { factionId: 'failing-market' } } } };
    const s = baseState();
    const card = { id: 'standing-arrangements', rulesName: 'Standing Arrangements', host: 'any live Situation' };
    expect(attachmentHosts(d, s, card).map((h) => h.id)).toEqual(['s2']);
    s.situations[1].live = false;
    expect(attachmentHosts(d, s, card).map((h) => h.id)).toEqual(['s1']);
    expect(attachmentHosts(d, baseState(), { host: 'any live Situation', rulesName: 'Writ' }).map((h) => h.id)).toEqual(['s1', 's2']);
  });
});

describe('Night allocation and Stun pickers', () => {
  const d: CardData = {
    cards: [], situations: [],
    byId: {
      hob: { id: 'hob', anchor: [{ capability: 'lore', level: 1 }, { capability: 'magic', level: 1 }] },
      sneak: { id: 'sneak', rulesName: 'Sneak', capabilities: [{ capability: 'stealth', level: 2 }] },
      brute: { id: 'brute', rulesName: 'Brute', capabilities: [{ capability: 'force', level: 2 }] },
      kit: { id: 'kit', rulesName: 'Quiet Passage Kit', behaviour: { primitives: [{ type: 'toolProfile', contribution: [{ capability: 'stealth', level: 2 }] }] } },
      reply: { id: 'reply', rulesName: 'Hold the Result' },
    },
  };
  function nightState(): any {
    return {
      situations: [{ id: 's1', live: true, zone: { powerSlot: null, support: [{ id: 'g-hob', kind: 'grog', definitionId: 'hob', face: 'up' }], holding: null } }],
      night: { party: ['c1', 'c2', 'c3'], carried: ['t1', 'g1'] },
      equipment: [{ id: 't1', kind: 'tool', definitionId: 'kit', used: false }, { id: 't2', kind: 'tool', definitionId: 'kit', used: false }],
      covenant: { grogs: [{ id: 'g1', kind: 'grog', rulesName: 'Lookout', capabilities: [{ capability: 'stealth', level: 1 }], used: false }] },
      players: { troupe: { creatures: [
        { id: 'c1', rulesName: 'Leader', definitionId: 'sneak', effort: 2 },
        { id: 'c2', rulesName: 'Sneak', definitionId: 'sneak', effort: 1 },
        { id: 'c3', rulesName: 'Brute', definitionId: 'brute', effort: 1 },
      ] } },
      pending: { attempt: { step: 2, leaderId: 'c1', requirements: [{ capability: 'stealth', level: 2 }] } },
    };
  }
  it('Stun offers matching non-leaders and unused carried tools or Troupe grogs', () => {
    const s = nightState();
    expect(stunTargets(d, s).map((t) => t.id)).toEqual(['c2', 't1', 'g1']);
    s.covenant.grogs[0].stunned = true; s.equipment[0].used = true;
    expect(stunTargets(d, s).map((t) => t.id)).toEqual(['c2']);
  });
  it('anchor clauses come from the declared pair or the target\'s printed anchor', () => {
    const s = nightState();
    s.pending.attempt = { kind: 'anchor', anchorTargetId: 'g-hob', requirements: [] };
    expect(routeCapabilities(d, s)).toEqual(['lore', 'magic']);
    s.pending.attempt.anchorPair = { a: 'force', b: 'influence' };
    expect(routeCapabilities(d, s)).toEqual(['force', 'influence']);
  });
  it('external sources never list uncarried equipment; the engine list wins when present', () => {
    const s = nightState();
    expect(allocationExternals(d, s).map((x) => x.id)).toEqual(['t1', 'g1']);
    s.night.carried = [];
    expect(allocationExternals(d, s)).toEqual([]);
    s.pending.attempt.reply = { planId: 'reply', mode: 'contribute', capabilities: [] };
    expect(allocationExternals(d, s, { externals: ['reply'] })).toEqual([{ id: 'reply', name: 'Reply Plan: Hold the Result', reply: true }]);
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

describe('Night person pickers (manual ch. 4)', () => {
  function nightState(): any {
    const s = baseState();
    s.phase = { kind: 'night', beatsLeft: 6, stage: 'approach' };
    s.night = { targetSituationId: 's1', party: ['c-lead', 'c-tired', 'c-stun'], carried: [], beatsRemaining: 6, stage: 'approach' };
    s.players.troupe.creatures = [
      { id: 'c-home', rulesName: 'Martin', effort: 2 },
      { id: 'c-lead', rulesName: 'Caterina', effort: 1 },
      { id: 'c-tired', rulesName: 'Tomas', effort: 0 },
      { id: 'c-stun', rulesName: 'Ysabel', effort: 2, stunned: true },
      { id: 'c-home-spent', rulesName: 'Guido', effort: 0 },
      { id: 'c-home-stun', rulesName: 'Agnes', effort: 1, stunned: true },
    ];
    return s;
  }
  it('Reconnoitre offers committed and home crew with available effort, never Stunned, labelled party/home', () => {
    const people = reconnoitrePeople(nightState());
    expect(people.map((p) => [p.id, p.where])).toEqual([['c-lead', 'party'], ['c-home', 'home']]);
    expect(people.find((p) => p.id === 'c-home')!.name).toMatch(/Martin \(home/);
    expect(people.find((p) => p.id === 'c-lead')!.name).toMatch(/Caterina \(party/);
  });
  it('Regroup / Withdraw offer every committed person (a Stunned or spent person may still be named)', () => {
    expect(nightCommittedPeople(nightState()).map((p) => p.id)).toEqual(['c-lead', 'c-tired', 'c-stun']);
  });
  it('Challenge / anchor leaders are committed, not Stunned, with available effort; home crew never lead', () => {
    expect(nightLeaders(nightState()).map((p) => p.id)).toEqual(['c-lead']);
  });
  it('outside Night there is no party, so only home crew could Reconnoitre and no one leads', () => {
    const s = nightState(); delete s.night;
    expect(nightLeaders(s)).toEqual([]);
    expect(reconnoitrePeople(s).every((p) => p.where === 'home')).toBe(true);
  });
});
