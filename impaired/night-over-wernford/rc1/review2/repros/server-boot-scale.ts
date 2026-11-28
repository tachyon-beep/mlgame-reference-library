/**
 * Boot-time / verification-cost measurement at HEAD 11d0d61 (hosting scale).
 *
 * The loader eagerly reads and JSON-parses every `*.json` in DATA_DIR on the listen callback
 * (blocking the event loop), and `verifyRecord` replays every schemaVersion-2 game whose cached
 * `verified` key does not match. The cache key is `specVersion|dataHash|gitSha` and the documented
 * Docker build stamps GIT_SHA=<commit>, so *every server-only deploy* changes the key, invalidates
 * the cache for every table and synchronously replays them all before /health can answer (the
 * Docker healthcheck has --start-period=20s).
 *
 * This repro loads a copy of the repo's real 972-table data dir plus 60 generated schemaVersion-2
 * games twice: with a matching cache (no replays) and with a stale cache (full replays).
 * Run:
 *   npx tsx review2/repros/server-boot-scale.ts match
 *   npx tsx review2/repros/server-boot-scale.ts replay
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { randomUUID } from 'node:crypto';
import { makeContext, replay, replayHash, SPEC_VERSION, type GameState, type Seat } from '@rc1/engine';
import { CardDatabase } from '@rc1/data';
import { walk } from '@rc1/testkit';
import { DATA_HASH, replaysRunForTests, startServer } from '../../apps/server/src/index.ts';
import { report } from './server-util.ts';

const MODE = process.argv[2] === 'replay' ? 'replay' : 'match';
const DIR = process.env.SCALE_DIR ?? '/tmp/now-boot-scale';
const V1 = join(DIR, 'v1');
const V2 = join(DIR, 'v2');
const REPO_DATA = join(import.meta.dirname, '../../apps/server/data');
const db = CardDatabase.load();
const ctx = makeContext(db);
const gitSha = (() => { try { return execFileSync('git', ['rev-parse', 'HEAD'], { cwd: join(import.meta.dirname, '../..') }).toString().trim(); } catch { return ''; } })();
const N_V2 = 60;

function copyDirFiles(src: string, dest: string): number {
  mkdirSync(dest, { recursive: true });
  let n = 0;
  for (const f of readdirSync(src)) { const s = statSync(join(src, f)); if (s.isFile()) { copyFileSync(join(src, f), join(dest, f)); n += 1; } }
  return n;
}

function generate(): void {
  rmSync(DIR, { recursive: true, force: true });
  mkdirSync(V1, { recursive: true }); mkdirSync(V2, { recursive: true });
  const t0 = performance.now();
  const v1Count = copyDirFiles(REPO_DATA, V1);
  const w = walk({ seed: 'boot-scale-seed', botSeed: 3, maxCommands: 200 });
  const record: any = {
    id: randomUUID(), inviteCode: 'ABCDEF', createdAt: new Date().toISOString(),
    seats: { troupe: { name: 'T', token: 'a'.repeat(36), reclaimCode: 'AAAAAAAA' }, world: { name: 'W', token: 'b'.repeat(36), reclaimCode: 'BBBBBBBB' } },
    state: w.final, schemaVersion: 2,
    engine: { specVersion: SPEC_VERSION, dataHash: DATA_HASH, gitSha },
    setup: { gameId: w.final.meta.gameId, seed: 'boot-scale-seed', players: { troupe: 'T', world: 'W' } },
    commands: w.steps.map((s, i) => ({ seq: i + 1, actor: s.actor, command: s.command, source: 'player', at: new Date(Date.UTC(2026, 10, 3, 0, 0, i)).toISOString() })),
    allowSpectators: false, spectatorTokens: [], timerSeconds: 0, deadlineAt: null,
  };
  record.verified = { key: `${SPEC_VERSION}|${DATA_HASH}|${gitSha}`, stateHash: replayHash(JSON.parse(JSON.stringify(record.state)) as GameState), commands: record.commands.length };
  const rebuilt = replay(db, record.setup, record.commands.map((c: any) => ({ command: c.command, actor: c.actor as Seat })));
  const rebuildOk = replayHash(JSON.parse(JSON.stringify(rebuilt.state))) === replayHash(JSON.parse(JSON.stringify(record.state)));
  const text = JSON.stringify(record);
  let firstFile = '';
  for (let i = 0; i < N_V2; i++) {
    const id = randomUUID();
    const file = join(V2, `${id}.json`);
    if (!firstFile) firstFile = file;
    writeFileSync(file, text.split(record.id).join(id));
  }
  writeFileSync(join(DIR, 'fixture.json'), JSON.stringify({ v1: v1Count, v2: N_V2, commands: record.commands.length, ended: w.final.meta.status, rebuildOk, fileBytes: statSync(firstFile).size }));
}

if (!existsSync(join(DIR, 'fixture.json'))) generate();
const fixture = JSON.parse(readFileSync(join(DIR, 'fixture.json'), 'utf8'));

// data dir the server loads: real v1 tables + generated v2 games (stale cache in replay mode)
const bootDir = join(DIR, `boot-${MODE}`);
rmSync(bootDir, { recursive: true, force: true });
mkdirSync(bootDir, { recursive: true });
const files = copyDirFiles(V1, bootDir) + copyDirFiles(V2, bootDir);
if (MODE === 'replay') {
  for (const f of readdirSync(bootDir)) {
    if (!f.endsWith('.json')) continue;
    const p = join(bootDir, f); const rec = JSON.parse(readFileSync(p, 'utf8'));
    if (rec.schemaVersion === 2) { rec.verified = { ...(rec.verified ?? {}), key: 'RC0.9|previous-data|previous-sha' }; writeFileSync(p, JSON.stringify(rec)); }
  }
}

const before = replaysRunForTests();
const rssBefore = process.memoryUsage().rss;
const t0 = performance.now();
const started = await startServer({ port: 0, dataDir: bootDir, fsync: false, rateLimit: false });
const bootMs = performance.now() - t0;
const replays = replaysRunForTests() - before;
const rssAfter = process.memoryUsage().rss;
const health = await (await fetch(`http://127.0.0.1:${started.port}/health`)).json();
await started.close();
const perReplay = replays ? bootMs / replays : 0;
report(`server-boot-scale [${MODE}]`, {
  dataDirFiles: files,
  realV1Tables: fixture.v1,
  generatedV2Tables: fixture.v2,
  commandLogPerGame: fixture.commands,
  fixtureGameEnded: fixture.ended,
  fixtureRebuildOk: fixture.rebuildOk,
  fixtureFileBytes: fixture.fileBytes,
  bootMs: Math.round(bootMs),
  replaysDuringLoad: replays,
  msPerReplay: replays ? +perReplay.toFixed(1) : 0,
  tablesInMemory: health.tables,
  rssBeforeMb: Math.round(rssBefore / 1e6),
  rssAfterMb: Math.round(rssAfter / 1e6),
  ...(replays ? { projection5000Tables: `≈${Math.round((perReplay * 5000) / 1000)} s of synchronous replay before /health answers`, afterServerOnlyDeploy: 'every build changes GIT_SHA → cache key changes → this cost on every deploy' } : { note: 'cache-valid boot is still eager: every file read+parsed before /health answers' }),
});
rmSync(bootDir, { recursive: true, force: true });
