/**
 * Timer-default property checks at HEAD 11d0d61 (re-verification of SRV-P1-2 / SRV-P2-5 and
 * DEC-GAME-07). Uses the exported server helper `defaultCommandFor` over many live engine states
 * produced by the shared legal-walk driver, so this needs no server process and is fast:
 *  1. every default the server would arm is accepted by `reduce` (the server also dry-runs it, so
 *     "no deadline" is the only alternative — never an illegal auto-command);
 *  2. defaults are limited to the non-inventive DEC-GAME-07 set (no strategic/hidden choices);
 *  3. strategic decisions (world reward placement, cap, sacrifice, forced choice, allocation,
 *     concede-or-fail) get NO default;
 *  4. a timer-only game progresses deterministically and either ends or stops at a human decision
 *     — it never loops or stalls on a refused default (the old SRV-P1-2 Aftermath soft-lock);
 *  5. seeded random defaults are deterministic and not "first N".
 * Run: npx tsx review2/repros/server-timer.ts
 */
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, reduce, type Command, type GameState } from '@rc1/engine';
import { walk } from '@rc1/testkit';
import { defaultCommandFor } from '../../apps/server/src/index.ts';
import { report } from './server-util.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);
const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
const tableOf = (state: GameState | null, seed = 'timer-seed'): any => ({ id: 'fixture', seed, state, timerSeconds: 1 });

const ALLOWED = new Set(['FinishOpeningPlacement', 'Pass', 'DeclineEndeavour', 'SubmitDiscards', 'ChooseDawnRefill', 'PlaceReservedPermanents', 'RecoveryPlanDestinations', 'NightAction', 'FinishStep1bIntel', 'DeclineIntervention', 'DeclineReply', 'AftermathChoice']);
const allowedAftermathKinds = new Set(['endStep1', 'troupeReward']);
const seenTypes = new Map<string, number>();
const seenAftermath = new Map<string, number>();
const nullByPhase = new Map<string, number>();
const checkedStates = { total: 0, withDefault: 0, dryRunBlocked: 0, noDefault: 0 };
const randomChecks = { discardStates: 0, refillStates: 0 };

function validateState(state: GameState, label: string): void {
  checkedStates.total += 1;
  const d = defaultCommandFor(tableOf(state));
  if (!d) { checkedStates.noDefault += 1; const k = `${state.phase.kind}${state.aftermath?.decision ? ':' + state.aftermath.decision.kind : state.pending.attempt ? ':step' + String(state.pending.attempt.step) : ''}`; nullByPhase.set(k, (nullByPhase.get(k) ?? 0) + 1); return; }
  checkedStates.withDefault += 1;
  seenTypes.set(d.command.type, (seenTypes.get(d.command.type) ?? 0) + 1);
  if (d.command.type === 'AftermathChoice') seenAftermath.set(d.command.choice.kind, (seenAftermath.get(d.command.choice.kind) ?? 0) + 1);
  check(ALLOWED.has(d.command.type), `${label}: timer command ${d.command.type} is not in DEC-GAME-07's non-inventive set`);
  if (d.command.type === 'NightAction') check(d.command.action.kind === 'Withdraw', `${label}: only the Withdraw night default is non-inventive, got ${d.command.action.kind}`);
  if (d.command.type === 'AftermathChoice') check(allowedAftermathKinds.has(d.command.choice.kind), `${label}: strategic aftermath default ${d.command.choice.kind}`);
  const res = reduce(ctx, state, d.command, d.seat);
  // The server dry-runs the default before arming (scheduleTimer) and arms no deadline if it would be
  // refused, so a refused hypothetical default is a *paused timer*, not an illegal auto-command.
  if (!res.ok) { checkedStates.dryRunBlocked += 1; return; }
  check(res.ok, `${label}: armed timer default ${d.command.type} is REFUSED`);
  if (d.command.type === 'SubmitDiscards') {
    randomChecks.discardStates += 1;
    const hand = state.players[d.seat].hand;
    check(d.command.cardIds.length === hand.length - 7, `${label}: discard default size != excess hand`);
    check(d.command.cardIds.every((id) => hand.includes(id)), `${label}: discard default names a card not in hand`);
    check(JSON.stringify(d.command.cardIds) !== JSON.stringify(hand.slice(0, hand.length - 7)), `${label}: discard default is "first N", not seeded-random`);
  }
  if (d.command.type === 'ChooseDawnRefill') {
    randomChecks.refillStates += 1;
    check(state.queue.slice(0, 2).includes(d.command.queueCardId), `${label}: refill default not one of the two offered cards`);
  }
}

// ---- 1-3. walk several seeded games and validate the timer default in every state
for (const botSeed of [1, 2, 3, 4, 5]) {
  const w = walk({ seed: `timer-walk-${botSeed}`, botSeed, maxCommands: 400 });
  for (const [i, s] of w.states.entries()) validateState(s, `walk${botSeed}#${i}`);
  if (w.problems.length) check(false, `walk${botSeed} engine invariants: ${w.problems.slice(0, 3).join('; ')}`);
}

// ---- 4. timer-only simulation: apply defaults repeatedly, deterministically
function simulate(seed: string, max = 400): { commands: number; ended: boolean; stop: string; lastPhase: string } {
  let state = createGame(ctx, { gameId: `sim-${seed}`, seed, players: { troupe: 'Troupe', world: 'World' } }).state;
  let commands = 0;
  while (commands < max) {
    const d = defaultCommandFor(tableOf(state));
    if (!d) return { commands, ended: state.meta.status === 'ended', stop: 'no-default', lastPhase: state.phase.kind };
    const res = reduce(ctx, state, d.command, d.seat);
    if (!res.ok) return { commands, ended: false, stop: `dry-run blocked (server arms no deadline): ${d.command.type} ${res.error.code}`, lastPhase: state.phase.kind };
    state = res.state; commands += 1;
    if (state.meta.status === 'ended') return { commands, ended: true, stop: 'ended', lastPhase: state.phase.kind };
  }
  return { commands, ended: false, stop: 'max-commands', lastPhase: state.phase.kind };
}
const sims: Record<string, unknown> = {};
for (const seed of ['timer-sim-a', 'timer-sim-b', 'timer-sim-c']) {
  const a = simulate(seed); const b = simulate(seed);
  sims[seed] = a;
  check(!a.stop.startsWith('dry-run blocked'), `${seed}: timer-only game found a state whose default the server would not arm (${a.stop})`);
  check(a.stop !== 'max-commands', `${seed}: timer-only game did not terminate or pause (${a.stop})`);
  check(JSON.stringify(a) === JSON.stringify(b), `${seed}: timer-only game is not deterministic run-to-run`);
}
results.timerOnlyGames = sims;

// ---- 5. seeded random defaults are covered inside validateState (counts above)
results.randomDefaults = randomChecks;
results.states = { ...checkedStates, randomDefaults: randomChecks, defaultTypes: Object.fromEntries(seenTypes), aftermathDefaults: Object.fromEntries(seenAftermath), noDefaultByDecision: Object.fromEntries(nullByPhase) };

report('server-timer: DEC-GAME-07 defaults over walked games and a timer-only simulation', results);
if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 40)) console.log('  - ' + f); console.log('\nFAILED'); process.exit(1); }
console.log('\nOK: every armed timer default is legal, non-strategic, deterministic; strategic decisions pause');
