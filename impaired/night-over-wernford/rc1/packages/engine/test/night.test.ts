import { beforeAll, describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, reduce, project, type Command, type CreateGameOptions, type GameState, type Seat } from '../src/index.ts';
import { removePiece } from '../src/phases.ts';
import { expectRejected } from '@rc1/testkit/vitest';

let db: CardDatabase;
let ctx: ReturnType<typeof makeContext>;
const OPTS: CreateGameOptions = { gameId: 'night-1', seed: 'night-seed-01', players: { troupe: 'Ada', world: 'Bram' } };

beforeAll(() => { db = CardDatabase.load(); ctx = makeContext(db); });

function apply(state: GameState, command: Command, actor?: Seat): GameState {
  const result = reduce(ctx, state, command, actor);
  if (!result.ok) throw new Error(`${command.type}: ${result.error.code} ${result.error.message}`);
  return result.state;
}
function started(): GameState {
  let s = createGame(ctx, OPTS).state;
  s = apply(s, { type: 'FinishOpeningPlacement' }, 'world');
  return s;
}
function toCommit(targetId?: string, partyDefs = ['tomas', 'bran', 'caterina']): GameState {
  let s = started();
  s = apply(s, { type: 'Pass' }, s.activeSeat!);
  s = apply(s, { type: 'Pass' }, s.activeSeat!);
  while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
    for (const seat of ['troupe', 'world'] as Seat[]) if (s.players[seat].hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: s.players[seat].hand.slice(0, s.players[seat].hand.length - 7) }, seat);
  }
  const party = s.players.troupe.creatures.filter((c) => partyDefs.includes(c.definitionId)).map((c) => c.id);
  const target = targetId ?? s.situations[0]!.id;
  return apply(s, { type: 'CommitEndeavour', situationId: target, party, carried: [] }, 'troupe');
}
function crewCaps(id: string) {
  const c = db.cards.find((x) => x.id === id || `crew-${x.id}` === id)!;
  return (c.capabilities ?? []) as { capability: string; level: number }[];
}
function canCover(id: string, req: { capability: string; level: number }): boolean {
  return crewCaps(id).some((c) => c.capability === req.capability && c.level >= req.level);
}
function findPlan(state: GameState): { route: 'A'|'B'; leaderId: string; leaderCap: string; assistantId: string; assistantCap: string } {
  const sit = state.situations.find((s) => s.id === state.night!.targetSituationId)!;
  const def = db.getSituation(sit.definitionId);
  const panel = def.positions[sit.position - 1]!;
  const stage = state.night!.stage;
  const party = state.players.troupe.creatures.filter((c) => state.night!.party.includes(c.id) && (c.effort ?? 0) > 0);
  for (const route of ['A', 'B'] as const) {
    if (panel.routes[stage][route].closed) continue;
    const reqs = panel.routes[stage][route].capabilities;
    if (reqs.length < 2) continue;
    for (const leader of party) {
      for (const assistant of party) {
        if (leader.id === assistant.id || (assistant.effort ?? 0) < 1) continue;
        if (canCover(leader.id, reqs[0]!) && canCover(assistant.id, reqs[1]!)) return { route, leaderId: leader.id, leaderCap: reqs[0]!.capability, assistantId: assistant.id, assistantCap: reqs[1]!.capability };
        if (canCover(leader.id, reqs[1]!) && canCover(assistant.id, reqs[0]!)) return { route, leaderId: leader.id, leaderCap: reqs[1]!.capability, assistantId: assistant.id, assistantCap: reqs[0]!.capability };
      }
    }
  }
  throw new Error('no legal attempt plan found');
}
function challenge(state: GameState, plan: ReturnType<typeof findPlan>): GameState {
  let s = state;
  s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: plan.route, leaderId: plan.leaderId } }, 'troupe');
  s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
  s = apply(s, { type: 'DeclineIntervention' }, 'world');
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  s = apply(s, { type: 'AllocateSources', leaderCapability: plan.leaderCap, assistantId: plan.assistantId, assistantCapability: plan.assistantCap }, 'troupe');
  return s;
}

describe('M2 Night and Challenge', () => {
  it('commits and reaches the first Challenge window', () => {
    const s = toCommit();
    expect(s.phase.kind).toBe('night');
    expect(s.night?.beatsRemaining).toBe(6);
    const declared = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: findPlan(s).route, leaderId: findPlan(s).leaderId } }, 'troupe');
    expect(declared.pending.attempt?.step).toBe('1b');
    expect(declared.night?.beatsRemaining).toBe(5);
    const afterIntel = apply(declared, { type: 'FinishStep1bIntel' }, 'troupe');
    expect(afterIntel.pending.attempt?.step).toBe(2);
    const afterIntervention = apply(afterIntel, { type: 'DeclineIntervention' }, 'world');
    expect(afterIntervention.pending.attempt?.step).toBe(3);
    const afterReply = apply(afterIntervention, { type: 'DeclineReply' }, 'troupe');
    expect(afterReply.pending.attempt?.step).toBe(5);
  });

  it('clears the first stage, then withdraws into Aftermath', () => {
    let s = toCommit();
    const plan = findPlan(s);
    s = challenge(s, plan);
    expect(s.log.events.some((e) => e.type === 'StageCleared')).toBe(true);
    expect(s.phase.kind).toBe('night');
    expect(s.night?.stage).toBe('undertaking');
    const withdrawer = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id) && (c.effort ?? 0) >= 0)!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Withdraw', personId: withdrawer.id } }, 'troupe');
    expect(s.meta.cycle).toBe(2);
    expect(s.phase.kind).toBe('day');
  });

  it('applies a World power intervention and spends its price', () => {
    const powerSit = started().situations.find((x) => x.zone.powerSlot)!;
    let s = toCommit(powerSit.id);
    const plan = findPlan(s);
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: plan.route, leaderId: plan.leaderId } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const powerId = powerSit.zone.powerSlot!.id;
    const suppliesBefore = s.players.world.resources.supplies;
    const responsesBefore = s.players.world.resources.responses;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
    expect(s.players.world.resources.supplies).toBe(suppliesBefore - 2);
    expect(s.players.world.resources.responses).toBe(responsesBefore - 1);
    expect(s.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!.used).toBe(true);
    expect(s.log.events.some((e) => e.type === 'InterventionInvoked')).toBe(true);
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'InterventionApplied')).toBe(true);
    expect(s.pending.attempt?.requirements.length).toBeGreaterThan(0);
  });

  it('overruns after six failed attempts', () => {
    let s = toCommit();
    let guard = 0;
    while (s.phase.kind === 'night' && s.meta.status === 'playing' && guard++ < 8) {
      const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
      const def = db.getSituation(sit.definitionId);
      const panel = def.positions[sit.position - 1]!;
      const stage = s.night!.stage;
      const route = (['A','B'] as const).find((r) => !panel.routes[stage][r].closed)!;
      const reqs = panel.routes[stage][route].capabilities;
      const party = s.players.troupe.creatures.filter((c) => s.night!.party.includes(c.id) && (c.effort ?? 0) > 0);
      if (!party.length) break;
      const leader = party[0]!;
      const cap = reqs.find((r) => canCover(leader.id, r))?.capability ?? crewCaps(leader.id)[0]!.capability;
      s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
      s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
      s = apply(s, { type: 'DeclineIntervention' }, 'world');
      s = apply(s, { type: 'DeclineReply' }, 'troupe');
      s = apply(s, { type: 'AllocateSources', leaderCapability: cap }, 'troupe');
      if (s.pending.attempt?.step === 7) s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
    }
    expect(s.log.events.some((e) => e.type === 'EndeavourEnded' && e.payload.outcome === 'overrun')).toBe(true);
    expect(s.phase.kind).not.toBe('night');
  });

  it('projects hidden attempt data safely', () => {
    const s = toCommit();
    const plan = findPlan(s);
    const declared = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: plan.route, leaderId: plan.leaderId } }, 'troupe');
    const troupeView = project(declared, 'troupe');
    const worldView = project(declared, 'world');
    expect(troupeView.pending.attempt.step).toBe('1b');
    expect(worldView.pending.attempt.step).toBe('1b');
    expect(worldView.players.troupe.hand).toEqual([]);
  });
});

describe('compulsory chain: Drives, Strain and break', () => {
  function powerSituationState(): GameState {
    const powerSit = started().situations.find((x) => x.zone.powerSlot)!;
    const s = toCommit(powerSit.id);
    // A Force contribution must match a current clause (DEC-ENGINE-26): re-point the power's
    // Situation at a panel (position II+, so a break can retreat it) whose first open Approach
    // route needs Force plus another clause (so the attempt still reaches step 7).
    const sit = s.situations.find((x) => x.id === powerSit.id)!;
    outer: for (const def of db.situations) {
      for (let i = 1; i < def.positions.length; i++) {
        const routes = def.positions[i]!.routes.approach;
        const first = (['A', 'B'] as const).map((r) => routes[r]).find((r) => !r.closed);
        if (first && first.capabilities.length >= 2 && first.capabilities.some((c) => c.capability === 'force')) {
          sit.definitionId = def.id; sit.position = i + 1; break outer;
        }
      }
    }
    return s;
  }
  function forceAttempt(state: GameState, leaderDef = 'bran'): GameState {
    let s = state;
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const def = db.getSituation(sit.definitionId);
    const panel = def.positions[sit.position - 1]!;
    const stage = s.night!.stage;
    const route = (['A','B'] as const).find((r) => !panel.routes[stage][r].closed)!;
    const leader = s.players.troupe.creatures.find((c) => c.definitionId === leaderDef)!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force' }, 'troupe');
    return s;
  }

  it('fires the seeded power Drive on a committed Force contribution', () => {
    const s = forceAttempt(powerSituationState());
    const power = s.situations.find((x) => x.id === s.night!.targetSituationId)!.zone.powerSlot!;
    expect(power.driveFired).toBe(true);
    expect(power.strain).toBe(1);
    expect(s.log.events.some((e) => e.type === 'DriveFired')).toBe(true);
    expect(s.log.events.some((e) => e.type === 'StrainChanged' && e.payload.strain === 1)).toBe(true);
  });

  it('breaks at Strain 3, retreats the Situation and continues the attempt', () => {
    const base = powerSituationState();
    const powerId = base.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!.id;
    const powerSitId = base.situations.find((x) => x.zone.powerSlot)!.id;
    const before = base.situations.find((x) => x.id === powerSitId)!.position;
    const withStrain = structuredClone(base);
    withStrain.situations.find((x) => x.zone.powerSlot?.id === powerId)!.zone.powerSlot!.strain = 2;
    const s = forceAttempt(withStrain);
    const power = s.situations.find((x) => x.id === powerSitId)!.zone.powerSlot!;
    expect(power.broken).toBe(true);
    expect(power.strain).toBe(3);
    expect(s.situations.find((x) => x.id === powerSitId)!.position).toBe(before - 1);
    expect(s.log.events.some((e) => e.type === 'PowerBroke')).toBe(true);
    expect(s.log.events.some((e) => e.type === 'SituationMovedByBreak')).toBe(true);
    // Attempt continues to the outcome decision rather than vanishing.
    expect(s.pending.attempt?.step).toBe(7);
  });

  it('cancels a pending intervention when its power breaks', () => {
    const base = powerSituationState();
    const powerSit = base.situations.find((x) => x.zone.powerSlot)!;
    const powerId = powerSit.zone.powerSlot!.id;
    const withStrain = structuredClone(base);
    withStrain.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!.strain = 2;
    const sit = withStrain.situations.find((x) => x.id === powerSit.id)!;
    const def = db.getSituation(sit.definitionId);
    const panel = def.positions[sit.position - 1]!;
    const stage = withStrain.night!.stage;
    const route = (['A','B'] as const).find((r) => !panel.routes[stage][r].closed)!;
    const leader = withStrain.players.troupe.creatures.find((c) => c.definitionId === 'bran')!;
    let s = apply(withStrain, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force' }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'InterventionCancelled')).toBe(true);
    expect(s.pending.attempt?.intervention?.cancelled).toBe(true);
    expect(s.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!.broken).toBe(true);
  });
});

describe('M3 Night effect catalogue', () => {
  const cardBy = (name: string) => db.cards.find((c) => c.rulesName === name)!;

  function insertWorldHand(state: GameState, name: string): string {
    const card = cardBy(name);
    state.players.world.hand = state.players.world.hand.filter((c) => c !== card.id);
    state.players.world.hand.push(card.id);
    return card.id;
  }
  function insertTroupePlan(state: GameState, name: string, situationId: string): string {
    const card = cardBy(name);
    state.players.troupe.hand = state.players.troupe.hand.filter((c) => c !== card.id);
    state.players.troupe.preparedPlans.push({ cardId: card.id, mode: 'placed', situationId, marker: 1, prepaid: true, knownIdentity: false });
    return card.id;
  }
  function declare(state: GameState, route: 'A'|'B', leaderId: string): GameState {
    let s = apply(state, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    return s;
  }
  function openRoute(state: GameState): { route: 'A'|'B'; reqs: any[] } {
    const sit = state.situations.find((x) => x.id === state.night!.targetSituationId)!;
    const def = db.getSituation(sit.definitionId);
    const panel = def.positions[sit.position - 1]!;
    const stage = state.night!.stage;
    const route = (['A','B'] as const).find((r) => !panel.routes[stage][r].closed)!;
    return { route, reqs: panel.routes[stage][route].capabilities };
  }

  it('Stuns a named assistant at step 4 and blocks its contribution', () => {
    let s = toCommit();
    const route = openRoute(s);
    const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id) && canCover(c.id, route.reqs[0]!))!;
    const assistant = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id) && c.id !== leader.id)!;
    const assistantCap = (db.cards.find((c) => c.id === assistant.definitionId)?.capabilities ?? []) as any[];
    const cardId = insertWorldHand(s, 'A Summons You Cannot Ignore');
    s = declare(s, route.route, leader.id);
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: cardId, choices: { targetId: assistant.id } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const stunned = s.players.troupe.creatures.find((c) => c.id === assistant.id)!;
    expect(stunned.stunned).toBe(true);
    expect(s.log.events.some((e) => e.type === 'StunApplied')).toBe(true);
    const result = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: route.reqs[0]!.capability, assistantId: assistant.id, assistantCapability: assistantCap[0]?.capability }, 'troupe');
    expectRejected(result, 'ILLEGAL_TARGET', "The assistant is Stunned");
  });

  it('applies a Night Supply loss at step 4 (The Account Comes Due)', () => {
    let s = toCommit();
    const route = openRoute(s);
    const leader = s.players.troupe.creatures.find((c: any) => s.night!.party.includes(c.id))!;
    const cardId = insertWorldHand(s, 'The Account Comes Due');
    const before = s.players.troupe.resources.supplies;
    s = declare(s, route.route, leader.id);
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: cardId }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.players.troupe.resources.supplies).toBe(Math.max(0, before - 2));
    expect(s.log.events.some((e) => e.type === 'SuppliesSpent' && e.payload.source === 'nightPlan')).toBe(true);
  });

  it('cancels an intervention with The Answer Already Sent', () => {
    const powerSit = started().situations.find((x) => x.zone.powerSlot)!;
    let s = toCommit(powerSit.id);
    const route = openRoute(s);
    const leader = s.players.troupe.creatures.find((c: any) => s.night!.party.includes(c.id))!;
    const planId = insertTroupePlan(s, 'The Answer Already Sent', powerSit.id);
    s = declare(s, route.route, leader.id);
    const powerId = s.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!.id;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId }, 'world');
    s = apply(s, { type: 'InvokeReply', planId }, 'troupe');
    expect(s.pending.attempt?.intervention?.cancelled).toBe(true);
    expect(s.log.events.some((e) => e.type === 'InterventionCancelled')).toBe(true);
    expect(s.log.events.some((e) => e.type === 'InterventionCancelledApplied')).toBe(true);
  });

  it('satisfies one clause at the final check with The Last Contingency', () => {
    let s = started();
    // Commit to s1 and pick a route whose clauses can be covered by one leader + the clause answer.
    s = apply(s, { type: 'Pass' }, s.activeSeat!);
    s = apply(s, { type: 'Pass' }, s.activeSeat!);
    while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
      for (const seat of ['troupe','world'] as Seat[]) if (s.players[seat].hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: s.players[seat].hand.slice(0, s.players[seat].hand.length - 7) }, seat);
    }
    const party = s.players.troupe.creatures.filter((c) => ['tomas','bran','caterina'].includes(c.definitionId)).map((c) => c.id);
    s = apply(s, { type: 'CommitEndeavour', situationId: s.situations[0]!.id, party, carried: [] }, 'troupe');
    const planId = insertTroupePlan(s, 'The Last Contingency', s.situations[0]!.id);
    const route = openRoute(s);
    const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id) && canCover(c.id, route.reqs[0]!)) ?? s.players.troupe.creatures[0]!;
    s = declare(s, route.route, leader.id);
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId }, 'troupe');
    const leaderCap = route.reqs.find((r) => canCover(leader.id, r))?.capability ?? route.reqs[0]!.capability;
    const answerCap = route.reqs.find((r) => r.capability !== leaderCap)?.capability ?? route.reqs[0]!.capability;
    s = apply(s, { type: 'AllocateSources', leaderCapability: leaderCap, clauseAnswerCapability: answerCap }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'StageCleared')).toBe(true);
  });
});

describe('attachments and passive modifiers', () => {
  function attachCard(state: GameState, name: string, targetId: string): GameState {
    const card = db.cards.find((c) => c.rulesName === name)!;
    state.players.world.hand = state.players.world.hand.filter((c) => c !== card.id);
    state.players.world.hand.push(card.id);
    state.players.world.resources.supplies = 10;
    return apply(state, { type: 'DayAction', action: { kind: 'DeployCard', cardId: card.id, targetId } }, 'world');
  }
  function commitTo(state: GameState, situationId: string, partyDefs = ['tomas','bran','caterina']): GameState {
    let s = apply(state, { type: 'Pass' }, state.activeSeat!);
    s = apply(s, { type: 'Pass' }, s.activeSeat!);
    while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
      for (const seat of ['troupe','world'] as Seat[]) if (s.players[seat].hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: s.players[seat].hand.slice(0, s.players[seat].hand.length - 7) }, seat);
    }
    const party = s.players.troupe.creatures.filter((c) => partyDefs.includes(c.definitionId)).map((c) => c.id);
    return apply(s, { type: 'CommitEndeavour', situationId, party, carried: [] }, 'troupe');
  }

  it('Paid in Advance makes the host intervention Cheap 1', () => {
    let s = started();
    const sit = s.situations.find((x) => x.zone.powerSlot)!;
    s = attachCard(s, 'Paid in Advance', sit.zone.powerSlot!.id);
    const attachment = s.situations.find((x) => x.id === sit.id)!.attached.find((a) => a.rulesName === 'Paid in Advance')!;
    expect(attachment.hostId).toBe(sit.zone.powerSlot!.id);
    s = commitTo(s, sit.id);
    const route = (['A','B'] as const).find((r) => {
      const def = db.getSituation(sit.definitionId); const panel = def.positions[s.situations.find((x) => x.id === sit.id)!.position - 1]!;
      return !panel.routes[s.night!.stage][r].closed;
    })!;
    const leader = s.players.troupe.creatures.find((c: any) => s.night!.party.includes(c.id))!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const powerId = s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!.id;
    const before = s.players.world.resources.supplies;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
    expect(s.players.world.resources.supplies).toBe(before - 1);
  });

  it('Trick Cane raises the host intervention requirement by 1 (Potent 2)', () => {
    let s = started();
    const sit = s.situations.find((x) => x.zone.powerSlot)!;
    s = attachCard(s, 'Trick Cane', sit.zone.powerSlot!.id);
    s = commitTo(s, sit.id);
    const route = (['A','B'] as const).find((r) => !db.getSituation(sit.definitionId).positions[s.situations.find((x) => x.id === sit.id)!.position - 1]!.routes[s.night!.stage][r].closed)!;
    const leader = s.players.troupe.creatures.find((c: any) => s.night!.party.includes(c.id))!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const powerId = s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!.id;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
    expect(s.pending.attempt?.intervention?.addClauses[0]?.level).toBe(2);
  });

  it('writes the attachment into the host and discards it exactly once when the host is removed', () => {
    let s = started();
    const sit = s.situations.find((x) => x.zone.powerSlot)!;
    s = attachCard(s, 'Trick Cane', sit.zone.powerSlot!.id);
    const powerId = sit.zone.powerSlot!.id;
    const before = s.players.world.discard.filter((c) => c === db.cards.find((x) => x.rulesName === 'Trick Cane')!.id).length;
    expect(s.situations.find((x) => x.id === sit.id)!.attached.some((a) => a.hostId === powerId)).toBe(true);
    const events: any[] = [];
    removePiece(s, s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!, events);
    expect(s.situations.find((x) => x.id === sit.id)!.attached.some((a) => a.hostId === powerId)).toBe(false);
    expect(s.players.world.discard.filter((c) => c === db.cards.find((x) => x.rulesName === 'Trick Cane')!.id).length).toBe(before + 1);
    expect(events.filter((e) => e.type === 'AttachmentDiscarded')).toHaveLength(1);
  });
});

describe('Regroup / Reconnoitre Reply windows', () => {
  function nightWithPlan(planName: string, extra?: (s: GameState) => void): { state: GameState; planId: string; personId: string } {
    let s = toCommit();
    const na = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
    const card = db.cards.find((c) => c.rulesName === planName)!;
    s.players.troupe.preparedPlans.push({ cardId: card.id, mode: 'placed', situationId: s.night!.targetSituationId, marker: 1, prepaid: true, knownIdentity: false });
    extra?.(s);
    return { state: s, planId: card.id, personId: na.id };
  }

  it('Regroup restores effort and A Rest Before Dawn removes Fatigue first', () => {
    const { state, planId, personId } = nightWithPlan('A Rest Before Dawn', (s) => {
      const c = s.players.troupe.creatures.find((x) => x.id === s.night!.party[0]!)!;
      c.fatigue = 'new'; c.effort = 0;
    });
    let s = apply(state, { type: 'NightAction', action: { kind: 'Regroup', personId } }, 'troupe');
    expect(s.pending.nightAction?.kind).toBe('regroup');
    s = apply(s, { type: 'InvokeReply', planId }, 'troupe');
    const c = s.players.troupe.creatures.find((x) => x.id === personId)!;
    expect(c.fatigue).toBeNull();
    expect(c.effort).toBe(1);
    expect(s.log.events.some((e) => e.type === 'RegroupPerformed')).toBe(true);
    expect(s.pending.nightAction).toBeNull();
  });

  it('Reconnoitre with Names Written Before Nightfall reveals a prepared Plan', () => {
    let s = toCommit();
    const planCard = db.cards.find((c) => c.rulesName === 'Names Written Before Nightfall')!;
    const otherPlan = db.cards.find((c) => c.rulesName === 'Measure Twice, Descend Once')!;
    s.players.troupe.preparedPlans.push({ cardId: planCard.id, mode: 'placed', situationId: s.night!.targetSituationId, marker: 1, prepaid: true, knownIdentity: false });
    s.players.troupe.preparedPlans.push({ cardId: otherPlan.id, mode: 'placed', situationId: s.night!.targetSituationId, marker: 2, prepaid: true, knownIdentity: false });
    const personId = s.night!.party[0]!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId, mode: 'intel' } }, 'troupe');
    // "Name one such Plan when invoking" (E2-08): the target is required.
    expect(reduce(ctx, s, { type: 'InvokeReply', planId: planCard.id }, 'troupe').ok).toBe(false);
    s = apply(s, { type: 'InvokeReply', planId: planCard.id, targetId: otherPlan.id }, 'troupe');
    expect(s.players.troupe.resources.intelBySituation[s.night!.targetSituationId]).toBe(1);
    expect(s.players.troupe.preparedPlans.find((p) => p.cardId === otherPlan.id)!.knownIdentity).toBe(true);
    expect(s.log.events.some((e) => e.type === 'ItemRevealed' && e.payload.planId === otherPlan.id)).toBe(true);
  });

  it('Declining the Regroup Reply still restores effort', () => {
    const { state, personId } = nightWithPlan('A Rest Before Dawn');
    let s = apply(state, { type: 'NightAction', action: { kind: 'Regroup', personId } }, 'troupe');
    const before = s.players.troupe.creatures.find((c) => c.id === personId)!.effort;
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.players.troupe.creatures.find((c) => c.id === personId)!.effort).toBe(Math.min(2, (before ?? 0) + 1));
    expect(s.players.troupe.preparedPlans.some((p) => p.cardId === db.cards.find((c) => c.rulesName === 'A Rest Before Dawn')!.id)).toBe(true);
  });
});

describe('hand Plan pricing', () => {
  it('pays printed cost + Costly 1 and allows only one hand Plan per Night', () => {
    const s0 = toCommit();
    const sit = s0.situations.find((x) => x.id === s0.night!.targetSituationId)!;
    const def = db.getSituation(sit.definitionId);
    const panel = def.positions[sit.position - 1]!;
    const stage = s0.night!.stage;
    const route = { route: (['A','B'] as const).find((r) => !panel.routes[stage][r].closed)! };
    const leader = s0.players.troupe.creatures.find((c) => s0.night!.party.includes(c.id))!;
    const card = db.cards.find((c) => c.rulesName === 'The Account Comes Due')!;
    let s = s0;
    s.players.world.hand.push(card.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: route.route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const before = s.players.world.resources.supplies;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card.id }, 'world');
    expect(s.players.world.resources.supplies).toBe(before - (Number(card.cost ?? 0) + 1));
    expect(s.night?.handPlanPlayed).toBe(true);
  });
});

const toDuskLocal = (state: GameState): GameState => {
  let s = state;
  while (s.phase.kind === 'day') s = apply(s, { type: 'Pass' });
  while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
    for (const seat of ['troupe', 'world'] as Seat[]) {
      const hand = s.players[seat].hand;
      if (hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: hand.slice(0, hand.length - 7) }, seat);
    }
  }
  return s;
};

describe('raise-type requirement interventions', () => {
  it('An Unstable Working raises an existing Magic clause rather than adding one', () => {
    // Find a live route with a Magic requirement and commit to that Situation.
    let base = started();
    const candidates: { sitId: string; route: 'A' | 'B'; stage: 'approach' | 'undertaking' | 'securing'; original: number }[] = [];
    for (const sit of base.situations) {
      const def = db.getSituation(sit.definitionId);
      const panel = def.positions[sit.position - 1]!;
      const stage = 'approach' as const;
      for (const route of ['A','B'] as const) {
        if (panel.routes[stage][route].closed) continue;
        const magic = panel.routes[stage][route].capabilities.find((c) => c.capability === 'magic');
        if (magic) candidates.push({ sitId: sit.id, route, stage, original: magic.level });
      }
    }
    expect(candidates.length).toBeGreaterThan(0);
    const target = candidates[0]!;
    let s = toDuskLocal(base);
    const party = s.players.troupe.creatures.filter((c: any) => ['tomas','bran','caterina','aelia'].includes(c.definitionId)).slice(0, 3).map((c: any) => c.id);
    s = apply(s, { type: 'CommitEndeavour', situationId: target.sitId, party, carried: [] }, 'troupe');
    const leader = s.players.troupe.creatures.find((c: any) => s.night!.party.includes(c.id))!;
    const card = db.cards.find((c) => c.rulesName === 'An Unstable Working')!;
    s.players.world.hand.push(card.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: target.route, leaderId: leader.id } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card.id }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const magic = s.pending.attempt?.requirements.find((c) => c.capability === 'magic');
    expect(magic?.level).toBe(target.original + 1);
    expect(s.pending.attempt?.intervention?.addClauses).toHaveLength(0);
  });
});
