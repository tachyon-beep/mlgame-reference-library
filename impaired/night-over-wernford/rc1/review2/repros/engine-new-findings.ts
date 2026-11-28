/**
 * ENGINE REVIEW — new-finding repros (run: npx tsx review2/repros/engine-new-findings.ts)
 *  F1  phase.beatsLeft is not updated when a Night Reconnoitre/Regroup spends a beat
 *  F2  replayHash(live state) != replayHash(JSON round-trip of the same state); replay().hash is live-only
 *  F3  AllocateSources accepts sources contributing a capability no current clause matches
 *      (manual ch.5 "Sources and boosts": "one chosen positive capability to one matching clause";
 *      leader "may contribute nothing"), and a non-matching leader contribution fires a Drive
 *  F4  a World hand Plan at Night ignores the global Cheap/Costly panel modifiers (manual ch.12 Payment order)
 *  F5  game ending at Aftermath step 7 leaves pending.aftermath / night in the ended state (AFT-006.9)
 *  F6  summoning a power (arrival naming a power already in play) leaves its attachments behind (manual ch.12 Summoning)
 *  F7  replacing a power's own token copy does not re-link its attachments to the new instance
 */
import { CardDatabase } from '../../packages/data/src/index.ts';
import {
  createGame, legalCommands, makeContext, project, reduce, replayHash,
  type Command, type GameState, type PermanentRef, type Seat,
} from '../../packages/engine/src/index.ts';
import { apply, card, committed, ctx, db, started, toDusk, walk } from '@rc1/testkit';
import { resolveArrivals } from '../../packages/engine/src/phases.ts';
import { activeSit, carryTool, declare, exactly, nightAt, partyId, placePower } from '../../packages/engine/test/scenario.ts';

const SEATS: Seat[] = ['troupe', 'world'];
function section(t: string) { console.log(`\n=== ${t} ===`); }
function show(label: string, value: unknown) { console.log(`${label}: ${typeof value === 'string' ? value : JSON.stringify(value)}`); }

// ---------------------------------------------------------------- F1 beatsLeft stale
section('F1 phase.beatsLeft after a Night Reconnoitre/Regroup');
{
  let s = committed();
  show('at Night start: phase.beatsLeft / night.beatsRemaining', [s.phase.beatsLeft, s.night!.beatsRemaining]);
  s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId: s.night!.party[0]! } }, 'troupe');
  show('after Regroup declared: phase.beatsLeft / night.beatsRemaining', [s.phase.beatsLeft, s.night!.beatsRemaining]);
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  show('after Regroup resolved: phase.beatsLeft / night.beatsRemaining', [s.phase.beatsLeft, s.night!.beatsRemaining]);
  show('(client-visible) projected phase', project(s, 'troupe').phase);
}

// ---------------------------------------------------------------- F2 replayHash drift
section('F2 replayHash live vs JSON round-trip');
{
  const s = apply(createGame(ctx, { gameId: 'hash', seed: 'hash-seed', players: { troupe: 'T', world: 'W' } }).state, { type: 'FinishOpeningPlacement' }, 'world');
  const rt = JSON.parse(JSON.stringify(s)) as GameState;
  show('replayHash(state)', replayHash(s));
  show('replayHash(JSON.parse(JSON.stringify(state)))', replayHash(rt));
  show('equal?', replayHash(s) === replayHash(rt));
  show('undefined-valued keys in state.pending (JSON drops them)', Object.entries(s.pending).filter(([, v]) => v === undefined).map(([k]) => k));
  show('empty-string payload keys in log (e.g. GameStarted.seed absent already)', []);
}

// ---------------------------------------------------------------- F3 allocation capability matching
section('F3 AllocateSources: non-matching contributions accepted, Drive fires');
{
  const setup = { stage: 'approach' as const, route: exactly('lore 2') };
  // leader Tomas (Lore 2, Force 1) contributes Force on a route that requires only Lore; the
  // Custodian's Drive watches "the first committed Force contribution here this cycle".
  let s = declare(setup, (x) => placePower(x, 'Custodian Under Water'));
  s = apply(s, { type: 'DeclineIntervention' }, 'world');
  s = apply(s, { type: 'DeclineReply' }, 'troupe');
  const leader = partyId(s, 'tomas');
  const powerId = activeSit(s).zone.powerSlot!.id;
  const before = activeSit(s).zone.powerSlot!.strain;
  const r = reduce(ctx, s, { type: 'AllocateSources', leaderCapability: 'force' }, 'troupe');
  show('route requires', s.pending.attempt!.requirements);
  show('accepted AllocateSources{leaderCapability:"force"}?', r.ok ? 'YES (accepted)' : (r as any).error.message);
  if (r.ok) {
    show('Custodian Strain before/after', [before, activeSit(r.state).zone.powerSlot!.strain]);
    show('DriveFired events', r.events.filter((e) => e.type === 'DriveFired').map((e) => e.payload));
    show('SourcesAllocated frozen', (r.events.find((e) => e.type === 'SourcesAllocated')!.payload as any).frozen);
  }
  // assistant contribution with no matching clause
  let a = declare(setup);
  a = apply(a, { type: 'DeclineIntervention' }, 'world');
  a = apply(a, { type: 'DeclineReply' }, 'troupe');
  const bran = partyId(a, 'bran');
  const ra = reduce(ctx, a, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: bran, assistantCapability: 'force' }, 'troupe');
  show('accepted assistant Force on a Lore-only route?', ra.ok ? 'YES (accepted)' : (ra as any).error.message);
  if (ra.ok) show('bran effort spent?', ra.events.some((e) => e.type === 'EffortSpent' && (e.payload as any).creatureId === bran));
}

// ---------------------------------------------------------------- F4 World hand-Plan price vs global Cheap
section('F4 World hand-Plan price under a global Cheap panel (The Working at the Unfinished Tower III)');
{
  let s = committed();
  const sit = activeSit(s);
  sit.definitionId = 'the-working-at-the-unfinished-tower';
  sit.position = 3; // III: "Open exchange (global): Plans are Cheap 1"
  const def = db.getSituation(sit.definitionId);
  const panel = def.positions[2]!;
  const route = (['A', 'B'] as const).find((r) => !panel.routes[s.night!.stage][r].closed)!;
  const leader = partyId(s, 'tomas');
  s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader } }, 'troupe');
  s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
  const cardId = card('Someone Knows the Old Name').id; // printed cost 2, window "intervention on a stage Challenge."
  s.players.world.hand.push(cardId);
  s.players.world.resources.supplies = 10;
  const r = reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: cardId }, 'world');
  const spent = r.ok ? (r.events.find((e) => e.type === 'SuppliesSpent')!.payload as any).amount : null;
  show('printed card cost', card('Someone Knows the Old Name').cost);
  show('engine charged (SuppliesSpent)', spent);
  show('rules expect 2 + Costly 1 (hand surcharge) - largest Cheap 1 = 2 (manual ch.12 Payment order)', 2);
}

// ---------------------------------------------------------------- F5 ended state retains aftermath/night
section('F5 game ended at Aftermath step 7 retains aftermath/night state');
{
  let found: GameState | undefined;
  for (const [seed, botSeed] of [['sweep-alpha', 1], ['sweep-bravo', 7], ['sweep-charlie', 23], ['sweep-delta', 101]] as [string, number][]) {
    const w = walk({ seed, botSeed, maxCommands: 450, legalShare: 0 });
    if (w.ended) { found = w.final; break; }
  }
  if (!found) console.log('no ended walk found');
  else {
    show('ended phase', found.phase);
    show('meta.status', found.meta.status);
    show('state.aftermath (spec AFT-006.9: empty/archived once ended)', found.aftermath);
    show('state.night retained?', Boolean(found.night));
    show('projected observer aftermath', project(found, 'observer').aftermath);
    show('legalCommands(troupe) after end', legalCommands(ctx, found, 'troupe').length);
  }
}

// ---------------------------------------------------------------- F6 summoning leaves attachments behind
section('F6 summoning a power does not move its attachments (manual ch.12 Summoning)');
{
  const s = started();
  const hostSit = s.situations[0]!;
  const targetSit = s.situations[1]!;
  // target Situation: The Queen Rides Through Wernford, position I, names The Reed-Crowned Guest
  targetSit.definitionId = 'the-queen-rides-through-wernford';
  targetSit.position = 1;
  targetSit.creationOrder = 90;
  targetSit.id = 's-summon';
  targetSit.zone = { powerSlot: null, support: [], holding: null };
  targetSit.attached = [];
  // an existing The Reed-Crowned Guest token at hostSit with an attachment on it
  const power = card('The Reed-Crowned Guest');
  const ref: PermanentRef = { kind: 'power', id: 'pw-existing', definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: hostSit.id, strain: 1, broken: false, used: true, driveFired: true, attached: ['att-1'] };
  hostSit.zone.powerSlot = ref;
  const att: PermanentRef = { kind: 'attachedPermanent', id: 'att-1', definitionId: card('Paid in Advance').id, rulesName: 'Paid in Advance', controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'pw-existing' };
  hostSit.attached.push(att);
  const events: any[] = [];
  resolveArrivals(ctx, s, targetSit, 1, events);
  show('summon event', events.map((e) => ({ t: e.type, p: e.payload })));
  show('power now at target?', targetSit.zone.powerSlot?.id === 'pw-existing');
  show('attachment still in old Situation (should follow the host)', hostSit.attached.map((a) => ({ id: a.id, hostId: a.hostId })));
  show('target Situation attachments', targetSit.attached.map((a) => ({ id: a.id, hostId: a.hostId })));
  show('host.attachmentsHeld', ref.attachmentsHeld ?? null);
}

// ---------------------------------------------------------------- F7 PowerCopyReplaced drops attachment links
section('F7 Deploying a power card onto its own token copy leaves attachments linked to the dead id');
{
  let s = started();
  s.activeSeat = 'world';
  const sit = s.situations[0]!;
  const power = card('The Watching Bell');
  sit.zone.powerSlot = { kind: 'power', id: 'pw-copy', definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, strain: 1, broken: false, used: false, driveFired: false, attached: [] };
  s.players.world.hand.push(card('Paid in Advance').id);
  s.players.world.resources.supplies = 10;
  s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: card('Paid in Advance').id, targetId: 'pw-copy' } }, 'world');
  const sitAfterAttach = s.situations.find((x) => x.id === sit.id)!;
  show('attachment after deploy: situation.attached hostId', sitAfterAttach.attached.map((a) => ({ id: a.id, hostId: a.hostId })));
  show('attachment applies to old power id?', sitAfterAttach.attached.some((a) => a.hostId === 'pw-copy'));
  // replace the token copy with the named card from hand
  s.activeSeat = 'world';
  s.players.world.hand.push(power.id);
  s.players.world.resources.supplies = 10;
  const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: power.id, situationId: sit.id } }, 'world');
  show('replace accepted?', r.ok ? 'YES' : (r as any).error.message);
  if (r.ok) {
    const sitAfter = r.state.situations.find((x) => x.id === sit.id)!;
    const newPower = sitAfter.zone.powerSlot!;
    show('new power id / kept strain+used (should copy)', [newPower.id, newPower.strain, newPower.used]);
    show('attachment hostId after replacement', sitAfter.attached.map((a) => ({ id: a.id, hostId: a.hostId })));
    show('attachment still applies to new instance?', sitAfter.attached.some((a) => a.hostId === newPower.id));
    show('host.attached ids on new instance', newPower.attached ?? []);
  }
}
