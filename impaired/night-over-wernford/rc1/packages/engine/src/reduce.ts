import type { CardDatabase } from '@rc1/data';
import { makeRng, shuffle } from './rng.ts';
import {
  handleAftermathChoice, handleChooseDawnRefill, handleCommit, handleConcede, handleDayAction,
  handleDecline, handlePass, handlePlaceReserved, handleRecoveryPlans, handleSpendIntel,
  handleSubmitDiscards,
} from './phases.ts';
import {
  handleAllocate, handleConcedeOrFail, handleDeclareIntervention, handleDeclineIntervention,
  handleDeclineReply, handleFinishStep1b, handleForcedChoice, handleInvokeReply,
  handleNightDeclaration,
} from './challenge.ts';
import { validateCommandShape } from './validate.ts';
import type {
  Command, CommandError, EngineContext, GameEvent, GameState,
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

/**
 * Seat on whose behalf an actor-less call acts (ENG-12). Only commands whose owner is unambiguous from the state are
 * inferred; seat-ambiguous commands (either seat may issue them in the same window) return null and are refused.
 * Authoritative callers (the server) always pass the actor explicitly.
 */
function actorDefault(state: GameState, command: Command, actor?: Seat): Seat | null {
  if (actor) return actor;
  switch (command.type) {
    case 'PlaceOpeningSpecialist': case 'FinishOpeningPlacement': return 'world';
    case 'CommitEndeavour': case 'DeclineEndeavour': return 'troupe';
    case 'NightAction': return 'troupe';
    case 'AftermathChoice': {
      if (command.choice.kind === 'discharge' || command.choice.kind === 'endStep1') return 'world';
      // The open decision names its owner: only the Troupe's reward discard belongs to the Troupe.
      return state.aftermath?.decision?.kind === 'troupeReward' ? 'troupe' : 'world';
    }
    case 'SubmitDiscards': case 'RecoveryPlanDestinations': case 'ConcedeMatch': return null;
    default: return state.activeSeat ?? 'troupe';
  }
}

export function reduce(ctx: EngineContext, state: GameState, command: Command, actor?: Seat): ReduceResult {
  const malformed = validateCommandShape(command);
  if (malformed) return reject(state, malformed);
  if (actor !== undefined && actor !== 'troupe' && actor !== 'world') return reject(state, { code: 'NOT_YOUR_TURN', message: 'Unknown actor seat.' });
  if (command.type === 'Ping') return { ok: true, state, events: [] };
  const resolved = actorDefault(state, command, actor);
  if (!resolved) return reject(state, { code: 'NOT_YOUR_TURN', message: `${command.type} can be issued by either seat; the acting seat must be given.` });
  const seat: Seat = resolved;
  if (state.meta.status === 'ended') return reject(state, { code: 'ILLEGAL_COMMAND', message: 'The game has ended.' });
  const result = dispatch(ctx, state, command, seat);
  return result.ok ? trimRevealedHands(result) : result;
}

/** Keep each seat's public `revealedHand` a sub-multiset of its hand (hidden copies leave first). */
function trimRevealedHands(result: ReduceResult & { ok: true }): ReduceResult {
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const p = result.state.players[seat];
    if (!p.revealedHand?.length) continue;
    // Dusk discards are already out of the hand but not yet revealed: trimming now would tell the
    // opponent which revealed card was discarded. The post-reveal list is applied at the reveal.
    if (result.state.pending.dusk?.revealedAfter?.[seat] !== undefined) continue;
    const left = [...p.hand];
    const kept: string[] = [];
    for (const id of p.revealedHand) {
      const i = left.indexOf(id);
      if (i >= 0) { kept.push(id); left.splice(i, 1); }
    }
    if (kept.length !== p.revealedHand.length) p.revealedHand = kept;
  }
  return result;
}

function dispatch(ctx: EngineContext, state: GameState, command: Command, seat: Seat): ReduceResult {
  switch (command.type) {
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
    case 'CommitEndeavour': return handleCommit(ctx, state, seat, command.situationId, command.party, command.carried ?? []);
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
