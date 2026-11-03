/**
 * Batch C3 rules fixes, each played through `reduce`.
 */
import { describe, expect, it } from 'vitest';
import { apply, attempt, card, ctx, db, resolveDawn, started } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { activeSit, carryTool, declare, exactly, nightAt, partyId, placeWorldGrog } from './scenario.ts';
import { legalCommands, project, type GameState, type SituationState } from '../src/index.ts';

const caps = (...names: string[]) => (reqs: { capability: string; level: number }[]) => names.every((n) => reqs.some((c) => c.capability === n && c.level < 3));

describe('C3-1 concession never concedes a clause a clause-answer Reply satisfied', () => {
  function atStep7(): GameState {
    let s = declare({ route: exactly('lockwork 3, stealth 1') }, (x) => { x.players.troupe.hand.push('the-last-contingency'); });
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: 'the-last-contingency' }, 'troupe');
    // Tomas leads and contributes nothing (no Lore clause): Lockwork 3 is unmet; The Last Contingency answers Stealth.
    expectRejected(attempt(s, { type: 'AllocateSources' }, 'troupe'), 'ILLEGAL_COMMAND', "Choose a capability clause in the current requirements for the Reply");
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', clauseAnswerCapability: 'stealth' }, 'troupe'), 'ILLEGAL_TARGET', 'The leader must contribute a capability matching a current requirement, or nothing.');
    s = apply(s, { type: 'AllocateSources', clauseAnswerCapability: 'stealth' }, 'troupe');
    expect(s.pending.attempt?.step).toBe(7);
    return s;
  }
  it('concedes only the unmet, unsatisfied clause (1 World point, not 2)', () => {
    const s = apply(atStep7(), { type: 'ConcedeOrFail', choice: 'concede' }, 'troupe');
    expect(s.players.world.recordedPoints.filter((p) => p.source === 'concession').map((p) => p.note)).toEqual(['lockwork']);
    const conceded = s.log.events.find((e) => e.type === 'ClausesConceded')!;
    expect((conceded.payload.unmet as { capability: string }[]).map((c) => c.capability)).toEqual(['lockwork']);
    expect(s.night!.salvaging).toBe(true);
  });
});

describe('C3-2 one shared Dawn arrival step: the first arrival in creation order summons a Unique power', () => {
  /** Two Situations whose IV arrival names The Exacting Bailiff, both at III. */
  function twoBailiffs(bailiffInReserve: boolean): GameState {
    let s = started();
    const mk = (defId: string, id: string, creationOrder: number): SituationState => {
      const def = db.getSituation(defId);
      return { id, definitionId: def.id, position: 3, creationOrder, tier: def.tier, seals: [], holdMarker: 'paid', intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true };
    };
    // Listed in creation order: a per-Situation duplicate check lets the later arrival re-summon the
    // power and win; the shared step keeps it with the first.
    s.situations = [mk('whispers-before-the-assize', 's-whispers', 1), mk('court-where-borrowed-wonders-fail', 's-court', 2)];
    s.queue = [];
    if (bailiffInReserve) {
      const bailiff = card('The Exacting Bailiff');
      s.reserve.push({ kind: 'power', id: 'bailiff', definitionId: bailiff.id, rulesName: bailiff.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, strain: 0, broken: false, used: false, driveFired: false, attached: [] });
    }
    while (s.phase.kind === 'day') s = apply(s, { type: 'Pass' });
    s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
    return resolveDawn(s);
  }
  for (const reserve of [false, true]) {
    it(reserve ? 'summons the reserved power to the earliest-created arrival only' : 'creates one token at the earliest-created arrival; the later arrival does nothing', () => {
      const s = twoBailiffs(reserve);
      const whispers = s.situations.find((x) => x.id === 's-whispers')!;
      const court = s.situations.find((x) => x.id === 's-court')!;
      expect(whispers.position).toBe(4);
      expect(court.position).toBe(4);
      expect(whispers.zone.powerSlot?.rulesName).toBe('The Exacting Bailiff');
      expect(court.zone.powerSlot).toBeNull();
      if (reserve) expect(whispers.zone.powerSlot?.id).toBe('bailiff');
      expect(s.log.events.some((e) => e.type === 'ArrivalSuppressed' && e.payload.situationId === 's-court' && e.payload.reason === 'duplicatePower')).toBe(true);
    });
  }
});

describe('C3-3 Complicate on an anchor attempt, with an explicit clause', () => {
  it('raises a declared grog-anchor clause and needs the clause named', () => {
    const s = declare({ anchorPair: { a: 'lore', b: 'influence' } });
    expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate' }, 'world'), 'ILLEGAL_TARGET', "Name the existing requirement Complicate raises");
    expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'force' } }, 'world'), 'ILLEGAL_TARGET', "Complicate can only raise an existing requirement");
    let next = apply(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'lore' } }, 'world');
    next = apply(next, { type: 'DeclineReply' }, 'troupe');
    expect(next.pending.attempt!.requirements).toEqual([{ capability: 'lore', level: 2 }, { capability: 'influence', level: 1 }]);
  });
});

describe('C3-4 Reconnoitre can reveal a face-down prepared Plan', () => {
  it('Day Reconnoitre reveals a World Plan by its public handle', () => {
    let s = started();
    s.activeSeat = 'troupe';
    const sit = s.situations[0]!;
    s.players.world.preparedPlans.push({ instanceId: 'wp1', cardId: 'the-invitation-is-revoked', mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: false });
    expect(project(s, 'troupe').players.world.preparedPlans[0].cardId).toBe('hidden');
    const martin = s.players.troupe.creatures.find((c) => c.definitionId === 'martin')!;
    // Any other face-down creature there would be the default; name the Plan explicitly.
    s = apply(s, { type: 'DayAction', action: { kind: 'Reconnoitre', creatureId: martin.id, situationId: sit.id, mode: 'reveal', itemId: 'wp1' } }, 'troupe');
    expect(s.players.world.preparedPlans[0]!.knownIdentity).toBe(true);
    expect(project(s, 'troupe').players.world.preparedPlans[0].cardId).toBe('the-invitation-is-revoked');
    expect(s.players.troupe.creatures.find((c) => c.id === martin.id)!.effort).toBe(1);
    expect(s.log.events.some((e) => e.type === 'ItemRevealed' && e.payload.planId === 'wp1')).toBe(true);
  });
  it('Night Reconnoitre reveals a face-down Plan at the active Situation', () => {
    let { s } = nightAt();
    const sit = activeSit(s);
    s.players.world.preparedPlans.push({ instanceId: 'wp1', cardId: 'the-apparatus-is-seized', mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: false });
    s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: partyId(s, 'tomas'), mode: 'reveal', itemId: 'wp1' } }, 'troupe');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.players.world.preparedPlans[0]!.knownIdentity).toBe(true);
    expect(s.night!.beatsRemaining).toBe(5);
  });
  it('rejects a guessed card id for a hidden World Plan', () => {
    const { s } = nightAt();
    s.players.world.preparedPlans.push({ instanceId: 'wp1', cardId: 'the-apparatus-is-seized', mode: 'placed', situationId: activeSit(s).id, marker: 1, prepaid: true, knownIdentity: false });
    expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: partyId(s, 'tomas'), mode: 'reveal', itemId: 'the-apparatus-is-seized' } }, 'troupe'), 'ILLEGAL_TARGET', "No face-down item to reveal");
  });
});

describe('C3-5 a power Deployed from hand may enter face down', () => {
  it('keeps the card hidden from the Troupe until it activates', () => {
    let s = started();
    const power = card('The Watching Bell');
    s.players.world.hand.push(power.id);
    const sit = s.situations.find((x) => !x.zone.powerSlot)!;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: power.id, situationId: sit.id, faceDown: true } }, 'world');
    const slot = s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!;
    expect(slot.face).toBe('down');
    const deployed = s.log.events.find((e) => e.type === 'PowerDeployed')!;
    expect(deployed.payload.definitionId).toBeUndefined();
    const seen = project(s, 'troupe');
    expect(seen.situations.find((x: SituationState) => x.id === sit.id).zone.powerSlot.definitionId).toBe('hidden');
    expect(JSON.stringify(seen.log.events)).not.toContain(power.id);
    expect(project(s, 'world').situations.find((x: SituationState) => x.id === sit.id).zone.powerSlot.definitionId).toBe(power.id);
  });
});

describe('C3-7 Boost, Stun and external-slot details', () => {
  it("Vis boosts only a person's Magic contribution, not a tool's", () => {
    const base = declare({ party: ['ysabel', 'tomas', 'bran'], leader: 'ysabel', route: caps('magic') }, (x) => { x.players.troupe.resources.vis = 2; carryTool(x, 'Bounded Working Diagram', 'diagram'); });
    let s = apply(base, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lockwork', externalId: 'diagram', externalCapability: 'magic', boost: 'vis', boostTargetId: 'diagram' }, 'troupe'), 'ILLEGAL_TARGET', "Vis boost needs a person's Magic contribution");
    const ok = apply(s, { type: 'AllocateSources', leaderCapability: 'magic', boost: 'vis' }, 'troupe');
    expect(ok.players.troupe.resources.vis).toBe(1);
  });
  it('a Stunned person cannot spend effort on a Night Reconnoitre', () => {
    const { s } = nightAt();
    s.players.troupe.creatures.find((c) => c.definitionId === 'bran')!.stunned = true;
    expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: partyId(s, 'bran'), mode: 'intel' } }, 'troupe'), 'ILLEGAL_TARGET', "A Stunned person cannot spend effort");
  });
  it('Stun may name an unused carried tool matching the route; the tool then cannot contribute', () => {
    const base = declare({ route: caps('force') }, (x) => { x.players.world.hand.push('a-summons-you-cannot-ignore'); carryTool(x, 'Shoring Frame and Tackle', 'shoring'); carryTool(x, 'Quiet Passage Kit', 'kit'); });
    // Quiet Passage Kit offers only Stealth: not a legal Stun target on a route without Stealth.
    if (!base.pending.attempt!.requirements.some((c) => c.capability === 'stealth')) {
      expectRejected(attempt(base, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'a-summons-you-cannot-ignore', choices: { targetId: 'kit' } }, 'world'), 'ILLEGAL_TARGET', "The Stun target must offer a capability matching the route");
    }
    let s = apply(base, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'a-summons-you-cannot-ignore', choices: { targetId: 'shoring' } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.equipment.find((t) => t.id === 'shoring')!.stunned).toBe(true);
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', externalId: 'shoring', externalCapability: 'force' }, 'troupe'), 'ILLEGAL_TARGET', "A Stunned tool cannot contribute");
  });
  it('a carried Troupe grog counts as a carried tool for Stun; it cannot contribute and Dawn clears it', () => {
    const base = declare({ route: caps('stealth') }, (x) => {
      x.players.world.hand.push('a-summons-you-cannot-ignore');
      x.covenant.grogs.push({ kind: 'grog', id: 'guide', definitionId: 'the-ferrymen', rulesName: 'Guide', controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, used: false, fragile: true, capabilities: [{ capability: 'stealth', level: 1 }] });
      x.night!.carried.push('guide');
    });
    let s = apply(base, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'a-summons-you-cannot-ignore', choices: { targetId: 'guide' } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.covenant.grogs.find((g) => g.id === 'guide')!.stunned).toBe(true);
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', externalId: 'guide', externalCapability: 'stealth' }, 'troupe'), 'ILLEGAL_TARGET', "A Stunned grog cannot contribute");
    const allocate = legalCommands(ctx, s, 'troupe').find((d) => d.commandType === 'AllocateSources')!;
    expect(allocate.input!.externals).not.toContain('guide');
    s = apply(s, { type: 'AllocateSources' }, 'troupe');
    if (s.pending.attempt) s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
    s = apply(s, { type: 'NightAction', action: { kind: 'Withdraw', personId: partyId(s, 'bran') } }, 'troupe');
    if (s.aftermath?.step === 1 && !s.aftermath.decision) s = apply(s, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world');
    s = resolveDawn(s);
    expect(s.phase.kind).toBe('day');
    expect(s.covenant.grogs.find((g) => g.id === 'guide')!.stunned).toBe(false);
  });
  it('a clause-answer Reply must name a capability in the current requirements', () => {
    let s = declare({ route: exactly('lockwork 3, stealth 1') }, (x) => { x.players.troupe.hand.push('the-last-contingency'); });
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: 'the-last-contingency' }, 'troupe');
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', clauseAnswerCapability: 'magic' }, 'troupe'), 'ILLEGAL_COMMAND', "Choose a capability clause in the current requirements for the Reply");
    expect(legalCommands(ctx, s, 'troupe').find((d) => d.commandType === 'AllocateSources')!.input).toMatchObject({ externals: ['the-last-contingency'], clauseAnswerCapabilities: ['lockwork', 'stealth'] });
  });
  it('a contribution Reply uses the one external slot: no tool may join it', () => {
    const base = declare({ stage: 'securing', route: caps('lore') }, (x) => { x.players.troupe.hand.push('hold-the-result-together'); carryTool(x, 'Shoring Frame and Tackle', 'shoring'); });
    let s = apply(base, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: 'hold-the-result-together' }, 'troupe');
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', externalId: 'shoring', externalCapability: 'force' }, 'troupe'), 'ILLEGAL_TARGET', "The Reply Plan uses the external slot");
    const ok = attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', externalId: 'hold-the-result-together', externalCapability: 'lore' }, 'troupe');
    expect(ok.ok).toBe(true);
  });
  it('only a World grog (whose profile has an anchor) can be the target of a grog anchor', () => {
    const { s } = nightAt();
    placeWorldGrog(s, 'The Common Hall', 'troupe-owned');
    const grog = activeSit(s).zone.support.find((r) => r.id === 'troupe-owned')!;
    grog.controller = 'troupe'; grog.owner = 'troupe';
    expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'troupe-owned', leaderId: partyId(s, 'tomas'), grogPair: { a: 'lore', b: 'force' } } }, 'troupe'), 'ILLEGAL_TARGET', "That grog has no anchor");
  });
});
