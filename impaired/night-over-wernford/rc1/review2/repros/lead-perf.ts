/**
 * Lead measurement: state size / clone / legalCommands / replay cost at a finished bot game.
 * Evidence for the event-log-out-of-state and AI/search enhancement sizing.
 * Run: npx tsx review2/repros/lead-perf.ts
 */
import { createGame, legalCommands, makeContext, reduce, replay, replayHash, type GameState } from '../../packages/engine/src/index.ts';
import { CardDatabase } from '../../packages/data/src/index.ts';
import { walk } from '../../packages/testkit/src/index.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);
const w = walk({ seed: 'perf-seed', botSeed: 42, maxCommands: 400 });
const s: GameState = w.final;
console.log('walk: ended=', w.ended, 'commands=', w.steps.length, 'events=', s.log.events.length);

const bytes = (v: unknown) => Buffer.byteLength(JSON.stringify(v));
console.log('state JSON bytes:', bytes(s), '| log.events bytes:', bytes(s.log.events), `(${((bytes(s.log.events) / bytes(s)) * 100).toFixed(1)}% of state)`);
console.log('commands log bytes (recorded steps):', bytes(w.steps));

const t = (label: string, n: number, fn: () => void) => {
  const t0 = performance.now();
  for (let i = 0; i < n; i++) fn();
  console.log(`${label}: ${((performance.now() - t0) / n).toFixed(3)} ms/op over ${n}`);
};
t('structuredClone(state)', 30, () => { structuredClone(s); });
t('JSON.stringify(state)', 30, () => { JSON.stringify(s); });
// legalCommands on a mid-game state (finished state has no legal commands)
const mid = w.states[Math.floor(w.states.length / 2)]!;
t('legalCommands(troupe)', 10, () => { legalCommands(ctx, mid, 'troupe'); });
t('legalCommands(world)', 10, () => { legalCommands(ctx, mid, 'world'); });
t('reduce(Pass)', 200, () => { reduce(ctx, mid, { type: 'Pass' }, mid.activeSeat ?? 'troupe'); });
const opts = { gameId: 'inv-42', seed: 'perf-seed', players: { troupe: 'T', world: 'W' } } as const; // must match walk()'s gameId
t('createGame', 20, () => { createGame(ctx, opts); });
const steps = w.steps;
t('replay(full game)', 3, () => { replay(db, createGame(ctx, opts).state ? opts : opts, steps); });
console.log('replay hash equals final live hash:', replayHash(replay(db, opts, steps).state) === replayHash(s));
