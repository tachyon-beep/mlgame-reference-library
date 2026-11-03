import { describe, expect, it } from 'vitest';
import { project, reduce } from '../src/index.ts';
import { removePiece } from '../src/phases.ts';
import { requirementList } from '../src/challenge.ts';
import { advanceAftermath } from '../src/phases.ts';
import { apply, attempt, card, committed, ctx, db, fresh, openRoute, started, submitNeeded, toDusk } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import type { GameState, PermanentRef } from '../src/index.ts';

function simplePlan(s: GameState): { route: 'A' | 'B'; leaderId: string; leaderCap: string; assistantId?: string; assistantCap?: string } {
  const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
  const def = db.getSituation(sit.definitionId);
  const panel = def.positions[sit.position - 1]!;
  const stage = s.night!.stage;
  const capsOf = (c: any) => (db.cards.find((x) => x.id === c.definitionId)?.capabilities ?? []) as any[];
  const covers = (c: any, req: any) => capsOf(c).some((cap: any) => cap.capability === req.capability && cap.level >= req.level);
  const party = s.players.troupe.creatures.filter((c) => s.night!.party.includes(c.id) && (c.effort ?? 0) > 0);
  for (const route of ['A', 'B'] as const) {
    if (panel.routes[stage][route].closed) continue;
    const reqs = panel.routes[stage][route].capabilities;
    for (const leader of party) {
      const lc = capsOf(leader).find((cap: any) => covers(leader, reqs[0]!));
      if (!lc) continue;
      if (reqs.length === 1) return { route, leaderId: leader.id, leaderCap: lc.capability };
      for (const assistant of party) {
        if (assistant.id === leader.id || (assistant.effort ?? 0) < 1) continue;
        const ac = capsOf(assistant).find((cap: any) => covers(assistant, reqs[1]!));
        if (ac) return { route, leaderId: leader.id, leaderCap: lc.capability, assistantId: assistant.id, assistantCap: ac.capability };
      }
    }
  }
  throw new Error('no simple plan');
}

describe('hardening invariants', () => {
  it('never projects the RNG seed or private server events', () => {
    const s = fresh();
    for (const viewer of ['troupe', 'world', 'observer'] as const) {
      const view = project(s, viewer) as any;
      expect(view.meta.seed).toBeUndefined();
      expect(JSON.stringify(view)).not.toContain(s.meta.seed);
      expect(view.log.events.some((e: any) => e.type === 'GameStarted')).toBe(false);
    }
    // Even an old/crafted public GameStarted event cannot leak the seed through projection.
    const crafted = structuredClone(s) as any;
    crafted.log.events.push({ type: 'GameStarted', payload: { seed: s.meta.seed }, visibility: 'public', seq: 999 });
    expect(JSON.stringify(project(crafted, 'troupe'))).not.toContain(s.meta.seed);
  });

  it('sanitizes event payloads for hidden pieces', () => {
    const s = fresh() as any;
    const sit = s.situations[0];
    const hidden: PermanentRef = { kind: 'specialist', id: 'hidden-event-piece', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world', owner: 'world', face: 'down', isToken: true };
    sit.zone.support.push(hidden);
    s.log.events.push(
      { type: 'PermanentMovedToReserve', payload: { pieceId: 'hidden-event-piece', definitionId: 'bound-savant' }, visibility: 'public', seq: 900 },
      { type: 'RecoveryWindowOpened', payload: { reserved: [{ permanentId: 'hidden-event-piece', definitionId: 'bound-savant', kind: 'specialist' }] }, visibility: 'public', seq: 901 },
      { type: 'PieceRelocated', payload: { pieceId: 'hidden-event-piece', definitionId: 'bound-savant', situationId: sit.id }, visibility: 'public', seq: 902 },
    );
    const troupeJson = JSON.stringify(project(s, 'troupe'));
    expect(troupeJson).not.toContain('bound-savant');
    expect(JSON.stringify(project(s, 'world'))).toContain('bound-savant');
  });

  it('hides a face-down piece in reserve and recovery plans from the opponent only', () => {
    const s = fresh() as any;
    const hidden: PermanentRef = { kind: 'specialist', id: 'hidden-spec', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world', owner: 'world', face: 'down', isToken: true };
    s.reserve.push(hidden);
    s.pending.recovery = { placed: false, plans: { troupe: [{ planId: 'secret-plan', situationId: null }], world: null }, revealed: false };
    const troupeView: any = project(s, 'troupe');
    const worldView: any = project(s, 'world');
    expect(troupeView.reserve[0].definitionId).toBe('hidden');
    expect(troupeView.pending.recovery.plans.troupe[0].planId).toBe('secret-plan');
    // Destinations (and which Plans stay unbound) are secret: only 'submitted' (non-null) shows.
    expect(worldView.pending.recovery.plans.troupe).toEqual([]);
    s.pending.recovery.revealed = true;
    expect((project(s, 'world') as any).pending.recovery.plans.troupe[0].planId).toBe('secret-plan');
    // Public metadata is not over-redacted.
    const faceUp: PermanentRef = { kind: 'power', id: 'pub-power', definitionId: 'custodian-under-water', rulesName: 'Custodian Under Water', controller: 'world', owner: 'world', face: 'up', isToken: false, assignedTo: 's1' };
    s.situations[0].zone.powerSlot = faceUp;
    const view: any = project(s, 'troupe');
    expect(view.situations[0].zone.powerSlot.assignedTo).toBe('s1');
  });

  it('requires the World seat to finish opening placement', () => {
    const s = fresh();
    const hostTry = reduce(ctx, s, { type: 'FinishOpeningPlacement' }, 'troupe');
    expectRejected(hostTry, 'NOT_YOUR_TURN', "Only the World may finish opening placement");
    const worldTry = reduce(ctx, s, { type: 'FinishOpeningPlacement' }, 'world');
    expect(worldTry.ok).toBe(true);
  });

  it('rejects an unsupported DeployCard instead of throwing', () => {
    let s = started();
    const plan = db.cardsByFamily('troupePlan')[0]!;
    s.players.world.hand.push(plan.id);
    const result = reduce(ctx, s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: plan.id } }, 'world');
    expectRejected(result, 'ILLEGAL_COMMAND', "That card cannot be deployed");
  });

  it('removes only attachments on the departing host', () => {
    const s = started();
    const sit = s.situations[0]!;
    const hostA: PermanentRef = { kind: 'power', id: 'host-a', definitionId: 'custodian-under-water', rulesName: 'Custodian Under Water', controller: 'world', owner: 'world', face: 'up', isToken: false, attached: [] };
    const hostB: PermanentRef = { kind: 'specialist', id: 'host-b', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world', owner: 'world', face: 'up', isToken: true, attached: [] };
    sit.zone.support.push(hostB);
    const attA: PermanentRef = { kind: 'attachedPermanent', id: 'att-a', definitionId: card('Trick Cane').id, rulesName: 'Trick Cane', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'host-a' };
    const attB: PermanentRef = { kind: 'attachedPermanent', id: 'att-b', definitionId: card('Paid in Advance').id, rulesName: 'Paid in Advance', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'host-b' };
    hostA.attached = ['att-a']; hostB.attached = ['att-b'];
    sit.attached.push(attA, attB);
    const events: any[] = [];
    removePiece(s, hostA, events);
    expect(s.situations[0]!.attached.map((a) => a.id)).toEqual(['att-b']);
    expect(s.players.world.discard).toContain(card('Trick Cane').id);
    expect(s.players.world.discard).not.toContain(card('Paid in Advance').id);
    expect(events.filter((e) => e.type === 'AttachmentDiscarded')).toHaveLength(1);
  });

  it('does not put a deployed attachment in the discard pile', () => {
    let s = started();
    const cane = card('Trick Cane');
    s.players.world.hand.push(cane.id);
    s.players.world.resources.supplies = 10;
    const seed = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: cane.id, targetId: seed.id } }, 'world');
    expect(s.players.world.discard).not.toContain(cane.id);
    expect(s.situations.flatMap((x) => x.attached).some((a) => a.definitionId === cane.id)).toBe(true);
  });

  it('Negate closes the attempt without mutating the input state', () => {
    let s = submitNeeded(toDusk(started()));
    const party = s.players.troupe.creatures.filter((c) => ['martin','ysabel'].includes(c.definitionId)).map((c) => c.id);
    s = apply(s, { type: 'CommitEndeavour', situationId: s.situations[0]!.id, party, carried: [] }, 'troupe');
    const plan = simplePlan(s);
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: plan.route, leaderId: plan.leaderId } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const negate = card('The Apparatus Is Seized');
    s.players.world.hand.push(negate.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: negate.id }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const before = structuredClone(s);
    const result = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: plan.leaderCap, ...(plan.assistantId ? { assistantId: plan.assistantId, assistantCapability: plan.assistantCap } : {}) }, 'troupe');
    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.state.pending.attempt).toBeNull();
      expect(result.events.some((e) => e.type === 'AttemptNegated')).toBe(true);
    }
    expect(s.pending.attempt?.step).toBe(5);
    expect(s.pending.attempt?.frozen).toBeUndefined();
    expect(before.pending.attempt?.step).toBe(5);
  });

  it('rejects a Stun intervention without a committed target', () => {
    let s = committed();
    const route = openRoute(s);
    const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: route.route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const stun = card('A Summons You Cannot Ignore');
    s.players.world.hand.push(stun.id);
    s.players.world.resources.supplies = 10;
    const result = attempt(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: stun.id }, 'world');
    expectRejected(result, 'ILLEGAL_TARGET', "Name a committed non-leader or an unused carried tool to Stun");
  });

  it('forbids Disperse from removing a power', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, s.activeSeat!);
    const power = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!;
    const helper = s.players.troupe.creatures.find((c) => (c.effort ?? 0) > 0)!;
    const result = attempt(s, { type: 'DayAction', action: { kind: 'Disperse', creatureId: helper.id, targetId: power.id } }, 'troupe');
    expectRejected(result, 'ILLEGAL_TARGET', "Disperse can only remove a specialist, grog or attached permanent");
  });
});

describe('per-copy card handling', () => {
  it('removes only one copy of a card from hand on Deploy', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, s.activeSeat!); // active troupe
    const tool = db.cardsByFamily('tool')[0]!;
    s.players.troupe.hand = [tool.id, tool.id];
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: tool.id } }, 'troupe');
    expect(s.players.troupe.hand.filter((c) => c === tool.id)).toHaveLength(1);
    expect(s.equipment.filter((e) => e.definitionId === tool.id)).toHaveLength(1);
  });

  it('discards one copy at a time when duplicate cards are discarded', () => {
    const s = started();
    const template = db.cardsByFamily('tool')[0]!;
    const others = db.cards.filter((c) => c.id !== template.id).slice(0, 6).map((c) => c.id);
    s.players.troupe.hand = [template.id, template.id, ...others];
    s.phase = { kind: 'dusk', stage: 'discard' };
    // World already submitted so the Troupe's discard completes the reveal.
    s.pending.dusk = { submitted: { troupe: false, world: true } };
    const next = apply(s, { type: 'SubmitDiscards', cardIds: [template.id] }, 'troupe');
    expect(next.players.troupe.hand).toHaveLength(7);
    expect(next.players.troupe.hand.filter((c) => c === template.id)).toHaveLength(1);
    expect(next.players.troupe.discard.filter((c) => c === template.id)).toHaveLength(1);
  });

  it('gives each prepared Plan copy an instance identity', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, s.activeSeat!); // active troupe
    const plan = db.cardsByFamily('troupePlan').find((c) => ['reply','intervention'].includes(String((c.window as any)?.kind)))!;
    s.players.troupe.hand = [plan.id, plan.id];
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
    if (s.activeSeat === 'world') s = apply(s, { type: 'Pass' }, 'world');
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
    expect(s.players.troupe.preparedPlans).toHaveLength(2);
    const [first, second] = s.players.troupe.preparedPlans;
    expect(first!.instanceId).toBeTruthy();
    expect(second!.instanceId).toBeTruthy();
    expect(first!.instanceId).not.toBe(second!.instanceId);
    if (s.activeSeat === 'world') s = apply(s, { type: 'Pass' }, 'world');
    const reclaimed = apply(s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: second!.instanceId! } }, 'troupe');
    expect(reclaimed.players.troupe.preparedPlans.map((p) => p.instanceId)).toEqual([first!.instanceId]);
    expect(reclaimed.players.troupe.hand).toContain(plan.id);
  });
});

describe('requirement model', () => {
  function challengeAt(s: GameState, route: 'A' | 'B', leaderId: string): GameState {
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    return apply(s, { type: 'DeclineReply' }, 'troupe');
  }

  it('sums sources on the same clause instead of requiring one big source', () => {
    let s = committed();
    const party = s.players.troupe.creatures;
    const caterina = party.find((c) => c.rulesName.includes('Caterina'))!;
    const bran = party.find((c) => c.rulesName.includes('Bran'))!;
    s = challengeAt(s, 'B', caterina.id);
    const result = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: bran.id, assistantCapability: 'influence' }, 'troupe');
    expect(result.ok).toBe(true);
    if (result.ok) expect(result.events.some((e) => e.type === 'StageCleared')).toBe(true);
  });

  it('merges Add X into an existing clause instead of duplicating it', () => {
    const s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    s.pending.attempt = {
      id: 'req-test', kind: 'challenge', situationId: sit.id, stage: 'approach', routeId: 'A',
      leaderId: s.night!.party[0]!, step: 4, requirements: [],
      intervention: {
        sourceKind: 'handPlan', sourceId: 'test', addClauses: [
          { capability: 'lockwork', level: 1 },
          { capability: 'lockwork', level: 1 },
          { capability: 'force', level: 1 },
        ],
        prevents: false, negates: false, counterMagic: false,
      },
    };
    const reqs = requirementList(ctx, s, s.pending.attempt!);
    const lockwork = reqs.filter((c) => c.capability === 'lockwork');
    expect(lockwork).toHaveLength(1);
    expect(lockwork[0]!.level).toBe(3); // printed 1 + 1 + 1, capped at 3
    expect(reqs.filter((c) => c.capability === 'force')).toHaveLength(1);
  });

  it('lets a World grog raise a chosen existing clause', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const grog: PermanentRef = { kind: 'grog', id: 'grog-r3', definitionId: card("The Hedge Tutor's Hearth").id, rulesName: 'Hedge Tutor', controller: 'world', owner: 'world', face: 'up', isToken: true, used: false };
    sit.zone.support.push(grog);
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const bad = attempt(s, { type: 'DeclareIntervention', sourceKind: 'worldGrog', sourceId: grog.id }, 'world');
    expectRejected(bad, 'ILLEGAL_TARGET', "Choose an existing requirement for the grog to raise");
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'worldGrog', sourceId: grog.id, choices: { capability: 'stealth' } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const stealth = s.pending.attempt!.requirements.find((c) => c.capability === 'stealth');
    expect(stealth?.level).toBe(3);
  });

  it('respects a seal on a route at Night', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    sit.seals.push({ stage: 'approach', route: 'A' });
    const sealed = attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    expectRejected(sealed, 'ILLEGAL_COMMAND', "Route is sealed");
    const open = attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: s.night!.party[0]! } }, 'troupe');
    expect(open.ok).toBe(true);
  });

  it('cancels a Negate intervention before allocation can negate', () => {
    let s = submitNeeded(toDusk(started()));
    const party = s.players.troupe.creatures.filter((c) => ['martin','ysabel'].includes(c.definitionId)).map((c) => c.id);
    s = apply(s, { type: 'CommitEndeavour', situationId: s.situations[0]!.id, party, carried: [] }, 'troupe');
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const plan = simplePlan(s);
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: plan.route, leaderId: plan.leaderId } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const negate = card('The Apparatus Is Seized');
    s.players.world.hand.push(negate.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: negate.id }, 'world');
    const cancel = card('The Answer Already Sent');
    s.players.troupe.preparedPlans.push({ instanceId: 'cancel-1', cardId: cancel.id, mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: false });
    s = apply(s, { type: 'InvokeReply', planId: 'cancel-1' }, 'troupe');
    const result = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: plan.leaderCap, ...(plan.assistantId ? { assistantId: plan.assistantId, assistantCapability: plan.assistantCap } : {}) }, 'troupe');
    expect(result.ok).toBe(true);
    if (result.ok) expect(result.events.some((e) => e.type === 'AttemptNegated')).toBe(false);
  });

  it('allocates a suppressed source at 0 instead of refusing it', () => {
    let s = committed();
    const caterina = s.players.troupe.creatures.find((c) => c.rulesName.includes('Caterina'))!;
    // Route B requires Influence 3, so Borrowed Authority's route precondition holds.
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: caterina.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const authority = card('Borrowed Authority');
    s.players.world.hand.push(authority.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: authority.id, choices: { targetId: caterina.id } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const result = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: 'influence' }, 'troupe');
    expect(result.ok).toBe(true);
    if (result.ok) {
      const frozen = result.state.pending.attempt?.frozen ?? [];
      expect(frozen[0]?.level).toBe(0);
      expect(frozen[0]?.baseLevel).toBeGreaterThan(0);
    }
  });

  it('allows a grog anchor only at the active Situation and with a declared pair', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const grog: PermanentRef = { kind: 'grog', id: 'grog-r9', definitionId: card("The Hedge Tutor's Hearth").id, rulesName: 'Hedge Tutor', controller: 'world', owner: 'world', face: 'up', isToken: true, used: false };
    sit.zone.support.push(grog);
    const tomas = s.players.troupe.creatures.find((c) => c.rulesName.includes('Tomas'))!;
    const caterina = s.players.troupe.creatures.find((c) => c.rulesName.includes('Caterina'))!;
    const bad = attempt(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: grog.id, leaderId: tomas.id } }, 'troupe');
    expectRejected(bad, 'ILLEGAL_TARGET', "Declare two different capabilities at 1 for the grog anchor");
    s = apply(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: grog.id, leaderId: tomas.id, grogPair: { a: 'lore', b: 'influence' } } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: caterina.id, assistantCapability: 'influence' }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'CreatureRemoved')).toBe(true);
  });
});

describe('windows, locations and reveals', () => {
  it('rejects a prepared intervention that is not at the active Situation', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const other = s.situations.find((x) => x.id !== sit.id)!;
    const planCard = db.cards.find((c) => c.family === 'worldPlan' && (c.window as any)?.kind === 'intervention')!;
    s.players.world.preparedPlans.push({ instanceId: 'wp-wrong', cardId: planCard.id, mode: 'placed', situationId: other.id, marker: 1, prepaid: true, knownIdentity: false });
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const result = attempt(s, { type: 'DeclareIntervention', sourceKind: 'preparedPlan', sourceId: 'wp-wrong' }, 'world');
    expectRejected(result, 'ILLEGAL_TARGET', "That prepared Plan is not at the active Situation");
  });

  it('lets the Troupe Reply from hand at the printed cost', () => {
    let s = committed();
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const negate = card('The Apparatus Is Seized');
    s.players.world.hand.push(negate.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: negate.id }, 'world');
    const cancel = card('The Answer Already Sent');
    s.players.troupe.hand.push(cancel.id);
    s.players.troupe.resources.supplies = 10;
    const result = reduce(ctx, s, { type: 'InvokeReply', planId: cancel.id }, 'troupe');
    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.state.players.troupe.resources.supplies).toBe(8);
      expect(result.state.players.troupe.hand).not.toContain(cancel.id);
      expect(result.state.log.events.some((e) => e.type === 'InterventionCancelled')).toBe(true);
    }
  });

  it('reserves the external slot for a clause-answer Reply', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const planCard = card('The Last Contingency');
    s.players.troupe.preparedPlans.push({ instanceId: 'satisfy-plan', cardId: planCard.id, mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: true });
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: 'satisfy-plan' }, 'troupe');
    const leader = s.players.troupe.creatures.find((c) => c.id === s.pending.attempt!.leaderId)!;
    const cap = ((db.cards.find((c) => c.id === leader.definitionId)?.capabilities ?? []) as any[])[0]?.capability ?? 'force';
    // A valid clause choice, so the rejection is the reserved external slot.
    const result = attempt(s, { type: 'AllocateSources', leaderCapability: cap, externalId: 'not-the-reply', clauseAnswerCapability: s.pending.attempt!.requirements[0]!.capability }, 'troupe');
    expectRejected(result, 'ILLEGAL_TARGET', "The Reply Plan reserves the external slot");
  });

  it('rejects a prepared Reply that is not at the active Situation', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const other = s.situations.find((x) => x.id !== sit.id)!;
    const cancel = card('The Answer Already Sent');
    s.players.troupe.preparedPlans.push({ instanceId: 'rp-wrong', cardId: cancel.id, mode: 'placed', situationId: other.id, marker: 1, prepaid: true, knownIdentity: false });
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    const result = attempt(s, { type: 'InvokeReply', planId: 'rp-wrong' }, 'troupe');
    expectRejected(result, 'ILLEGAL_TARGET', "That prepared Plan is not at the active Situation");
  });

  it('lets Intel reveal a World prepared Plan', () => {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const planCard = db.cards.find((c) => c.family === 'worldPlan' && (c.window as any)?.kind === 'intervention')!;
    s.players.world.preparedPlans.push({ instanceId: 'wp-reveal', cardId: planCard.id, mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: false });
    s.players.troupe.resources.intelBySituation[sit.id] = 1;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'SpendIntel', situationId: sit.id, itemId: 'wp-reveal' }, 'troupe');
    expect(s.players.world.preparedPlans.find((p) => p.instanceId === 'wp-reveal')!.knownIdentity).toBe(true);
  });
});

describe('attachments follow surviving hosts', () => {
  function targetWithCane(): { state: any; sit: any; power: any; caneId: string } {
    const s: any = started();
    const sit = s.situations[0];
    sit.position = 4;
    const power = sit.zone.powerSlot ?? (sit.zone.powerSlot = { kind: 'power', id: 'host-power', definitionId: 'custodian-under-water', rulesName: 'Custodian Under Water', controller: 'world', owner: 'world', face: 'up', isToken: false, assignedTo: sit.id, strain: 0, broken: false, used: false, driveFired: false, attached: [] });
    const caneId = card('Trick Cane').id;
    const att: PermanentRef = { kind: 'attachedPermanent', id: 'cane-att', definitionId: caneId, rulesName: 'Trick Cane', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: power.id };
    power.attached = ['cane-att'];
    sit.attached.push(att);
    return { state: s, sit, power, caneId };
  }

  it('keeps an attachment on a power moved to reserve by a non-Secure departure', () => {
    const { state, sit, power } = targetWithCane();
    state.phase = { kind: 'aftermath', stage: 'start' };
    state.activeSeat = 'world';
    state.aftermath = { step: 3, phase: 3, declined: true, targetOutcome: null, capturedWorldConcluded: [sit.id], provisionalHoldSituationIds: [], pendingTroupeRewards: [], pendingWorldRewards: [], sacrificed: [], decision: null };
    const events: any[] = [];
    advanceAftermath(ctx, state, events);
    const reserved = state.reserve.find((r: any) => r.id === power.id)!;
    expect(reserved.attachmentsHeld?.map((a: any) => a.id)).toEqual(['cane-att']);
    expect(state.players.world.discard).not.toContain(card('Trick Cane').id);
    expect(events.some((e: any) => e.type === 'AttachmentFollowedHost')).toBe(true);
  });

  it('discards an attachment on an assigned creature when the target is Secured', () => {
    const { state, sit, power } = targetWithCane();
    state.phase = { kind: 'aftermath', stage: 'start' };
    state.activeSeat = 'world';
    state.night = { targetSituationId: sit.id, party: [], carried: [], beatsRemaining: 0, stage: 'approach', stageIndex: 0, outcome: 'secured', started: true, salvaging: false, handPlanPlayed: false };
    state.aftermath = { step: 3, phase: 3, declined: false, targetOutcome: 'secured', capturedWorldConcluded: [], provisionalHoldSituationIds: [], pendingTroupeRewards: [], pendingWorldRewards: [], sacrificed: [], decision: null };
    advanceAftermath(ctx, state, []);
    expect(state.players.world.discard).toContain(card('Trick Cane').id);
    const reserved = state.reserve.find((r: any) => r.id === power.id)!;
    expect(reserved.attachmentsHeld ?? []).toHaveLength(0);
  });
});
