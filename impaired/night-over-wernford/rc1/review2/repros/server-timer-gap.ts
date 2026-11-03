/**
 * NEW finding probe: the timer scheduler has no default for a Night-action Reply window.
 *
 * `defaultCommandFor` (apps/server/src/index.ts:465-478) treats "night phase with no attempt" as the
 * Withdraw default. But after a Night `Reconnoitre`/`Regroup` — in particular when it spent the last
 * beat — `state.pending.nightAction` is set, `state.pending.attempt` is null and `beatsRemaining` is 0.
 * In that state Withdraw is refused ("No beats remain."), while `DeclineReply` (a DEC-GAME-07
 * decline-window default) is legal. scheduleTimer dry-runs the default, sees the refusal and arms NO
 * deadline, so an opted-in timer game silently waits forever at that window.
 *
 * The repro builds two real schemaVersion-2 table files from walked engine states (one in the reply
 * window with no beats, one in an ordinary night state with beats left), boots the server on them and
 * compares the `deadlineAt` it arms.
 * Run: npx tsx review2/repros/server-timer-gap.ts
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { randomUUID } from 'node:crypto';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, reduce, replay, replayHash, SPEC_VERSION, type GameState, type ReplayStep, type Seat } from '@rc1/engine';
import { walk } from '@rc1/testkit';
import { boot, getJson, report, sleep } from './server-util.ts';
import { DATA_HASH, defaultCommandFor } from '../../apps/server/src/index.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);
const gitSha = (() => { try { return execFileSync('git', ['rev-parse', 'HEAD'], { cwd: join(import.meta.dirname, '../..') }).toString().trim(); } catch { return ''; } })();
const stampKey = `${SPEC_VERSION}|${DATA_HASH}|${gitSha}`;
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };

const fake = (state: GameState, seed: string) => ({ id: 'fixture', seed, state, timerSeconds: 300 } as any);

// ---- find the reply-window state and an armed-night control state in one walked game
const w = walk({ seed: 'timer-walk-1', botSeed: 1, maxCommands: 400 });
let gapIndex = -1; let armedIndex = -1;
for (const [i, s] of w.states.entries()) {
  const d = defaultCommandFor(fake(s, 'timer-walk-1'));
  if (!d) continue;
  const r = reduce(ctx, s, d.command, d.seat);
  if (s.phase.kind === 'night' && !s.pending.attempt && s.pending.nightAction && !r.ok && gapIndex < 0) gapIndex = i;
  if (s.phase.kind === 'night' && !s.pending.attempt && s.pending.nightAction && r.ok && armedIndex < 0) armedIndex = i;
}
check(gapIndex >= 0 && armedIndex >= 0, 'fixture states not found');

function tableRecord(state: GameState, steps: ReplayStep[], seed: string) {
  const id = randomUUID();
  const commands = steps.map((s, i) => ({ seq: i + 1, actor: s.actor, command: s.command, source: 'player' as const, at: new Date(Date.UTC(2026, 10, 3, 0, 0, i)).toISOString() }));
  return {
    id, inviteCode: 'ABCDEF', createdAt: new Date().toISOString(),
    seats: { troupe: { name: 'T', token: 'troupe-token-'.padEnd(32, 'a'), reclaimCode: 'AAAAAAAA' }, world: { name: 'W', token: 'world-token-'.padEnd(32, 'b'), reclaimCode: 'BBBBBBBB' } },
    state, schemaVersion: 2,
    engine: { specVersion: SPEC_VERSION, dataHash: DATA_HASH, gitSha },
    setup: { gameId: state.meta.gameId, seed, players: { troupe: 'T', world: 'W' } },
    commands,
    verified: { key: stampKey, stateHash: replayHash(JSON.parse(JSON.stringify(state)) as GameState), commands: commands.length },
    allowSpectators: false, spectatorTokens: [], timerSeconds: 300, deadlineAt: null,
  };
}

const results: Record<string, unknown> = {};
let srv: Awaited<ReturnType<typeof boot>> | undefined;
try {
  check(gapIndex >= 0 && armedIndex >= 0, 'cannot continue without fixtures');
  const gapState = w.states[gapIndex]!;
  const armedState = w.states[armedIndex]!;
  const gapSteps = w.steps.slice(0, gapIndex);
  const armedSteps = w.steps.slice(0, armedIndex);
  const gapRec = tableRecord(gapState, gapSteps, 'timer-walk-1');
  const armedRec = tableRecord(armedState, armedSteps, 'timer-walk-1');
  // Both logs must replay to the stored state (else the loader would mark them legacy).
  for (const [rec, state] of [[gapRec, gapState], [armedRec, armedState]] as const) {
    const rebuilt = replay(db, rec.setup, rec.commands.map((c) => ({ command: c.command, actor: c.actor as Seat })));
    check(replayHash(JSON.parse(JSON.stringify(rebuilt.state))) === replayHash(JSON.parse(JSON.stringify(rec.state))), 'fixture log does not replay');
  }
  const dir = mkdtempSync(join(tmpdir(), 'now-srv-timergap-'));
  writeFileSync(join(dir, `${gapRec.id}.json`), JSON.stringify(gapRec));
  writeFileSync(join(dir, `${armedRec.id}.json`), JSON.stringify(armedRec));
  srv = await boot({ dataDir: dir });

  const gapD = defaultCommandFor(fake(gapState, 'timer-walk-1'))!;
  const gapTrial = reduce(ctx, gapState, gapD.command, gapD.seat);
  const decline = reduce(ctx, gapState, { type: 'DeclineReply' }, 'troupe');
  const legal = (await getJson(srv.base, `/api/tables/${gapRec.id}/state?token=${gapRec.seats.troupe.token}`)).body;
  const armedLegal = (await getJson(srv.base, `/api/tables/${armedRec.id}/state?token=${armedRec.seats.world.token}`)).body;
  results.replyWindowState = {
    phase: gapState.phase.kind,
    beatsRemaining: gapState.night?.beatsRemaining,
    pendingNightAction: gapState.pending.nightAction,
    pendingAttempt: gapState.pending.attempt,
    defaultChosenByServer: gapD.command,
    defaultAcceptedByEngine: gapTrial.ok,
    defaultError: gapTrial.ok ? null : `${gapTrial.error.code}: ${gapTrial.error.message}`,
    declineReplyAccepted: decline.ok,
    deadlineAtArmedForThisTable: legal.deadlineAt,
    legalEnabledTroupe: (legal.legal ?? []).filter((d: any) => d.enabled).map((d: any) => d.commandType),
  };
  results.controlNightState = { phase: armedState.phase.kind, beatsRemaining: armedState.night?.beatsRemaining, deadlineAtArmedForThisTable: armedLegal.deadlineAt };
  check(legal.deadlineAt === null, 'expected NO deadline at the reply-window state (the bug)');
  check((legal.legal ?? []).some((d: any) => d.commandType === 'DeclineReply' && d.enabled), 'DeclineReply should be an enabled legal default here');
  check(gapTrial.ok === false, 'default should be refused (Withdraw without beats)');
  check(Boolean(armedLegal.deadlineAt), 'control night state should have a deadline armed');
  results.verdict = legal.deadlineAt === null && (legal.legal ?? []).some((d: any) => d.commandType === 'DeclineReply' && d.enabled)
    ? 'CONFIRMED: timer-game stalls at the last-beat Reconnoitre/Regroup Reply window although DeclineReply is a legal non-inventive default'
    : 'not reproduced';
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
} finally {
  await srv?.stop();
  try { rmSync(join(tmpdir(), ''), { recursive: false, force: true }); } catch { /* noop */ }
  report('server-timer-gap: Night-action Reply window has no armed deadline', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 20)) console.log('  - ' + f); }
  if (results.FAILURE || failures.length) { console.log('\nFAILED'); process.exit(1); }
  console.log('\nCONFIRMED');
}
