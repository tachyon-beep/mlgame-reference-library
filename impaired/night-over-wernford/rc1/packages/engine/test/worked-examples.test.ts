import { describe, expect, it } from 'vitest';
import { apply, attempt, card, ctx, db, started } from './vectors/harness.ts';
import type { GameState, PermanentRef } from '../src/index.ts';

/** Scenario state for Manual Example 1 ("The drowned records"), at Dusk of cycle 2. */
function example1(): GameState {
  const s = started();
  const sitDef = db.situations.find((d) => d.name === 'Below the Drowned Scriptorium')!;
  const custodian = card('Custodian Under Water');
  const target: any = {
    id: 's1', definitionId: sitDef.id, position: 3, creationOrder: 1, tier: sitDef.tier, seals: [],
    holdMarker: 'unused', fundingMarker: 'unused', intel: 1,
    zone: { powerSlot: { kind: 'power', id: 'custodian', definitionId: custodian.id, rulesName: custodian.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, assignedTo: 's1', strain: 0, broken: false, used: false, driveFired: false, attached: [] } as PermanentRef, support: [], holding: null },
    attached: [], live: true,
  };
  s.situations = [target];
  s.queue = [];
  s.meta.cycle = 2;
  s.players.troupe.resources.supplies = 5;
  s.players.troupe.hand = ['the-answer-already-sent', 'measure-twice-descend-once', 'take-my-place-at-the-winch'];
  s.players.world.hand = ['the-sanctuary-has-conditions'];
  s.players.world.resources.supplies = 3;
  s.players.world.resources.responses = 3;
  s.players.world.preparedPlans = [{ instanceId: 'p1', cardId: 'the-apparatus-is-seized', mode: 'placed', situationId: 's1', marker: 1, prepaid: true, knownIdentity: true }];
  const tool = (id: string, name: string): PermanentRef => ({ kind: 'tool', id, definitionId: card(name).id, rulesName: name, controller: 'troupe', owner: 'troupe', face: 'up', isToken: false });
  s.equipment = [tool('quiet-kit', 'Quiet Passage Kit'), tool('shoring-frame', 'Shoring Frame and Tackle')];
  for (const c of s.players.troupe.creatures) { c.effort = 2; c.fatigue = null; }
  const ysabel = s.players.troupe.creatures.find((c) => c.rulesName.includes('Ysabel'))!;
  const tomas = s.players.troupe.creatures.find((c) => c.rulesName.includes('Tomas'))!;
  const bran = s.players.troupe.creatures.find((c) => c.rulesName.includes('Bran'))!;
  s.night = { targetSituationId: 's1', party: [ysabel.id, tomas.id, bran.id], carried: ['quiet-kit', 'shoring-frame'], beatsRemaining: 6, stage: 'approach', stageIndex: 0, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
  s.phase = { kind: 'night', beatsLeft: 6, stage: 'approach' };
  s.activeSeat = 'troupe';
  s.pending = {};
  return s;
}

const id = (name: string) => card(name).id;
const creature = (s: GameState, name: string) => s.players.troupe.creatures.find((c) => c.rulesName.includes(name))!;

describe('manual worked examples', () => {
  it('Example 1 (drowned records) plays through five beats as written', () => {
    let s = example1();
    const ysabel = creature(s, 'Ysabel');
    const tomas = creature(s, 'Tomas');
    const bran = creature(s, 'Bran');

    // Beat 1: Approach — Negate, hand Reply cancels it, sources sum, push clears.
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: ysabel.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'preparedPlan', sourceId: 'p1' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: id('The Answer Already Sent') }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', externalId: 'quiet-kit', externalCapability: 'stealth', boost: 'push' }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'StageCleared' && e.payload.stage === 'approach')).toBe(true);
    expect(s.night?.stage).toBe('undertaking');
    expect(s.players.troupe.resources.supplies).toBe(3); // 5 - Answer 2
    expect(creature(s, 'Ysabel').effort).toBe(1);
    expect(creature(s, 'Ysabel').fatigue).toBe('new');
    expect(s.equipment.find((e) => e.id === 'quiet-kit')?.used).toBe(true);

    // Beat 2: Undertaking — overdrive Custodian adds Stealth, Tomas cannot cover it; fail.
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: tomas.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'custodian', payment: 'overdrive' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore' }, 'troupe');
    expect(s.pending.attempt?.step).toBe(7);
    const worldSupplies = s.players.world.resources.supplies;
    expect(worldSupplies).toBe(2);
    expect(s.situations[0]!.zone.powerSlot?.strain).toBe(1);
    s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
    expect(s.night?.stage).toBe('undertaking');
    expect(creature(s, 'Tomas').effort).toBe(1);

    // Beat 3: retry Undertaking — World declines; Tomas spends last effort and pushes.
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: tomas.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', boost: 'push' }, 'troupe');
    expect(s.night?.stage).toBe('securing');

    // Beat 4: Regroup Tomas restores his fatigued limit of 1.
    s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId: tomas.id } }, 'troupe');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(creature(s, 'Tomas').effort).toBe(1);

    // Beat 5: Securing — Bran leads, Shoring Frame covers Force, Tomas covers Lore.
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: bran.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: tomas.id, assistantCapability: 'lore', externalId: 'shoring-frame', externalCapability: 'force' }, 'troupe');
    expect(s.phase.kind).toBe('aftermath');
    expect(s.aftermath?.targetOutcome).toBe('secured');
    expect(s.night?.outcome).toBe('secured');
    expect(s.log.events.some((e) => e.type === 'EndeavourEnded' && e.payload.outcome === 'secured')).toBe(true);
  });
});

/** Manual Example 3's World preparation: seal Approach B, seal Securing A, prepare the Invitation. */
function example3(): { state: GameState; targetId: string } {
  let s = started();
  const def = db.situations.find((d) => d.name === 'The Bailiff Calls the Households')!;
  const target: any = {
    id: 's1', definitionId: def.id, position: 2, creationOrder: 1, tier: def.tier, seals: [],
    holdMarker: 'unused', fundingMarker: 'unused', intel: 0,
    zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true,
  };
  s.situations = [target];
  s.phase = { kind: 'day', actionsLeft: { troupe: 4, world: 4 }, passesInRow: 0 };
  s.activeSeat = 'world';
  s.players.world.resources.supplies = 10;
  s.players.world.hand = [id('The Invitation Is Revoked')];
  s.players.troupe.hand = [id('The Answer Already Sent')];
  for (const c of s.players.troupe.creatures) { c.effort = 2; c.fatigue = null; }
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: 's1', stage: 'approach', route: 'B' } }, 'world');
  s = apply(s, { type: 'Pass' }, 'troupe');
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: 's1', stage: 'securing', route: 'A' } }, 'world');
  s = apply(s, { type: 'Pass' }, 'troupe');
  s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: id('The Invitation Is Revoked'), situationId: 's1' } }, 'world');
  return { state: s, targetId: 's1' };
}

describe('manual Example 3: seals preserve routes across the tight threshold', () => {
  it('seals Approach B and Securing A, then B remains legal at III', () => {
    let s = example3().state;
    const sit = s.situations[0]!;
    expect(sit.seals).toEqual(expect.arrayContaining([
      expect.objectContaining({ stage: 'approach', route: 'B' }),
      expect.objectContaining({ stage: 'securing', route: 'A' }),
    ]));
    expect(s.players.world.preparedPlans).toHaveLength(1);

    // Night: move the Situation to III and attempt Securing.
    sit.position = 3;
    const party = s.players.troupe.creatures.filter((c) => ['ysabel','tomas','bran'].includes(c.definitionId)).map((c) => c.id);
    s.phase = { kind: 'night', beatsLeft: 6, stage: 'securing' };
    s.night = { targetSituationId: 's1', party, carried: [], beatsRemaining: 6, stage: 'securing', stageIndex: 2, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
    s.activeSeat = 'troupe';
    s.pending = {};
    const leader = s.players.troupe.creatures.find((c) => c.rulesName.includes('Ysabel'))!;
    const sealed = attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: leader.id } }, 'troupe');
    expect(sealed.ok).toBe(false);
    if (!sealed.ok) expect(sealed.error.code).toBe('ILLEGAL_COMMAND');
    const preserved = attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: leader.id } }, 'troupe');
    expect(preserved.ok).toBe(true);
  });
});

describe('manual Example 4: a break lifts applied suppression', () => {
  it('restores a suppressed frozen contribution when the suppressing power breaks', () => {
    // Find a position whose Approach route requires both Force and Lore.
    const pick = (() => {
      for (const d of db.situations) for (const p of d.positions) for (const route of ['A','B'] as const) {
        const caps = p.routes.approach[route];
        if (caps.closed) continue;
        const has = (cap: string) => caps.capabilities.some((c: any) => c.capability === cap);
        if (has('force') && has('lore')) return { def: d, route };
      }
      throw new Error('no Force+Lore Approach route in the fixture');
    })();
    let s = started();
    const target: any = {
      id: 's1', definitionId: pick.def.id, position: 1, creationOrder: 1, tier: pick.def.tier, seals: [],
      holdMarker: 'unused', fundingMarker: 'unused', intel: 0,
      zone: { powerSlot: { kind: 'power', id: 'choir', definitionId: id('The Choir of Unsettled Dead'), rulesName: 'The Choir of Unsettled Dead', controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: 's1', strain: 2, broken: false, used: false, driveFired: false, attached: [] }, support: [], holding: null },
      attached: [], live: true,
    };
    s.situations = [target];
    const bran = creature(s, 'Bran');
    const tomas = creature(s, 'Tomas');
    s.players.troupe.creatures.forEach((c) => { c.effort = 2; c.fatigue = null; });
    s.players.world.resources.responses = 3;
    s.players.world.resources.supplies = 10;
    s.phase = { kind: 'night', beatsLeft: 6, stage: 'approach' };
    s.night = { targetSituationId: 's1', party: [bran.id, tomas.id], carried: [], beatsRemaining: 6, stage: 'approach', stageIndex: 0, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
    s.activeSeat = 'troupe';
    s.pending = {};
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: pick.route, leaderId: bran.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'choir', choices: { targetId: bran.id } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: tomas.id, assistantCapability: 'lore' }, 'troupe');
    expect(s.situations[0]!.zone.powerSlot!.broken).toBe(true);
    expect(s.log.events.some((e) => e.type === 'StageCleared' && e.payload.stage === 'approach')).toBe(true);
  });
});

describe('manual Example 4: a cancelled intervention still consumes the Hob', () => {
  it('removes the Ethereal grog at attempt close even though its modifier was cancelled', () => {
    const fair = db.situations.find((d) => d.name === 'The Midsummer Fair')!;
    let s = started();
    const grog: PermanentRef = { kind: 'grog', id: 'hob', definitionId: id('A Supper Set for Nobody'), rulesName: 'Uninvited Guest', controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: 's1', boundTo: 's1', used: false };
    const target: any = {
      id: 's1', definitionId: fair.id, position: 2, creationOrder: 1, tier: fair.tier, seals: [],
      holdMarker: 'unused', fundingMarker: 'unused', intel: 0,
      zone: { powerSlot: null, support: [grog], holding: null }, attached: [], live: true,
    };
    s.situations = [target];
    s.phase = { kind: 'night', beatsLeft: 6, stage: 'approach' };
    s.night = { targetSituationId: 's1', party: [creature(s, 'Tomas').id, creature(s, 'Caterina').id], carried: [], beatsRemaining: 6, stage: 'approach', stageIndex: 0, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
    s.activeSeat = 'troupe';
    s.pending = {};
    s.players.troupe.creatures.forEach((c) => { c.effort = 2; c.fatigue = null; });
    s.players.troupe.hand = [id('The Answer Already Sent')];
    s.players.troupe.resources.supplies = 5;
    s.players.world.resources.responses = 3;
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: creature(s, 'Tomas').id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'worldGrog', sourceId: 'hob', choices: { capability: 'influence' } }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: id('The Answer Already Sent') }, 'troupe');
    expect(s.pending.attempt?.intervention?.cancelled).toBe(true);
    // The cancelled modifier is gone, so the base requirements remain; fail and close the attempt.
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore' }, 'troupe');
    if (s.pending.attempt?.step === 7) s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
    expect(s.situations[0]!.zone.support.some((r) => r.id === 'hob')).toBe(false);
    expect(s.log.events.some((e) => e.type === 'EtherealPieceConsumed')).toBe(true);
    expect(s.log.events.some((e) => e.type === 'EtherealPieceRemoved')).toBe(true);
  });
});
