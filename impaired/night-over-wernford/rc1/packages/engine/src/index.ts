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

/** Convenience for tests/replays: create a game and apply commands in order. */
export function replay(data: CardDatabase, opts: CreateGameOptions, commands: Command[]): { state: GameState; events: GameState['log']['events']; hash: string } {
  const ctx = makeContext(data);
  const setup: SetupResult = createGame(ctx, opts);
  let state = setup.state;
  const events = [...setup.events];
  for (const command of commands) {
    const result: ReduceResult = reduce(ctx, state, command);
    if (!result.ok) throw new Error(`Replay failed at ${command.type}: ${result.error.code} ${result.error.message}`);
    state = result.state;
    events.push(...result.events);
  }
  return { state, events, hash: replayHash(state) };
}

export function legalFor(data: CardDatabase, state: GameState, seat: Seat) {
  return legalCommands(makeContext(data), state, seat);
}
