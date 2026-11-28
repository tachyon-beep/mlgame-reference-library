/**
 * Round-3 engine fixes (F-ENG): malformed-command fuzz (L-07), Night Intel location (ENG-09), Unique powers through
 * recovery/Relocate (ENG-08), forced-choice turn owner (ENG-13), reclaimed revealed Plans (ENG-16), Day Plan event
 * order (ENG-17), actor inference and replay (ENG-12/L-13), Ping (ENG-20).
 */
import { describe, expect, it } from 'vitest';
import { advanceAftermath } from '../src/phases.ts';
import { legalCommands, project, reduce, replay, type Command, type GameState, type PermanentRef, type Seat } from '../src/index.ts';
import { OPTS, apply, attempt, card, committed, ctx, db, fresh, started, submitNeeded, toDusk } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';

// ------------------------------------------------------------------ L-07 fuzz

function rng(seed: number) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const COMMAND_TYPES = [
  'StartGame', 'PlaceOpeningSpecialist', 'FinishOpeningPlacement', 'DayAction', 'Pass', 'SpendIntel', 'ChooseDawnRefill',
  'PlaceReservedPermanents', 'RecoveryPlanDestinations', 'SubmitDiscards', 'CommitEndeavour', 'DeclineEndeavour',
  'AftermathChoice', 'NightAction', 'FinishStep1bIntel', 'DeclineIntervention', 'DeclareIntervention',
  'ResolveForcedChoice', 'DeclineReply', 'InvokeReply', 'AllocateSources', 'ConcedeOrFail', 'ConcedeMatch', 'Ping',
];
const FIELDS = ['action', 'choice', 'kind', 'situationId', 'profileId', 'face', 'itemId', 'queueCardId', 'assignments', 'cardIds',
  'party', 'carried', 'sourceKind', 'sourceId', 'payment', 'choices', 'option', 'planId', 'capability', 'targetId',
  'leaderCapability', 'assistantId', 'boost', 'route', 'leaderId', 'personId', 'mode', 'creatureId', 'powerId', 'pieceId',
  'destinationSituationId', 'holdingId', 'placements', 'pointIds', 'situationIds', 'grogPair', 'permanentId', 'stage'];
const KINDS = ['GainSupplies', 'DrawCard', 'PreparePlan', 'ReclaimPlan', 'PlayDayPlan', 'DeployCard', 'HireGrog', 'Reconnoitre',
  'Distil', 'Rest', 'Disperse', 'SteerSituation', 'IntroduceSituation', 'RelocatePiece', 'ContainPower', 'DemobilisePower',
  'RecruitSpecialist', 'SealRoute', 'SpendIntel', 'Challenge', 'Regroup', 'WorkAnchor', 'Withdraw', 'discharge', 'endStep1',
  'troupeReward', 'worldRewards', 'cap', 'sacrifice', 'UnknownKind'];

function junk(r: () => number, depth = 0): unknown {
  const pick = Math.floor(r() * 12);
  switch (pick) {
    case 0: return null;
    case 1: return undefined;
    case 2: return Math.floor(r() * 2000) - 1000;
    case 3: return r() < 0.5;
    case 4: return '';
    case 5: return 'x'.repeat(Math.floor(r() * 5));
    case 6: return depth > 2 ? [] : [junk(r, depth + 1), junk(r, depth + 1)];
    case 7: return depth > 2 ? {} : { [FIELDS[Math.floor(r() * FIELDS.length)]!]: junk(r, depth + 1), kind: KINDS[Math.floor(r() * KINDS.length)] };
    case 8: return NaN;
    case 9: return { length: 3 };
    case 10: return ['a', 'b'];
    default: return KINDS[Math.floor(r() * KINDS.length)];
  }
}

/** Corrupt a well-formed command: drop, null, retype or add fields (also inside the nested action/choice). */
function mutate(r: () => number, command: Command): unknown {
  const c: any = structuredClone(command);
  const target = (c.action && typeof c.action === 'object' && r() < 0.6) ? c.action : (c.choice && typeof c.choice === 'object' && r() < 0.6) ? c.choice : c;
  const keys = Object.keys(target).filter((k) => k !== 'type');
  const op = Math.floor(r() * 4);
  const key = keys.length && op < 3 ? keys[Math.floor(r() * keys.length)]! : FIELDS[Math.floor(r() * FIELDS.length)]!;
  if (op === 0) delete target[key];
  else if (op === 1) target[key] = null;
  else target[key] = junk(r);
  return c;
}

function fuzzStates(): { name: string; state: GameState }[] {
  const day = started();
  const dusk = submitNeeded(toDusk(started()));
  const night = committed();
  const leader = night.players.troupe.creatures.find((c) => night.night!.party.includes(c.id))!;
  const sit = night.situations.find((x) => x.id === night.night!.targetSituationId)!;
  const panel = db.getSituation(sit.definitionId).positions[sit.position - 1]!;
  const route = (['A', 'B'] as const).find((x) => !panel.routes[night.night!.stage][x].closed) ?? 'A';
  const step1b = attempt(night, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
  const aftermath = attempt(night, { type: 'NightAction', action: { kind: 'Withdraw', personId: leader.id } }, 'troupe');
  return [
    { name: 'setup', state: fresh() },
    { name: 'day', state: day },
    { name: 'dusk', state: dusk },
    { name: 'night', state: night },
    ...(step1b.ok ? [{ name: 'step1b', state: step1b.state }] : []),
    ...(aftermath.ok ? [{ name: 'after-withdraw', state: aftermath.state }] : []),
  ];
}

describe('L-07 malformed commands never throw and never touch the input state', () => {
  it('repro payloads from the engine review are refused, not thrown', () => {
    const s = started();
    expectRejected(reduce(ctx, s, { type: 'DayAction' } as any, 'world'), 'ILLEGAL_COMMAND', 'command.action must be an object');
    expectRejected(reduce(ctx, s, { type: 'DayAction', action: null } as any, 'world'), 'ILLEGAL_COMMAND', 'command.action must be an object');
    expectRejected(reduce(ctx, s, { type: 'DayAction', action: { kind: 'UnknownKind' } } as any, 'world'), 'ILLEGAL_COMMAND', 'command.action.kind must be one of');
    expectRejected(reduce(ctx, s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: 3, situationId: 's' } } as any, 'world'), 'ILLEGAL_COMMAND', 'command.action.cardId must be a string');
    expectRejected(reduce(ctx, s, { type: 'SubmitDiscards', cardIds: [1] } as any, 'world'), 'ILLEGAL_COMMAND', 'command.cardIds must be an array of strings');
    expectRejected(reduce(ctx, s, null as any, 'world'), 'ILLEGAL_COMMAND', 'expected an object');
    expectRejected(reduce(ctx, s, [] as any, 'world'), 'ILLEGAL_COMMAND', 'expected an object');
    expectRejected(reduce(ctx, s, { type: 'Nope' } as any, 'world'), 'UNKNOWN_COMMAND', 'Unknown command');
    expectRejected(reduce(ctx, s, { type: 'Pass' }, 'spectator' as any), 'NOT_YOUR_TURN', 'Unknown actor seat');
  });

  it('extra keys on a well-formed command are tolerated', () => {
    const s = started();
    const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'GainSupplies', extra: 1 }, junk: [null] } as any, 'world');
    expect(r.ok).toBe(true);
  });

  it('random and mutated payloads for every command type in several phases', () => {
    const r = rng(0x5eed);
    let runs = 0;
    let accepted = 0;
    for (const { name, state } of fuzzStates()) {
      const snapshot = structuredClone(state);
      const legal = (['troupe', 'world'] as Seat[]).flatMap((seat) => legalCommands(ctx, state, seat).flatMap((d) => d.input?.example ? [d.input.example as Command] : []));
      const payloads: unknown[] = [];
      for (const type of COMMAND_TYPES) {
        payloads.push({ type }, { type, extra: 1 });
        for (let i = 0; i < 25; i++) {
          const p: any = { type };
          const n = Math.floor(r() * 4);
          for (let k = 0; k < n; k++) p[FIELDS[Math.floor(r() * FIELDS.length)]!] = junk(r);
          payloads.push(p);
        }
      }
      for (const cmd of legal) for (let i = 0; i < 30; i++) payloads.push(mutate(r, cmd));
      for (let i = 0; i < 40; i++) payloads.push(junk(r));
      for (const payload of payloads) {
        for (const actor of ['troupe', 'world', undefined] as (Seat | undefined)[]) {
          runs++;
          let result;
          try { result = reduce(ctx, state, payload as Command, actor); }
          catch (e) { throw new Error(`[${name}] reduce threw for ${JSON.stringify(payload)} actor=${actor}: ${(e as Error).message}`); }
          if (!result.ok) {
            expect(result.state, `[${name}] rejection must return the input state`).toBe(state);
            expect(result.events).toEqual([]);
            expect(typeof result.error.code).toBe('string');
          } else accepted++;
        }
      }
      expect(state, `[${name}] input state mutated by fuzzing`).toEqual(snapshot);
    }
    expect(runs).toBeGreaterThan(5000);
    expect(accepted).toBeGreaterThan(0);
  });
});

// ------------------------------------------------------------------ ENG-09

describe('ENG-09 Night step-1b Intel is spent only at the active Situation', () => {
  it('refuses a non-active Situation and accepts the active one', () => {
    let s = committed();
    const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const panel = db.getSituation(sit.definitionId).positions[sit.position - 1]!;
    const route = (['A', 'B'] as const).find((x) => !panel.routes[s.night!.stage][x].closed)!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
    expect(s.pending.attempt?.step).toBe('1b');
    const other = s.situations.find((x) => x.live && x.id !== sit.id)!;
    const def = card('The Loud Alderman');
    for (const [x, id] of [[other, 'fd-other'], [s.situations.find((y) => y.id === sit.id)!, 'fd-active']] as const) {
      x.zone.support.push({ kind: 'specialist', id, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
      s.players.troupe.resources.intelBySituation[x.id] = 1;
    }
    const before = structuredClone(s);
    expectRejected(attempt(s, { type: 'SpendIntel', situationId: other.id, itemId: 'fd-other' }, 'troupe'), 'ILLEGAL_TARGET', 'only at the active Situation');
    expect(s).toEqual(before);
    const ok = apply(s, { type: 'SpendIntel', situationId: sit.id, itemId: 'fd-active' }, 'troupe');
    expect(ok.situations.find((x) => x.id === sit.id)!.zone.support.find((p) => p.id === 'fd-active')!.face).toBe('up');
  });
});

// ------------------------------------------------------------------ ENG-08

function powerRef(id: string, name: string, extra: Record<string, unknown> = {}) {
  const def = card(name);
  return { kind: 'power' as const, id, definitionId: def.id, rulesName: def.rulesName, controller: 'world' as const, owner: 'world' as const, face: 'up' as const, isToken: true, strain: 0 as const, broken: false, used: false, driveFired: false, attached: [], ...extra };
}

describe('ENG-08 Unique powers: recovery and Relocate respect same-name uniqueness (manual ch. 12)', () => {
  it('recovery cannot send a reserved power to a zone while a same-name power is in play', () => {
    const s = started();
    for (const x of s.situations) x.zone.powerSlot = null;
    s.reserve.push(powerRef('res-bell', 'The Watching Bell'));
    s.recoveryDue = true;
    s.phase = { kind: 'aftermath', stage: 'start' } as any;
    s.activeSeat = 'world';
    s.aftermath = { step: 8, phase: 8, declined: true, targetOutcome: null, capturedWorldConcluded: [], provisionalHoldSituationIds: [], pendingTroupeRewards: [], pendingWorldRewards: [], sacrificed: [], decision: null };
    advanceAftermath(ctx, s, []);
    expect(s.phase.kind).toBe('dawn');
    const live = s.situations.filter((x) => x.live);
    live[0]!.zone.powerSlot = powerRef('bell-copy', 'The Watching Bell', { assignedTo: live[0]!.id });
    expectRejected(attempt(s, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: 'res-bell', situationId: live[1]!.id }] }, 'world'), 'ILLEGAL_COMMAND', 'Another power with that name');
    // A different name is still placeable.
    live[0]!.zone.powerSlot = powerRef('other', 'The Crooked Man', { assignedTo: live[0]!.id });
    const ok = apply(s, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: 'res-bell', situationId: live[1]!.id }] }, 'world');
    expect(ok.situations.find((x) => x.id === live[1]!.id)!.zone.powerSlot?.id).toBe('res-bell');
  });

  it('Relocate cannot move a reserved power into play while a same-name power is in play', () => {
    const s = started();
    expect(s.activeSeat).toBe('world');
    for (const x of s.situations) x.zone.powerSlot = null;
    const live = s.situations.filter((x) => x.live);
    live[0]!.zone.powerSlot = powerRef('bell-a', 'The Watching Bell', { assignedTo: live[0]!.id });
    s.reserve.push(powerRef('bell-b', 'The Watching Bell'));
    s.players.world.resources.supplies = 10;
    expectRejected(attempt(s, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: 'bell-b', destinationSituationId: live[1]!.id } }, 'world'), 'ILLEGAL_COMMAND', 'Another power with that name');
    // Moving the in-play copy itself is not blocked by its own name (only by the other copy in reserve).
    s.reserve = [];
    const ok = apply(s, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: 'bell-a', destinationSituationId: live[1]!.id } }, 'world');
    expect(ok.situations.find((x) => x.id === live[1]!.id)!.zone.powerSlot?.id).toBe('bell-a');
  });
});

// ------------------------------------------------------------------ ENG-13

describe('ENG-13 the Troupe holds the turn at a forced choice (step 2b)', () => {
  it('activeSeat is troupe once the forced choice opens', () => {
    const s = committed();
    s.night!.stage = 'securing'; s.night!.stageIndex = 2;
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    sit.zone.powerSlot = powerRef('river', 'The River Keeps Its Price', { isToken: false });
    s.players.world.resources.supplies = 10;
    const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
    let n = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: leader.id } }, 'troupe');
    n = apply(n, { type: 'FinishStep1bIntel' }, 'troupe');
    expect(n.activeSeat).toBe('world');
    n = apply(n, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'river', payment: 'safe' }, 'world');
    expect(n.pending.attempt?.step).toBe('2b');
    expect(n.activeSeat).toBe('troupe');
    // And an actor-less call now defaults to the right seat.
    expect(reduce(ctx, n, { type: 'ResolveForcedChoice', option: 'raise-force' }).ok).toBe(true);
  });
});

// ------------------------------------------------------------------ ENG-16 / ENG-17

function troupeTurn(s: GameState): GameState { return s.activeSeat === 'world' ? apply(s, { type: 'Pass' }, 'world') : s; }
const nightPlan = () => db.cardsByFamily('troupePlan').find((c) => ['reply', 'intervention'].includes(String((c.window as any)?.kind)))!;

describe('ENG-16 a revealed Plan reclaimed to hand keeps its public identity (CORE-036)', () => {
  function revealedPrepared() {
    let s = troupeTurn(started());
    const plan = nightPlan();
    s.players.troupe.hand = [plan.id];
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
    s.players.troupe.preparedPlans[0]!.knownIdentity = true;
    return { s: troupeTurn(s), plan };
  }

  it('the World still sees the card after ReclaimPlan; the event names it', () => {
    const { s, plan } = revealedPrepared();
    const instanceId = s.players.troupe.preparedPlans[0]!.instanceId!;
    const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: instanceId } }, 'troupe');
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.state.players.troupe.revealedHand).toEqual([plan.id]);
    const worldView = project(r.state, 'world');
    expect(worldView.players.troupe.hand).toEqual([]);
    expect(worldView.players.troupe.revealedHand).toEqual([plan.id]);
    expect(r.events.find((e) => e.type === 'PlanReclaimed')!.payload).toMatchObject({ planId: instanceId, definitionId: plan.id });
  });

  it('a hidden Plan reclaimed stays hidden', () => {
    const { s } = revealedPrepared();
    s.players.troupe.preparedPlans[0]!.knownIdentity = false;
    const r = apply(s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: s.players.troupe.preparedPlans[0]!.instanceId! } }, 'troupe');
    expect(r.players.troupe.revealedHand ?? []).toEqual([]);
    expect(r.log.events.at(-1)!.payload).not.toHaveProperty('definitionId');
  });

  it('the public mark leaves with the card; re-preparing it keeps the identity known', () => {
    const { s, plan } = revealedPrepared();
    let r = apply(s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: s.players.troupe.preparedPlans[0]!.instanceId! } }, 'troupe');
    r = troupeTurn(r);
    r = apply(r, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: r.situations[1]!.id } }, 'troupe');
    expect(r.players.troupe.revealedHand).toEqual([]);
    expect(r.players.troupe.preparedPlans[0]!.knownIdentity).toBe(true);
    expect(project(r, 'world').players.troupe.preparedPlans[0].cardId).toBe(plan.id);
  });

  it('a revealed copy discarded at Dusk drops out of revealedHand (sub-multiset of hand)', () => {
    const { s, plan } = revealedPrepared();
    let r = apply(s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: s.players.troupe.preparedPlans[0]!.instanceId! } }, 'troupe');
    r.players.troupe.hand = [plan.id, ...Array(8).fill(card('Word from Both Banks').id)];
    r = toDusk(r);
    expect(r.phase).toMatchObject({ kind: 'dusk', stage: 'discard' });
    expect(r.players.troupe.revealedHand).toEqual([plan.id]);
    r = apply(r, { type: 'SubmitDiscards', cardIds: [plan.id, card('Word from Both Banks').id] }, 'troupe');
    expect(r.players.troupe.revealedHand).toEqual([]);
  });
});

describe('DEC-ENGINE-21 public exits take the revealed copy first (manual ch. 3: face up "until it is played or discarded")', () => {
  it('Dusk discard of one of two copies drops the revealed mark — but only when discards are revealed together', () => {
    let s = troupeTurn(started());
    const plan = nightPlan();
    const filler = card('Word from Both Banks').id;
    s.players.troupe.hand = [plan.id, plan.id, ...Array(6).fill(filler)];
    s.players.troupe.revealedHand = [plan.id];
    s.players.world.hand = [...s.players.world.hand, ...Array(9).fill(s.players.world.hand[0] ?? filler)].slice(0, 9);
    s = toDusk(s);
    expect(s.phase).toMatchObject({ kind: 'dusk', stage: 'discard' });
    s = apply(s, { type: 'SubmitDiscards', cardIds: [plan.id] }, 'troupe');
    // The World has not submitted: its view must not reveal which card the Troupe chose.
    expect(s.players.troupe.revealedHand).toEqual([plan.id]);
    expect(project(s, 'world').players.troupe.revealedHand).toEqual([plan.id]);
    expect(project(s, 'world').pending.dusk?.revealedAfter?.troupe).toBeUndefined();
    s = submitNeeded(s);
    expect(s.players.troupe.hand.filter((c) => c === plan.id)).toHaveLength(1);
    expect(s.players.troupe.revealedHand).toEqual([]);
    expect(s.pending.dusk?.revealedAfter).toBeUndefined();
  });

  it('Dusk discard of the only revealed copy stays visible until discards are revealed together', () => {
    let s = troupeTurn(started());
    const plan = nightPlan();
    const filler = card('Word from Both Banks').id;
    s.players.troupe.hand = [plan.id, ...Array(7).fill(filler)];
    s.players.troupe.revealedHand = [plan.id];
    s.players.world.hand = [...s.players.world.hand, ...Array(9).fill(s.players.world.hand[0] ?? filler)].slice(0, 9);
    s = toDusk(s);
    expect(s.phase).toMatchObject({ kind: 'dusk', stage: 'discard' });
    s = apply(s, { type: 'SubmitDiscards', cardIds: [plan.id] }, 'troupe');
    expect(s.pending.dusk?.submitted).toMatchObject({ troupe: true, world: false });
    expect(project(s, 'world').players.troupe.revealedHand).toEqual([plan.id]);
    expect(project(s, 'world').pending.dusk?.revealedAfter?.troupe).toBeUndefined();
    s = submitNeeded(s);
    expect(s.players.troupe.hand).not.toContain(plan.id);
    expect(s.players.troupe.revealedHand).toEqual([]);
  });

  it('a Reply played from hand with a revealed and a hidden copy takes the revealed one', () => {
    let s = committed();
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    const negate = card('The Apparatus Is Seized');
    s.players.world.hand.push(negate.id);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: negate.id }, 'world');
    const cancel = card('The Answer Already Sent');
    s.players.troupe.hand.push(cancel.id, cancel.id);
    s.players.troupe.revealedHand = [cancel.id];
    s.players.troupe.resources.supplies = 10;
    const r = reduce(ctx, s, { type: 'InvokeReply', planId: cancel.id }, 'troupe');
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.state.players.troupe.hand.filter((c) => c === cancel.id)).toHaveLength(1);
    expect(r.state.players.troupe.revealedHand).toEqual([]);
  });

  it('Prepare (a hidden exit) still uses the hidden copy first', () => {
    let s = troupeTurn(started());
    const plan = nightPlan();
    s.players.troupe.hand = [plan.id, plan.id];
    s.players.troupe.revealedHand = [plan.id];
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
    expect(s.players.troupe.revealedHand).toEqual([plan.id]);
    expect(s.players.troupe.preparedPlans[0]!.knownIdentity).toBe(false);
  });
});

describe('Relocate checks the destination before payment', () => {
  it('a same-name power elsewhere is reported even when the World cannot afford the price', () => {
    const s = started();
    const w = s.activeSeat === 'world' ? s : apply(s, { type: 'Pass' }, 'troupe');
    const power = db.cardsByFamily('worldPower')[0]!;
    const mk = (id: string, assignedTo?: string): PermanentRef => ({ kind: 'power', id, definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, assignedTo, strain: 0, broken: false, used: false, driveFired: false, attached: [] });
    w.situations[0]!.zone.powerSlot = mk('pw-a', w.situations[0]!.id);
    w.reserve.push(mk('pw-b'));
    w.situations[1]!.zone.powerSlot = null;
    w.players.world.resources.supplies = 0;
    const r = attempt(w, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: 'pw-b', destinationSituationId: w.situations[1]!.id } }, 'world');
    expectRejected(r, 'ILLEGAL_COMMAND', 'Another power with that name is in play or reserve.');
  });
});

describe('ENG-17 PlayDayPlan events follow CORE-037: DayPlanPlayed -> effect events -> CardDiscarded', () => {
  it('orders the stream', () => {
    const s = troupeTurn(started());
    const def = card('The Loud Alderman');
    s.situations[0]!.zone.support.push({ kind: 'specialist', id: 'fd-a', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
    s.situations[1]!.zone.support.push({ kind: 'specialist', id: 'fd-c', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
    s.players.troupe.hand.push(card('Word from Both Banks').id);
    s.players.troupe.resources.supplies = 10;
    const r = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card('Word from Both Banks').id, choices: { targetIds: ['fd-a', 'fd-c'] } } }, 'troupe');
    const types = r.log.events.slice(s.log.events.length).map((e) => e.type);
    const played = types.indexOf('DayPlanPlayed');
    const revealed = types.indexOf('ItemRevealed');
    const discarded = types.indexOf('CardDiscarded');
    expect(played).toBeGreaterThanOrEqual(0);
    expect(revealed).toBeGreaterThan(played);
    expect(discarded).toBeGreaterThan(types.lastIndexOf('ItemRevealed'));
    expect(types).toEqual(['DayActionTaken', 'DayPlanPlayed', 'ItemRevealed', 'ItemRevealed', 'CardDiscarded', 'TurnStarted']);
    const seqs = r.log.events.map((e) => e.seq);
    expect(new Set(seqs).size).toBe(seqs.length);
  });
});

// ------------------------------------------------------------------ ENG-12 / L-13 / ENG-20

describe('ENG-12/L-13 actor inference and replay', () => {
  it('seat-ambiguous commands need an explicit actor', () => {
    const s = started();
    expectRejected(reduce(ctx, s, { type: 'ConcedeMatch' }), 'NOT_YOUR_TURN', 'the acting seat must be given');
    expectRejected(reduce(ctx, s, { type: 'SubmitDiscards', cardIds: [] }), 'NOT_YOUR_TURN', 'the acting seat must be given');
    expectRejected(reduce(ctx, s, { type: 'RecoveryPlanDestinations', assignments: [] }), 'NOT_YOUR_TURN', 'the acting seat must be given');
    expect(reduce(ctx, s, { type: 'ConcedeMatch' }, 'troupe').ok).toBe(true);
  });

  it('an actor-less AftermathChoice belongs to the owner of the open decision (Troupe reward discard)', () => {
    const s = started();
    s.phase = { kind: 'aftermath', stage: 'start' } as any;
    s.aftermath = { step: 4, phase: 4, declined: false, targetOutcome: null, capturedWorldConcluded: [], provisionalHoldSituationIds: [], pendingTroupeRewards: [], pendingWorldRewards: [], sacrificed: [], decision: { kind: 'troupeReward', rewardDefinitionId: db.cardsByFamily('holding')[0]!.id, holdingIds: [] } };
    const r = reduce(ctx, s, { type: 'AftermathChoice', choice: { kind: 'troupeReward' } });
    expect(r.ok).toBe(true);
    expectRejected(reduce(ctx, s, { type: 'AftermathChoice', choice: { kind: 'troupeReward' } }, 'world'), 'NOT_YOUR_TURN', 'Not your Aftermath decision');
  });

  it('replay() accepts {command, actor} steps (and mixed bare commands)', () => {
    const steps = [
      { command: { type: 'FinishOpeningPlacement' } as Command, actor: 'world' as Seat },
      { type: 'Pass' } as Command,
      { command: { type: 'ConcedeMatch' } as Command, actor: 'troupe' as Seat },
    ];
    const out = replay(db, OPTS, steps);
    expect(out.state.meta.status).toBe('ended');
    expect(() => replay(db, OPTS, [{ type: 'FinishOpeningPlacement' }, { type: 'ConcedeMatch' }])).toThrow(/NOT_YOUR_TURN/);
  });
});

describe('ENG-20 Ping', () => {
  it('returns no events and the same state', () => {
    const s = started();
    const r = reduce(ctx, s, { type: 'Ping' });
    expect(r.ok).toBe(true);
    expect(r.events).toEqual([]);
    expect(r.state).toBe(s);
  });
});
