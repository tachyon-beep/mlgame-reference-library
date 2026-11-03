import { describe, expect, it } from 'vitest';
import { project, reduce } from '../src/index.ts';
import { removePiece } from '../src/phases.ts';
import { apply, attempt, card, committed, ctx, db, fresh, openRoute, started, submitNeeded, toDusk } from './vectors/harness.ts';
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

  it('hides a face-down piece in reserve and recovery plans from the opponent only', () => {
    const s = fresh() as any;
    const hidden: PermanentRef = { kind: 'specialist', id: 'hidden-spec', definitionId: 'bound-savant', rulesName: 'Bound Savant', controller: 'world', owner: 'world', face: 'down', isToken: true };
    s.reserve.push(hidden);
    s.pending.recovery = { placed: false, plans: { troupe: [{ planId: 'secret-plan', situationId: null }], world: null }, revealed: false };
    const troupeView: any = project(s, 'troupe');
    const worldView: any = project(s, 'world');
    expect(troupeView.reserve[0].definitionId).toBe('hidden');
    expect(troupeView.pending.recovery.plans.troupe[0].planId).toBe('secret-plan');
    expect(worldView.pending.recovery.plans.troupe[0].planId).toBe('hidden');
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
    expect(hostTry.ok).toBe(false);
    if (!hostTry.ok) expect(hostTry.error.code).toBe('NOT_YOUR_TURN');
    const worldTry = reduce(ctx, s, { type: 'FinishOpeningPlacement' }, 'world');
    expect(worldTry.ok).toBe(true);
  });

  it('rejects an unsupported DeployCard instead of throwing', () => {
    let s = started();
    const plan = db.cardsByFamily('troupePlan')[0]!;
    s.players.world.hand.push(plan.id);
    const result = reduce(ctx, s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: plan.id } }, 'world');
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error.code).toBe('ILLEGAL_COMMAND');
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
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error.code).toBe('ILLEGAL_TARGET');
  });

  it('forbids Disperse from removing a power', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, s.activeSeat!);
    const power = s.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!;
    const helper = s.players.troupe.creatures.find((c) => (c.effort ?? 0) > 0)!;
    const result = attempt(s, { type: 'DayAction', action: { kind: 'Disperse', creatureId: helper.id, targetId: power.id } }, 'troupe');
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error.code).toBe('ILLEGAL_TARGET');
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
    s.pending.dusk = { submitted: { troupe: false, world: false } };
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
