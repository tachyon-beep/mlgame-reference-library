import { expect } from 'vitest';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, reduce, type Command, type CommandError, type CreateGameOptions, type GameState, type ReduceResult, type Seat } from '../../src/index.ts';

export const db = CardDatabase.load();
export const ctx = makeContext(db);
export const OPTS: CreateGameOptions = { gameId: 'vectors', seed: 'vector-seed-01', players: { troupe: 'T', world: 'W' } };

export function fresh(): GameState { return createGame(ctx, OPTS).state; }
export function apply(state: GameState, command: Command, actor?: Seat): GameState {
  const r = reduce(ctx, state, command, actor);
  if (!r.ok) throw new Error(`${command.type}: ${r.error.code} ${r.error.message}`);
  return r.state;
}
export function attempt(state: GameState, command: Command, actor?: Seat) { return reduce(ctx, state, command, actor); }
export function started(): GameState {
  let s = fresh();
  s = apply(s, { type: 'FinishOpeningPlacement' }, 'world');
  return s;
}
export function toDusk(state: GameState): GameState {
  let s = state;
  while (s.phase.kind === 'day') s = apply(s, { type: 'Pass' });
  return s;
}
export function submitNeeded(state: GameState): GameState {
  let s = state;
  while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
    for (const seat of ['troupe', 'world'] as Seat[]) {
      const hand = s.players[seat].hand;
      if (hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: hand.slice(0, hand.length - 7) }, seat);
    }
  }
  return s;
}
export function committed(partyDefs = ['tomas', 'bran', 'caterina']): GameState {
  let s = submitNeeded(toDusk(started()));
  const party = s.players.troupe.creatures.filter((c) => partyDefs.includes(c.definitionId)).map((c) => c.id);
  s = apply(s, { type: 'CommitEndeavour', situationId: s.situations[0]!.id, party, carried: [] }, 'troupe');
  return s;
}
export function card(name: string) { return db.cards.find((c) => c.rulesName === name)!; }
export function openRoute(state: GameState): { route: 'A'|'B'; requirements: { capability: string; level: number }[] } {
  const sit = state.situations.find((s) => s.id === state.night!.targetSituationId)!;
  const def = db.getSituation(sit.definitionId);
  const panel = def.positions[sit.position - 1]!;
  const stage = state.night!.stage;
  // Mirrors the engine's Challenge check: a seal at this stage closes the sealed route (and the World may only
  // seal when the other route is open); without a seal, the printed panel decides.
  const seal = (sit.seals ?? []).find((x) => x.stage === stage);
  const route = (['A', 'B'] as const).find((r) => (seal ? seal.route !== r : !panel.routes[stage][r].closed));
  if (!route) throw new Error(`openRoute: no open, unsealed route at ${sit.id} ${stage}`);
  return { route, requirements: panel.routes[stage][route].capabilities };
}

export type { GameState, Seat } from '../../src/index.ts';

export function resolveDawn(state: GameState): GameState {
  let s = state;
  let guard = 0;
  while (guard++ < 30 && s.phase.kind === 'dawn') {
    if (s.phase.stage === 'refill' && s.queue.length > 0) s = apply(s, { type: 'ChooseDawnRefill', queueCardId: s.queue[0]! }, 'world');
    else if (s.phase.stage === 'recovery' && s.pending.recovery) {
      if (!s.pending.recovery.placed) s = apply(s, { type: 'PlaceReservedPermanents', assignments: s.reserve.map((r) => ({ permanentId: r.id, situationId: null })) }, 'world');
      const rec: any = s.pending.recovery;
      if (rec && rec.plans.troupe === null) s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [] }, 'troupe');
      const rec2: any = s.pending.recovery;
      if (rec2 && rec2.plans.world === null) s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [] }, 'world');
    } else break;
  }
  return s;
}

/**
 * Assert a command was rejected for a specific reason: the machine-readable code is mandatory, and an optional
 * message substring/pattern pins which rule fired (codes alone are coarse — most refusals are ILLEGAL_COMMAND).
 */
export function expectRejected(
  result: ReduceResult,
  code: CommandError['code'],
  message?: string | RegExp,
): asserts result is Extract<ReduceResult, { ok: false }> {
  expect(result.ok ? 'accepted' : result.error.code, result.ok ? 'command was accepted' : result.error.message).toBe(code);
  if (!result.ok && message !== undefined) {
    if (typeof message === 'string') expect(result.error.message).toContain(message);
    else expect(result.error.message).toMatch(message);
  }
}
