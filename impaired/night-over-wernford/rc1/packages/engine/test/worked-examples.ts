/**
 * RC1.0 Part Two worked examples (manual.md "Part Two: Worked Examples"), played through `reduce`.
 *
 * Each example starts from the earliest practical state. Where the manual begins mid-game, the
 * board position is hand-built and every such shortcut is called out in a `SHORTCUT:` comment;
 * everything after that point — Day actions, Dusk Intel and commitment, every beat, intervention,
 * Reply, allocation, concession and the Aftermath — is a real command. Every outcome the manual
 * text states is asserted. Bound as vectors V-CORE-055 (Example 3), V-CORE-056 (Example 1),
 * V-CORE-057 and AFT-VEC-040 (Example 2); Example 4's positions are exercised by `example4*`.
 */
import { expect } from 'vitest';
import { apply, attempt, ctx, db, started } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { legalCommands, type Command, type GameEvent, type GameState, type PermanentRef, type Seat, type SituationState } from '../src/index.ts';

// ------------------------------------------------------------------ helpers

export const crew = (s: GameState, defId: string): PermanentRef => s.players.troupe.creatures.find((c) => c.definitionId === defId)!;
const crewId = (defId: string) => `crew-${defId}`;
const sitById = (s: GameState, id: string): SituationState => s.situations.find((x) => x.id === id)!;
/** Events appended since `from` (a state earlier in the same line of play). */
export const since = (from: GameState, to: GameState): GameEvent[] => to.log.events.filter((e) => e.seq >= from.log.seq);
const types = (events: GameEvent[]) => events.map((e) => e.type);
const find = (events: GameEvent[], type: string, match: Record<string, unknown> = {}) => events.find((e) => e.type === type && Object.entries(match).every(([k, v]) => JSON.stringify(e.payload[k]) === JSON.stringify(v)));

function situation(defId: string, id: string, position: number, creationOrder: number, extra: Partial<SituationState> = {}): SituationState {
  const def = db.getSituation(defId);
  return { id, definitionId: def.id, position, creationOrder, tier: def.tier, seals: [], holdMarker: 'unused', fundingMarker: 'unused', intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true, ...extra };
}
function worldPiece(kind: PermanentRef['kind'], defId: string, id: string, at: string, extra: Partial<PermanentRef> = {}): PermanentRef {
  const def = db.getCard(defId);
  const base: PermanentRef = { kind, id, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: at, used: false };
  if (kind === 'power') Object.assign(base, { strain: 0, broken: false, driveFired: false, attached: [] });
  return { ...base, ...extra };
}
/** A World grog token hired from / arrived for the named World holding (its definitionId is the holding's). */
function worldGrog(holdingId: string, id: string, at: string): PermanentRef {
  const holding = db.getCard(holdingId);
  return { kind: 'grog', id, definitionId: holding.id, rulesName: String((holding.grogProfile as any)?.name ?? 'grog'), controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: at, boundTo: at, used: false };
}
function tool(defId: string, id: string): PermanentRef {
  const def = db.getCard(defId);
  return { kind: 'tool', id, definitionId: def.id, rulesName: def.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: false, used: false };
}
/** Put specific cards on top of a deck (remaining copies keep their order). */
function stack(deck: string[], top: string[]): string[] {
  const rest = [...deck];
  for (const id of top) { const i = rest.indexOf(id); if (i >= 0) rest.splice(i, 1); }
  return [...top, ...rest];
}
/** Day → Dusk: both seats pass in turn. */
export function passDay(s: GameState): GameState {
  let next = s;
  while (next.phase.kind === 'day') next = apply(next, { type: 'Pass' }, next.activeSeat!);
  return next;
}
/** Close Aftermath step 1 without discharging. */
function endStep1(s: GameState): GameState {
  return s.phase.kind === 'aftermath' && s.aftermath?.step === 1 && !s.aftermath.decision ? apply(s, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world') : s;
}
/** Dawn: choose the first refill each time; place reserved permanents and Plans nowhere. */
function settleDawn(s: GameState): GameState {
  let next = s;
  for (let guard = 0; guard < 20 && next.phase.kind === 'dawn'; guard++) {
    if (next.phase.stage === 'refill') next = apply(next, { type: 'ChooseDawnRefill', queueCardId: next.queue[0]! }, 'world');
    else if (next.pending.recovery && !next.pending.recovery.placed) next = apply(next, { type: 'PlaceReservedPermanents', assignments: next.reserve.map((r) => ({ permanentId: r.id, situationId: null })) }, 'world');
    else if (next.pending.recovery) {
      const seat = (['troupe', 'world'] as Seat[]).find((x) => next.pending.recovery!.plans[x] === null)!;
      next = apply(next, { type: 'RecoveryPlanDestinations', assignments: next.players[seat].preparedPlans.filter((p) => p.mode === 'unbound').map((p) => ({ planId: p.instanceId ?? p.cardId, situationId: null })) }, seat);
    } else break;
  }
  return next;
}
/** Day → Dusk → Decline → Aftermath (no discharge) → next Day. */
export function declineCycle(s: GameState): GameState {
  let next = passDay(s);
  next = apply(next, { type: 'DeclineEndeavour' }, 'troupe');
  next = endStep1(next);
  return settleDawn(next);
}
/** Declare a Challenge and close step 1b: the World's intervention window is open. */
function challenge(s: GameState, route: 'A' | 'B', leader: string): GameState {
  const declared = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: crewId(leader) } }, 'troupe');
  return apply(declared, { type: 'FinishStep1bIntel' }, 'troupe');
}
const declineBoth = (s: GameState) => apply(apply(s, { type: 'DeclineIntervention' }, 'world'), { type: 'DeclineReply' }, 'troupe');
const intervene = (s: GameState, sourceKind: any, sourceId: string, extra: Partial<Extract<Command, { type: 'DeclareIntervention' }>> = {}): GameState => apply(s, { type: 'DeclareIntervention', sourceKind, sourceId, ...extra } as Command, 'world');

// ================================================================== Example 1

const SCRIPTORIUM = 'below-the-drowned-scriptorium';

/**
 * Example 1 "The drowned records": from the end of cycle 1 through the Dawn drift to III, the
 * cycle-2 Day (Reconnoitre, World Prepare), Dusk, the five beats and the Aftermath.
 */
export function example1Setup(): GameState {
  let s = started();
  // SHORTCUT: the board at the end of the cycle-1 Day is hand-built — only the Scriptorium is live
  // (at II, no route sealed, Hold unused) with the seed Custodian face up at Strain 0 in its slot;
  // its II River grog "was Dispersed on an earlier Day", so its zone holds no other creature; no
  // queue, so no refill or other panel changes requirements or prices ("no other panel or effect").
  // The two carried tools were deployed earlier. Hands and deck tops are fixed so that the cycle-2
  // Dawn draw completes the hands named at Dusk.
  s.situations = [situation(SCRIPTORIUM, 'scriptorium', 2, 1, { zone: { powerSlot: worldPiece('power', 'custodian-under-water', 'custodian', 'scriptorium'), support: [], holding: null } })];
  s.queue = [];
  s.equipment = [tool('quiet-passage-kit', 'quiet-kit'), tool('shoring-frame-and-tackle', 'shoring')];
  s.players.troupe.hand = ['the-answer-already-sent', 'measure-twice-descend-once'];
  s.players.troupe.deck = stack(s.players.troupe.deck, ['take-my-place-at-the-winch']);
  s.players.world.hand = ['the-apparatus-is-seized'];
  s.players.world.deck = stack(s.players.world.deck, ['the-sanctuary-has-conditions']);
  s.players.troupe.resources.supplies = 2; // +3 at the cycle-2 Dawn = 5 at Dusk
  s.players.world.resources.supplies = 2; // +3 at Dawn, −2 for the Prepare = 3 at Dusk
  for (const c of s.players.troupe.creatures) c.fatigue = null;
  return s;
}

/** Cycle 1 closes; Dawn drifts the Scriptorium II → III; the cycle-2 Day; Dusk Intel and declaration. */
export function example1ToNight(): GameState {
  let s = example1Setup();
  s = declineCycle(s);
  expect(s.meta.cycle).toBe(2);
  const sit = sitById(s, 'scriptorium');
  expect(sit.position).toBe(3); // "drifted from II to III this Dawn"
  expect(s.log.events.some((e) => e.type === 'SituationDrifted' && e.payload.situationId === 'scriptorium' && e.payload.from === 2 && e.payload.to === 3)).toBe(true);
  expect(sit.zone.support).toEqual([]); // III prints no arrival
  // At III only the hard routes are open (tight threshold).
  const panel = db.getSituation(SCRIPTORIUM).positions[2]!;
  expect(panel.routes.approach.A.capabilities).toEqual([{ capability: 'lockwork', level: 3 }, { capability: 'stealth', level: 1 }]);
  expect(panel.routes.undertaking.A.capabilities).toEqual([{ capability: 'lore', level: 3 }]);
  expect(panel.routes.securing.A.capabilities).toEqual([{ capability: 'force', level: 3 }, { capability: 'lore', level: 1 }]);
  for (const st of ['approach', 'undertaking', 'securing'] as const) expect(panel.routes[st].B.closed).toBe(true);
  expect(sit.holdMarker).toBe('unused');
  expect(sit.zone.powerSlot).toMatchObject({ id: 'custodian', face: 'up', strain: 0, used: false });

  // Cycle-2 Day (the Troupe opens even cycles): "the Troupe Reconnoitred there for 1 Intel" with a
  // crew member who stays home (Martin), and "the World prepared a Plan face down at the Scriptorium (P1)".
  expect(s.activeSeat).toBe('troupe');
  s = apply(s, { type: 'DayAction', action: { kind: 'Reconnoitre', creatureId: crewId('martin'), situationId: 'scriptorium', mode: 'intel' } }, 'troupe');
  s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: 'the-apparatus-is-seized', situationId: 'scriptorium' } }, 'world');
  const p1 = s.players.world.preparedPlans[0]!;
  expect(p1).toMatchObject({ marker: 1, mode: 'placed', situationId: 'scriptorium', knownIdentity: false });
  s = passDay(s);

  // Dusk position.
  expect(s.phase).toMatchObject({ kind: 'dusk', stage: 'intel' });
  expect(s.players.troupe.resources.supplies).toBe(5);
  expect(s.players.troupe.hand.sort()).toEqual(['measure-twice-descend-once', 'take-my-place-at-the-winch', 'the-answer-already-sent']);
  expect(s.players.world.resources.supplies).toBe(3);
  expect(s.players.world.hand).toEqual(['the-sanctuary-has-conditions']);
  expect(s.players.troupe.resources.intelBySituation.scriptorium).toBe(1);
  expect(s.covenant.holdings).toHaveLength(1); // an empty holding place for the reward
  for (const id of ['ysabel', 'tomas', 'bran']) expect(crew(s, id)).toMatchObject({ effort: 2, fatigue: null });

  // Intel: reveal P1 — The Apparatus Is Seized.
  const before = s;
  s = apply(s, { type: 'SpendIntel', situationId: 'scriptorium', itemId: p1.instanceId! }, 'troupe');
  expect(find(since(before, s), 'ItemRevealed', { planId: p1.instanceId })).toBeTruthy();
  expect(s.players.world.preparedPlans[0]).toMatchObject({ cardId: 'the-apparatus-is-seized', knownIdentity: true });
  expect(s.players.troupe.resources.intelBySituation.scriptorium).toBe(0);

  // Declare: Ysabel, Tomas, Bran; carry Quiet Passage Kit and Shoring Frame. World gets 3 responses; 6 beats.
  const dusk = s;
  s = apply(s, { type: 'CommitEndeavour', situationId: 'scriptorium', party: [crewId('ysabel'), crewId('tomas'), crewId('bran')], carried: ['quiet-kit', 'shoring'] }, 'troupe');
  const ev = since(dusk, s);
  expect(types(ev)).toEqual(expect.arrayContaining(['CommitmentDeclared', 'ResponsesGranted', 'NightStarted']));
  expect(find(ev, 'ResponsesGranted')!.payload.count).toBe(3);
  expect(s.players.world.resources.responses).toBe(3);
  expect(s.night).toMatchObject({ beatsRemaining: 6, stage: 'approach' });
  return s;
}

export interface Example1Beats { beat2Step5: GameState; beat2Step7: GameState; secured: GameState }

/** The clean five-beat line; returns intermediate states for the alternative lines. */
export function example1CleanLine(): Example1Beats {
  let s = example1ToNight();

  // ---- Beat 1: Approach.
  let b = s;
  s = challenge(s, 'A', 'ysabel');
  expect(find(since(b, s), 'BeatSpent')!.payload.beatsRemaining).toBe(5);
  expect(crew(s, 'ysabel').effort).toBe(1); // reserves 1 effort
  s = intervene(s, 'preparedPlan', s.players.world.preparedPlans[0]!.instanceId!);
  expect(s.players.world.resources.responses).toBe(2);
  expect(s.players.world.resources.supplies).toBe(3); // a prepared Plan costs no Supplies
  expect(s.pending.attempt!.intervention).toMatchObject({ negates: true });
  s = apply(s, { type: 'InvokeReply', planId: 'the-answer-already-sent' }, 'troupe');
  expect(s.players.troupe.resources.supplies).toBe(3);
  expect(s.pending.attempt!.intervention!.cancelled).toBe(true);
  expect(s.players.world.resources.responses).toBe(2); // the World's response stays spent
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', externalId: 'quiet-kit', externalCapability: 'stealth', boost: 'push' }, 'troupe');
  let ev = since(b, s);
  expect(types(ev)).toEqual(expect.arrayContaining(['AttemptDeclared', 'InterventionInvoked', 'ReplyInvoked', 'InterventionCancelled', 'SourcesAllocated', 'StageCleared', 'AttemptClosed']));
  expect(find(ev, 'RequirementsRead')!.payload.unmet).toEqual([]);
  expect(find(ev, 'AttemptClosed')!.payload.outcome).toBe('clear');
  expect(crew(s, 'ysabel')).toMatchObject({ effort: 1, fatigue: 'new' });
  expect(s.equipment.find((t) => t.id === 'quiet-kit')!.used).toBe(true);
  expect(s.night!.stage).toBe('undertaking');
  // Both invoked Plans are discarded.
  expect(s.players.troupe.discard).toContain('the-answer-already-sent');
  expect(s.players.world.discard).toContain('the-apparatus-is-seized');
  expect(s.players.world.preparedPlans).toEqual([]);

  // ---- Beat 2: Undertaking.
  b = s;
  s = challenge(s, 'A', 'tomas');
  expect(s.night!.beatsRemaining).toBe(4);
  s = intervene(s, 'power', 'custodian', { payment: 'overdrive' });
  expect(s.players.world.resources).toMatchObject({ responses: 1, supplies: 2 });
  expect(sitById(s, 'scriptorium').zone.powerSlot).toMatchObject({ strain: 1, used: true });
  // "Nothing in the Troupe's hand answers this."
  expectRejected(attempt(s, { type: 'InvokeReply', planId: 'measure-twice-descend-once' }, 'troupe'), 'ILLEGAL_COMMAND', 'only open at approach');
  expectRejected(attempt(s, { type: 'InvokeReply', planId: 'take-my-place-at-the-winch' }, 'troupe'), 'ILLEGAL_COMMAND', 'replies to a Regroup or Reconnoitre, not to an attempt');
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lore', level: 3 }, { capability: 'stealth', level: 1 }]);
  const beat2Step5 = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore' }, 'troupe');
  expect(s.pending.attempt!.step).toBe(7);
  expect(find(since(b, s), 'RequirementsRead')!.payload.unmet).toEqual([{ capability: 'lore', level: 3 }, { capability: 'stealth', level: 1 }]);
  expect(crew(s, 'tomas')).toMatchObject({ effort: 1, fatigue: null });
  const beat2Step7 = s;
  s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
  ev = since(b, s);
  expect(find(ev, 'AttemptClosed')!.payload.outcome).toBe('fail');
  expect(s.players.world.recordedPoints).toEqual([]); // no clause conceded, no points
  expect(s.night!.stage).toBe('undertaking');
  expect(sitById(s, 'scriptorium').zone.powerSlot!.used).toBe(true); // "the power stays used"

  // ---- Beat 3: retry Undertaking.
  b = s;
  s = challenge(s, 'A', 'tomas');
  expect(s.pending.attempt!.requirements).toEqual([]); // not read yet; printed Lore 3 below
  // The World cannot intervene: Custodian used, Complicate cannot raise Lore 3, Sanctuary costs 3 from hand.
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'custodian', payment: 'safe' }, 'world'), 'ILLEGAL_TARGET', "Power is not legal");
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'lore' } }, 'world'), 'ILLEGAL_COMMAND', "That requirement is already at 3; Complicate would not change it");
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'the-sanctuary-has-conditions' }, 'world'), 'ILLEGAL_COMMAND', "Cannot afford the intervention");
  expect(legalCommands(ctx, s, 'world').find((d) => d.commandType === 'DeclareIntervention')!.enabled).toBe(false);
  s = declineBoth(s);
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lore', level: 3 }]);
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', boost: 'push' }, 'troupe');
  expect(find(since(b, s), 'StageCleared', { stage: 'undertaking' })).toBeTruthy();
  expect(crew(s, 'tomas')).toMatchObject({ effort: 0, fatigue: 'new' });
  expect(s.night).toMatchObject({ stage: 'securing', beatsRemaining: 3, salvaging: false });

  // ---- Beat 4: Regroup Tomas to his fatigued limit of 1; no World intervention is possible.
  b = s;
  s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId: crewId('tomas') } }, 'troupe');
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'lore' } }, 'world'), 'WRONG_PHASE', "No attempt");
  expect(legalCommands(ctx, s, 'world').filter((d) => d.enabled).map((d) => d.commandType)).toEqual(['ConcedeMatch']);
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  expect(crew(s, 'tomas').effort).toBe(1);
  expect(crew(s, 'bran').effort).toBe(2); // restores no other person's effort
  expect(s.night!.beatsRemaining).toBe(2);
  expect(find(since(b, s), 'RegroupPerformed')!.payload).toMatchObject({ personId: crewId('tomas'), effort: 1 });

  // ---- Beat 5: Securing.
  b = s;
  s = challenge(s, 'A', 'bran');
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'the-sanctuary-has-conditions' }, 'world'), 'ILLEGAL_COMMAND', "Cannot afford the intervention");
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'force' } }, 'world'), 'ILLEGAL_COMMAND', "That requirement is already at 3; Complicate would not change it");
  expect(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'lore' } }, 'world').ok).toBe(true); // "Complicate could raise Lore 1 to 2"
  s = declineBoth(s);
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: crewId('tomas'), assistantCapability: 'lore', externalId: 'shoring', externalCapability: 'force' }, 'troupe');
  ev = since(b, s);
  expect(find(ev, 'DriveFired')!.payload).toMatchObject({ powerId: 'custodian', event: 'committedForce', strainBefore: 1, strainAfter: 2 });
  expect(find(ev, 'StageCleared', { stage: 'securing' })).toBeTruthy();
  expect(find(ev, 'EndeavourEnded')!.payload.outcome).toBe('secured');
  expect(crew(s, 'bran').effort).toBe(1);
  expect(crew(s, 'tomas').effort).toBe(0);
  expect(crew(s, 'tomas').fatigue).toBe('new'); // assisting needs no freshness
  expect(s.night!.beatsRemaining).toBe(1); // ends on beat 5, one beat unused
  expect(s.players.world.recordedPoints).toEqual([]);
  return { beat2Step5, beat2Step7, secured: s };
}

/** The Aftermath of the clean line, through the next Dawn's recovery. */
export function example1Aftermath(secured: GameState): GameState {
  let s = secured;
  // Step 1: the World pays 1 Supply to discharge 1 Strain with its last response.
  expect(s.aftermath).toMatchObject({ step: 1, targetOutcome: 'secured' });
  expect(s.players.world.resources).toMatchObject({ responses: 1, supplies: 2 });
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'discharge', powerId: 'custodian' } }, 'world');
  expect(s.players.world.resources).toMatchObject({ responses: 0, supplies: 1 });
  expect(sitById(s, 'scriptorium').zone.powerSlot!.strain).toBe(1);
  const b = s;
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world');
  const ev = since(b, s);
  // Step 2: captured as Secured. Step 3: record 2, depart, Archive reward, Custodian to reserve at Strain 1.
  expect(find(ev, 'CaptureRecorded')!.payload).toMatchObject({ targetOutcome: 'secured', worldConcluded: [] });
  expect(find(ev, 'PointRecorded', { seat: 'troupe', source: 'securedAward', amount: 2 })).toBeTruthy();
  expect(ev.filter((e) => e.type === 'PointRecorded' && e.payload.seat === 'world')).toEqual([]);
  expect(find(ev, 'SituationDeparted')!.payload).toMatchObject({ situationId: 'scriptorium', reason: 'secured' });
  expect(find(ev, 'RewardHoldingGained')!.payload).toMatchObject({ definitionId: 'friends-at-the-archive-holding', controller: 'troupe', destination: 'covenant' });
  expect(s.covenant.holdings.map((h) => h.rulesName)).toContain('Friends at the Archive');
  expect((db.getCard('friends-at-the-archive-holding').grogProfile as any).name).toBe('Scribe'); // available for a later paid Hire
  expect(find(ev, 'PermanentMovedToReserve', { pieceId: 'custodian' })).toBeTruthy();
  expect(find(ev, 'RecoveryDue')).toBeTruthy();
  // No Hold or conclusion from the departed target; step 7 awards the Troupe 2, the World nothing.
  expect(ev.filter((e) => e.type === 'HoldRecorded')).toEqual([]);
  expect(find(ev, 'PointsAwarded', { seat: 'troupe' })!.payload).toMatchObject({ gained: 2, score: 2 });
  expect(find(ev, 'PointsAwarded', { seat: 'world' })!.payload).toMatchObject({ gained: 0, score: 0 });
  // Step 8 and the next Dawn: the Custodian waits in reserve at Strain 1 with its markers; recovery is due.
  expect(s.meta.cycle).toBe(3);
  expect(s.phase).toMatchObject({ kind: 'dawn', stage: 'recovery' });
  expect(s.reserve.find((r) => r.id === 'custodian')).toMatchObject({ strain: 1, used: true, broken: false });
  expect(crew(s, 'ysabel').fatigue).toBe('new'); // new Fatigue stays through step 8
  expect(crew(s, 'tomas').fatigue).toBe('new');
  // No live Situation has an empty power slot, so the Custodian stays reserved.
  const worldSupplies = s.players.world.resources.supplies;
  s = apply(s, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: 'custodian', situationId: null }] }, 'world');
  expect(s.phase.kind).toBe('day');
  expect(s.players.world.resources.supplies).toBe(worldSupplies + 3); // recovery is free; only the Dawn's +3
  expect(crew(s, 'ysabel')).toMatchObject({ fatigue: 'old', effort: 1 }); // keeps her 1 effort
  expect(crew(s, 'tomas')).toMatchObject({ fatigue: 'old', effort: 1 }); // rises 0 → 1
  expect(s.players.troupe.score).toBe(2);
  expect(s.players.world.score).toBe(0);
  return s;
}

/** The alternative lines in the boxed note. */
export function example1Alternatives(beats: Example1Beats): void {
  // Without the push, conceding beat 2 would concede two clauses: 2 World points.
  const both = apply(beats.beat2Step7, { type: 'ConcedeOrFail', choice: 'concede' }, 'troupe');
  expect(both.players.world.recordedPoints.filter((p) => p.source === 'concession')).toHaveLength(2);

  // "A faster Salvage costs the clean prize": Tomas pushes on beat 2 despite the Stealth gap.
  let s = apply(beats.beat2Step5, { type: 'AllocateSources', leaderCapability: 'lore', boost: 'push' }, 'troupe');
  expect(s.pending.attempt!.step).toBe(7);
  expect(crew(s, 'tomas')).toMatchObject({ effort: 1, fatigue: 'new' });
  const pushed = s;
  s = apply(s, { type: 'ConcedeOrFail', choice: 'concede' }, 'troupe');
  expect(s.players.world.recordedPoints.filter((p) => p.source === 'concession').map((p) => p.note)).toEqual(['stealth']);
  expect(s.night).toMatchObject({ stage: 'securing', salvaging: true, beatsRemaining: 4 }); // no extra beat
  // Beat 3: Bran Force 2 + Shoring Force 2 + Tomas Lore 2; Tomas 1 → 0; the Drive takes Strain 1 → 2.
  s = challenge(s, 'A', 'bran');
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: 'the-sanctuary-has-conditions' }, 'world'), 'ILLEGAL_COMMAND', "Cannot afford the intervention");
  s = declineBoth(s);
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: crewId('tomas'), assistantCapability: 'lore', externalId: 'shoring', externalCapability: 'force' }, 'troupe');
  expect(crew(s, 'tomas').effort).toBe(0);
  expect(find(since(b, s), 'DriveFired')!.payload).toMatchObject({ strainBefore: 1, strainAfter: 2 });
  expect(find(since(b, s), 'EndeavourEnded')!.payload.outcome).toBe('salvaged');
  expect(s.night!.beatsRemaining).toBe(3); // ends on beat 3
  // Containment as above; then 0 Troupe points, no Archive reward, the conceded point owed to the World.
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'discharge', powerId: 'custodian' } }, 'world');
  const a = s;
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world');
  const ev = since(a, s);
  expect(find(ev, 'SituationDeparted')!.payload.reason).toBe('salvaged');
  expect(find(ev, 'RewardHoldingGained')).toBeUndefined();
  expect(find(ev, 'PointsAwarded', { seat: 'troupe' })!.payload).toMatchObject({ gained: 0 });
  expect(find(ev, 'PointsAwarded', { seat: 'world' })!.payload).toMatchObject({ gained: 1 });
  expect(s.reserve.find((r) => r.id === 'custodian')!.strain).toBe(1);
  expect(crew(s, 'ysabel').fatigue).toBe('new');
  expect(crew(s, 'tomas').fatigue).toBe('new');

  // From the already-pushed state, failing and withdrawing leaves the unused Hold to pay 1 this
  // Aftermath, then at most 1 conclusion point after the next drift (award 2 − paid Hold 1).
  s = apply(pushed, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
  s = apply(s, { type: 'NightAction', action: { kind: 'Withdraw', personId: crewId('bran') } }, 'troupe');
  s = endStep1(s);
  expect(s.players.world.score).toBe(1);
  expect(sitById(s, 'scriptorium').holdMarker).toBe('paid');
  s = settleDawn(s);
  expect(sitById(s, 'scriptorium').position).toBe(4);
  s = declineCycle(s);
  expect(s.players.world.score).toBe(2);
  expect(s.resolvedPile.find((r) => r.situationId === 'scriptorium')!.reason).toBe('worldConcluded');
}

export function example1(): void {
  const beats = example1CleanLine();
  example1Aftermath(beats.secured);
  example1Alternatives(beats);
}

// ================================================================== Example 2

/**
 * Example 2 "A crowded reckoning": cycle 5. The Troupe's last beat clears the Charter's Securing,
 * then the whole Aftermath runs through `reduce` with one World decision (the cap).
 */
export function example2Night(scores: { troupe: number; world: number } = { troupe: 4, world: 3 }): GameState {
  let s = started();
  // SHORTCUT: the cycle-5 Night is hand-built at the Charter's Securing stage. Earlier beats cleared
  // Approach and Undertaking cleanly and spent all three World responses ("The World has no unused
  // responses"). The five live Situations, their positions, Hold markers and pieces are as tabled;
  // the Charter's I arrival left its temporary Bailiff's Muster Hall, the River's I and III arrivals
  // its two grogs, and a Ward Custodian is assigned at the River. Pieces the example does not
  // mention are omitted. Some crew carry Fatigue so step 8 can be checked.
  s.meta.cycle = 5;
  s.players.troupe.score = scores.troupe;
  s.players.world.score = scores.world;
  s.situations = [
    situation('the-charter-in-the-strongroom', 'charter', 2, 1, { zone: { powerSlot: null, support: [], holding: { kind: 'holding', id: 'charter-hall', definitionId: 'the-bailiffs-muster-hall', rulesName: "The Bailiff's Muster Hall", controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: 'charter', role: 'temporary' } } }),
    situation('the-river-at-the-covenant-gates', 'river', 4, 2, { zone: { powerSlot: null, support: [worldPiece('specialist', 'ward-custodian', 'ward', 'river'), worldGrog('the-riverside-shrine', 'river-grog-1', 'river'), worldGrog('the-riverside-shrine', 'river-grog-2', 'river')], holding: null } }),
    situation('the-observatory-before-the-conjunction', 'observatory', 4, 3, { holdMarker: 'paid' }),
    situation('the-stair-beneath-the-ash-monastery', 'stair', 3, 4),
    situation('conjunction-above-the-unfinished-tower', 'conjunction', 3, 5),
  ];
  s.queue = ['the-midsummer-fair', 'the-bailiff-calls-the-households', 'below-the-drowned-scriptorium'];
  for (const c of s.players.troupe.creatures) { c.effort = 2; c.fatigue = null; }
  crew(s, 'aelia').fatigue = 'old';
  crew(s, 'caterina').fatigue = 'new';
  s.players.world.resources.responses = 0;
  s.night = { targetSituationId: 'charter', party: [crewId('martin'), crewId('bran'), crewId('tomas')], carried: [], beatsRemaining: 2, stage: 'securing', stageIndex: 2, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
  s.phase = { kind: 'night', beatsLeft: 2, stage: 'securing' };
  s.activeSeat = 'troupe';
  s.pending = {};
  // Securing at II: route A (Stealth 2 AND Force 1). Martin leads with Stealth 2, Bran assists with Force.
  s = challenge(s, 'A', 'martin');
  expectRejected(attempt(s, { type: 'DeclareIntervention', sourceKind: 'complicate', sourceId: 'complicate', choices: { capability: 'force' } }, 'world'), 'ILLEGAL_COMMAND', "No response available");
  s = declineBoth(s);
  return apply(s, { type: 'AllocateSources', leaderCapability: 'stealth', assistantId: crewId('bran'), assistantCapability: 'force' }, 'troupe');
}

const STANDARD_CAP = ['pt-wc-river', 'pt-wc-observatory', 'pt-hold-stair'];

/** V-CORE-057: the played Aftermath and its stated results. */
export function example2(): void {
  const night = example2Night();
  const atCap = night;
  // 1. Containment: nothing to spend — step 1 closes by itself.
  expect(atCap.players.world.resources.responses).toBe(0);
  const after = atCap.log.events;
  const aft = after.slice(after.findIndex((e) => e.type === 'AftermathStarted'));
  expect(find(aft, 'AftermathStepCompleted', { step: 1 })).toBeTruthy();
  // 2. Capture.
  expect(find(aft, 'CaptureRecorded')!.payload).toMatchObject({ targetOutcome: 'secured', worldConcluded: ['river', 'observatory'] });
  // 3. Departures and awards.
  expect(find(aft, 'PointRecorded', { seat: 'troupe', source: 'securedAward', amount: 2, situationId: 'charter' })).toBeTruthy();
  expect(aft.filter((e) => e.type === 'PointRecorded' && e.payload.source === 'seals')).toEqual([]);
  expect(find(aft, 'HoldingDestroyed', { holdingId: 'charter-hall', reason: 'secured' })).toBeTruthy();
  expect(find(aft, 'PointRecorded', { seat: 'world', source: 'worldConclusion', amount: 2, situationId: 'river' })).toBeTruthy();
  expect(find(aft, 'PermanentMovedToReserve', { pieceId: 'ward' })).toBeTruthy();
  expect(find(aft, 'TokenCeased', { pieceId: 'river-grog-1' })).toBeTruthy();
  expect(find(aft, 'TokenCeased', { pieceId: 'river-grog-2' })).toBeTruthy();
  expect(find(aft, 'PointRecorded', { seat: 'world', source: 'worldConclusion', amount: 1, situationId: 'observatory' })).toBeTruthy();
  expect(aft.filter((e) => e.type === 'SituationDeparted').map((e) => [e.payload.situationId, e.payload.reason])).toEqual([['charter', 'secured'], ['river', 'worldConcluded'], ['observatory', 'worldConcluded']]);
  // 4. Hold: the Stair and the Conjunction, 1 each.
  expect(aft.filter((e) => e.type === 'HoldRecorded').map((e) => e.payload.situationId)).toEqual(['stair', 'conjunction']);
  // 5. The cap: 2 + 1 + 1 + 1 = 5 > 4; the World chooses.
  expect(atCap.aftermath!.decision).toMatchObject({ kind: 'cap', cap: 4 });
  const offered = (atCap.aftermath!.decision as any).candidates as { id: string; amount: number }[];
  expect(offered.reduce((n, c) => n + c.amount, 0)).toBe(5); // without the cap the World would have had 3 + 5 = 8
  expect(legalCommands(ctx, atCap, 'world').find((d) => d.commandType === 'AftermathChoice:cap')!.input).toMatchObject({ cap: 4, requiredTotal: 4 });
  const s = apply(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: STANDARD_CAP } }, 'world');
  const rest = since(atCap, s);
  expect(find(rest, 'HoldPaid', { situationId: 'stair' })).toBeTruthy();
  expect(find(rest, 'HoldPaid', { situationId: 'conjunction' })).toBeUndefined();
  expect(find(rest, 'SituationIncomeCapped')!.payload).toMatchObject({ offered: 5, selected: 4 });
  expect(sitById(s, 'stair').holdMarker).toBe('paid');
  expect(sitById(s, 'conjunction').holdMarker).toBe('unused');
  // 6. Capacity: two live Situations, nothing sacrificed.
  expect(find(rest, 'SituationsSacrificed')).toBeUndefined();
  expect(find(rest, 'AftermathStepCompleted', { step: 6 })).toBeTruthy();
  // 7. Award and end check: Troupe 6, World 7; the game continues.
  expect(find(rest, 'PointsAwarded', { seat: 'troupe' })!.payload).toMatchObject({ gained: 2, score: 6 });
  expect(find(rest, 'PointsAwarded', { seat: 'world' })!.payload).toMatchObject({ gained: 4, score: 7 });
  expect(find(rest, 'GameEnded')).toBeUndefined();
  expect(s.meta.status).toBe('playing');
  // 8. Close: old Fatigue removed, new kept; cycle 6; drift and refill before recovery.
  expect(find(rest, 'CycleClosed')!.payload).toMatchObject({ cycle: 5, nextCycle: 6 });
  expect(crew(s, 'aelia').fatigue).toBeNull();
  expect(crew(s, 'caterina').fatigue).toBe('new');
  expect(s.meta.cycle).toBe(6);
  expect(s.phase).toMatchObject({ kind: 'dawn', stage: 'refill' }); // the table refills at the next Dawn, not at step 6
  expect(s.recoveryDue).toBe(true);
  expect(s.reserve.map((r) => r.id)).toEqual(['ward']);
  expect(s.situations.filter((x) => x.live).map((x) => [x.id, x.position])).toEqual([['stair', 4], ['conjunction', 4]]);
  expect(s.resolvedPile.map((r) => [r.situationId, r.reason])).toEqual([['charter', 'secured'], ['river', 'worldConcluded'], ['observatory', 'worldConcluded']]);
  expect(s.players.troupe.recordedPoints).toEqual([]);
  expect(s.players.world.recordedPoints).toEqual([]);
  // The reserved Ward Custodian can be reassigned under the ordinary recovery rules after the refill.
  let dawn = apply(s, { type: 'ChooseDawnRefill', queueCardId: s.queue[0]! }, 'world');
  while (dawn.phase.stage === 'refill') dawn = apply(dawn, { type: 'ChooseDawnRefill', queueCardId: dawn.queue[0]! }, 'world');
  expect(dawn.phase).toMatchObject({ kind: 'dawn', stage: 'recovery' });
  dawn = apply(dawn, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: 'ward', situationId: 'stair' }] }, 'world');
  expect(sitById(dawn, 'stair').zone.support.map((r) => r.id)).toContain('ward');
}

/** AFT-VEC-040: event order, the alternative legal cap selections, and the 8/7 end-check note. */
export function example2Conformance(): void {
  const atCap = example2Night();
  const aft = atCap.log.events.slice(atCap.log.events.findIndex((e) => e.type === 'AftermathStarted'));
  const order = types(aft).filter((t) => ['AftermathStarted', 'CaptureRecorded', 'PointRecorded', 'SituationDeparted', 'HoldRecorded', 'AftermathDecisionOpened'].includes(t));
  expect(order).toEqual(['AftermathStarted', 'CaptureRecorded', 'PointRecorded', 'SituationDeparted', 'PointRecorded', 'SituationDeparted', 'PointRecorded', 'SituationDeparted', 'HoldRecorded', 'HoldRecorded', 'AftermathDecisionOpened']);
  // Alternative selections summing to 4 are accepted; a non-maximal or over-cap one is not.
  const alt1 = apply(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: ['pt-wc-river', 'pt-wc-observatory', 'pt-hold-conjunction'] } }, 'world');
  expect(sitById(alt1, 'conjunction').holdMarker).toBe('paid');
  expect(sitById(alt1, 'stair').holdMarker).toBe('unused');
  expect(alt1.players.world.score).toBe(7);
  const alt2 = apply(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: ['pt-wc-river', 'pt-hold-stair', 'pt-hold-conjunction'] } }, 'world');
  // The unpaid conclusion's points are lost; the Observatory still departed.
  expect(alt2.players.world.score).toBe(7);
  expect(sitById(alt2, 'stair').holdMarker).toBe('paid');
  expect(sitById(alt2, 'conjunction').holdMarker).toBe('paid');
  expect(sitById(alt2, 'observatory').live).toBe(false);
  expectRejected(attempt(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: ['pt-wc-river', 'pt-wc-observatory'] } }, 'world'), 'ILLEGAL_COMMAND', "Choose a maximal whole-award selection");
  expectRejected(attempt(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: ['pt-wc-river', 'pt-wc-observatory', 'pt-hold-stair', 'pt-hold-conjunction'] } }, 'world'), 'ILLEGAL_COMMAND', "Selection exceeds the cap");
  expectRejected(attempt(atCap, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: STANDARD_CAP } }, 'troupe'), 'NOT_YOUR_TURN', "Not your Aftermath decision");
  // "Reaching 10 triggers the end check, not an automatic victory": from 8 and 7, World wins 11 to 10.
  const high = apply(example2Night({ troupe: 8, world: 7 }), { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: STANDARD_CAP } }, 'world');
  expect(high.meta.status).toBe('ended');
  expect(high.phase.result).toMatchObject({ winner: 'world', troupeScore: 10, worldScore: 11, reason: 'score' });
}

// ================================================================== Example 3

const BAILIFF = 'the-bailiff-calls-the-households';

/** From the end of cycle 1, the Bailiff enters at I in cycle 2 and drifts to II at the cycle-3 Dawn. */
export function example3Setup(): GameState {
  let s = started();
  // SHORTCUT: the cycle-1 board is hand-built with no live Situation and the Bailiff alone in the
  // queue, so it is the cycle-2 refill and nothing else changes prices or requirements. Hands are
  // fixed (the World holds The Invitation Is Revoked, the Troupe The Answer Already Sent); the
  // Troupe has a Shoring Frame deployed earlier; Supplies start low so Funding's +2 is visible.
  s.situations = [];
  s.queue = [BAILIFF];
  s.players.world.hand = ['the-invitation-is-revoked'];
  s.players.troupe.hand = ['the-answer-already-sent'];
  s.players.world.resources.supplies = 0;
  s.players.troupe.resources.supplies = 0;
  s.equipment = [tool('shoring-frame-and-tackle', 'shoring')];
  for (const c of s.players.troupe.creatures) c.fatigue = null;
  s = passDay(s);
  s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
  s = endStep1(s);
  expect(s.phase).toMatchObject({ kind: 'dawn', stage: 'refill' });
  s = apply(s, { type: 'ChooseDawnRefill', queueCardId: BAILIFF }, 'world');
  const bailiff = s.situations.find((x) => x.definitionId === BAILIFF)!;
  expect(bailiff.position).toBe(1); // "entered at I last cycle"
  expect(bailiff.zone.holding).toMatchObject({ definitionId: 'the-bailiffs-muster-hall', role: 'temporary' });
  s = declineCycle(s);
  expect(s.meta.cycle).toBe(3);
  expect(s.situations.find((x) => x.definitionId === BAILIFF)!.position).toBe(2); // drifted to II this Dawn
  expect(s.activeSeat).toBe('world'); // "Cycle 3, World's Day"
  return s;
}

/** The World's three Day turns, with the Troupe's turns (Reconnoitre reveal) between them. */
export function example3Day(): { s: GameState; id: string } {
  let s = example3Setup();
  const id = s.situations.find((x) => x.definitionId === BAILIFF)!.id;
  const def = db.getSituation(BAILIFF);
  expect([def.securedAward, def.worldAward, def.holdPosition]).toEqual([0, 0, null]);
  const panel2 = def.positions[1]!;
  for (const st of ['approach', 'undertaking', 'securing'] as const) for (const r of ['A', 'B'] as const) expect(panel2.routes[st][r].closed).toBe(false);
  const supplies0 = s.players.world.resources.supplies;
  // 1. Seal Approach B: one Day action, no Supplies; the Secured award rises 0 → 1.
  let b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: id, stage: 'approach', route: 'B' } }, 'world');
  expect(find(since(b, s), 'SealPlaced')!.payload).toMatchObject({ stage: 'approach', route: 'B', securedAwardDelta: 1 });
  expect(s.players.world.resources.supplies).toBe(supplies0);
  expect(s.phase.actionsLeft!.world).toBe(3);
  s = apply(s, { type: 'Pass' }, 'troupe');
  // 2. Prepare the Invitation: one Day action and 2 Supplies, face down.
  s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: 'the-invitation-is-revoked', situationId: id } }, 'world');
  expect(s.players.world.resources.supplies).toBe(supplies0 - 2);
  const plan = s.players.world.preparedPlans[0]!;
  expect(plan).toMatchObject({ situationId: id, knownIdentity: false });
  // The Troupe's next Day turn: Martin Reconnoitres and reveals the Plan.
  b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'Reconnoitre', creatureId: crewId('martin'), situationId: id, mode: 'reveal', itemId: plan.instanceId! } }, 'troupe');
  expect(find(since(b, s), 'ItemRevealed', { planId: plan.instanceId })).toBeTruthy();
  expect(s.players.world.preparedPlans[0]!.knownIdentity).toBe(true);
  expect(crew(s, 'martin').effort).toBe(1);
  // 3. Seal Securing A: the award rises 1 → 2.
  b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: id, stage: 'securing', route: 'A' } }, 'world');
  expect(find(since(b, s), 'SealPlaced')!.payload).toMatchObject({ stage: 'securing', route: 'A', securedAwardDelta: 1 });
  expect(s.players.world.resources.supplies).toBe(supplies0 - 2); // two seals: two Day actions, no Supplies
  expect(s.phase.actionsLeft!.world).toBe(1);
  expect(sitById(s, id).seals).toEqual([{ stage: 'approach', route: 'B' }, { stage: 'securing', route: 'A' }]);
  s = passDay(s);
  expect(s.phase).toMatchObject({ kind: 'dusk', stage: 'intel' });
  return { s, id };
}

const commitBailiff = (s: GameState, id: string, carried: string[] = []) =>
  apply(s, { type: 'CommitEndeavour', situationId: id, party: [crewId('caterina'), crewId('martin'), crewId('ysabel')], carried }, 'troupe');

/** Approach A at the Bailiff: the Invitation is invoked and cancelled; Caterina and Martin cover it. */
function bailiffApproach(s: GameState, planId: string): GameState {
  expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: crewId('caterina') } }, 'troupe'), 'ILLEGAL_COMMAND', "Route is sealed"); // sealed
  let next = challenge(s, 'A', 'caterina');
  next = intervene(next, 'preparedPlan', planId); // Prevent on an Approach route containing Influence
  next = apply(next, { type: 'InvokeReply', planId: 'the-answer-already-sent' }, 'troupe');
  next = apply(next, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: crewId('martin'), assistantCapability: 'stealth' }, 'troupe');
  expect(next.night!.stage).toBe('undertaking');
  return next;
}

/** V-CORE-055: Example 3 played through, plus the "job waits until III" and World-conclusion lines. */
export function example3(): void {
  const { s: dusk, id } = example3Day();
  const planId = dusk.players.world.preparedPlans[0]!.instanceId!;

  // ---- At II: Caterina+Martin (Approach A), Ysabel+Caterina (Undertaking A), Ysabel (Securing B).
  let s = commitBailiff(dusk, id);
  s = bailiffApproach(s, planId);
  s = declineBoth(challenge(s, 'A', 'ysabel'));
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', assistantId: crewId('caterina'), assistantCapability: 'influence' }, 'troupe');
  expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: crewId('ysabel') } }, 'troupe'), 'ILLEGAL_COMMAND', "Route is sealed"); // Securing A sealed
  s = declineBoth(challenge(s, 'B', 'ysabel'));
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lockwork', level: 1 }]);
  // Each paid the ordinary effort (the leader's is paid at declaration).
  for (const c of ['caterina', 'martin', 'ysabel']) expect(crew(s, c).effort).toBe(0);
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork' }, 'troupe');
  s = endStep1(s);
  const ev = since(b, s);
  // A zero-point job becomes a 2-point clean completion (the seal bonus); no World points.
  expect(find(ev, 'PointRecorded', { seat: 'troupe', source: 'seals', amount: 2 })).toBeTruthy();
  expect(find(ev, 'PointRecorded', { source: 'securedAward' })).toBeUndefined();
  expect(find(ev, 'PointsAwarded', { seat: 'troupe' })!.payload).toMatchObject({ gained: 2, score: 2 });
  expect(find(ev, 'PointsAwarded', { seat: 'world' })!.payload).toMatchObject({ gained: 0 });
  // Secure destroys the temporary holding and denies the World-concluded reward.
  expect(find(ev, 'HoldingDestroyed', { reason: 'secured' })).toBeTruthy();
  expect(find(ev, 'RewardHoldingGained')).toBeUndefined();

  // ---- The job waits: Funding pays 2 Supplies once at step 4 while the Bailiff is live at II.
  const supplies = dusk.players.world.resources.supplies;
  s = apply(dusk, { type: 'DeclineEndeavour' }, 'troupe');
  s = endStep1(s);
  expect(s.log.events.filter((e) => e.type === 'SuppliesGained' && e.payload.source === 'Funding')).toHaveLength(1);
  expect(sitById(s, id).fundingMarker).toBe('used');
  s = settleDawn(s);
  expect(s.players.world.resources.supplies).toBe(supplies + 2 + 3); // Funding, then the Dawn's +3
  expect(sitById(s, id).position).toBe(3);
  // At III the tight threshold closes every B route — but the seals preserve Approach A and Securing B.
  const panel3 = db.getSituation(BAILIFF).positions[2]!;
  expect(panel3.routes.securing.B).toMatchObject({ closed: true, capabilities: [{ capability: 'lockwork', level: 2 }, { capability: 'force', level: 1 }] });
  const waited = passDay(s);
  s = commitBailiff(waited, id, ['shoring']);
  s = bailiffApproach(s, planId);
  expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: crewId('ysabel') } }, 'troupe'), 'ILLEGAL_COMMAND', "Route is closed"); // printed closed at III, no seal
  s = declineBoth(challenge(s, 'A', 'ysabel'));
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', assistantId: crewId('caterina'), assistantCapability: 'influence' }, 'troupe');
  expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: crewId('ysabel') } }, 'troupe'), 'ILLEGAL_COMMAND', "Route is sealed");
  s = declineBoth(challenge(s, 'B', 'ysabel')); // preserved Securing B, though printed struck at III
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lockwork', level: 2 }, { capability: 'force', level: 1 }]);
  const atSecuring = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', externalId: 'shoring', externalCapability: 'force' }, 'troupe');
  expect(find(since(atSecuring, s), 'EndeavourEnded')!.payload.outcome).toBe('secured');
  s = endStep1(s);
  // Secure refunds no Funding already paid.
  expect(since(atSecuring, s).filter((e) => e.type === 'SuppliesSpent' && e.payload.seat === 'world')).toEqual([]);
  expect(s.players.troupe.score).toBe(2);
  // No second Funding (once per Situation), and none after a Secure.
  expect(s.log.events.filter((e) => e.type === 'SuppliesGained' && e.payload.source === 'Funding')).toHaveLength(1);

  // ---- World conclusion: no points (award 0), the temporary holding ceases, the permanent Muster Hall reward is gained.
  s = declineCycle(waited);
  expect(sitById(s, id).position).toBe(4);
  s = passDay(s);
  s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
  s = endStep1(s);
  expect(s.aftermath!.decision).toMatchObject({ kind: 'worldRewards', rewards: ['the-bailiffs-muster-hall'] });
  const worldScore = s.players.world.score;
  const r = s;
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: [{ definitionId: 'the-bailiffs-muster-hall', situationId: null }] } }, 'world');
  const wc = since(dusk, s);
  expect(find(wc, 'SituationDeparted', { situationId: id })!.payload.reason).toBe('worldConcluded');
  expect(find(wc, 'TokenCeased', { definitionId: 'the-bailiffs-muster-hall' })).toBeTruthy();
  expect(find(since(r, s), 'RewardHoldingGained')!.payload).toMatchObject({ definitionId: 'the-bailiffs-muster-hall', controller: 'world', destination: 'reserve' });
  expect(s.players.world.score).toBe(worldScore);
  expect(wc.filter((e) => e.type === 'PointRecorded' && e.payload.seat === 'world')).toEqual([]);
}

/** V-CORE-055 as specified: seal the ◆ Approach A at II; B survives tightening at III. */
export function sealBeforeThreshold(): void {
  let s = example3Setup();
  const id = s.situations.find((x) => x.definitionId === BAILIFF)!.id;
  const b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: id, stage: 'approach', route: 'A' } }, 'world');
  expect(find(since(b, s), 'SealPlaced')!.payload).toMatchObject({ stage: 'approach', route: 'A', securedAwardDelta: 1 });
  /** At Dusk: commit, then Approach A (sealed) is refused and Approach B accepted at the current position. */
  const routesAt = (dusk: GameState, position: number) => {
    expect(sitById(dusk, id).position).toBe(position);
    const night = apply(dusk, { type: 'CommitEndeavour', situationId: id, party: [crewId('bran'), crewId('tomas')], carried: [] }, 'troupe');
    expectRejected(attempt(night, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: crewId('bran') } }, 'troupe'), 'ILLEGAL_COMMAND', "Route is sealed");
    expect(attempt(night, { type: 'NightAction', action: { kind: 'Challenge', route: 'B', leaderId: crewId('bran') } }, 'troupe').ok).toBe(true);
    return night;
  };
  const nextDusk = (dusk: GameState) => passDay(settleDawn(endStep1(apply(dusk, { type: 'DeclineEndeavour' }, 'troupe'))));
  // "At every position": Steer back to I the same Day, then let it drift through II, III and IV.
  s = apply(s, { type: 'Pass' }, 'troupe');
  s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: id } }, 'world');
  let dusk = passDay(s);
  routesAt(dusk, 1);
  dusk = nextDusk(dusk);
  routesAt(dusk, 2);
  dusk = nextDusk(dusk);
  // III: B is printed closed by the tight threshold, yet the seal keeps it open.
  expect(db.getSituation(BAILIFF).positions[2]!.routes.approach.B.closed).toBe(true);
  let n = routesAt(dusk, 3);
  n = declineBoth(challenge(n, 'B', 'bran'));
  expect(n.pending.attempt!.requirements).toEqual([{ capability: 'force', level: 2 }, { capability: 'lore', level: 1 }]);
  n = apply(n, { type: 'AllocateSources', leaderCapability: 'force', assistantId: crewId('tomas'), assistantCapability: 'lore' }, 'troupe');
  expect(n.night!.stage).toBe('undertaking');
  // Without a Securing seal, the tight panel at III leaves only Securing A (Influence 2 AND Lore 1).
  expect(sitById(n, id).seals.some((x) => x.stage === 'securing')).toBe(false);
  expect(db.getSituation(BAILIFF).positions[2]!.routes.securing).toMatchObject({ A: { closed: false, capabilities: [{ capability: 'influence', level: 2 }, { capability: 'lore', level: 1 }] }, B: { closed: true } });
  routesAt(nextDusk(dusk), 4);
}

// ================================================================== Example 4

/** A committed endeavour at a chosen Situation and position, with only that Situation live. */
export function nightAtSituation(defId: string, position: number, party: string[], opts: { stage?: 'approach' | 'undertaking' | 'securing'; carried?: PermanentRef[]; pieces?: PermanentRef[]; power?: PermanentRef | null; beats?: number } = {}): GameState {
  // SHORTCUT (every Example 4 position): "short positions" — the named Situation is the only live
  // one (no other panel changes prices), its zone holds only the pieces the example names, the
  // named crew are committed with 2 effort and no Fatigue, and both players can pay the costs shown.
  const s = started();
  s.situations = [situation(defId, 'here', position, 1, { zone: { powerSlot: opts.power ?? null, support: opts.pieces ?? [], holding: null } })];
  s.queue = [];
  for (const c of s.players.troupe.creatures) { c.effort = 2; c.fatigue = null; }
  for (const t of opts.carried ?? []) (t.kind === 'tool' ? s.equipment : s.covenant.grogs).push(t);
  s.players.troupe.resources.supplies = 8;
  s.players.world.resources.supplies = 8;
  s.players.world.resources.responses = 3;
  const stage = opts.stage ?? 'approach';
  const beats = opts.beats ?? 6;
  s.night = { targetSituationId: 'here', party: party.map(crewId), carried: (opts.carried ?? []).map((t) => t.id), beatsRemaining: beats, stage, stageIndex: ['approach', 'undertaking', 'securing'].indexOf(stage), outcome: null, started: true, salvaging: false, handPlanPlayed: false };
  s.phase = { kind: 'night', beatsLeft: beats, stage };
  s.activeSeat = 'troupe';
  s.pending = {};
  return s;
}
const FAIR = 'the-midsummer-fair';
const hob = (id = 'hob') => worldGrog('the-fairy-ring', id, 'here');
function luckyStranger(id = 'stranger'): PermanentRef {
  const h = db.getCard('luck-borrowed-at-the-fair');
  return { kind: 'grog', id, definitionId: h.id, rulesName: 'Lucky Stranger', controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, used: false, fragile: true, capabilities: [{ capability: 'stealth', level: 2 }] };
}

/** "Declare the grog's anchor." */
export function example4GrogAnchor(): void {
  let s = nightAtSituation(FAIR, 2, ['tomas', 'caterina'], { pieces: [hob()] });
  s = apply(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'hob', leaderId: crewId('tomas'), grogPair: { a: 'lore', b: 'influence' } } }, 'troupe');
  s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
  s = intervene(s, 'complicate', 'complicate', { choices: { capability: 'lore' } });
  expect(s.players.world.resources).toMatchObject({ responses: 2, supplies: 6 });
  // The pair cannot change after the intervention: there is no command for it, and no second declaration.
  expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'hob', leaderId: crewId('tomas'), grogPair: { a: 'lore', b: 'stealth' } } }, 'troupe'), 'ILLEGAL_COMMAND', "Finish the current attempt first");
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lore', level: 2 }, { capability: 'influence', level: 1 }]);
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: crewId('caterina'), assistantCapability: 'influence' }, 'troupe');
  const ev = since(b, s);
  expect(find(ev, 'AnchorSucceeded')).toBeTruthy();
  expect(find(ev, 'CreatureRemoved', { targetId: 'hob' })).toBeTruthy();
  expect(sitById(s, 'here').zone.support).toEqual([]);
  expect(crew(s, 'tomas').effort).toBe(1);
  expect(crew(s, 'caterina').effort).toBe(1);
  expect(s.night).toMatchObject({ beatsRemaining: 5, stage: 'approach', salvaging: false }); // one beat, no stage cleared
  expect(find(ev, 'StageCleared')).toBeUndefined();
  expect(s.players.world.recordedPoints).toEqual([]); // no concession
  expect(find(ev, 'EtherealPieceConsumed')).toBeUndefined(); // removal is not a paid use
}

/** "A cancelled intervention still consumes the Hob" — and with Standing Arrangements, which is Deployed during Day. */
export function example4CancelledHob(): void {
  for (const arrangements of [false, true]) {
    let s = nightAtSituation(FAIR, 2, ['tomas', 'caterina'], { pieces: [hob()] });
    s.players.troupe.hand = ['the-answer-already-sent'];
    if (arrangements) {
      // Played: rewind to Day, the World Deploys Standing Arrangements on the Fair, then Dusk and commit.
      const night = s.night!;
      s.night = null; s.phase = { kind: 'day', actionsLeft: { troupe: 4, world: 4 }, passesInRow: 0 }; s.activeSeat = 'world';
      s.players.world.hand.push('standing-arrangements');
      s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: 'standing-arrangements', targetId: 'here' } }, 'world');
      expect(sitById(s, 'here').attached.map((a) => a.rulesName)).toEqual(['Standing Arrangements']);
      s = passDay(s);
      s = apply(s, { type: 'CommitEndeavour', situationId: 'here', party: night.party, carried: [] }, 'troupe');
    }
    s = challenge(s, 'A', 'tomas');
    const supplies = s.players.world.resources.supplies;
    s = intervene(s, 'worldGrog', 'hob', { choices: { capability: 'influence' } });
    expect(s.players.world.resources.responses).toBe(2);
    expect(s.players.world.resources.supplies).toBe(supplies - (arrangements ? 0 : 1));
    const troupeSupplies = s.players.troupe.resources.supplies;
    s = apply(s, { type: 'InvokeReply', planId: 'the-answer-already-sent' }, 'troupe');
    expect(s.players.troupe.resources.supplies).toBe(troupeSupplies - 2);
    expect(s.pending.attempt!.requirements).toEqual([{ capability: 'influence', level: 2 }, { capability: 'magic', level: 1 }]); // raise cancelled
    expect(sitById(s, 'here').zone.support.map((r) => r.id)).toEqual(['hob']); // stays until the attempt closes
    s = apply(s, { type: 'AllocateSources' }, 'troupe'); // Tomas's Lore matches no clause: he contributes nothing
    expect(s.pending.attempt!.step).toBe(7); // Influence 2 and Magic 1 both unmet
    s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
    expect(sitById(s, 'here').zone.support).toEqual([]);
    expect(s.log.events.some((e) => e.type === 'EtherealPieceRemoved' && e.payload.permanentId === 'hob')).toBe(true);
  }
}

/** "Allocation, not carrying, consumes the Stranger." */
export function example4LuckyStranger(): void {
  const atScriptorium = (beats = 6) => {
    let s = nightAtSituation(SCRIPTORIUM, 3, ['ysabel', 'tomas'], { carried: [luckyStranger()], beats });
    s.players.world.preparedPlans = [{ instanceId: 'neg', cardId: 'the-apparatus-is-seized', mode: 'placed', situationId: 'here', marker: 1, prepaid: true, knownIdentity: true }];
    s = challenge(s, 'A', 'ysabel');
    s = intervene(s, 'preparedPlan', 'neg');
    return apply(s, { type: 'DeclineReply' }, 'troupe'); // the Negate survives the Reply
  };
  // Withhold the Stranger: only the compulsory leader effort is paid; the Stranger is not consumed.
  let s = apply(atScriptorium(), { type: 'AllocateSources', leaderCapability: 'lockwork' }, 'troupe');
  expect(s.log.events.some((e) => e.type === 'AttemptNegated')).toBe(true);
  expect(s.covenant.grogs.map((g) => g.id)).toEqual(['stranger']);
  expect(crew(s, 'ysabel').effort).toBe(1);
  expect(s.players.world.recordedPoints).toEqual([]);
  // Commit it anyway: the Negate ends the attempt after allocation, the Stranger leaves at close, its point is recorded.
  s = apply(atScriptorium(), { type: 'AllocateSources', leaderCapability: 'lockwork', externalId: 'stranger', externalCapability: 'stealth' }, 'troupe');
  expect(s.covenant.grogs).toEqual([]);
  expect(s.log.events.some((e) => e.type === 'EtherealPieceRemoved' && e.payload.permanentId === 'stranger')).toBe(true);
  expect(s.players.world.recordedPoints.map((p) => p.note)).toEqual(['Lucky Stranger']);
  // A Prevent before allocation does not consume an unallocated Stranger.
  let p = nightAtSituation(FAIR, 2, ['caterina', 'tomas'], { carried: [luckyStranger()] });
  p.players.world.hand.push('the-invitation-is-revoked');
  p = challenge(p, 'A', 'caterina');
  p = intervene(p, 'handPlan', 'the-invitation-is-revoked');
  p = apply(p, { type: 'DeclineReply' }, 'troupe');
  expect(p.log.events.some((e) => e.type === 'AttemptPrevented')).toBe(true);
  expect(p.covenant.grogs.map((g) => g.id)).toEqual(['stranger']);
  // On the last beat the unfinished endeavour overruns: Fragile destroys the carried Stranger, allocated or not.
  s = apply(atScriptorium(1), { type: 'AllocateSources', leaderCapability: 'lockwork' }, 'troupe');
  expect(s.log.events.some((e) => e.type === 'CarriedGrogDestroyed' && e.payload.grogId === 'stranger')).toBe(true);
  expect(s.covenant.grogs).toEqual([]);
}

/** "A compulsory Drive is not use or an intervention." */
export function example4ReedCrownedGuest(): void {
  const guest = worldPiece('power', 'the-reed-crowned-guest', 'guest', 'here');
  let s = nightAtSituation('the-queen-rides-through-wernford', 1, ['caterina', 'martin'], { power: guest });
  s.players.troupe.hand = ['the-answer-already-sent'];
  const b = s;
  s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: crewId('martin'), mode: 'intel' } }, 'troupe');
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  const ev = since(b, s);
  const order = types(ev);
  expect(order.indexOf('DriveFired')).toBeGreaterThan(order.indexOf('ReconnoitrePerformed'));
  expect(order.indexOf('DriveFired')).toBeLessThan(order.indexOf('IntelGained')); // settles before the Intel
  expect(sitById(s, 'here').zone.powerSlot).toMatchObject({ strain: 1, used: false, driveFired: true });
  expect(s.players.world.resources.responses).toBe(3); // no response spent
  expect(ev.some((e) => e.type === 'EtherealPieceConsumed')).toBe(false); // the Drive does not consume it
  // Its later paid intervention consumes it, even though cancelled; it stays until that attempt closes.
  s = challenge(s, 'A', 'caterina');
  s = intervene(s, 'power', 'guest', { payment: 'safe' });
  s = apply(s, { type: 'InvokeReply', planId: 'the-answer-already-sent' }, 'troupe');
  expect(sitById(s, 'here').zone.powerSlot?.id).toBe('guest');
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'stealth', assistantId: crewId('martin'), assistantCapability: 'stealth' }, 'troupe');
  expect(s.pending.attempt!.step).toBe(7); // Stealth 3 of 2, Influence 0 of 1
  expect(sitById(s, 'here').zone.powerSlot?.id).toBe('guest'); // still live until the attempt closes
  s = apply(s, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
  expect(sitById(s, 'here').zone.powerSlot).toBeNull();
  expect(s.log.events.some((e) => e.type === 'EtherealPieceRemoved' && e.payload.permanentId === 'guest')).toBe(true);
}

/** "World specialists follow their assignment." */
export function example4SpecialistAssignment(): void {
  let s = started();
  // SHORTCUT: two live Situations, A at its final position (it World-concludes this Aftermath), B at I.
  s.situations = [situation('the-river-at-the-covenant-gates', 'A', 4, 1, { zone: { powerSlot: null, support: [worldPiece('specialist', 'sadistic-fey', 'fey', 'A')], holding: null } }), situation(FAIR, 'B', 1, 2)];
  s.queue = [];
  s.players.world.resources.supplies = 8;
  s = apply(s, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: 'fey', destinationSituationId: 'B' } }, 'world');
  expect(sitById(s, 'B').zone.support.map((r) => r.id)).toContain('fey');
  s = passDay(s);
  s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
  s = endStep1(s);
  expect(sitById(s, 'A').live).toBe(false); // A leaves the table; the Fey stays at B
  expect(sitById(s, 'B').zone.support.find((r) => r.id === 'fey')).toBeTruthy();
  expect(s.reserve.find((r) => r.id === 'fey')).toBeUndefined();
  // B leaves: the Fey moves to the reserve with its markers (here its used marker).
  // SHORTCUT: B is made to leave by sacrifice — five more live Situations are hand-added so the
  // Aftermath must sacrifice one, and B is given the earliest creation order.
  s = settleDawn(s);
  s.situations.push(...['s-x1', 's-x2', 's-x3', 's-x4', 's-x5'].map((id, i) => situation('the-observatory-before-the-conjunction', id, 1, 10 + i)));
  sitById(s, 'B').creationOrder = 0;
  sitById(s, 'B').zone.support.find((r) => r.id === 'fey')!.used = true;
  s = passDay(s);
  s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
  s = endStep1(s);
  expect(s.aftermath!.decision).toMatchObject({ kind: 'sacrifice', count: 1 });
  s = apply(s, { type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: ['B'] } }, 'world');
  expect(s.reserve.find((r) => r.id === 'fey')).toMatchObject({ used: true, face: 'up' });
}

/** "Attachments follow their hosts." */
export function example4Attachments(): void {
  const cane = (host: string, at = 'here'): PermanentRef => ({ kind: 'attachedPermanent', id: 'cane', definitionId: 'trick-cane', rulesName: 'Trick Cane', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: host, assignedTo: at });
  // Securing at the Fair II (route A Influence 2 AND Lore 1): Caterina leads, Tomas assists.
  const securing = (salvaging: boolean) => {
    const power = worldPiece('power', 'the-watching-bell', 'bell', 'here');
    let s = nightAtSituation(FAIR, 2, ['caterina', 'tomas'], { stage: 'securing', power });
    s.night!.salvaging = salvaging; // SHORTCUT: an earlier concession made the endeavour Salvaging
    sitById(s, 'here').attached.push(cane('bell'));
    s = declineBoth(challenge(s, 'A', 'caterina'));
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: crewId('tomas'), assistantCapability: 'lore' }, 'troupe');
    return endStep1(s);
  };
  // After a Salvage the Cane follows its surviving host to reserve and waits there.
  let s = securing(true);
  expect(s.reserve.find((r) => r.id === 'bell')!.attachmentsHeld!.map((a) => a.id)).toEqual(['cane']);
  expect(s.players.world.discard).not.toContain('trick-cane');
  // A Secure discards the Cane before its host moves to reserve.
  s = securing(false);
  expect(s.reserve.find((r) => r.id === 'bell')!.attachmentsHeld ?? []).toEqual([]);
  expect(s.players.world.discard).toContain('trick-cane');
  // Removing a specialist by its anchor discards its Cane too.
  let a = nightAtSituation(FAIR, 2, ['caterina', 'aelia'], { pieces: [worldPiece('specialist', 'sadistic-fey', 'fey', 'here')] });
  sitById(a, 'here').attached.push(cane('fey'));
  a = apply(a, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'fey', leaderId: crewId('caterina') } }, 'troupe');
  a = declineBoth(apply(a, { type: 'FinishStep1bIntel' }, 'troupe'));
  a = apply(a, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: crewId('aelia'), assistantCapability: 'magic' }, 'troupe');
  expect(a.log.events.some((e) => e.type === 'AttachmentDiscarded' && e.payload.attachmentId === 'cane')).toBe(true);
  expect(sitById(a, 'here').attached).toEqual([]);
  // Dispersing only the Cane: a Day action, 3 Supplies and 1 effort; its host stays.
  let d = started();
  d.situations = [situation(FAIR, 'here', 2, 1, { zone: { powerSlot: null, support: [worldPiece('specialist', 'sadistic-fey', 'fey', 'here')], holding: null } })];
  sitById(d, 'here').attached.push(cane('fey'));
  d.activeSeat = 'troupe';
  d.players.troupe.resources.supplies = 5;
  d = apply(d, { type: 'DayAction', action: { kind: 'Disperse', targetId: 'cane', creatureId: crewId('martin') } }, 'troupe');
  expect(d.players.troupe.resources.supplies).toBe(2);
  expect(crew(d, 'martin').effort).toBe(1);
  expect(d.phase.actionsLeft!.troupe).toBe(3);
  expect(sitById(d, 'here').zone.support.map((r) => r.id)).toEqual(['fey']);
  expect(sitById(d, 'here').attached).toEqual([]);
  // An attachment on the Situation is discarded when that Situation departs.
  let w = nightAtSituation(FAIR, 2, ['caterina', 'tomas'], { stage: 'securing' });
  sitById(w, 'here').attached.push({ kind: 'attachedPermanent', id: 'writ', definitionId: 'writ-of-personal-attendance', rulesName: 'Writ of Personal Attendance', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'here', assignedTo: 'here' });
  w.night!.salvaging = true; // SHORTCUT: an earlier concession made the endeavour Salvaging
  w = declineBoth(challenge(w, 'A', 'caterina'));
  w = endStep1(apply(w, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: crewId('tomas'), assistantCapability: 'lore' }, 'troupe'));
  expect(w.players.world.discard).toContain('writ-of-personal-attendance');
}

/** "Reread the current panel after a break." */
export function example4RereadAfterBreak(): void {
  const council = worldPiece('power', 'the-council-of-neighbours', 'council', 'here', { strain: 2 });
  let s = nightAtSituation('the-river-at-the-covenant-gates', 3, ['ysabel', 'aelia'], { stage: 'securing', power: council });
  s = declineBoth(challenge(s, 'A', 'ysabel'));
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lockwork', level: 2 }, { capability: 'lore', level: 2 }]);
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', assistantId: crewId('aelia'), assistantCapability: 'lore' }, 'troupe');
  const ev = since(b, s);
  expect(find(ev, 'PowerBroke', { powerId: 'council' })).toBeTruthy();
  expect(find(ev, 'SituationMovedByBreak')!.payload).toMatchObject({ from: 3, to: 2 });
  expect(find(ev, 'RequirementsRead')!.payload).toMatchObject({ requirements: [{ capability: 'lockwork', level: 2 }, { capability: 'lore', level: 1 }], unmet: [] });
  expect(find(ev, 'EndeavourEnded')!.payload.outcome).toBe('secured');
  expect(crew(s, 'ysabel').effort).toBe(1);
  expect(crew(s, 'aelia').effort).toBe(1);
}

/** "The anchor's target breaks first." */
export function example4AnchorTargetBreaks(): void {
  const ledger = worldPiece('power', 'the-ledger-nobody-can-read', 'ledger', 'here', { strain: 2 });
  let s = nightAtSituation('the-debts-come-due', 3, ['tomas', 'martin'], { power: ledger });
  s = apply(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: 'ledger', leaderId: crewId('tomas') } }, 'troupe');
  s = declineBoth(apply(s, { type: 'FinishStep1bIntel' }, 'troupe'));
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: crewId('martin'), assistantCapability: 'lockwork' }, 'troupe');
  const ev = since(b, s);
  expect(ev.filter((e) => e.type === 'PowerBroke')).toHaveLength(1); // broken by its Drive, not again
  expect(ev.filter((e) => e.type === 'SituationMovedByBreak')).toHaveLength(1);
  expect(sitById(s, 'here').position).toBe(2);
  expect(find(ev, 'AnchorSucceeded')).toBeTruthy();
  expect(find(ev, 'StageCleared')).toBeUndefined();
  expect(s.night!.stage).toBe('approach');
}

/** "A break lifts applied suppression." */
export function example4BreakLiftsSuppression(): void {
  const choir = worldPiece('power', 'the-choir-of-unsettled-dead', 'choir', 'here', { strain: 2 });
  // Securing at the Scriptorium II: route A Force 2 AND Lore 1.
  let s = nightAtSituation(SCRIPTORIUM, 2, ['bran', 'tomas'], { stage: 'securing', power: choir });
  s = challenge(s, 'A', 'bran');
  s = intervene(s, 'power', 'choir', { payment: 'safe', choices: { targetId: crewId('bran') } });
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: crewId('tomas'), assistantCapability: 'lore' }, 'troupe');
  const ev = since(b, s);
  expect(find(ev, 'ContributionSuppressed', { sourceId: crewId('bran') })).toBeTruthy();
  expect(find(ev, 'PowerBroke', { powerId: 'choir' })).toBeTruthy();
  expect(find(ev, 'SituationMovedByBreak')).toBeTruthy();
  expect(find(ev, 'ContributionRestored', { sourceId: crewId('bran') })).toBeTruthy();
  expect(find(ev, 'EndeavourEnded')!.payload.outcome).toBe('secured');
}

/** "One Steer a Day." */
export function example4OneSteer(): void {
  let s = started();
  s.situations = [situation('the-boundaries-that-moved', 'bounds', 3, 1), situation(FAIR, 'fair', 3, 2, { zone: { powerSlot: worldPiece('power', 'the-watching-bell', 'bell', 'fair'), support: [], holding: null } })];
  s.queue = [];
  s.players.world.resources.supplies = 8;
  s.players.troupe.resources.supplies = 8;
  const b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: 'bounds' } }, 'world');
  expect(s.players.world.resources.supplies).toBe(7); // the base 1 Supply; Reorganisation does not raise it
  expect(sitById(s, 'bounds').position).toBe(2);
  expect(since(b, s).some((e) => e.type === 'ArrivalResolved')).toBe(false); // moving back creates no arrival
  expect(sitById(s, 'bounds').zone.powerSlot).toBeNull();
  s = apply(s, { type: 'Pass' }, 'troupe');
  expectRejected(attempt(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: 'fair' } }, 'world'), 'ILLEGAL_COMMAND', "Already Steered this Day");
  // Reorganisation now makes later paid Day actions Costly 1.
  s = apply(s, { type: 'DayAction', action: { kind: 'SealRoute', situationId: 'fair', stage: 'approach', route: 'B' } }, 'world'); // zero-cost: unaffected
  expect(s.players.world.resources.supplies).toBe(7);
  // A paid Day action is now Costly 1, for either seat: Rest 1 → 2, Demobilise 1 → 2.
  s = apply(s, { type: 'DayAction', action: { kind: 'Rest', creatureId: crewId('aelia') } }, 'troupe');
  expect(s.players.troupe.resources.supplies).toBe(6);
  s = apply(s, { type: 'DayAction', action: { kind: 'DemobilisePower', powerId: 'bell' } }, 'world');
  expect(s.players.world.resources.supplies).toBe(5);
  // Next Dawn: drifts back to III (no arrival at III); the daily allowance resets.
  s = declineCycle(s);
  expect(sitById(s, 'bounds').position).toBe(3);
  expect(s.players.world.dailySteerUsed).toBe(false);
  if (s.activeSeat === 'troupe') s = apply(s, { type: 'Pass' }, 'troupe');
  const before = s.players.world.resources.supplies;
  s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: 'bounds' } }, 'world');
  expect(s.players.world.resources.supplies).toBe(before - 1);
}

/** "Steer back, arrive again." */
export function example4SteerBackArriveAgain(): void {
  let s = started();
  s.situations = [situation('the-stair-beneath-the-ash-monastery', 'stair', 2, 1, { zone: { powerSlot: null, support: [worldGrog('the-charnel-house', 'dead-1', 'stair'), worldGrog('the-charnel-house', 'dead-2', 'stair')], holding: null } })];
  s.queue = [];
  const b = s;
  s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: 'stair' } }, 'world');
  expect(sitById(s, 'stair').position).toBe(1);
  expect(since(b, s).some((e) => e.type === 'ArrivalResolved')).toBe(false);
  // Until Dawn the Troupe can Disperse a grog (or take the job at the I panel).
  s = apply(s, { type: 'DayAction', action: { kind: 'Disperse', targetId: 'dead-1', creatureId: crewId('martin') } }, 'troupe');
  expect(sitById(s, 'stair').zone.support.map((r) => r.id)).toEqual(['dead-2']);
  s = declineCycle(s);
  expect(sitById(s, 'stair').position).toBe(2);
  expect(sitById(s, 'stair').zone.support.filter((r) => r.kind === 'grog')).toHaveLength(2); // II brings another grog
}

/** "The same Guard grows" and "One powerful contribution". */
export function example4GuardGrows(): void {
  let s = started();
  s.situations = [situation(SCRIPTORIUM, 'here', 3, 1)];
  s.queue = [];
  s.activeSeat = 'troupe';
  s.players.troupe.resources.supplies = 12;
  s.players.troupe.hand = ['greybanks-gatehouse-plan', 'greybanks-gatehouse-plan'];
  const gatehouse = s.covenant.holdings.find((h) => h.rulesName === "Greybank's Gatehouse")!;
  s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: gatehouse.id } }, 'troupe');
  const guard = s.covenant.grogs[0]!;
  expect(guard.capabilities).toEqual([{ capability: 'force', level: 1 }]);
  s = apply(s, { type: 'Pass' }, 'world');
  let supplies = s.players.troupe.resources.supplies;
  s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'greybanks-gatehouse-plan', choices: { mode: 'enhance', holdingId: gatehouse.id, capability: 'force' } } }, 'troupe');
  expect(s.players.troupe.resources.supplies).toBe(supplies - 2);
  expect(s.covenant.holdings.find((h) => h.id === gatehouse.id)!.upgrades).toEqual([{ capability: 'force', level: 2 }]);
  s = apply(s, { type: 'Pass' }, 'world');
  supplies = s.players.troupe.resources.supplies;
  s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'greybanks-gatehouse-plan', choices: { mode: 'enhance', holdingId: gatehouse.id, capability: 'force' } } }, 'troupe');
  expect(s.players.troupe.resources.supplies).toBe(supplies - 2);
  expect(s.covenant.holdings.find((h) => h.id === gatehouse.id)!.upgrades).toEqual([{ capability: 'force', level: 3 }]);
  expect(s.covenant.grogs).toHaveLength(1); // no new Hire
  expect(s.covenant.grogs[0]!.used).toBe(guard.used);
  // One powerful contribution: Securing A at III (Force 3 AND Lore 1) plus the Custodian's Stealth 1.
  // (The manual's Force 3 AND Lore 2 AND Stealth 1 route is hypothetical; this is the closest real one.)
  s = passDay(s);
  s.situations[0]!.zone.powerSlot = worldPiece('power', 'custodian-under-water', 'custodian', 'here');
  s = apply(s, { type: 'CommitEndeavour', situationId: 'here', party: [crewId('tomas'), crewId('martin')], carried: [guard.id] }, 'troupe');
  s.night!.stage = 'securing'; s.night!.stageIndex = 2; s.phase.stage = 'securing'; // SHORTCUT: Approach and Undertaking already cleared
  s = challenge(s, 'A', 'tomas');
  s = intervene(s, 'power', 'custodian', { payment: 'safe' });
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'force', level: 3 }, { capability: 'lore', level: 1 }, { capability: 'stealth', level: 1 }]);
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: crewId('martin'), assistantCapability: 'stealth', externalId: guard.id, externalCapability: 'force' }, 'troupe');
  const frozen = find(since(b, s), 'SourcesAllocated')!.payload.frozen as { id: string; capability: string; level: number }[];
  expect(frozen.find((x) => x.id === guard.id)).toMatchObject({ capability: 'force', level: 3 });
  expect(find(since(b, s), 'EndeavourEnded')!.payload.outcome).toBe('secured');
  expect(s.covenant.grogs[0]!.used).toBe(true); // used for the rest of the Night
  expect(crew(s, 'tomas').effort).toBe(1);
  expect(crew(s, 'martin').effort).toBe(1);
}

/** "Same name, shared benefit." */
export function example4SharedBenefit(): void {
  const archive = (id: string, role: PermanentRef['role']): PermanentRef => ({ kind: 'holding', id, definitionId: 'friends-at-the-archive-holding', rulesName: 'Friends at the Archive', controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, role });
  let s = started();
  // SHORTCUT: Archive A (created earlier by a Friends at the Archive Plan) and Archive B (earned by
  // Securing the Scriptorium) are already at the covenant; only the Fair is live.
  s.situations = [situation(FAIR, 'here', 2, 1)];
  s.queue = [];
  s.covenant.holdings.push(archive('archive-a', 'permanent'), archive('archive-b', 'reward'));
  s.activeSeat = 'troupe';
  s.players.troupe.resources.supplies = 12;
  s.players.troupe.hand = ['friends-at-the-archive-plan'];
  s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'archive-a' } }, 'troupe');
  s = apply(s, { type: 'Pass' }, 'world');
  s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'archive-b' } }, 'troupe');
  const [scribeA, scribeB] = s.covenant.grogs.map((g) => g.id) as [string, string];
  expect(s.covenant.grogs.map((g) => g.capabilities)).toEqual([[{ capability: 'lore', level: 1 }], [{ capability: 'lore', level: 1 }]]);
  s = apply(s, { type: 'Pass' }, 'world');
  // Enhance only A to Lore 2.
  s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'friends-at-the-archive-plan', choices: { mode: 'enhance', holdingId: 'archive-a', capability: 'lore' } } }, 'troupe');
  expect(s.covenant.holdings.find((h) => h.id === 'archive-a')!.upgrades).toEqual([{ capability: 'lore', level: 2 }]);
  expect(s.covenant.holdings.find((h) => h.id === 'archive-b')!.upgrades ?? []).toEqual([]); // B's own profile stays at Lore 1
  s = apply(s, { type: 'Pass' }, 'world');
  // A Scribe Hired after A reached Lore 2 is no different.
  s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'archive-a' } }, 'troupe');
  const scribeC = s.covenant.grogs[2]!.id;
  /** The level a Scribe offers, read from its frozen contribution on Approach B (Stealth 2 AND Lore 1). */
  const offered = (from: GameState, scribe: string): number => {
    let n = nightAtSituation(FAIR, 2, ['martin']);
    n.covenant = structuredClone(from.covenant);
    n.night!.carried = [scribe];
    n = declineBoth(challenge(n, 'B', 'martin'));
    const b = n;
    n = apply(n, { type: 'AllocateSources', leaderCapability: 'stealth', externalId: scribe, externalCapability: 'lore' }, 'troupe');
    return (find(since(b, n), 'SourcesAllocated')!.payload.frozen as { id: string; level: number }[]).find((x) => x.id === scribe)!.level;
  };
  // A's profile applies to every Scribe the Troupe controls: both (and the new one) offer Lore 2.
  for (const id of [scribeA, scribeB, scribeC]) expect(offered(s, id)).toBe(2);
  // A is discarded when gaining a holding at a full covenant: both Scribes return to their printed Lore 1.
  let g = nightAtSituation(FAIR, 2, ['caterina', 'tomas'], { stage: 'securing' });
  g.covenant = structuredClone(s.covenant);
  g.covenant.holdings.push({ kind: 'holding', id: 'ferrymen', definitionId: 'the-ferrymen', rulesName: 'The Ferrymen', controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, role: 'reward' });
  expect(g.covenant.holdings).toHaveLength(4);
  g = declineBoth(challenge(g, 'A', 'caterina'));
  g = apply(g, { type: 'AllocateSources', leaderCapability: 'influence', assistantId: crewId('tomas'), assistantCapability: 'lore' }, 'troupe');
  g = endStep1(g);
  expect(g.aftermath!.decision).toMatchObject({ kind: 'troupeReward', rewardDefinitionId: 'luck-borrowed-at-the-fair' });
  g = apply(g, { type: 'AftermathChoice', choice: { kind: 'troupeReward', discardHoldingId: 'archive-a' } }, 'troupe');
  expect(g.covenant.holdings.map((h) => h.id)).not.toContain('archive-a');
  for (const id of [scribeA, scribeB]) expect(offered(g, id)).toBe(1);
}

/** "Spend the last contingency on one result." */
export function example4LastContingency(): void {
  const custodian = worldPiece('power', 'custodian-under-water', 'custodian', 'here');
  const setup = (extra?: (s: GameState) => void) => {
    let s = nightAtSituation(SCRIPTORIUM, 3, ['ysabel', 'tomas'], { power: custodian, carried: [tool('quiet-passage-kit', 'kit')] });
    s.players.troupe.hand = ['the-last-contingency'];
    extra?.(s);
    return s;
  };
  let s = challenge(setup(), 'A', 'ysabel');
  s = intervene(s, 'power', 'custodian', { payment: 'safe' });
  const supplies = s.players.troupe.resources.supplies;
  s = apply(s, { type: 'InvokeReply', planId: 'the-last-contingency' }, 'troupe');
  expect(s.players.troupe.resources.supplies).toBe(supplies - 3);
  expect(s.pending.attempt!.requirements).toEqual([{ capability: 'lockwork', level: 3 }, { capability: 'stealth', level: 2 }]);
  // No tool or grog can join that allocation: the Plan reserves the external slot.
  expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lockwork', boost: 'push', externalId: 'kit', externalCapability: 'stealth', clauseAnswerCapability: 'stealth' }, 'troupe'), 'ILLEGAL_TARGET', "The Reply Plan reserves the external slot");
  const b = s;
  s = apply(s, { type: 'AllocateSources', leaderCapability: 'lockwork', boost: 'push', clauseAnswerCapability: 'stealth' }, 'troupe');
  const ev = since(b, s);
  expect(find(ev, 'RequirementsRead')!.payload.unmet).toEqual([]);
  expect(find(ev, 'StageCleared', { stage: 'approach' })).toBeTruthy();
  expect(s.night!.salvaging).toBe(false); // cleanly
  expect(find(ev, 'CastRecorded')).toBeUndefined(); // not Magic, no Cast
  expect(s.players.troupe.discard).toContain('the-last-contingency');
  expect(crew(s, 'ysabel')).toMatchObject({ effort: 1, fatigue: 'new' });
  // A surviving Negate ends the attempt at its usual step instead.
  let n = setup((x) => { x.players.world.preparedPlans = [{ instanceId: 'neg', cardId: 'the-apparatus-is-seized', mode: 'placed', situationId: 'here', marker: 1, prepaid: true, knownIdentity: true }]; });
  n = intervene(challenge(n, 'A', 'ysabel'), 'preparedPlan', 'neg');
  n = apply(n, { type: 'InvokeReply', planId: 'the-last-contingency' }, 'troupe');
  n = apply(n, { type: 'AllocateSources', leaderCapability: 'lockwork', clauseAnswerCapability: 'stealth' }, 'troupe');
  expect(n.log.events.some((e) => e.type === 'AttemptNegated')).toBe(true);
  expect(n.night!.stage).toBe('approach');
}

export function example4(): void {
  example4GrogAnchor();
  example4CancelledHob();
  example4LuckyStranger();
  example4ReedCrownedGuest();
  example4SpecialistAssignment();
  example4Attachments();
  example4RereadAfterBreak();
  example4AnchorTargetBreaks();
  example4BreakLiftsSuppression();
  example4OneSteer();
  example4SteerBackArriveAgain();
  example4GuardGrows();
  example4SharedBenefit();
  example4LastContingency();
}

