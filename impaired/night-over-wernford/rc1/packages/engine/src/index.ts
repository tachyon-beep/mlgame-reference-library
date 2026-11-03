import type { CardDatabase } from '@rc1/data';
import type { CreateGameOptions } from './setup.ts';
import type { SetupResult } from './types.ts';
import { createGame } from './setup.ts';
import { reduce } from './reduce.ts';
import { commandTypeKey, legalCommands } from './legal.ts';
import { project, replayHash } from './project.ts';
import type { Command, EngineContext, GameState, ReduceResult, Seat } from './types.ts';

export * from './types.ts';
export { commandTypeKey, createGame, legalCommands, reduce, project, replayHash };
export type { CreateGameOptions, SetupResult };

export function makeContext(data: CardDatabase): EngineContext { return { data }; }

/** One replay step: the command and the seat that issued it (as persisted by an authoritative log). */
export interface ReplayStep { command: Command; actor: Seat }

/**
 * Create a game and apply commands in order (ENG-12/L-13). Pass `{ command, actor }` steps to replay a real log —
 * Troupe and World decisions in the same window are only distinguishable by actor. A bare `Command` is still accepted
 * for owner-unambiguous commands (the actor is then inferred as in `reduce`).
 */
export function replay(data: CardDatabase, opts: CreateGameOptions, commands: readonly (Command | ReplayStep)[]): { state: GameState; events: GameState['log']['events']; hash: string } {
  const ctx = makeContext(data);
  const setup: SetupResult = createGame(ctx, opts);
  let state = setup.state;
  const events = [...setup.events];
  for (const step of commands) {
    const { command, actor } = isReplayStep(step) ? step : { command: step, actor: undefined };
    const result: ReduceResult = reduce(ctx, state, command, actor);
    if (!result.ok) throw new Error(`Replay failed at ${command.type}: ${result.error.code} ${result.error.message}`);
    state = result.state;
    events.push(...result.events);
  }
  return { state, events, hash: replayHash(state) };
}

function isReplayStep(step: Command | ReplayStep): step is ReplayStep {
  return typeof step === 'object' && step !== null && !('type' in step) && 'command' in step;
}

export function legalFor(data: CardDatabase, state: GameState, seat: Seat) {
  return legalCommands(makeContext(data), state, seat);
}
