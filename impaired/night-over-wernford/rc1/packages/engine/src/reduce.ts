import type { CardDatabase } from '@rc1/data';
import { makeRng, shuffle } from './rng.ts';
import type {
  Command, CommandError, EngineContext, GameEvent, GameState, LegalCommandDescriptor,
  PlayerState, PermanentRef, ReduceResult, Seat,
} from './types.ts';

function reject(state: GameState, error: CommandError): ReduceResult {
  return { ok: false, error, state, events: [] };
}

function clone<T>(value: T): T { return structuredClone(value); }

function eventSeq(state: GameState, offset: number): number { return state.log.seq + offset; }

function pushEvent(state: GameState, drafts: Omit<GameEvent, 'seq'>[], emitted: GameEvent[]): void {
  for (const d of drafts) {
    const event: GameEvent = { ...d, seq: eventSeq(state, emitted.length) } as GameEvent;
    emitted.push(event);
  }
}

function buildDeck(db: CardDatabase, seat: Seat): string[] {
  const entries = db.deckEntries(seat === 'troupe' ? 'troupe' : 'world');
  const cards: string[] = [];
  for (const e of entries) for (let i = 0; i < e.copies; i++) cards.push(e.definitionId);
  return cards;
}

function draw(deck: string[], count: number): { drawn: string[]; deck: string[] } {
  return { drawn: deck.slice(0, count), deck: deck.slice(count) };
}

/** Apply FinishOpeningPlacement: resources, hands, first Dawn. Deterministic deck shuffles come from seed+':decks'. */
function finishOpeningPlacement(ctx: EngineContext, state: GameState): ReduceResult {
  const db = ctx.data;
  const next = clone(state);
  const emitted: GameEvent[] = [];
  const rng = makeRng(`${state.meta.seed}:decks`);
  const order: Seat[] = ['troupe', 'world'];
  const decks = new Map<Seat, string[]>();
  for (const seat of order) decks.set(seat, shuffle(buildDeck(db, seat), rng));
  const hands = new Map<Seat, string[]>();
  for (const seat of order) {
    const d = decks.get(seat)!;
    const out = draw(d, 5);
    hands.set(seat, out.drawn);
    decks.set(seat, out.deck);
    const p = next.players[seat];
    p.hand = out.drawn;
    p.deck = out.deck;
    p.resources = { supplies: 5, vis: seat === 'troupe' ? 2 : 0, intelBySituation: {}, responses: 0, dayActions: 0 };
  }
  next.pending.setup = undefined;
  pushEvent(next, [
    { type: 'OpeningPlacementFinished', payload: {}, visibility: 'public' },
    { type: 'ResourcesSet', payload: { troupeSupplies: 5, troupeVis: 2, worldSupplies: 5 }, visibility: 'public' },
  ], emitted);

  // First Dawn: no drift/refill/recovery; reset, raise effort to 2, income, draw, day actions.
  for (const seat of order) {
    const p = next.players[seat];
    p.dailySteerUsed = false;
    p.resources.supplies += 3;
    p.resources.dayActions = 4;
    const d = draw(p.deck, 1);
    p.hand.push(...d.drawn);
    p.deck = d.deck;
    if (seat === 'troupe') for (const ref of p.creatures) ref.effort = 2;
  }
  next.meta.status = 'playing';
  next.phase = { kind: 'day', actionsLeft: { troupe: 4, world: 4 }, passesInRow: 0 };
  next.activeSeat = 'world';
  pushEvent(next, [
    { type: 'DawnResolved', payload: { cycle: 1, firstDawn: true, troupeSupplies: 8, worldSupplies: 8, troupeHand: 6, worldHand: 6, dayActions: 4 }, visibility: 'public' },
    { type: 'PhaseChanged', payload: { phase: 'day', cycle: 1, activeSeat: 'world' }, visibility: 'public' },
  ], emitted);
  next.log.seq += emitted.length;
  next.log.events.push(...emitted);
  return { ok: true, state: next, events: emitted };
}

/** Deterministic engine entry point. Pure: the input state is never mutated. */
export function reduce(ctx: EngineContext, state: GameState, command: Command): ReduceResult {
  if (command.type === 'Ping') {
    const emitted: GameEvent[] = [{ type: 'Pong', payload: {}, visibility: 'public', seq: state.log.seq }];
    return { ok: true, state, events: emitted };
  }
  if (command.type === 'StartGame') {
    return reject(state, { code: 'WRONG_PHASE', message: 'A game is already created; use createGame() for the initial state.' });
  }
  if (command.type === 'PlaceOpeningSpecialist') {
    if (state.phase.kind !== 'setup' || !state.pending.setup) return reject(state, { code: 'WRONG_PHASE', message: 'Opening specialists are only placed during setup.' });
    if (state.activeSeat !== 'world') return reject(state, { code: 'NOT_YOUR_TURN', message: 'The World places opening specialists.' });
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
    const ref: PermanentRef = {
      kind: 'specialist', id: `spec-${sit.id}-${sit.zone.support.length + 1}`, definitionId: specialist.id,
      rulesName: specialist.rulesName, controller: 'world', owner: 'world', face: command.face,
      isToken: true, assignedTo: sit.id,
    };
    sit.zone.support.push(ref);
    next.pending.setup!.placementsLeft -= 1;
    const emitted: GameEvent[] = [{
      type: 'SpecialistPlaced', payload: { situationId: sit.id, tokenId: ref.id, face: command.face, ...(command.face === 'up' ? { definitionId: specialist.id } : {}) },
      visibility: 'public', seq: next.log.seq,
    }];
    next.log.seq += 1;
    next.log.events.push(...emitted);
    return { ok: true, state: next, events: emitted };
  }
  if (command.type === 'FinishOpeningPlacement') {
    if (state.phase.kind !== 'setup' || !state.pending.setup) return reject(state, { code: 'WRONG_PHASE', message: 'The opening placement window is already closed.' });
    return finishOpeningPlacement(ctx, state);
  }
  if (command.type === 'Pass') {
    if (state.phase.kind !== 'day') return reject(state, { code: 'WRONG_PHASE', message: 'Pass is a Day command.' });
    const next = clone(state);
    next.phase.passesInRow = (next.phase.passesInRow ?? 0) + 1;
    const emitted: GameEvent[] = [{ type: 'Passed', payload: { seat: state.activeSeat }, visibility: 'public', seq: next.log.seq }];
    next.log.seq += 1;
    next.log.events.push(...emitted);
    return { ok: true, state: next, events: emitted };
  }
  return reject(state, { code: 'UNKNOWN_COMMAND', message: 'Unknown command for milestone 1.' });
}

export function legalCommands(ctx: EngineContext, state: GameState, seat: Seat): LegalCommandDescriptor[] {
  const phase = state.phase.kind;
  const list: LegalCommandDescriptor[] = [];
  if (phase === 'setup') {
    if (seat === 'world' && (state.pending.setup?.placementsLeft ?? 0) > 0) {
      list.push({
        commandType: 'PlaceOpeningSpecialist', phase, actor: 'world', enabled: true, rule: 'CORE-002',
        input: {
          profiles: ctx.data.cardsByFamily('specialist').filter((c) => c.countsToward !== 'moduleOnly').map((c) => c.id),
          situations: state.situations.map((s) => s.id),
          placementsLeft: state.pending.setup!.placementsLeft,
        },
      });
    }
    list.push({ commandType: 'FinishOpeningPlacement', phase, actor: seat, enabled: true, rule: 'CORE-003' });
  } else if (phase === 'day') {
    list.push({ commandType: 'Pass', phase, actor: state.activeSeat, enabled: state.activeSeat === seat, rule: 'CORE-031' });
  }
  return list;
}
