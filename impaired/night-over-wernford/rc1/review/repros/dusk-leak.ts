import { CardDatabase } from '../../packages/data/src/index.ts';
import { createGame, makeContext, reduce, project, type Command, type GameState, type Seat } from '../../packages/engine/src/index.ts';
const db = CardDatabase.load(); const ctx = makeContext(db);
const OPTS = { gameId: 'repro2', seed: 'repro-seed-2', players: { troupe: 'T', world: 'W' } } as const;
function apply(s: GameState, c: Command, actor?: Seat): GameState { const r = reduce(ctx, s, c, actor); if (!r.ok) throw new Error(`${c.type}: ${r.error.code} ${r.error.message}`); return r.state; }
let s = apply(createGame(ctx, OPTS).state, { type: 'FinishOpeningPlacement' }, 'world');
// Troupe spends its Day actions drawing, growing its hand to 10 so Dusk forces 3 discards.
let guard = 0;
while (s.phase.kind === 'day' && guard++ < 20) {
  const acting = s.activeSeat!;
  if (s.players[acting].resources.dayActions > 0) s = apply(s, { type: 'DayAction', action: { kind: 'DrawCard' } }, acting);
  else s = apply(s, { type: 'Pass' }, acting);
}
console.log('phase:', s.phase.kind, s.phase.stage, '| troupe hand:', s.players.troupe.hand.length);
const excess = s.players.troupe.hand.length - 7;
const chosen = s.players.troupe.hand.slice(0, excess);
s = apply(s, { type: 'SubmitDiscards', cardIds: chosen }, 'troupe');
console.log('troupe submitted hidden discards:', chosen);
const worldView: any = project(s, 'world');
console.log('world projected pending.dusk =', JSON.stringify(worldView.pending.dusk));
const obs: any = project(s, 'observer');
console.log('observer projected pending.dusk =', JSON.stringify(obs.pending.dusk));
