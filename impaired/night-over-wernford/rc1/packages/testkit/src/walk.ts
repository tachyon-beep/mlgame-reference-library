/**
 * Legal-walk driver: plays one seeded game through `reduce`, choosing each move from
 * `legalCommands` (enabled descriptors' `input.example` / `input.options`) or the bot's
 * candidates, and runs `checkInvariants` after every accepted command. Vitest-free.
 */
import {
  createGame, legalCommands, reduce,
  type Command, type GameEvent, type GameState, type ReplayStep, type Seat,
} from '@rc1/engine';
import { candidates, pick, rng } from './bot.ts';
import { ctx, db } from './harness.ts';
import { checkInvariants } from './invariants.ts';

const SEATS: Seat[] = ['troupe', 'world'];

export interface WalkOptions {
  /** Game seed for `createGame` (ignored for the deal when `initial` is given, but kept for labels). */
  seed: string;
  botSeed: number;
  maxCommands: number;
  /** Share of moves taken from `legalCommands` rather than the bot (default 0.3). */
  legalShare?: number;
  /** Start from this state (e.g. a scenario built with harness helpers) instead of a fresh game. */
  initial?: GameState;
}
export interface WalkStats {
  /** Event type → count over the walk. */
  events: Map<string, number>;
  /** States in which some permanent held attachments off-board (`attachmentsHeld` non-empty). */
  statesWithAttachmentsHeld: number;
  /** States with a broken power anywhere (zone or reserve). */
  statesWithBrokenPower: number;
}
export interface Walk { steps: ReplayStep[]; states: GameState[]; problems: string[]; final: GameState; ended: boolean; stats: WalkStats }

export function legalMove(rand: () => number, s: GameState): ReplayStep | undefined {
  const moves: ReplayStep[] = [];
  for (const seat of SEATS) {
    for (const d of legalCommands(ctx, s, seat)) {
      if (!d.enabled || d.commandType === 'ConcedeMatch') continue;
      const options = (d.input?.options as { example: Command }[] | undefined) ?? [];
      const example = d.input?.example as Command | undefined;
      const chosen = options.length ? pick(rand, options)!.example : example;
      if (chosen) moves.push({ command: chosen, actor: seat });
    }
  }
  return pick(rand, moves);
}

function observe(s: GameState, stats: WalkStats): void {
  const pieces = [...s.situations.flatMap((x) => [...(x.zone.powerSlot ? [x.zone.powerSlot] : []), ...x.zone.support]), ...s.reserve];
  if (pieces.some((p) => p.kind === 'power' && p.broken)) stats.statesWithBrokenPower++;
  if (pieces.some((p) => (p.attachmentsHeld?.length ?? 0) > 0)) stats.statesWithAttachmentsHeld++;
}

/**
 * Play one seeded game, checking invariants after every accepted command. Failures name the seed,
 * bot seed and command index; the same options reproduce the walk exactly.
 */
export function walk(opts: WalkOptions): Walk {
  const { seed, botSeed, maxCommands, legalShare = 0.3 } = opts;
  const rand = rng(botSeed);
  let s = opts.initial ? structuredClone(opts.initial) : createGame(ctx, { gameId: `inv-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } }).state;
  const steps: ReplayStep[] = [];
  const states: GameState[] = [s];
  const problems: string[] = [];
  const stats: WalkStats = { events: new Map(), statesWithAttachmentsHeld: 0, statesWithBrokenPower: 0 };
  const report = (n: number, step: ReplayStep | null, vs: ReturnType<typeof checkInvariants>) => {
    for (const x of vs) problems.push(`seed=${seed} botSeed=${botSeed} command#${n}${step ? ` ${step.actor}:${JSON.stringify(step.command).slice(0, 160)}` : ''} [${x.rule}] ${x.detail}`);
  };
  report(0, null, checkInvariants(s, undefined, { db }));
  observe(s, stats);
  for (let n = 1; n <= maxCommands && s.meta.status !== 'ended' && problems.length === 0; n++) {
    let accepted: { step: ReplayStep; state: GameState; events: GameEvent[] } | null = null;
    // Legal-descriptor moves reach commands the bot never proposes (and vice versa).
    const fromLegal = rand() < legalShare ? legalMove(rand, s) : undefined;
    const tries: ReplayStep[] = [...(fromLegal ? [fromLegal] : []), ...candidates(rand, s).slice(0, 80).map((c) => ({ command: c.command, actor: c.seat }))];
    for (const step of tries) {
      const r = reduce(ctx, s, step.command, step.actor);
      if (r.ok) { accepted = { step, state: r.state, events: r.events }; break; }
    }
    if (!accepted) { const lm = legalMove(rand, s); if (lm) { const r = reduce(ctx, s, lm.command, lm.actor); if (r.ok) accepted = { step: lm, state: r.state, events: r.events }; } }
    if (!accepted) { problems.push(`seed=${seed} botSeed=${botSeed} command#${n}: stuck at ${JSON.stringify(s.phase)} (no legal or bot move accepted)`); break; }
    report(n, accepted.step, checkInvariants(accepted.state, s, { db, events: accepted.events }));
    for (const e of accepted.events) stats.events.set(e.type, (stats.events.get(e.type) ?? 0) + 1);
    s = accepted.state;
    observe(s, stats);
    steps.push(accepted.step);
    states.push(s);
  }
  return { steps, states, problems: problems.slice(0, 12), final: s, ended: s.meta.status === 'ended', stats };
}
