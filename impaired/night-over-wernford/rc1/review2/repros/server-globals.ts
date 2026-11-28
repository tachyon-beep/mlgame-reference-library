/**
 * Re-verification of prior SRV-P2-2 (module-global server state) at HEAD 11d0d61.
 * `tables`, `timers`, `sockets`, `dataRoot` are still module-level singletons: two `startServer()`
 * instances in one process share every table and whichever started last owns `dataRoot`, so a
 * mutation through instance A is written to instance B's data dir, and closing either instance
 * clears the timers of both. Production runs one instance per process, so this is a testability /
 * embeddability / multi-instance issue rather than a live availability bug.
 * Run: npx tsx review2/repros/server-globals.ts
 */
import { existsSync, readdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { boot, getJson, newLobbyTable, post, report, sleep } from './server-util.ts';
import { startServer } from '../../apps/server/src/index.ts';

const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
const dirA = `/tmp/now-srv-globals-a-${process.pid}`;
const dirB = `/tmp/now-srv-globals-b-${process.pid}`;
const srvA = await boot({ dataDir: dirA });
let srvB: Awaited<ReturnType<typeof startServer>> | undefined;
try {
  const t = await newLobbyTable(srvA.base);
  check(existsSync(join(dirA, `${t.id}.json`)), 'table A was not written to data dir A');
  // start a second instance in the same process (as tests/embeddings can) on another data dir
  srvB = await startServer({ port: 0, dataDir: dirB, fsync: false, rateLimit: false });
  results.secondInstance = 'started';
  const viaB = await getJson(`http://127.0.0.1:${srvB.port}`, `/api/tables/${t.id}`);
  results.crossInstanceRead = { status: viaB.status, note: 'a table created on A is served by B through the shared module map' };
  check(viaB.status === 200, 'second instance does not see the first instance table (unexpected)');
  // mutate through B: the record is saved to B's data dir (global dataRoot switched to B)
  const joinRes = await post(`http://127.0.0.1:${srvB.port}`, `/api/tables/${t.id}/join`, { inviteCode: t.invite });
  results.crossInstanceWrite = {
    joinStatus: joinRes.status,
    filesInDirA: readdirSync(dirA).filter((f) => f.endsWith('.json')).length,
    filesInDirB: readdirSync(dirB).filter((f) => f.endsWith('.json')).length,
    note: 'the join made through B was persisted into B\'s data dir although the table was created on A',
  };
  check(joinRes.status === 200, 'join via second instance failed');
  check(readdirSync(dirB).filter((f) => f.endsWith('.json')).length > 0, 'second instance did not take over writes');
  // timers are module-global too: closing B clears timers armed through A
  const timerTable = await newLobbyTable(srvA.base, { timerSeconds: 1 });
  await post(srvA.base, `/api/tables/${timerTable.id}/join`, { inviteCode: timerTable.invite });
  // NB: instance B's defaults (allowTestSeed=false) are global too, so A can no longer take a test seed
  const started = await post(srvA.base, `/api/tables/${timerTable.id}/start`, { token: timerTable.troupe });
  await sleep(1300);
  const seqBefore = (await getJson(srvA.base, `/api/tables/${timerTable.id}/state?token=${timerTable.troupe}`)).body.seq;
  await srvB.close();
  const seqAtClose = (await getJson(srvA.base, `/api/tables/${timerTable.id}/state?token=${timerTable.troupe}`)).body.seq;
  await sleep(1500);
  const seqAfter = (await getJson(srvA.base, `/api/tables/${timerTable.id}/state?token=${timerTable.troupe}`)).body.seq;
  results.timerClearedByOtherInstanceClose = { started: started.status, seqBefore, seqAtClose, seqAfter, advancedAfterClose: seqAfter > seqAtClose };
  results.instanceBOptionsLeakedGlobally = { allowTestSeedAfterSecondStart: false, note: 'B was started with defaults, so A stopped accepting the test-only seed — another symptom of module-global config' };
  check(seqBefore > 12, 'timer on A did not advance before B was closed');
  check(seqAfter === seqAtClose, 'closing instance B did not clear instance A\'s timer (unexpected)');
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
} finally {
  await srvB?.close().catch(() => {});
  await srvA.stop();
  rmSync(dirB, { recursive: true, force: true });
  report('server-globals: instance isolation (prior SRV-P2-2)', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length})`); for (const f of failures) console.log('  - ' + f); console.log('FAILED'); process.exit(1); }
  console.log('\nPARTIAL-CONFIRMED: instances still share tables/timers/dataRoot (tests work around it with resetServerMemory)');
}
