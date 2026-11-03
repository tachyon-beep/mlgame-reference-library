import type { CardDatabase } from '@rc1/data';
import { makeRng, shuffle } from './rng.ts';
import {
  handleAftermathChoice, handleChooseDawnRefill, handleCommit, handleConcede, handleDayAction,
  handleDecline, handlePass, handlePlaceReserved, handleRecoveryPlans, handleSpendIntel,
  handleSubmitDiscards, liveSituations,
} from './phases.ts';
import {
  handleAllocate, handleConcedeOrFail, handleDeclareIntervention, handleDeclineIntervention,
  handleDeclineReply, handleFinishStep1b, handleForcedChoice, handleInvokeReply,
  handleNightDeclaration, legalChallengeCommands,
} from './challenge.ts';
import type {
  Command, CommandError, EngineContext, GameEvent, GameState, LegalCommandDescriptor,
  PermanentRef, ReduceResult, Seat,
} from './types.ts';

function reject(state: GameState, error: CommandError): ReduceResult { return { ok: false, error, state, events: [] }; }
const clone = <T>(v: T): T => structuredClone(v);

function buildDeck(db: CardDatabase, seat: Seat): string[] {
  const entries = db.deckEntries(seat === 'troupe' ? 'troupe' : 'world');
  const cards: string[] = [];
  for (const e of entries) for (let i = 0; i < e.copies; i++) cards.push(e.definitionId);
  return cards;
}
function draw(deck: string[], count: number): { drawn: string[]; deck: string[] } {
  return { drawn: deck.slice(0, count), deck: deck.slice(count) };
}

/** Apply FinishOpeningPlacement: resources, hands, first Dawn (no drift/refill/recovery). */
function finishOpeningPlacement(ctx: EngineContext, state: GameState): ReduceResult {
  const db = ctx.data;
  const next = clone(state);
  const emitted: GameEvent[] = [];
  const rng = makeRng(`${state.meta.seed}:decks`);
  const order: Seat[] = ['troupe', 'world'];
  const decks = new Map<Seat, string[]>();
  for (const seat of order) decks.set(seat, shuffle(buildDeck(db, seat), rng));
  for (const seat of order) {
    const d = decks.get(seat)!;
    const out = draw(d, 5);
    decks.set(seat, out.deck);
    const p = next.players[seat];
    p.hand = out.drawn; p.deck = out.deck;
    p.resources = { supplies: 5, vis: seat === 'troupe' ? 2 : 0, intelBySituation: {}, responses: 0, dayActions: 0 };
  }
  next.pending.setup = undefined;
  emitted.push(
    { type: 'OpeningPlacementFinished', payload: {}, visibility: 'public', seq: next.log.seq },
    { type: 'ResourcesSet', payload: { troupeSupplies: 5, troupeVis: 2, worldSupplies: 5 }, visibility: 'public', seq: next.log.seq + 1 },
  );
  for (const seat of order) {
    const p = next.players[seat];
    p.dailySteerUsed = false;
    p.resources.supplies += 3;
    p.resources.dayActions = 4;
    const d = draw(p.deck, 1);
    p.hand.push(...d.drawn); p.deck = d.deck;
    if (seat === 'troupe') for (const ref of p.creatures) ref.effort = 2;
  }
  next.meta.status = 'playing';
  next.phase = { kind: 'day', actionsLeft: { troupe: 4, world: 4 }, passesInRow: 0 };
  next.activeSeat = 'world';
  emitted.push(
    { type: 'DawnResolved', payload: { cycle: 1, firstDawn: true, troupeSupplies: 8, worldSupplies: 8, troupeHand: 6, worldHand: 6, dayActions: 4 }, visibility: 'public', seq: next.log.seq + 2 },
    { type: 'PhaseChanged', payload: { phase: 'day', cycle: 1, activeSeat: 'world' }, visibility: 'public', seq: next.log.seq + 3 },
  );
  next.log.seq += emitted.length;
  next.log.events.push(...emitted);
  return { ok: true, state: next, events: emitted };
}

function actorDefault(state: GameState, command: Command, actor?: Seat): Seat {
  if (actor) return actor;
  if (command.type === 'PlaceOpeningSpecialist') return 'world';
  if (command.type === 'FinishOpeningPlacement') return 'world';
  if (command.type === 'CommitEndeavour' || command.type === 'DeclineEndeavour') return 'troupe';
  if (command.type === 'AftermathChoice') return 'world';
  if (command.type === 'NightAction') return 'troupe';
  return state.activeSeat ?? 'troupe';
}

export function reduce(ctx: EngineContext, state: GameState, command: Command, actor?: Seat): ReduceResult {
  const seat = actorDefault(state, command, actor);
  if (state.meta.status === 'ended' && command.type !== 'Ping') return reject(state, { code: 'ILLEGAL_COMMAND', message: 'The game has ended.' });
  switch (command.type) {
    case 'Ping': {
      const emitted: GameEvent[] = [{ type: 'Pong', payload: {}, visibility: 'public', seq: state.log.seq }];
      return { ok: true, state, events: emitted };
    }
    case 'StartGame':
      return reject(state, { code: 'WRONG_PHASE', message: 'A game is already created; use createGame() for the initial state.' });
    case 'PlaceOpeningSpecialist': {
      if (state.phase.kind !== 'setup' || !state.pending.setup) return reject(state, { code: 'WRONG_PHASE', message: 'Opening specialists are only placed during setup.' });
      if (seat !== 'world') return reject(state, { code: 'NOT_YOUR_TURN', message: 'The World places opening specialists.' });
      if (state.pending.setup.placementsLeft <= 0) return reject(state, { code: 'ILLEGAL_COMMAND', message: 'No opening placements remain.' });
      const specialist = ctx.data.findCard((c) => c.family === 'specialist' && c.id === command.profileId);
      if (!specialist) return reject(state, { code: 'ILLEGAL_TARGET', message: `Unknown specialist profile ${command.profileId}` });
      if (command.face !== 'up' && command.face !== 'down') return reject(state, { code: 'ILLEGAL_COMMAND', message: 'face must be up or down' });
      if (specialist.countsToward === 'moduleOnly' || (specialist as any).moduleOnly) return reject(state, { code: 'ILLEGAL_TARGET', message: 'Module-only profile not available in this release.' });
      const situation = state.situations.find((s) => s.id === command.situationId);
      if (!situation) return reject(state, { code: 'ILLEGAL_TARGET', message: `Unknown Situation ${command.situationId}` });
      if (situation.zone.support.length >= 4) return reject(state, { code: 'ILLEGAL_TARGET', message: 'Support places are full.' });
      const next = clone(state);
      const sit = next.situations.find((s) => s.id === command.situationId)!;
      const ref: PermanentRef = { kind: 'specialist', id: `spec-${sit.id}-${sit.zone.support.length + 1}`, definitionId: specialist.id, rulesName: specialist.rulesName, controller: 'world', owner: 'world', face: command.face, isToken: true, assignedTo: sit.id };
      sit.zone.support.push(ref);
      next.pending.setup!.placementsLeft -= 1;
      const emitted: GameEvent[] = [{ type: 'SpecialistPlaced', payload: { situationId: sit.id, tokenId: ref.id, face: command.face, ...(command.face === 'up' ? { definitionId: specialist.id } : {}) }, visibility: 'public', seq: next.log.seq }];
      next.log.seq += 1; next.log.events.push(...emitted);
      return { ok: true, state: next, events: emitted };
    }
    case 'FinishOpeningPlacement': {
      if (state.phase.kind !== 'setup' || !state.pending.setup) return reject(state, { code: 'WRONG_PHASE', message: 'The opening placement window is already closed.' });
      if (seat !== 'world') return reject(state, { code: 'NOT_YOUR_TURN', message: 'Only the World may finish opening placement.' });
      return finishOpeningPlacement(ctx, state);
    }
    case 'DayAction': return handleDayAction(ctx, state, seat, command.action);
    case 'Pass': return handlePass(ctx, state, seat);
    case 'SpendIntel': return handleSpendIntel(ctx, state, seat, command.situationId, command.itemId);
    case 'ChooseDawnRefill': return handleChooseDawnRefill(ctx, state, seat, command.queueCardId);
    case 'PlaceReservedPermanents': return handlePlaceReserved(ctx, state, seat, command.assignments);
    case 'RecoveryPlanDestinations': return handleRecoveryPlans(ctx, state, seat, command.assignments);
    case 'SubmitDiscards': return handleSubmitDiscards(ctx, state, seat, command.cardIds);
    case 'CommitEndeavour': return handleCommit(ctx, state, seat, command.situationId, command.party, command.carried);
    case 'DeclineEndeavour': return handleDecline(ctx, state, seat);
    case 'AftermathChoice': return handleAftermathChoice(ctx, state, seat, command.choice);
    case 'NightAction': return handleNightDeclaration(ctx, state, seat, command);
    case 'FinishStep1bIntel': return handleFinishStep1b(ctx, state, seat);
    case 'DeclineIntervention': return handleDeclineIntervention(ctx, state, seat);
    case 'DeclareIntervention': return handleDeclareIntervention(ctx, state, seat, command.sourceKind, command.sourceId, command.payment, command.choices ?? {});
    case 'ResolveForcedChoice': return handleForcedChoice(ctx, state, seat, command.option);
    case 'DeclineReply': return handleDeclineReply(ctx, state, seat);
    case 'InvokeReply': return handleInvokeReply(ctx, state, seat, command.planId, command.capability, command.targetId);
    case 'AllocateSources': return handleAllocate(ctx, state, seat, command);
    case 'ConcedeOrFail': return handleConcedeOrFail(ctx, state, seat, command.choice);
    case 'ConcedeMatch': return handleConcede(state, seat);
    default: return reject(state, { code: 'UNKNOWN_COMMAND', message: 'Unknown command.' });
  }
}

export function legalCommands(ctx: EngineContext, state: GameState, seat: Seat): LegalCommandDescriptor[] {
  const phase = state.phase.kind;
  const list: LegalCommandDescriptor[] = [];
  if (phase === 'setup') {
    if (seat === 'world' && (state.pending.setup?.placementsLeft ?? 0) > 0) {
      list.push({ commandType: 'PlaceOpeningSpecialist', phase, actor: 'world', enabled: true, rule: 'CORE-002', input: { profiles: ctx.data.cardsByFamily('specialist').map((c) => c.id), situations: state.situations.map((s) => s.id), placementsLeft: state.pending.setup!.placementsLeft } });
    }
    if (seat === 'world') list.push({ commandType: 'FinishOpeningPlacement', phase, actor: 'world', enabled: true, rule: 'CORE-003' });
  } else if (phase === 'day') {
    if (state.activeSeat === seat) {
      list.push({ commandType: 'Pass', phase, actor: seat, enabled: true, rule: 'CORE-030' });
      for (const kind of ['GainSupplies', 'DrawCard', 'PreparePlan', 'ReclaimPlan', 'PlayDayPlan', 'DeployCard', 'HireGrog', 'RelocatePiece', 'Reconnoitre', 'Distil', 'Rest', 'Disperse', 'SteerSituation', 'IntroduceSituation', 'ContainPower', 'DemobilisePower', 'RecruitSpecialist', 'SealRoute']) list.push({ commandType: `DayAction:${kind}`, phase, actor: seat, enabled: true });
      if (seat === 'troupe') list.push({ commandType: 'SpendIntel', phase, actor: seat, enabled: true });
    }
  } else if (phase === 'dusk') {
    if (state.phase.stage === 'discard') list.push({ commandType: 'SubmitDiscards', phase, actor: seat, enabled: !state.pending.dusk?.submitted[seat] });
    if (state.phase.stage === 'intel' || (state.phase.stage === 'discard' && state.pending.dusk?.submitted[seat])) {
      list.push({ commandType: 'SpendIntel', phase, actor: 'troupe', enabled: seat === 'troupe' });
      list.push({ commandType: 'CommitEndeavour', phase, actor: 'troupe', enabled: seat === 'troupe' });
      list.push({ commandType: 'DeclineEndeavour', phase, actor: 'troupe', enabled: seat === 'troupe' });
    }
  } else if (phase === 'night' || state.pending.attempt) {
    for (const commandType of legalChallengeCommands(state, seat)) list.push({ commandType, phase: state.phase.kind, actor: seat, enabled: true });
    if (state.pending.nightAction && seat === 'troupe') { list.push({ commandType: 'InvokeReply', phase: state.phase.kind, actor: seat, enabled: true }); list.push({ commandType: 'DeclineReply', phase: state.phase.kind, actor: seat, enabled: true }); }
  } else if (phase === 'aftermath') {
    if (state.aftermath?.step === 1 && seat === 'world') {
      list.push({ commandType: 'AftermathChoice:discharge', phase, actor: 'world', enabled: true });
      list.push({ commandType: 'AftermathChoice:endStep1', phase, actor: 'world', enabled: true });
    }
  } else if (phase === 'dawn' && state.phase.stage === 'refill') {
    list.push({ commandType: 'ChooseDawnRefill', phase, actor: 'world', enabled: seat === 'world', input: { choices: state.queue.slice(0, 2) } });
  } else if (phase === 'dawn' && state.phase.stage === 'recovery' && state.pending.recovery) {
    if (seat === 'world' && !state.pending.recovery.placed) list.push({ commandType: 'PlaceReservedPermanents', phase, actor: 'world', enabled: true, input: { reserved: state.reserve.map((r) => ({ permanentId: r.id, kind: r.kind, definitionId: r.definitionId })), situations: liveSituations(state).map((s) => s.id) } });
    if (state.pending.recovery.placed && state.pending.recovery.plans[seat] === null) list.push({ commandType: 'RecoveryPlanDestinations', phase, actor: seat, enabled: true, input: { plans: state.players[seat].preparedPlans.filter((p) => p.mode === 'unbound').map((p) => p.instanceId ?? p.cardId), situations: liveSituations(state).map((s) => s.id) } });
  }
  list.push({ commandType: 'ConcedeMatch', phase, actor: seat, enabled: state.meta.status === 'playing' });
  return list;
}
