import { CardDatabase } from '../../packages/data/src/index.ts';
import { createGame, makeContext, reduce, replayHash, project, replay, type GameState, type Command, type Seat } from '../../packages/engine/src/index.ts';
const db = CardDatabase.load(); const ctx = makeContext(db);
const OPTS = { gameId: 'inv', seed: 'inv-seed-77', players: { troupe: 'T', world: 'W' } } as const;
const snap = (s: GameState) => JSON.stringify(s);
// 1) same seed => same initial hash
const a = createGame(ctx, OPTS).state, b = createGame(ctx, OPTS).state;
console.log('initial hash equal:', replayHash(a) === replayHash(b));
// 2) reduce must not mutate its input state
let s = a; const cmds: Command[] = [{ type: 'FinishOpeningPlacement' }];
const before = snap(s); const r = reduce(ctx, s, cmds[0]!, 'world');
if (!r.ok) throw new Error('setup');
s = r.state;
const passed: Command[] = [];
while (s.phase.kind === 'day') { passed.push({ type: 'Pass' }); const rr = reduce(ctx, s, { type: 'Pass' }, s.activeSeat!); if (!rr.ok) throw new Error('pass'); s = rr.state; }
const after = snap(a); console.log('reduce did not mutate input state:', before !== snap(a) ? 'INPUT MUTATED' : 'ok');
// 3) replay reproduces the same final hash
const all = [cmds[0]!, ...passed];
const rp = replay(db as any, createGame(ctx, OPTS).state ? OPTS : OPTS, all as Command[]);
console.log('replay hash == live hash:', rp.hash === replayHash(s));
// 4) projections are JSON-safe and diverge from full state only by redaction
for (const v of ['troupe', 'world', 'observer'] as const) {
  const p = project(s, v);
  const json = JSON.stringify(p);
  console.log(v, 'projection JSON ok:', json.length > 0, 'deck cleared:', (p as any).players.troupe.deck.length === 0);
}
