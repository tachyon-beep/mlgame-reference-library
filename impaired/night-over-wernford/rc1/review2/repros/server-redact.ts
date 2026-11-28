/**
 * Boundary redaction + command-log fidelity over a full seeded bot game played through the
 * real server (child process). For every broadcast it checks that:
 *   - each viewer's `state` is exactly the engine's `project(state, viewer)` (server adds nothing),
 *   - each viewer's `events` is exactly `outboundEvents(state, viewer, engineEvents)` (engine sanitiser),
 *   - observer frames are public-only, no frame contains the seed, no `visibility:"server"` events,
 *   - `/replay` equals the viewer-projected log and the whole game is reconstructible from the
 *     persisted `{setup, commands}` log (DEC-STACK-11).
 * Also exercises: dedupe persistence across a real restart, restart re-load, and a tampered record
 * becoming view-only `legacy`.
 *
 * Run: npx tsx review2/repros/server-redact.ts
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, project, reduce, replay, replayHash, type GameState, type ReplayStep, type Seat } from '@rc1/engine';
import { candidates, rng } from '@rc1/testkit';
import { outboundEvents } from '../../apps/server/src/index.ts';
import { bootChild, connect, dropDir, getJson, newTable, post, report, sleep, type ChildServer, type WsClient } from './server-util.ts';

const PORT = 3402;
const DIR = `/tmp/now-srv-redact-${process.pid}`;
const db = CardDatabase.load();
const ctx = makeContext(db);
const SEED = 'redact-seed-7c1f';
const results: Record<string, unknown> = {};
const failures: string[] = [];
const note = (k: string, v: unknown) => { results[k] = v; };

function deepEq(a: unknown, b: unknown, path = '$'): string | null {
  if (a === b) return null;
  if (typeof a !== typeof b) return `${path}: type ${typeof a} vs ${typeof b}`;
  if (a === null || b === null || typeof a !== 'object') return `${path}: ${JSON.stringify(a)} vs ${JSON.stringify(b)}`;
  const ao = a as Record<string, unknown>; const bo = b as Record<string, unknown>;
  const keys = new Set([...Object.keys(ao), ...Object.keys(bo)]);
  for (const k of keys) { const d = deepEq(ao[k], bo[k], `${path}.${k}`); if (d) return d; }
  return null;
}
const roundtrip = <T,>(x: T): T => JSON.parse(JSON.stringify(x)) as T;
function check(cond: boolean, msg: string): void { if (!cond) failures.push(msg); }

const readDisk = (id: string): any => JSON.parse(readFileSync(join(DIR, `${id}.json`), 'utf8'));
async function nxt(c: WsClient, pred: (m: any) => boolean, label: string, ms = 5000): Promise<any> {
  try { return await c.next(pred, ms); } catch (e) { throw new Error(`${label} :: ${e instanceof Error ? e.message : String(e)} :: queued=${JSON.stringify(c.all.slice(-4).map((m) => m.type + (m.code ? ':' + m.code : '')))}`); }
}
const fileSize = (id: string) => readFileSync(join(DIR, `${id}.json`)).length;

async function waitFor(pred: () => boolean, ms = 10_000): Promise<boolean> {
  const until = Date.now() + ms;
  while (Date.now() < until) { if (pred()) return true; await sleep(3); }
  return false;
}

let srv: ChildServer | undefined;
try {
  srv = await bootChild(PORT, DIR);
  const t = await newTable(srv.base, { allowSpectators: true, seed: SEED });
  const created = { gameId: t.id, seed: SEED, players: { troupe: 'Troupe', world: 'World' } };
  let local: GameState = createGame(ctx, created).state;
  const diskStart = readDisk(t.id).state;
  check(deepEq(roundtrip(local), diskStart) === null, `server start state differs from local createGame: ${deepEq(roundtrip(local), diskStart)}`);

  const socks: Record<'troupe' | 'world', WsClient> = { troupe: await connect(srv.base, t.id, t.troupe), world: await connect(srv.base, t.id, t.world) };
  await socks.troupe.opened; await socks.world.opened;
  const wT = await nxt(socks.troupe, (m) => m.type === 'welcome', 'troupe welcome');
  const wW = await nxt(socks.world, (m) => m.type === 'welcome', 'world welcome');
  check(deepEq(wT.state, roundtrip(project(local, 'troupe'))) === null, 'troupe welcome state != project');
  check(deepEq(wW.state, roundtrip(project(local, 'world'))) === null, 'world welcome state != project');
  check(wT.legal.length > 0 && wW.legal.length > 0, 'welcome legal should not be empty for seats at start');

  const spec = await post(srv.base, `/api/tables/${t.id}/spectate`, {});
  check(spec.status === 200, `spectate status ${spec.status}`);
  const obs = await connect(srv.base, t.id, spec.body.token);
  await obs.opened;
  const wO = await nxt(obs, (m) => m.type === 'welcome', 'observer welcome');
  check(deepEq(wO.state, roundtrip(project(local, 'observer'))) === null, 'observer welcome state != project');
  check(deepEq(wO.legal, []) === null, 'observer welcome legal must be []');

  // ---- play the seeded bot game over the real sockets, verifying every frame exactly
  const rand = rng(7);
  let sent = 0; let frames = 0; let maxFrameBytes = 0; let totalFrameBytes = 0; let dupChecks = 0;
  const maxCommands = 160;
  while (sent < maxCommands) {
    const disk = readDisk(t.id);
    if (disk.state.meta.status === 'ended') break;
    check(disk.commands.length === sent, `commands length ${disk.commands.length} != sent ${sent}`);
    check(deepEq(disk.state, roundtrip(local)) === null, `server state diverged from local engine at step ${sent}: ${deepEq(disk.state, roundtrip(local))}`);
    const pick = candidates(rand, local).slice(0, 80).find((c) => reduce(ctx, local, c.command, c.seat).ok);
        if (!pick) throw new Error(`bot stuck at ${JSON.stringify(local.phase)}`);
    const res = reduce(ctx, local, pick.command, pick.seat);
    if (!res.ok) throw new Error('unreachable');
    const before = local;
    const expectedEvents = res.events;
    local = res.state;
    const commandId = `redact-bot-${sent}`;
    const framesBefore = Object.fromEntries((['troupe', 'world'] as const).map((k) => [k, socks[k].all.length]));
    const obsBefore = obs.all.length;
    socks[pick.seat].send({ type: 'command', commandId, expectedSeq: before.log.seq, command: pick.command });
    const grew = await waitFor(() => readDisk(t.id).commands.length === sent + 1);
    if (!grew) throw new Error(`command ${sent} (${pick.command.type}) was never logged`);
    // one `events` frame per connected seat and one for the observer
    for (const viewer of ['troupe', 'world'] as const) {
      const m = await nxt(socks[viewer], (x: any) => x.type === 'events', `step ${sent} ${viewer} events`);
      frames += 1;
      const text = JSON.stringify(m); totalFrameBytes += text.length; maxFrameBytes = Math.max(maxFrameBytes, text.length);
      check(m.seq === local.log.seq, `${viewer} events seq ${m.seq} != ${local.log.seq} at step ${sent}`);
      const expState = roundtrip(project(local, viewer));
      const ds = deepEq(m.state, expState);
      check(ds === null, `${viewer} state leak/mismatch at step ${sent} (${pick.command.type}): ${ds}`);
      const expEvents = roundtrip(outboundEvents(local, viewer, expectedEvents));
      const de = deepEq(m.events, expEvents);
      check(de === null, `${viewer} events mismatch at step ${sent} (${pick.command.type}): ${de}`);
      check(m.deadlineAt === null, `${viewer} deadlineAt should be null (timers off)`);
      for (const ev of m.events) check(ev.visibility !== 'server', `${viewer} received a server-only event ${ev.type}`);
      check(!text.includes(SEED), `${viewer} frame contains the seed`);
      check(!text.includes('"seed"'), `${viewer} frame contains a seed field`);
      if (viewer !== 'troupe') check(deepEq(m.state.players.troupe.hand, []) === null, 'world can see troupe hand');
      if (viewer !== 'world') check(deepEq(m.state.players.world.hand, []) === null, 'troupe can see world hand');
    }
    const om = await nxt(obs, (x: any) => x.type === 'events', `step ${sent} observer events`);
    frames += 1;
    const otext = JSON.stringify(om); totalFrameBytes += otext.length; maxFrameBytes = Math.max(maxFrameBytes, otext.length);
    check(deepEq(om.state, roundtrip(project(local, 'observer'))) === null, `observer state mismatch at step ${sent}`);
    check(deepEq(om.events, roundtrip(outboundEvents(local, 'observer', expectedEvents))) === null, `observer events mismatch at step ${sent}`);
    check(om.legal.length === 0, 'observer legal must be []');
    check(!otext.includes(SEED), 'observer frame contains the seed');
    // dedupe: replaying the identical command returns events:[] and the current snapshot, no double effect
    socks[pick.seat].send({ type: 'command', commandId, expectedSeq: before.log.seq, command: pick.command });
    const dup = await nxt(socks[pick.seat], (x: any) => x.type === 'events', `step ${sent} dup`);
    check(dup.events.length === 0, 'duplicate commandId must return events: []');
    check(dup.commandId === commandId, 'duplicate reply must carry commandId');
    check(dup.state.log.seq === local.log.seq, 'duplicate reply state must be the current snapshot');
    dupChecks += 1;
    // a different body under the same id is a BAD_REQUEST (dedupe precedes expectedSeq); the nonce guarantees a different body
    // (Pass was the step-7 command here, so an unmodified Pass would be a legitimate duplicate)
    socks[pick.seat].send({ type: 'command', commandId, expectedSeq: local.log.seq, command: { type: 'Pass', nonce: commandId } });
    const dupErr = await nxt(socks[pick.seat], (x: any) => x.type === 'error', `step ${sent} dupErr`);
    check(dupErr.code === 'BAD_REQUEST' && /different command/.test(dupErr.message), `reused commandId with a different body must be BAD_REQUEST, got ${dupErr.code} ${dupErr.message}`);
    sent += 1;
  }
  note('game_commands', sent);
  note('ended', local.meta.status);
  note('frames_checked', frames);
  note('avg_frame_bytes_raw', Math.round(totalFrameBytes / Math.max(1, frames)));
  note('max_frame_bytes_raw', maxFrameBytes);
  note('dup_checks', dupChecks);

  // ---- disk record / command log (schemaVersion 2, DEC-STACK-11)
  const rec = readDisk(t.id);
  note('schemaVersion', rec.schemaVersion);
  note('engine', rec.engine);
  note('setup', rec.setup);
  note('commands', rec.commands.length);
  note('command_sources', [...new Set(rec.commands.map((c: any) => c.source))]);
  check(rec.schemaVersion === 2 && rec.engine?.specVersion === 'RC1.0.0', 'schema v2 + engine stamp missing');
  check(rec.commands.length === sent, 'command log length != accepted commands');
  check(rec.commands.every((c: any, i: number) => c.seq === i + 1 && (c.actor === 'troupe' || c.actor === 'world') && !Number.isNaN(Date.parse(c.at))), 'bad command log entries');
  check(JSON.stringify(rec.setup) === JSON.stringify(created), 'setup stored != createGame options');
  const rebuilt = replay(db, rec.setup, rec.commands.map((c: any) => ({ command: c.command, actor: c.actor }) as ReplayStep));
  check(replayHash(roundtrip(rebuilt.state)) === replayHash(rec.state), 'persisted log does not rebuild to the stored state');
  note('disk_bytes', fileSize(t.id));

  // ---- /replay equals the projected log for each viewer
  for (const [viewer, token] of [['troupe', t.troupe], ['world', t.world], ['observer', spec.body.token]] as const) {
    const r = await getJson(srv.base, `/api/tables/${t.id}/replay?token=${token}`);
    check(r.status === 200 && r.body.viewer === viewer, `replay /${viewer} bad response`);
    check(deepEq(r.body.finalState, roundtrip(project(local, viewer))) === null, `replay finalState mismatch for ${viewer}`);
    check(deepEq(r.body.events, roundtrip(project(local, viewer)).log.events) === null, `replay events mismatch for ${viewer}`);
    check(!JSON.stringify(r.body).includes(SEED), `replay for ${viewer} contains seed`);
    note(`replay_events_${viewer}`, r.body.events.length);
    note(`replay_has_server_events_${viewer}`, r.body.events.some((e: any) => e.visibility === 'server'));
  }

  // ---- dedupe survives a real restart (commandLog is persisted)
  const lastId = `redact-bot-${sent - 1}`;
  const lastCommand = rec.commands[rec.commands.length - 1].command;
  await srv.kill('SIGTERM');
  srv = await bootChild(PORT, DIR);
  const lastActor = rec.commands[rec.commands.length - 1].actor;
  const lastToken = lastActor === 'troupe' ? t.troupe : t.world;
  const dupAfterRestart = await (async () => {
    const c = await connect(srv.base, t.id, lastToken);
    await c.next((m) => m.type === 'welcome');
    c.send({ type: 'command', commandId: lastId, expectedSeq: rec.state.log.seq, command: lastCommand });
    const m = await c.next((x: any) => x.type === 'events' || x.type === 'error');
    c.close();
    return m;
  })();
  note('dedupe_after_restart', { type: dupAfterRestart.type, events: dupAfterRestart.events?.length, commandId: dupAfterRestart.commandId, code: dupAfterRestart.code });
  check(dupAfterRestart.type === 'events' && dupAfterRestart.events.length === 0, 'dedupe did not survive a restart');
  const stateAfter = await getJson(srv.base, `/api/tables/${t.id}/state?token=${t.troupe}`);
  note('state_after_restart', { seq: stateAfter.body.seq, status: stateAfter.body.state?.meta?.status, legacy: stateAfter.body.legacy });
  check(stateAfter.body.seq === rec.state.log.seq, `seq changed across restart: ${stateAfter.body.seq} vs ${rec.state.log.seq}`);
  check(!stateAfter.body.legacy, 'healthy table became legacy after restart');

  // ---- a tampered record loads as view-only legacy
  const t2 = await newTable(srv.base, { seed: 'tamper-seed' });
  const w2 = await connect(srv.base, t2.id, t2.world);
  const w2w = await nxt(w2, (m) => m.type === 'welcome', 'tamper world welcome');
  w2.send({ type: 'command', commandId: 'c1', expectedSeq: w2w.seq, command: { type: 'FinishOpeningPlacement' } });
  const ev = await nxt(w2, (m) => m.type === 'events', 'tamper finish events');
  check(ev.state.phase.kind === 'day', 'tamper fixture did not reach Day');
  w2.close();
  const tampered = readDisk(t2.id);
  tampered.state.players.troupe.score += 5;
  writeFileSync(join(DIR, `${t2.id}.json`), JSON.stringify(tampered));
  await srv.kill('SIGTERM');
  srv = await bootChild(PORT, DIR);
  const st = await getJson(srv.base, `/api/tables/${t2.id}/state?token=${t2.troupe}`);
  note('tampered_legacy', { legacy: st.body.legacy, reason: st.body.legacyReason, legal: st.body.legal?.length });
  check(st.body.legacy === true && st.body.legal.length === 0, 'tampered record not view-only');
  const lg = await connect(srv.base, t2.id, t2.troupe);
  const wl = await nxt(lg, (m) => m.type === 'welcome', 'legacy welcome');
  check(wl.legacy === true, 'legacy welcome missing legacy flag');
  lg.send({ type: 'command', commandId: 'x', expectedSeq: 1, command: { type: 'Pass' } });
  const lerr = await nxt(lg, (m) => m.type === 'error', 'legacy command error');
  note('legacy_command_error', lerr.code);
  check(lerr.code === 'LEGACY_TABLE', 'legacy command not rejected with LEGACY_TABLE');
  lg.send({ type: 'command', command: { type: 'Ping' } });
  const lping = await nxt(lg, (m) => m.type === 'pong', 'legacy ping');
  note('legacy_ping', lping.type);
  lg.close();
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
  results.serverStderrTail = srv?.stderr().split('\n').slice(-15).join('\n');
} finally {
  await srv?.kill('SIGTERM');
  report('server-redact: boundary projection, command log, dedupe, legacy', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 40)) console.log('  - ' + f); }
  if (results.FAILURE || failures.length) { console.log('\nFAILED'); process.exit(1); }
  dropDir(DIR);
  console.log('\nOK: projection is exactly engine project(); command log rebuilds; legacy is view-only');
}
