/**
 * ENGINE REVIEW — performance measurements (mid-game, not ended).
 * Run: npx tsx review2/repros/engine-perf.ts
 */
import { createGame, legalCommands, makeContext, project, reduce, replayHash, type Command, type GameState, type Seat } from '../../packages/engine/src/index.ts';
import { CardDatabase } from '../../packages/data/src/index.ts';
import { walk } from '@rc1/testkit';

const db = CardDatabase.load();
const ctx = makeContext(db);
const clone = <T>(v: T): T => structuredClone(v);

function bench(n: number, fn: () => unknown): number {
  fn(); // warm
  const t = process.hrtime.bigint();
  for (let i = 0; i < n; i++) fn();
  return Number(process.hrtime.bigint() - t) / 1e6 / n;
}

const w = walk({ seed: 'perf-alpha', botSeed: 1, maxCommands: 450, legalShare: 0.3 });
const s = w.final;
const midIndex = Math.floor(w.steps.length * 0.6);
const mid = w.states[midIndex]!;
const step = w.steps[midIndex]!;
const midPhase = mid.phase.kind;

const stateKB = Math.round(JSON.stringify(s).length / 1024);
const midKB = Math.round(JSON.stringify(mid).length / 1024);
const logKB = Math.round(JSON.stringify(s.log.events).length / 1024);

const legalSeat: Seat = mid.activeSeat && mid.activeSeat !== 'troupe' ? 'troupe' : 'world';
const legalSeat2: Seat = legalSeat === 'troupe' ? 'world' : 'troupe';

console.log(JSON.stringify({
  commands: w.steps.length, finalCycles: s.meta.cycle, finalEnded: s.meta.status === 'ended',
  finalEvents: s.log.events.length, finalStateKB: stateKB, finalLogKB: logKB,
  midIndex, midCommandsBefore: midIndex, midStateKB: midKB, midPhase,
  cloneStateMs: +bench(100, () => clone(mid)).toFixed(2),
  cloneFinalMs: +bench(50, () => clone(s)).toFixed(2),
  reduceMidStepMs: +bench(30, () => reduce(ctx, mid, step.command as Command, step.actor)).toFixed(2),
  projectMidMs: +bench(30, () => project(mid, 'observer')).toFixed(2),
  projectFinalMs: +bench(30, () => project(s, 'observer')).toFixed(2),
  legalMidTroupeMs: +bench(5, () => legalCommands(ctx, mid, legalSeat)).toFixed(2),
  legalMidWorldMs: +bench(5, () => legalCommands(ctx, mid, legalSeat2)).toFixed(2),
  replayHashMidMs: +bench(100, () => replayHash(mid)).toFixed(2),
  replayHashFinalMs: +bench(50, () => replayHash(s)).toFixed(2),
  replayHashOfLogMs: +bench(50, () => replayHash({ log: mid.log } as unknown as GameState)).toFixed(2),
}));

// legalCommands on a Day state (the most probe-heavy phase)
const dayIdx = w.states.findIndex((x) => x.phase.kind === 'day' && x.meta.status === 'playing' && x.meta.cycle > 1);
if (dayIdx > 0) {
  const day = w.states[dayIdx]!;
  const seat: Seat = day.activeSeat ?? 'world';
  console.log(JSON.stringify({ dayIdx, dayCycle: day.meta.cycle, dayStateKB: Math.round(JSON.stringify(day).length / 1024),
    legalDayActiveMs: +bench(3, () => legalCommands(ctx, day, seat)).toFixed(2),
    legalDayOtherMs: +bench(3, () => legalCommands(ctx, day, seat === 'troupe' ? 'world' : 'troupe')).toFixed(2) }));
}

// clone cost excluding the event log (the log is [logKB] KB of [stateKB] KB, i.e. the bulk)
const noLog = { ...mid, log: { seq: mid.log.seq, events: [] } } as GameState;
console.log(JSON.stringify({ cloneMidWithoutLogMs: +bench(100, () => clone(noLog)).toFixed(2) }));
