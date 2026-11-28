/**
 * Repro for L-03: a face-down World creature activated as an intervention is never
 * revealed (no face flip, no PowerRevealed event), and its identity leaks through
 * the projected pending.attempt / public InterventionInvoked payload.
 */
import { CardDatabase } from '../../packages/data/src/index.ts';
import { createGame, makeContext, reduce, project, type Command, type GameState, type Seat } from '../../packages/engine/src/index.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);
const OPTS = { gameId: 'repro', seed: 'repro-seed-1', players: { troupe: 'T', world: 'W' } } as const;
function apply(s: GameState, c: Command, actor?: Seat): GameState {
  const r = reduce(ctx, s, c, actor);
  if (!r.ok) throw new Error(`${c.type}: ${r.error.code} ${r.error.message}`);
  return r.state;
}
let s = createGame(ctx, OPTS).state;
s = apply(s, { type: 'FinishOpeningPlacement' }, 'world');
const sit = s.situations.find((x) => x.zone.powerSlot)!;
sit.zone.powerSlot!.face = 'down'; // simulate a hidden deployment (see L-04)
const targetId = sit.id;
const powerId = sit.zone.powerSlot!.id;
console.log('target situation:', targetId, '| hidden power:', sit.zone.powerSlot!.definitionId);

while (s.phase.kind === 'day') s = apply(s, { type: 'Pass' }, s.activeSeat!);
while (s.phase.kind === 'dusk' && s.phase.stage === 'discard') {
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const h = s.players[seat].hand;
    if (h.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: h.slice(0, h.length - 7) }, seat);
  }
}
const party = s.players.troupe.creatures.filter((c) => ['tomas', 'bran', 'caterina'].includes(c.definitionId)).map((c) => c.id);
s = apply(s, { type: 'CommitEndeavour', situationId: targetId, party, carried: [] }, 'troupe');

const night = s.night!;
const target = s.situations.find((x) => x.id === targetId)!;
const def = db.getSituation(target.definitionId);
const panel = def.positions[target.position - 1]!;
const capsOf = (c: any) => (db.cards.find((x: any) => x.id === c.definitionId)?.capabilities ?? []) as any[];
const partyCreatures = s.players.troupe.creatures.filter((c) => night.party.includes(c.id) && (c.effort ?? 0) > 0);
const stage = night.stage;
let route: 'A' | 'B' = 'A';
for (const r of ['A', 'B'] as const) if (!panel.routes[stage][r].closed) { route = r; break; }
const reqs = panel.routes[stage][route].capabilities;
const leader = partyCreatures.find((c) => reqs.some((req: any) => capsOf(c).some((cap: any) => cap.capability === req.capability && cap.level >= req.level)));
if (!leader) throw new Error('no leader capable enough for the repro seed');
s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader.id } }, 'troupe');
s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
console.log('before intervention: face =', s.situations.find((x) => x.id === targetId)!.zone.powerSlot!.face);

const r = reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
if (!r.ok) { console.log('intervention rejected:', r.error); process.exit(0); }
s = r.state;
const after = s.situations.find((x) => x.id === targetId)!.zone.powerSlot!;
console.log('after intervention: face =', after.face, '| used =', after.used);
console.log('BUG:', after.face !== 'up' ? 'hidden power was never revealed (manual.md:517)' : 'revealed correctly');
const troupeView: any = project(s, 'troupe');
console.log('troupe projected slot definitionId =', troupeView.situations.find((x: any) => x.id === targetId).zone.powerSlot.definitionId);
console.log('troupe projected pending.attempt.intervention.definitionId =', troupeView.pending.attempt.intervention.definitionId);
console.log('troupe-visible last events =', JSON.stringify(troupeView.log.events.slice(-2)));
