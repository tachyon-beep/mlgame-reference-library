import { CardDatabase } from '../../packages/data/src/index.ts';
import { createGame, makeContext, reduce, type GameState, type Seat } from '../../packages/engine/src/index.ts';
const db = CardDatabase.load(); const ctx = makeContext(db);
const s0: GameState = (() => { let s = createGame(ctx, { gameId: 'f', seed: 'f', players: { troupe: 'T', world: 'W' } }).state; const r = reduce(ctx, s, { type: 'FinishOpeningPlacement' }, 'world'); if (!r.ok) throw new Error('setup'); return r.state; })();
const payloads: any[] = [
  { type: 'DayAction' }, { type: 'DayAction', action: null }, { type: 'DayAction', action: {} },
  { type: 'DayAction', action: { kind: 'DeployCard' } }, { type: 'DayAction', action: { kind: 'PreparePlan' } },
  { type: 'DayAction', action: { kind: 'Reconnoitre' } }, { type: 'DayAction', action: { kind: 'HireGrog' } },
  { type: 'DayAction', action: { kind: 'UnknownKind' } }, { type: 'NightAction' }, { type: 'NightAction', action: null },
  { type: 'NightAction', action: { kind: 'Challenge' } }, { type: 'NightAction', action: { kind: 'WorkAnchor' } },
  { type: 'AllocateSources' }, { type: 'DeclareIntervention' }, { type: 'InvokeReply' },
  { type: 'SubmitDiscards' }, { type: 'AftermathChoice' }, { type: 'AftermathChoice', choice: null },
  { type: 'PlaceReservedPermanents' }, { type: 'RecoveryPlanDestinations' }, { type: 'ChooseDawnRefill' },
  { type: 'SpendIntel' }, { type: 'CommitEndeavour' }, { type: 'Ping' },
  { type: 'PlaceOpeningSpecialist' }, { type: 'FinishOpeningPlacement' }, { type: 'StartGame' },
];
let thrown = 0;
for (const payload of payloads) {
  for (const actor of ['troupe', 'world'] as Seat[]) {
    try { reduce(ctx, s0, payload as any, actor); }
    catch (e: any) { thrown++; console.log(`THROW actor=${actor} cmd=${JSON.stringify(payload)} -> ${e.message}`); }
  }
}
console.log('thrown =', thrown, 'of', payloads.length * 2);
