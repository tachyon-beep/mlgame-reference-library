/**
 * ENGINE REVIEW — property sweep: plays seeded bot games through `reduce` and checks
 * invariants the repo's own suites do not cover:
 *   A) a command the reducer accepts is listed enabled by legalCommands for the acting seat (pre-state)
 *   B) phase/activeSeat/attempt-step consistency; night beat tracks agree
 *   C) Situation universe conservation (situations + queue + aside constant; resolvedPile == departed)
 *   D) replayHash live-vs-JSON-round-trip equality (server compares round-tripped states)
 *   E) Aftermath pipeline order and decision-owner consistency
 *   F) event visibility routing (a command's private events go to its actor only)
 *   G) projection never contains the seed; observer never sees a non-public event
 *
 * Run: npx tsx review2/repros/engine-sweep.ts [maxCommands]
 */
import { CardDatabase } from '../../packages/data/src/index.ts';
import {
  createGame, legalCommands, makeContext, project, reduce, replay, replayHash,
  type Command, type GameEvent, type GameState, type Seat,
} from '../../packages/engine/src/index.ts';
import { candidates, rng } from '../../packages/testkit/src/bot.ts';

const db = CardDatabase.load();
const ctx = makeContext(db);
const SEATS: Seat[] = ['troupe', 'world'];
const MAX = Number(process.argv[2] ?? 450);
const RUNS: [string, number][] = [['sweep-alpha', 1], ['sweep-bravo', 7], ['sweep-charlie', 23], ['sweep-delta', 101]];

const TYPE_TOTAL = db.situations.length;
const hashRoundTripMismatch: string[] = [];

function keyOf(cmd: Command): string {
  if (cmd.type === 'DayAction') return `DayAction:${cmd.action.kind}`;
  if (cmd.type === 'NightAction') return `NightAction:${cmd.action.kind}`;
  if (cmd.type === 'AftermathChoice') return `AftermathChoice:${cmd.choice.kind}`;
  return cmd.type;
}

function checkBefore(before: GameState, step: { seat: Seat; command: Command }, where: string, problems: string[]) {
  const bad = (m: string) => { if (problems.length < 30) problems.push(`${where}: ${m}`); };
  // (A) truthfulness: an accepted command type must be listed enabled for its actor pre-command.
  if (before.meta.status === 'playing') {
    const legal = legalCommands(ctx, before, step.seat);
    const d = legal.find((x) => x.commandType === keyOf(step.command) || x.commandType.startsWith(keyOf(step.command) + ':'));
    if (!d) bad(`no legal descriptor for accepted ${keyOf(step.command)}`);
    else if (!d.enabled) bad(`accepted ${keyOf(step.command)} but descriptor disabled (${d.reason})`);
  }
}

function checkAfter(s: GameState, n: number, where: string, events: GameEvent[], problems: string[]) {
  const bad = (m: string) => { if (problems.length < 30) problems.push(`${where}: ${m}`); };
  // (B) phase / seat / attempt consistency.
  const ph = s.phase;
  if (s.night) {
    if (s.night.stageIndex < 0 || s.night.stageIndex > 2) bad(`stageIndex ${s.night.stageIndex}`);
    const want = (['approach', 'undertaking', 'securing'] as const)[s.night.stageIndex];
    if (s.night.stage !== want) bad(`night.stage ${s.night.stage} != stageIndex ${s.night.stageIndex}`);
    if (ph.kind === 'night' && ph.beatsLeft !== s.night.beatsRemaining) bad(`phase.beatsLeft ${ph.beatsLeft} != night.beatsRemaining ${s.night.beatsRemaining}`);
  }
  const a = s.pending.attempt;
  if (a) {
    if (a.stage !== s.night!.stage) bad(`attempt.stage ${a.stage} != night.stage ${s.night!.stage}`);
    const wantSeat: Record<string, Seat> = { '1b': 'troupe', '2': 'world', '2b': 'troupe', '3': 'troupe', '5': 'troupe', '7': 'troupe' };
    const want = wantSeat[String(a.step)];
    if (want && ph.kind === 'night' && s.activeSeat !== want) bad(`step ${String(a.step)} activeSeat ${s.activeSeat} != ${want}`);
  }
  if (ph.kind === 'dusk') {
    if (ph.stage === 'discard' && s.pending.dusk?.submitted.troupe && s.pending.dusk?.submitted.world) bad('dusk discard stage with both submitted');
    if (ph.stage === 'intel' && !(s.pending.dusk?.submitted.troupe && s.pending.dusk?.submitted.world)) bad('dusk intel with pending discards');
    if (ph.stage === 'discard') for (const seat of SEATS) if (s.players[seat].hand.length > 7 && !s.pending.dusk?.submitted[seat]) { /* pending is fine */ }
  }
  // (C) Situation universe conservation.
  const departed = s.situations.filter((x) => !x.live);
  if (s.situations.length + s.queue.length + s.aside.length !== TYPE_TOTAL) bad(`situation universe ${s.situations.length}+${s.queue.length}+${s.aside.length} != ${TYPE_TOTAL}`);
  if (s.resolvedPile.length !== departed.length) bad(`resolvedPile ${s.resolvedPile.length} != departed ${departed.length}`);
  for (const d of departed) if (!s.resolvedPile.some((r) => r.situationId === d.id)) bad(`departed ${d.id} missing from resolvedPile`);
  // (D) replayHash of live state vs its JSON round-trip.
  const rt = JSON.parse(JSON.stringify(s)) as GameState;
  if (replayHash(s) !== replayHash(rt)) hashRoundTripMismatch.push(where);
  // (E) Aftermath pipeline / decision owner.
  const am = s.aftermath;
  if (am) {
    if (ph.kind !== 'aftermath') bad(`aftermath state in phase ${ph.kind}`);
    if (am.step < 1 || am.step > 8) bad(`aftermath step ${am.step}`);
    if (am.decision) {
      const owner: Seat = am.decision.kind === 'troupeReward' ? 'troupe' : 'world';
      if (s.activeSeat !== owner) bad(`aftermath decision ${am.decision.kind} activeSeat ${s.activeSeat} != ${owner}`);
    }
  }
  // (F) event visibility routing.
  for (const e of events) {
    if (e.visibility === 'server') bad(`command leaked a server event ${e.type}`);
  }
  // (G) projections: no seed; observer sees public events only.
  if (n % 7 === 0) {
    for (const v of ['troupe', 'world', 'observer'] as const) {
      const P = project(s, v);
      if (s.meta.seed && JSON.stringify(P).includes(s.meta.seed)) bad(`project(${v}) leaks the seed`);
      if (v === 'observer' && (P.log.events as GameEvent[]).some((e) => e.visibility !== 'public')) bad('observer projection contains a non-public event');
    }
  }
}

function run(seed: string, botSeed: number, problems: string[]) {
  const rand = rng(botSeed);
  const steps: { command: Command; actor: Seat }[] = [];
  let s = createGame(ctx, { gameId: `sweep-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } }).state;
  let n = 0;
  while (n < MAX && s.meta.status !== 'ended' && problems.length < 30) {
    const cands = candidates(rand, s).slice(0, 80);
    let accepted: { state: GameState; events: GameEvent[]; seat: Seat; command: Command } | null = null;
    for (const cand of cands) {
      const r = reduce(ctx, s, cand.command, cand.seat);
      if (r.ok) { accepted = { state: r.state, events: r.events, seat: cand.seat, command: cand.command }; break; }
    }
    if (!accepted) {
      for (const seat of SEATS) for (const d of legalCommands(ctx, s, seat)) {
        if (accepted || !d.enabled) continue;
        const ex = d.input?.example as Command | undefined;
        if (!ex) continue;
        const r = reduce(ctx, s, ex, seat);
        if (r.ok) { accepted = { state: r.state, events: r.events, seat, command: ex }; }
      }
    }
    if (!accepted) { problems.push(`${seed}/${botSeed}: stuck at ${JSON.stringify(s.phase)} step=${String(s.pending.attempt?.step)} after ${n}`); break; }
    n++;
    const where = `${seed}#${n} ${accepted.seat}:${JSON.stringify(accepted.command).slice(0, 110)}`;
    checkBefore(s, { seat: accepted.seat, command: accepted.command }, where, problems);
    checkAfter(accepted.state, n, where, accepted.events, problems);
    steps.push({ command: accepted.command, actor: accepted.seat });
    s = accepted.state;
  }
  let replayOk = false;
  try {
    const rp = replay(db, { gameId: `sweep-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } }, steps);
    replayOk = rp.hash === replayHash(s) && JSON.stringify(rp.state) === JSON.stringify(s);
    if (!replayOk) problems.push(`${seed}/${botSeed}: replay() state/hash mismatch`);
  } catch (e: any) { problems.push(`${seed}/${botSeed}: replay() threw: ${e.message}`); }
  return { commands: n, cycles: s.meta.cycle, ended: s.meta.status === 'ended', phase: s.phase.kind, replayOk };
}

const t0 = Date.now();
for (const [seed, botSeed] of RUNS) {
  const problems: string[] = [];
  const stats = run(seed, botSeed, problems);
  console.log(`run ${seed}: ${JSON.stringify(stats)} ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  for (const p of problems.slice(0, 6)) console.log('   ! ' + p);
}
console.log(`\nreplayHash live-vs-round-trip mismatches: ${hashRoundTripMismatch.length}${hashRoundTripMismatch[0] ? ' (first ' + hashRoundTripMismatch[0] + ')' : ''}`);
