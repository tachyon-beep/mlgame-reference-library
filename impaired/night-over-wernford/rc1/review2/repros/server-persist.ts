/**
 * Persistence / restart / schema-versioning probes at HEAD 11d0d61 (prior SRV-P2-6, L-09,
 * SRV-P3-2/3, SRV-P3-5 plus table-file hygiene):
 *  - command log is on disk and replayable; `.bak` exists and a corrupt main file recovers from it
 *  - timers are re-armed after a *real process restart* (fresh future deadline, then auto-play)
 *  - version-1 tables: lobby upgraded, in-progress works unlogged, finished is legacy
 *  - schemaVersion from the future is legacy; orphan `.bak` is loaded and `.tmp` files are swept
 *  - persisted `deadlineAt` is stale but the restarted server serves a fresh deadline
 *  - table files are world-readable (tokens + seed at rest) unless the operator changes the umask
 * Run: npx tsx review2/repros/server-persist.ts
 */
import { chmodSync, existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { bootChild, connect, dropDir, getJson, newLobbyTable, newTable, post, report, sleep, type ChildServer } from './server-util.ts';

const PORT = 3403;
const DIR = `/tmp/now-srv-persist-${process.pid}`;
const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
const fileOf = (id: string) => join(DIR, `${id}.json`);
const readDisk = (id: string): any => JSON.parse(readFileSync(fileOf(id), 'utf8'));
const mode = (p: string) => (statSync(p).mode & 0o777).toString(8);
async function waitFor(pred: () => boolean, ms = 8000): Promise<boolean> {
  const until = Date.now() + ms;
  while (Date.now() < until) { if (pred()) return true; await sleep(25); }
  return false;
}
let srv: ChildServer | undefined;
const restart = async (env: Record<string, string> = {}) => { await srv!.kill('SIGTERM'); srv = await bootChild(PORT, DIR, env); };
const st = (id: string, token: string) => getJson(srv!.base, `/api/tables/${id}/state?token=${token}`);
const welcomeOf = async (id: string, token: string) => { const c = await connect(srv!.base, id, token); const w = await c.next((m: any) => m.type === 'welcome'); return { c, w }; };

try {
  srv = await bootChild(PORT, DIR);
  const h = await getJson(srv.base, '/health');
  results.health = h.body;

  // ---------- A. command log + .bak + real restart ----------
  const t = await newTable(srv.base, { seed: 'persist-seed', timerSeconds: 0 });
  const w = await connect(srv.base, t.id, t.world);
  const wWelcome = await w.next((m: any) => m.type === 'welcome');
  w.send({ type: 'command', commandId: 'fin-1', expectedSeq: wWelcome.seq, command: { type: 'FinishOpeningPlacement' } });
  await w.next((m: any) => m.type === 'events');
  w.close();
  const rec = readDisk(t.id);
  results.disk = { schemaVersion: rec.schemaVersion, fileBytes: statSync(fileOf(t.id)).size, commands: rec.commands?.length, firstCommand: rec.commands?.[0], hasBak: existsSync(`${fileOf(t.id)}.bak`), fileMode: mode(fileOf(t.id)), dirMode: mode(DIR) };
  results.deadlineAtPersisted = rec.deadlineAt;
  check(rec.schemaVersion === 2, 'schemaVersion not 2');
  check(rec.commands?.[0]?.seq === 1 && rec.commands[0].source === 'player' && rec.commands[0].actor === 'world', 'command log entry shape');
  check(existsSync(`${fileOf(t.id)}.bak`), '.bak missing after a second save');
  const seqBefore = rec.state.log.seq;
  await restart();
  const after = await st(t.id, t.troupe);
  results.restart = { seqBefore, seqAfter: after.body.seq, legacy: after.body.legacy, legal: after.body.legal?.length, statePhase: after.body.state?.phase?.kind };
  check(after.body.seq === seqBefore && !after.body.legacy, 'restart did not restore the game');
  const stale = readDisk(t.id).deadlineAt;
  results.deadlineAtAfterRestartDisk = stale;

  // ---------- B. corrupt main file -> .bak recovery ----------
  await srv.kill('SIGTERM');
  writeFileSync(fileOf(t.id), '{ this is not json');
  srv = await bootChild(PORT, DIR);
  results.backupRecovery = { stderrHasRecovery: /RECOVERED FROM BACKUP/.test(srv.stderr()), mainRestoredValidJson: (() => { try { JSON.parse(readFileSync(fileOf(t.id), 'utf8')); return true; } catch { return false; } })() };
  check(results.backupRecovery.stderrHasRecovery, 'no RECOVERED FROM BACKUP log');
  check(results.backupRecovery.mainRestoredValidJson, 'main file not restored from backup');
  const recovered = await st(t.id, t.troupe);
  results.backupRecovery.seq = recovered.body.seq;

  // ---------- C. timers are re-armed after a real restart ----------
  const tt = await newTable(srv.base, { seed: 'timer-restart-seed', timerSeconds: 1 });
  // world timer fires setup default FinishOpeningPlacement, then Day passes etc.; wait for one timer command
  const timerFired = await waitFor(() => (readDisk(tt.id).commands ?? []).some((c: any) => c.source === 'timer'), 6000);
  check(timerFired, 'timer never fired before restart');
  await sleep(1100); // let a second timer fire so the persisted deadline is measurably stale
  const preRestart = readDisk(tt.id);
  const preDeadline = preRestart.deadlineAt;
  await restart({ FSYNC: 'off' });
  const s1 = await st(tt.id, tt.troupe);
  const deadline = s1.body.deadlineAt;
  results.timerRearm = { persistedDeadlineWas: preDeadline, deadlineAfterRestart: deadline,
    deadlineIsFuture: deadline ? Date.parse(deadline) > Date.now() : false,
    deadlineWithinTimerWindow: deadline ? Date.parse(deadline) - Date.now() <= 1100 : false,
    seqAtRestart: s1.body.seq };
  check(Boolean(deadline) && Date.parse(deadline) > Date.now(), 'timer not re-armed after restart (deadlineAt null/past)');
  const seq0 = s1.body.seq;
  const advanced = await waitFor(() => readDisk(tt.id).state.log.seq > seq0, 4000);
  const s2 = await st(tt.id, tt.troupe);
  results.timerRearm.advancedAfterRestart = advanced;
  results.timerRearm.seqAdvancedFrom = seq0;
  results.timerRearm.seqAdvancedTo = s2.body.seq;
  check(advanced, 'timer did not advance the game after restart');

  // ---------- D. version-1 tables (lobby upgraded / in-progress unlogged / finished legacy) ----------
  const inProgress = await newTable(srv.base, { seed: 'v1-progress' });
  // (started at setup, nothing else played)
  const lobby = await newLobbyTable(srv.base);
  const endedRaw = readDisk(inProgress.id);
  await srv.kill('SIGTERM');
  const strip = (id: string, mutate: (r: any) => void = () => {}) => {
    const r = readDisk(id);
    delete r.schemaVersion; delete r.engine; delete r.setup; delete r.commands; delete r.verified;
    r.events = [];
    mutate(r);
    writeFileSync(fileOf(r.id), JSON.stringify(r));
  };
  const endedId = 'v1-ended-fixture';
  strip(inProgress.id);
  strip(lobby.id);
  const ended = JSON.parse(JSON.stringify(endedRaw));
  delete ended.schemaVersion; delete ended.engine; delete ended.setup; delete ended.commands; delete ended.verified;
  ended.id = endedId; ended.state.meta.status = 'ended'; ended.events = [];
  writeFileSync(fileOf(endedId), JSON.stringify(ended));
  // orphan backup + stale tmp sweep
  writeFileSync(join(DIR, 'junk.json.tmp'), '{}');
  writeFileSync(join(DIR, 'orphan-1.json.bak'), JSON.stringify({ ...ended, id: 'orphan-1' }));
  srv = await bootChild(PORT, DIR);
  const prog = await st(inProgress.id, inProgress.troupe);
  results.v1InProgress = { legacy: prog.body.legacy, phase: prog.body.state?.phase?.kind };
  check(!prog.body.legacy, 'in-progress v1 table became legacy');
  const { c: pws, w: pw } = await welcomeOf(inProgress.id, inProgress.world);
  pws.send({ type: 'command', commandId: 'v1c', expectedSeq: pw.seq, command: { type: 'FinishOpeningPlacement' } });
  const pmsg = await pws.next((m: any) => m.type === 'events' || m.type === 'error');
  pws.close();
  results.v1InProgress.finishAccepted = pmsg.type === 'events' && pmsg.state?.phase?.kind === 'day';
  results.v1InProgress.commandsPersisted = readDisk(inProgress.id).commands;
  check(results.v1InProgress.finishAccepted, 'in-progress v1 table refused a command');
  check(results.v1InProgress.commandsPersisted === undefined, 'v1 in-progress table unexpectedly logged commands');
  // lobby upgraded in memory: join+start it; the file then records schema v2 + log
  const joined = await post(srv.base, `/api/tables/${lobby.id}/join`, { inviteCode: lobby.invite });
  check(joined.status === 200, `v1 lobby join failed: ${joined.status}`);
  const started = await post(srv.base, `/api/tables/${lobby.id}/start`, { token: lobby.troupe, seed: 'v1-lobby-upgrade' });
  check(started.status === 200, `v1 lobby start failed: ${started.status}`);
  const lobbyDisk = readDisk(lobby.id);
  results.v1Lobby = { schemaVersionInMemoryUpgraded: lobbyDisk.schemaVersion, commands: lobbyDisk.commands?.length };
  check(lobbyDisk.schemaVersion === 2, 'v1 lobby was not upgraded to schema 2 on start');
  const endedState = await st(endedId, endedRaw.seats.troupe.token);
  results.v1Ended = { legacy: endedState.body.legacy, reason: endedState.body.legacyReason };
  check(endedState.body.legacy === true, 'finished v1 table is not legacy');
  const orphan = await getJson(srv.base, '/api/tables/orphan-1');
  results.orphanBak = { status: orphan.status, started: orphan.body.started };
  check(orphan.status === 200, 'orphan .bak table was not loaded');
  results.tmpSwept = !existsSync(join(DIR, 'junk.json.tmp'));
  check(results.tmpSwept, '.json.tmp was not swept on load');

  // ---------- E. schemaVersion from the future ----------
  await srv.kill('SIGTERM');
  const future = readDisk(tt.id);
  future.id = 'future-schema-fixture'; future.schemaVersion = 99;
  writeFileSync(fileOf(future.id), JSON.stringify(future));
  srv = await bootChild(PORT, DIR);
  const fut = await getJson(srv.base, `/api/tables/future-schema-fixture`);
  const futState = await st('future-schema-fixture', future.seats.troupe.token);
  results.futureSchema = { publicLegacy: fut.body.legacy, stateLegacy: futState.body.legacy, reason: futState.body.legacyReason };
  check(fut.body.legacy === true && futState.body.legacy === true, 'future schema not marked legacy');

  // ---------- F. read-only data dir -> REST mutations roll back (prior SRV-P2-1) ----------
  const roTable = await newLobbyTable(srv.base, { allowSpectators: true });
  await post(srv.base, `/api/tables/${roTable.id}/join`, { inviteCode: roTable.invite });
  const roStarted = await post(srv.base, `/api/tables/${roTable.id}/start`, { token: roTable.troupe, seed: 'ro-seed' });
  check(roStarted.status === 200, 'rollback fixture game did not start');
  const roSpec = await post(srv.base, `/api/tables/${roTable.id}/spectate`, {});
  const ro2 = await newLobbyTable(srv.base); // unjoined lobby
  const ro3 = await newLobbyTable(srv.base); // joined but unstarted lobby
  await post(srv.base, `/api/tables/${ro3.id}/join`, { inviteCode: ro3.invite });
  await srv.kill('SIGTERM');
  chmodSync(DIR, 0o555);
  srv = await bootChild(PORT, DIR); // boots (reads only)
  const failJoin = await post(srv.base, `/api/tables/${ro2.id}/join`, { inviteCode: ro2.invite });
  const failStart = await post(srv.base, `/api/tables/${ro3.id}/start`, { token: ro3.troupe });
  const failReclaim = await post(srv.base, `/api/tables/${roTable.id}/reclaim`, { seat: 'troupe', reclaimCode: roTable.reclaimCode });
  const failSpectate = await post(srv.base, `/api/tables/${roTable.id}/spectate`, {});
  const view = await getJson(srv.base, `/api/tables/${roTable.id}/state?token=${roTable.troupe}`);
  chmodSync(DIR, 0o755);
  results.readOnlyRollback = {
    join: failJoin.status, start: failStart.status, reclaim: failReclaim.status, spectate: failSpectate.status,
    worldSeatStillFree: (await getJson(srv.base, `/api/tables/${ro2.id}`)).body.seats.world === null,
    gameStillUnstarted: view.body.state?.phase?.kind === 'setup',
    troupeTokenStillValid: view.status,
    spectateTokenStillOutstanding: roSpec.status,
  };
  check(failJoin.status === 500 && failStart.status === 500 && failReclaim.status === 500 && failSpectate.status === 500, `save failures on REST mutations should be HTTP 500 (got ${failJoin.status}/${failStart.status}/${failReclaim.status}/${failSpectate.status})`);
  check(results.readOnlyRollback.worldSeatStillFree, 'join left the World seat consumed after a failed save');
  check(results.readOnlyRollback.troupeTokenStillValid === 200, 'failed reclaim invalidated the old token');
  // after restoring the dir, retries must work (nothing was half-applied)
  const retryJoin = await post(srv.base, `/api/tables/${ro2.id}/join`, { inviteCode: ro2.invite });
  const retryStart = await post(srv.base, `/api/tables/${ro3.id}/start`, { token: ro3.troupe, seed: 'ro2-seed' });
  results.readOnlyRollback.retriesAfterRestore = { join: retryJoin.status, start: retryStart.status };
  check(retryJoin.status === 200 && retryStart.status === 200, 'mutations could not be retried after a failed save');
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
  results.serverStderrTail = srv?.stderr().split('\n').slice(-15).join('\n');
} finally {
  await srv?.kill('SIGTERM');
  report('server-persist: restart, .bak, timers, versioning, file hygiene', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 40)) console.log('  - ' + f); }
  if (results.FAILURE || failures.length) { console.log('\nFAILED'); process.exit(1); }
  dropDir(DIR);
  console.log('\nOK: persistence/restart/versioning behave as specified');
}
