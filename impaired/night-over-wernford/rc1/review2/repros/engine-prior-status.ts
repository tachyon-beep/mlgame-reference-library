/**
 * ENGINE REVIEW — re-verification of the prior audit's engine findings at HEAD 11d0d61.
 * Run: npx tsx review2/repros/engine-prior-status.ts
 * Each block prints PASS/FIXED or the current (bad) behaviour, so the status table in
 * review2/engine.md has executable evidence rather than a code-reading claim.
 */
import {
  createGame, legalCommands, makeContext, project, reduce, type Command, type GameState, type Seat,
} from '../../packages/engine/src/index.ts';
import { apply, card, committed, ctx, db, started, toDusk } from '@rc1/testkit';
import { activeSit, declare, exactly, nightAt, partyId, placePower, placeSpecialist } from '../../packages/engine/test/scenario.ts';

function report(id: string, status: 'FIXED' | 'OPEN' | 'PARTIAL', detail: string) { console.log(`${id}: ${status} — ${detail}`); }
const firstErr = (r: any) => (r.ok ? 'ACCEPTED' : `${r.error.code} "${r.error.message}"`);

// ENG-01 printed source windows (was: specialist fired at the wrong stage)
{
  const s = declare({ stage: 'approach', route: exactly('lore 2') }, (x) => placeSpecialist(x, 'The Lantern-Bearer at Noon'));
  const r = reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'test-spec' }, 'world');
  report('ENG-01 source windows', r.ok ? 'OPEN' : 'FIXED', `Lantern-Bearer (Securing-only) at Approach -> ${firstErr(r)}`);
}
// ENG-02 "an Approach stage Challenge" phrasing (was: Measure Twice accepted at Securing)
{
  let s = declare({ stage: 'securing', route: exactly('force 2') });
  s.players.troupe.hand.push(card('Measure Twice, Descend Once').id);
  s = apply(s, { type: 'DeclineIntervention' }, 'world');
  const r = reduce(ctx, s, { type: 'InvokeReply', planId: card('Measure Twice, Descend Once').id }, 'troupe');
  report('ENG-02 stage phrasing', r.ok ? 'OPEN' : 'FIXED', `Measure Twice (Approach-only) Reply at Securing -> ${firstErr(r)}`);
}
// ENG-03 secret recovery destinations
{
  let s = started();
  for (const seat of ['troupe', 'world'] as Seat[]) s.players[seat].preparedPlans.push({ instanceId: `plan-u-${seat}`, cardId: s.players[seat].hand.shift()!, mode: 'unbound', situationId: null, marker: 1, prepaid: true, knownIdentity: false });
  s.phase = { kind: 'dawn', stage: 'recovery' } as any; s.activeSeat = 'world';
  s.pending.recovery = { placed: true, plans: { troupe: null, world: null }, revealed: false };
  const dest = s.situations[0]!.id;
  s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [{ planId: 'plan-u-troupe', situationId: dest }] }, 'troupe');
  const w = project(s, 'world').pending.recovery.plans.troupe;
  report('ENG-03 recovery destination leak', JSON.stringify(w) === '[]' ? 'FIXED' : 'OPEN', `world sees troupe plans = ${JSON.stringify(w)} (want [])`);
}
// ENG-04 RecoveryPlanDestinations per-copy ids
{
  let s = started();
  s.players.troupe.preparedPlans.push({ instanceId: 'plan-999', cardId: 'a-rest-before-dawn', mode: 'unbound', situationId: null, marker: 1, prepaid: true, knownIdentity: false });
  s.phase = { kind: 'dawn', stage: 'recovery' } as any; s.activeSeat = 'world';
  s.pending.recovery = { placed: true, plans: { troupe: null, world: [] }, revealed: false };
  const d = legalCommands(ctx, s, 'troupe').find((x) => x.commandType === 'RecoveryPlanDestinations');
  const input = (d?.input ?? {}) as any;
  const r = reduce(ctx, s, { type: 'RecoveryPlanDestinations', assignments: [{ planId: 'plan-999', situationId: null }] }, 'troupe');
  report('ENG-04 recovery instanceId', r.ok ? 'FIXED' : 'OPEN', `advertised plans=${JSON.stringify(input.plans)}; submitting the instance id -> ${firstErr(r)}`);
}
// ENG-05 Night-action Reply location
{
  let s = committed();
  const other = s.situations.find((x) => x.id !== s.night!.targetSituationId)!;
  s.players.troupe.preparedPlans.push({ instanceId: 'plan-other', cardId: card('A Rest Before Dawn').id, mode: 'placed', situationId: other.id, marker: 1, prepaid: true, knownIdentity: false });
  const personId = s.night!.party[0]!;
  s.players.troupe.creatures.find((c) => c.id === personId)!.fatigue = 'old';
  s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId } }, 'troupe');
  const r = reduce(ctx, s, { type: 'InvokeReply', planId: 'plan-other' }, 'troupe');
  report('ENG-05 night-action Reply location', r.ok ? 'OPEN' : 'FIXED', `Plan prepared at another Situation -> ${firstErr(r)}`);
}
// ENG-07 Night Reconnoitre reveal without itemId (was: silent no-op)
{
  let s = committed();
  const sit = activeSit(s);
  const spec = card('The Loud Alderman');
  sit.zone.support.push({ kind: 'specialist', id: 'hidden-spec', definitionId: spec.id, rulesName: spec.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
  s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: s.night!.party[0]!, mode: 'reveal' } }, 'troupe');
  const declared = s.pending.nightAction?.itemId;
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  const revealed = s.log.events.slice(-6).some((e) => e.type === 'ItemRevealed');
  report('ENG-07 Night reveal w/o itemId', declared && revealed ? 'FIXED' : 'OPEN', `itemId fixed at declaration = ${String(declared)}; ItemRevealed after resolve = ${revealed}`);
}
// L-04 hidden power deployment
{
  let s = started(); s.activeSeat = 'world';
  const power = card('The Watching Bell');
  s.players.world.hand.push(power.id); s.players.world.resources.supplies = 10;
  s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: power.id, situationId: s.situations[0]!.id, faceDown: true } }, 'world');
  const slot = s.situations[0]!.zone.powerSlot!;
  const seen = project(s, 'troupe').situations[0].zone.powerSlot;
  report('L-04 hidden power deploy', slot.face === 'down' && seen.definitionId === 'hidden' ? 'FIXED' : 'OPEN', `face=${slot.face}; troupe projection definitionId=${seen.definitionId}`);
}
// L-03 hidden creature activated as intervention is revealed before payment
{
  const s = declare({ stage: 'approach', route: exactly('lore 2') }, (x) => placePower(x, 'Custodian Under Water'));
  const sit = activeSit(s);
  sit.zone.powerSlot!.face = 'down';
  sit.zone.powerSlot!.used = false;
  const id = activeSit(s).zone.powerSlot!.id;
  const r = reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: id, payment: 'safe' }, 'world');
  if (!r.ok) report('L-03 hidden activation reveal', 'OPEN', firstErr(r));
  else {
    const types = r.events.map((e) => e.type);
    const reveal = types.indexOf('PowerRevealed');
    report('L-03 hidden activation reveal', reveal >= 0 && reveal < types.indexOf('InterventionInvoked') ? 'FIXED' : 'OPEN', `events before invocation: ${types.slice(0, types.indexOf('InterventionInvoked') + 1).join(',')}`);
  }
}
// ENG-20 Ping must not mint a duplicate-seq event
{
  const s = started();
  const r = reduce(ctx, s, { type: 'Ping' }, 'world');
  report('ENG-20 Ping event', r.ok && r.events.length === 0 ? 'FIXED' : 'OPEN', `Ping -> ok=${r.ok} events=${r.events.length}`);
}
// ENG-18 event payload drift spot check: recovery reveal + GameEnded
{
  console.log('ENG-18 payload drift (code evidence):');
  console.log('  phases.ts:811 emit PlanDestinationsRevealed {} (spec AFT-260 wants {assignments}); phases.ts:803 PlanReplaced is visibility:{seat}');
  console.log('  phases.ts:1442 emit GameEnded {winner, troupeScore, worldScore} (spec SCORE-060 wants {result:{...reason}});');
  console.log('  phases.ts:1433 PointsAwarded emitted per seat (2 events) where SCORE-050 wants a single aggregated event.');
}
// ENG-19 dead code
console.log('ENG-19 dead code (run `npx tsc -p tsconfig.json --noUnusedLocals`): rngCursor (types.ts:265), maxSubsetSum/findCreature/STAGES/Ev and 2 all-unused imports in phases.ts, unused CardDatabase/NightState imports in challenge.ts, clone in effects.ts.');
