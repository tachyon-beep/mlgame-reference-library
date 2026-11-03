import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { createHash, randomBytes, randomUUID, timingSafeEqual } from 'node:crypto';
import { chmodSync, closeSync, copyFileSync, fchmodSync, existsSync, fsyncSync, linkSync, mkdirSync, openSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { gzipSync } from 'node:zlib';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { Duplex } from 'node:stream';
import { WebSocketServer, type WebSocket } from 'ws';
import { CardDatabase, validateData, type DataValidationResult } from '@rc1/data';
import {
  createGame, legalFor, makeContext, project, reduce, replay, replayHash, SPEC_VERSION,
  type Command, type CommandError, type CreateGameOptions, type EngineContext, type GameEvent, type GameState, type ReplayStep, type Seat,
} from '@rc1/engine';

const here = dirname(fileURLToPath(import.meta.url));
const webRoot = resolve(here, '../../../apps/web/public');
let webDist = resolve(here, '../../web/dist');
let dataRoot = resolve(here, '../data');

/** Table file format. Records without `schemaVersion` are version 1 (no command log). DEC-STACK-11. */
export const SCHEMA_VERSION = 2;

export interface SeatRecord { name: string; token: string; reclaimCode: string }
/** One accepted command, in application order (B1). `seq` is the 1-based position in the log. */
export interface CommandRecord { seq: number; actor: Seat | null; command: Command; source: 'player' | 'timer'; at: string }
/**
 * Which server build wrote/started the game (informational; the replay check is authoritative).
 * `buildHash` is a content hash of the engine, data and server sources (see `computeBuildHash`); `gitSha` is
 * informational only — it is empty in images built without `--build-arg GIT_SHA` and blind to uncommitted edits.
 */
export interface EngineStamp { specVersion: string; dataHash: string; buildHash?: string; gitSha?: string }
export interface TableRecord {
  id: string;
  inviteCode: string;
  createdAt: string;
  seats: { troupe: SeatRecord | null; world: SeatRecord | null };
  state: GameState | null;
  /** Absent ⇒ version 1. */
  schemaVersion?: number;
  engine?: EngineStamp;
  /** createGame options, so the game can be rebuilt from scratch with `replay(setup, commands)`. */
  setup?: CreateGameOptions;
  /** Every accepted command since createGame (player and timer); version ≥ 2 only. */
  commands?: CommandRecord[];
  /** Load-time verdict (not persisted): the record cannot be verified/rebuilt; view-only, commands rejected. */
  legacy?: boolean;
  legacyReason?: string;
  /**
   * Cached replay verdict, written on every save of a verifiable table: the engine stamp key it was checked
   * against, the stored state's replayHash, the log length and a sha256 of the whole log (NEW-9, R5). Load skips
   * the replay only when all four still match; a verdict without `logHash` (written before R5) is not trusted.
   */
  verified?: { key: string; stateHash: string; commands: number; logHash?: string };
  /** Runtime only (NEW-3, R5): a finished version-2 game whose replay check is deferred to its first access. */
  verifyPending?: boolean;
  seed?: string;
  allowSpectators?: boolean;
  spectatorTokens?: string[];
  timerSeconds?: number;
  deadlineAt?: string | null;
  /** Legacy (pre-seat-keyed) dedupe list; no longer consulted. */
  commandIds?: string[];
  /** Applied commands keyed by seat + commandId, with a fingerprint of the command body. */
  commandLog?: CommandLogEntry[];
}
export interface CommandLogEntry { seat: Seat; commandId: string; hash: string }

/** Thrown away on save: load-time verdicts are recomputed on every load. */
const RUNTIME_ONLY_KEYS = ['legacy', 'legacyReason', 'verifyPending'] as const;

const tables = new Map<string, TableRecord>();
const timers = new Map<string, NodeJS.Timeout>();
const sockets = new Map<string, Map<Seat, Set<WebSocket>>>();
/** Seat token each player socket authenticated with (A3: rotated tokens lose their sockets). */
const socketTokens = new WeakMap<WebSocket, string>();
/** B3 heartbeat: false once pinged, true again on pong. */
const alive = new WeakMap<WebSocket, boolean>();

function readRecord(path: string): TableRecord {
  const record = JSON.parse(readFileSync(path, 'utf8')) as TableRecord;
  if (!record || typeof record !== 'object' || !record.id) throw new Error('record has no id');
  return record;
}

/**
 * Load `<id>.json`; if it is unreadable fall back to `<id>.json.bak` (the previous good write) and restore
 * the main file from it, so the next save does not rotate the corrupt copy into the backup slot (B3).
 */
function loadTableFile(file: string): TableRecord | null {
  const main = join(dataRoot, file);
  const bak = `${main}.bak`;
  if (!existsSync(main)) console.error(`PERSISTENCE ERROR: ${main} is missing; loading its backup ${bak}`);
  else try { return readRecord(main); } catch (err) {
    if (!existsSync(bak)) {
      console.error(`PERSISTENCE ERROR: could not load table file ${main}; it was skipped:`, err);
      return null;
    }
    console.error(`PERSISTENCE ERROR: could not load table file ${main}; trying backup ${bak}:`, err);
  }
  try {
    const record = readRecord(bak);
    console.error(`PERSISTENCE ERROR: table ${record.id} RECOVERED FROM BACKUP ${bak}; its most recent change may be lost`);
    try { copyFileSync(bak, main); fsyncFile(main); fsyncDir(dataRoot); } catch (err) { console.error(`PERSISTENCE ERROR: could not restore ${main} from its backup:`, err); }
    return record;
  } catch (err) {
    console.error(`PERSISTENCE ERROR: backup ${bak} is also unreadable; table file ${main} was skipped:`, err);
    return null;
  }
}

/**
 * NEW-3 (R5): a finished version-2 game cannot accept commands, so its replay check is deferred to its first access
 * (`tableFor`): boot cost is proportional to the games in progress, not to every game ever played. Everything else
 * (games in progress, lobbies, version-1 and future-schema files) is verified at load, before any timer is armed.
 */
function deferVerification(record: TableRecord): boolean {
  return record.schemaVersion === SCHEMA_VERSION && record.state?.meta?.status === 'ended';
}

/** Run a deferred replay check (NEW-3) before the record is used. */
function ensureVerified(record: TableRecord): TableRecord {
  if (record.verifyPending) {
    try {
      verifyRecord(record);
    } catch (err) {
      // Never serve an unverified finished game: a verification that throws makes the table view-only legacy.
      markLegacy(record, `deferred verification failed: ${(err as Error).message}`);
    }
    delete record.verifyPending;
  }
  return record;
}

export function loadPersistedTables(): number {
  let loaded = 0;
  let deferred = 0;
  const replaysBefore = replaysRun;
  try {
    mkdirSync(dataRoot, { recursive: true, mode: 0o700 });
    // NEW-6 (R5): table files hold seat tokens and reclaim codes: drop group/other access to the directory (best
    // effort; the owner bits are left alone, so an operator's read-only directory stays read-only).
    stripGroupOther(dataRoot);
    const files = readdirSync(dataRoot);
    const names = new Set(files);
    for (const file of files) {
      // A temp file is a save that never reached its rename; the main file (or .bak) is authoritative.
      if (file.endsWith('.json.tmp')) { try { rmSync(join(dataRoot, file), { force: true }); } catch { /* ignore */ } continue; }
      // An orphaned backup (crash between writes, or the main file deleted) is loaded as the table.
      const orphan = file.endsWith('.json.bak') && !names.has(file.slice(0, -'.bak'.length));
      if (!file.endsWith('.json') && !orphan) continue;
      const mainName = orphan ? file.slice(0, -'.bak'.length) : file;
      try {
        const record = orphan ? loadTableFile(mainName) : loadTableFile(file);
        if (!record) continue;
        for (const seat of ['troupe', 'world'] as Seat[]) if (record.seats?.[seat] && !record.seats[seat]!.reclaimCode) record.seats[seat]!.reclaimCode = newToken().slice(0, 8).toUpperCase();
        delete (record as { events?: unknown }).events; // pre-B1 files carried an (empty) duplicate of state.log.events
        record.deadlineAt = null;
        delete record.verifyPending;
        if (deferVerification(record)) { record.verifyPending = true; deferred += 1; } else verifyRecord(record);
        tables.set(record.id, record);
        loaded += 1;
        // NEW-6 (R5): tighten files written by older builds (0644) to owner-only.
        for (const f of [mainName, `${mainName}.bak`]) if (existsSync(join(dataRoot, f))) stripGroupOther(join(dataRoot, f));
      } catch (err) {
        console.error(`PERSISTENCE ERROR: could not load table file ${join(dataRoot, file)}; it was skipped:`, err);
      }
    }
    if (loaded) console.log(`loaded ${loaded} persisted table(s): ${replaysRun - replaysBefore} replayed, ${deferred} finished game(s) verified on first access`);
  } catch (err) { console.error(`PERSISTENCE ERROR: could not read data directory ${dataRoot}:`, err); }
  // Timers are not persisted; re-arm them for every live table (A4c).
  for (const table of tables.values()) scheduleTimer(table);
  return loaded;
}

function stripGroupOther(path: string): void {
  try { const mode = statSync(path).mode & 0o777; if (mode & 0o077) chmodSync(path, mode & 0o700); } catch { /* not ours / unsupported */ }
}

function markLegacy(record: TableRecord, reason: string): void {
  record.legacy = true;
  record.legacyReason = reason;
  console.warn(`table ${record.id} loaded as LEGACY (view-only): ${reason}`);
}

/**
 * B1 / DEC-STACK-11: decide whether a loaded table may keep accepting commands.
 * - version ≥ 2 with a game: rebuild from `setup` + `commands` via the engine's `replay` and compare `replayHash`
 *   with the stored state; any mismatch or replay failure ⇒ legacy (view-only).
 * - version 1 lobby (no game yet): upgraded in memory to version 2 (nothing to replay).
 * - version 1 in progress: keeps working unverified while its `specVersion` matches this engine; finished or
 *   spec-mismatched version-1 games ⇒ legacy.
 * - a schema newer than this server ⇒ legacy.
 */
export function verifyRecord(record: TableRecord): void {
  delete record.legacy;
  delete record.legacyReason;
  const version = record.schemaVersion ?? 1;
  if (version > SCHEMA_VERSION) return markLegacy(record, `table schema ${version} is newer than this server (${SCHEMA_VERSION})`);
  if (!record.state) {
    if (version < SCHEMA_VERSION) { record.schemaVersion = SCHEMA_VERSION; record.engine = engineStamp(); record.commands = []; }
    return;
  }
  if (version < 2) {
    if (record.state.meta?.specVersion !== SPEC_VERSION) return markLegacy(record, `version-1 table from spec ${String(record.state.meta?.specVersion)} (this engine: ${SPEC_VERSION}) has no command log`);
    if (record.state.meta.status === 'ended') return markLegacy(record, 'version-1 table (no command log); finished game is view-only');
    console.warn(`table ${record.id} is a version-1 game in progress: it keeps working but has no command log and cannot be verified`);
    return;
  }
  if (!record.setup || !Array.isArray(record.commands)) return markLegacy(record, 'version-2 table without setup/command log');
  const stamp = engineStamp();
  const v = record.verified;
  const key = stampKey();
  if (v && key !== undefined && v.key === key && v.commands === record.commands.length && v.logHash === commandLogHash(record.commands) && v.stateHash === replayHash(record.state)) return;
  if (record.engine && record.engine.dataHash !== stamp.dataHash) console.warn(`table ${record.id} was started with different card data (${record.engine.dataHash.slice(0, 12)} vs ${stamp.dataHash.slice(0, 12)}); verifying by replay`);
  try {
    const steps = record.commands.map((c) => (c.actor ? { command: c.command, actor: c.actor } as ReplayStep : c.command));
    replaysRun += 1;
    const rebuilt = replay(db, record.setup, steps);
    // Hash the JSON round-trip of the rebuilt state: the stored state went through JSON (undefined fields dropped).
    const rebuiltHash = replayHash(JSON.parse(JSON.stringify(rebuilt.state)) as GameState);
    if (rebuiltHash !== replayHash(record.state)) return markLegacy(record, `replayed command log does not reproduce the stored state (${record.commands.length} commands)`);
  } catch (err) {
    return markLegacy(record, `command log does not replay on this engine: ${err instanceof Error ? err.message : String(err)}`);
  }
}

/** Drop all in-memory tables, timers and socket bookkeeping (tests use this to force a real reload from disk). */
export function resetServerMemory(): void {
  for (const id of [...timers.keys()]) clearTimer(id);
  for (const bySeat of sockets.values()) for (const set of bySeat.values()) for (const ws of set) ws.terminate();
  tables.clear();
  sockets.clear();
  rateBuckets.clear();
}

function removeSocket(gameId: string, key: Seat, ws: WebSocket): void {
  const bySeat = sockets.get(gameId);
  const set = bySeat?.get(key);
  if (!bySeat || !set) return;
  set.delete(ws);
  if (!set.size) bySeat.delete(key);
  if (!bySeat.size) sockets.delete(gameId);
}
const OBSERVER = 'observer' as unknown as Seat;

function getSockets(gameId: string): Map<Seat, Set<WebSocket>> {
  let m = sockets.get(gameId);
  if (!m) { m = new Map(); sockets.set(gameId, m); }
  return m;
}

function fsyncFile(path: string): void {
  if (!durableWrites) return;
  const fd = openSync(path, 'r+');
  try { fsyncSync(fd); } finally { closeSync(fd); }
}

/** fsync on save (default). `FSYNC=off` / `fsync: false` trades crash durability for speed (dev/test only). */
let durableWrites = true;
function fsyncDir(dir: string): void {
  if (!durableWrites) return;
  // Persist the rename itself. Directories cannot be opened for fsync on every platform (e.g. Windows): best effort.
  let fd: number | undefined;
  try { fd = openSync(dir, 'r'); fsyncSync(fd); } catch { /* unsupported */ } finally { if (fd !== undefined) closeSync(fd); }
}

/**
 * B3: compact JSON → `<id>.json.tmp`, fsync, keep the previous file as `<id>.json.bak` (hard link, copy fallback),
 * atomic rename over `<id>.json`, fsync the directory. The loader falls back to `.bak` if the main file is corrupt.
 */
function save(table: TableRecord): boolean {
  // Never stamp a fresh verdict on a record whose deferred check has not run (NEW-3).
  ensureVerified(table);
  try {
    mkdirSync(dataRoot, { recursive: true, mode: 0o700 });
    const file = join(dataRoot, `${table.id}.json`);
    const tmp = `${file}.tmp`;
    const bak = `${file}.bak`;
    const persisted: Record<string, unknown> = { ...table };
    for (const key of RUNTIME_ONLY_KEYS) delete persisted[key];
    // B1: the server built this state from this log itself, so record the verdict and skip the replay next load.
    delete persisted.verified;
    const key = stampKey();
    if (key !== undefined && !table.legacy && table.state && (table.schemaVersion ?? 1) >= 2 && table.setup && Array.isArray(table.commands)) {
      // Hash the JSON round-trip: that is what the loader will hash (undefined fields are dropped).
      persisted.verified = { key, stateHash: replayHash(JSON.parse(JSON.stringify(table.state)) as GameState), commands: table.commands.length, logHash: commandLogHash(table.commands) };
    }
    // NEW-6 (R5): owner-only (0600); fchmod too in case a stale temp file already existed with wider bits.
    const fd = openSync(tmp, 'w', 0o600);
    try { try { fchmodSync(fd, 0o600); } catch { /* unsupported */ } writeSync(fd, JSON.stringify(persisted)); if (durableWrites) fsyncSync(fd); } finally { closeSync(fd); }
    if (existsSync(file)) {
      rmSync(bak, { force: true });
      try { linkSync(file, bak); } catch { copyFileSync(file, bak); fsyncFile(bak); }
    }
    renameSync(tmp, file);
    fsyncDir(dataRoot);
    return true;
  } catch (err) { console.error('persistence failed', err); return false; }
}

/** NEW-2 (R5): largest accepted command, as compact JSON (UTF-8 bytes). The largest command seen in 40 bot games is ~450 B. */
export const MAX_COMMAND_BYTES = 4096;

/**
 * Every field name the engine's command shapes declare (`packages/engine/src/validate.ts`: COMMANDS, the nested
 * DayAction/NightAction/AftermathChoice kinds). A normalisation hint only — never an acceptance whitelist.
 */
const COMMAND_FIELDS = new Set([
  'type', 'action', 'choice', 'kind', 'choices',
  'a', 'b', 'assignments', 'assistantCapability', 'assistantId', 'boost', 'boostTargetId', 'capability', 'cardId', 'cardIds',
  'carried', 'clauseAnswerCapability', 'creatureId', 'definitionId', 'destinationSituationId', 'discardHoldingId',
  'externalCapability', 'externalId', 'face', 'faceDown', 'grogPair', 'holdingId', 'itemId', 'leaderCapability', 'leaderId',
  'mode', 'option', 'party', 'payment', 'permanentId', 'personId', 'pieceId', 'placements', 'planId', 'pointIds', 'powerId',
  'profileId', 'queueCardId', 'route', 'seed', 'situationId', 'situationIds', 'sourceId', 'sourceKind', 'stage', 'targetId',
]);
function stripUnknownFields(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(stripUnknownFields);
  if (!value || typeof value !== 'object') return value;
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(value)) {
    if (!COMMAND_FIELDS.has(k)) continue;
    // `choices` is free-form card input (its keys are card-specific): kept verbatim.
    out[k] = k === 'choices' ? v : stripUnknownFields(v);
  }
  return out;
}

/**
 * NEW-2 (R5): the form of an accepted command that goes into the persisted log. Keys the engine's shapes do not
 * declare are dropped — but only if a dry-run of the stripped command from the same prior state yields a state
 * with the identical `replayHash`, so the normalisation can never change what a replay rebuilds. Otherwise the
 * command is kept as sent (already bounded by MAX_COMMAND_BYTES).
 */
export function canonicalCommand(prior: GameState, command: Command, actor: Seat, accepted: GameState): Command {
  const stripped = stripUnknownFields(command) as Command;
  if (stableStringify(stripped) === stableStringify(command)) return command;
  const trial = reduce(ctx, prior, stripped, actor);
  if (trial.ok && replayHash(trial.state) === replayHash(accepted)) return stripped;
  console.warn(`command ${command.type} kept verbatim: its stripped form does not reproduce the accepted state`);
  return command;
}

/** B1: append an accepted command to a version-≥2 table's log (version-1 games in progress are not logged). */
function appendCommand(table: TableRecord, actor: Seat | null, command: Command, source: CommandRecord['source']): CommandRecord[] | undefined {
  if ((table.schemaVersion ?? 1) < 2) return table.commands;
  const list = table.commands ?? [];
  return [...list, { seq: list.length + 1, actor, command, source, at: new Date().toISOString() }];
}

function json(res: ServerResponse, status: number, body: unknown): void {
  const text = JSON.stringify(body);
  // SRV-P3-4: API JSON carries seat/spectator tokens and live state, so it is never cached; no CORS
  // headers are sent because the client is same-origin (served by this process or via the Vite proxy).
  res.writeHead(status, { 'content-type': 'application/json; charset=utf-8', 'content-length': Buffer.byteLength(text), 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' });
  res.end(text);
}

class HttpError extends Error {
  statusCode: number;
  constructor(statusCode: number, message: string) { super(message); this.statusCode = statusCode; }
}
const MAX_BODY = 1_000_000;
async function body(req: IncomingMessage): Promise<any> {
  const declared = Number(req.headers['content-length'] ?? 0);
  if (Number.isFinite(declared) && declared > MAX_BODY) throw new HttpError(413, 'request body too large');
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const chunk of req) {
    size += (chunk as Buffer).length;
    if (size > MAX_BODY) throw new HttpError(413, 'request body too large');
    chunks.push(chunk as Buffer);
  }
  if (!chunks.length) return {};
  let parsed: unknown;
  try { parsed = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch { throw new HttpError(400, 'invalid JSON body'); }
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new HttpError(400, 'JSON body must be an object');
  return parsed;
}

// ---- A6: simple in-memory per-IP token bucket for lobby mutations.
export interface RateLimitOptions { capacity: number; refillPerSecond: number }
let rateLimit: RateLimitOptions | null = { capacity: 30, refillPerSecond: 1 };
/** B3: `/start` honours a caller-supplied `seed` only when enabled (ALLOW_TEST_SEED=1 / `allowTestSeed`). */
let allowTestSeed = false;
const rateBuckets = new Map<string, { tokens: number; at: number }>();
let lastRateSweep = Date.now();
/** Concurrently connected observer sockets per table. */
const MAX_SPECTATORS_PER_TABLE = 20;
/** Issued spectator tokens retained per table; the oldest unconnected token is evicted beyond this. */
const MAX_SPECTATOR_TOKENS = 50;
/** DEC-GAME-08: with TRUST_PROXY=1 the server sits behind exactly one trusted reverse proxy. */
let trustProxy = false;
/**
 * Rate-limit key. Behind a trusted proxy, the X-Forwarded-For hop nearest this server (the rightmost entry, which
 * the proxy itself appended) is used; entries to its left were supplied by the client and are ignored (spoofable).
 */
export function clientIp(req: IncomingMessage, trusted = trustProxy): string {
  if (trusted) {
    const raw = req.headers['x-forwarded-for'];
    const header = Array.isArray(raw) ? raw.join(',') : raw;
    const hops = (header ?? '').split(',').map((h) => h.trim()).filter(Boolean);
    const nearest = hops[hops.length - 1];
    if (nearest && nearest.length <= 64) return nearest;
  }
  return req.socket.remoteAddress ?? 'unknown';
}
function rateLimited(req: IncomingMessage, action: string): boolean {
  if (!rateLimit) return false;
  const key = `${clientIp(req)}|${action}`;
  const now = Date.now();
  const bucket = rateBuckets.get(key) ?? { tokens: rateLimit.capacity, at: now };
  bucket.tokens = Math.min(rateLimit.capacity, bucket.tokens + ((now - bucket.at) / 1000) * rateLimit.refillPerSecond);
  bucket.at = now;
  if (bucket.tokens < 1) { rateBuckets.set(key, bucket); return true; }
  bucket.tokens -= 1;
  rateBuckets.set(key, bucket);
  // TTL sweep, at most once a minute: a bucket idle long enough to refill fully is indistinguishable from a new one.
  if (now - lastRateSweep > 60_000) {
    lastRateSweep = now;
    const ttl = (rateLimit.capacity / rateLimit.refillPerSecond) * 1000;
    for (const [k, b] of rateBuckets) if (now - b.at >= ttl) rateBuckets.delete(k);
  }
  return false;
}
function tooMany(res: ServerResponse): true { json(res, 429, { error: 'too many requests; slow down' }); return true; }

function stableStringify(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stableStringify).join(',')}]`;
  if (value && typeof value === 'object') return `{${Object.keys(value as object).sort().map((k) => `${JSON.stringify(k)}:${stableStringify((value as any)[k])}`).join(',')}}`;
  return JSON.stringify(value) ?? 'null';
}
function commandHash(command: unknown): string { return createHash('sha256').update(stableStringify(command)).digest('hex'); }
/** NEW-9 (R5): sha256 of the full command log (every field), so an edited log never reuses a cached verdict. */
function commandLogHash(commands: CommandRecord[]): string { return createHash('sha256').update(stableStringify(commands)).digest('hex'); }
function safeEqual(a: string, b: string): boolean {
  const ab = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  return ab.length === bb.length && timingSafeEqual(ab, bb);
}

function tableFor(id: string): TableRecord | undefined { const t = tables.get(id); return t && ensureVerified(t); }
/** Test/inspection hook: the in-memory record for a table (do not mutate); runs a deferred verification like any access. */
export function tableRecordForTests(id: string): TableRecord | undefined { return tableFor(id); }
/** Test hook: the record without triggering a deferred verification. */
export function rawTableRecordForTests(id: string): TableRecord | undefined { return tables.get(id); }

function seatOf(table: TableRecord, token: string | null | undefined): Seat | null {
  if (!token) return null;
  if (table.seats.troupe?.token === token) return 'troupe';
  if (table.seats.world?.token === token) return 'world';
  return null;
}

function spectatorOf(table: TableRecord, token: string | null | undefined): boolean {
  return Boolean(token && (table.spectatorTokens ?? []).includes(token));
}
function viewerOf(table: TableRecord, token: string | null | undefined): Seat | 'observer' | null {
  const seat = seatOf(table, token);
  if (seat) return seat;
  return spectatorOf(table, token) ? 'observer' : null;
}
function publicTable(table: TableRecord): unknown {
  return { gameId: table.id, createdAt: table.createdAt, seats: { troupe: table.seats.troupe?.name ?? null, world: table.seats.world?.name ?? null }, started: table.state !== null, phase: table.state?.phase.kind ?? 'lobby', allowSpectators: Boolean(table.allowSpectators), ...(table.legacy ? { legacy: true } : {}) };
}

/** Present only on legacy (view-only) tables: `{ legacy: true, legacyReason }`. */
function legacyFields(table: TableRecord): { legacy?: true; legacyReason?: string } {
  return table.legacy ? { legacy: true, legacyReason: table.legacyReason ?? 'unverifiable table record' } : {};
}

function newToken(): string { return randomBytes(18).toString('hex'); }
function newInvite(): string { return randomBytes(3).toString('hex').toUpperCase(); }

const db: CardDatabase = CardDatabase.load();
const ctx: EngineContext = makeContext(db);
/** sha256 of the canonical card + Situation data this engine plays with (B1 version stamp). */
export const DATA_HASH = createHash('sha256').update(stableStringify({ cards: db.cards, situations: db.situations })).digest('hex');
/** NEW-5 (R5): the static `/api/data` body, serialised and compressed once. */
const DATA_PAYLOAD = (() => {
  const raw = Buffer.from(JSON.stringify({ cards: db.cards, situations: db.situations }));
  return { raw, gzip: gzipSync(raw, { level: 9 }), etag: `"${createHash('sha256').update(raw).digest('base64url').slice(0, 32)}"` };
})();
function etagMatches(header: string | undefined, etag: string): boolean {
  if (!header) return false;
  return header.split(',').map((t) => t.trim().replace(/^W\//, '')).some((t) => t === '*' || t === etag);
}
function acceptsGzip(header: string | undefined): boolean {
  if (!header) return false;
  return header.split(',').some((part) => {
    const [coding, ...params] = part.trim().toLowerCase().split(';').map((x) => x.trim());
    if (coding !== 'gzip' && coding !== '*') return false;
    const q = params.find((p) => p.startsWith('q='));
    return !q || Number(q.slice(2)) > 0;
  });
}
let stampCache: EngineStamp | undefined;
/**
 * Cache key for `verified`: any change of spec, card data or engine/data/server source re-verifies every table
 * once. `undefined` when no build hash could be computed: the cache is then disabled (every load replays).
 * gitSha is deliberately not part of the key (DEC-STACK-11).
 */
function stampKey(): string | undefined { const st = engineStamp(); return st.buildHash ? `${st.specVersion}|${st.dataHash}|${st.buildHash}` : undefined; }
let replaysRun = 0;
/** Test hook: number of load-time replays performed so far in this process. */
export function replaysRunForTests(): number { return replaysRun; }

const repoRoot = resolve(here, '../../..');
/**
 * Sources whose bytes can change a game's outcome or how a table file is read (relative to the repo root):
 * the engine, the data loader + bundled card/Situation JSON and schema, and the server itself. All are shipped
 * in the image (Dockerfile), so the hash is computable without `.git`.
 */
export const BUILD_HASH_DIRS = ['packages/engine/src', 'packages/data/src', 'packages/data/data', 'packages/data/schema', 'apps/server/src'] as const;
/** Optional files folded in when present (dependency versions). */
const BUILD_HASH_FILES = ['package-lock.json'] as const;
const BUILD_HASH_EXT = /\.(?:[cm]?[jt]s|json)$/;

/**
 * DEC-STACK-11: sha256 over every source file under `dirs` (sorted relative path + length + bytes), plus the
 * optional lockfile. Returns `undefined` if any directory is missing/unreadable or holds no source file, so a
 * broken install never yields a stable key that could vouch for a stale verdict.
 */
export function computeBuildHash(root: string = repoRoot, dirs: readonly string[] = BUILD_HASH_DIRS): string | undefined {
  try {
    const files: string[] = [];
    const walk = (dir: string) => {
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        if (entry.name === 'node_modules' || entry.name.startsWith('.')) continue;
        const full = join(dir, entry.name);
        if (entry.isDirectory()) walk(full);
        else if (entry.isFile() && BUILD_HASH_EXT.test(entry.name)) files.push(full);
      }
    };
    for (const d of dirs) {
      const before = files.length;
      const abs = resolve(root, d);
      if (!statSync(abs).isDirectory()) return undefined;
      walk(abs);
      if (files.length === before) return undefined;
    }
    for (const f of BUILD_HASH_FILES) if (existsSync(resolve(root, f))) files.push(resolve(root, f));
    const h = createHash('sha256');
    const rel = files.map((f) => ({ f, r: relative(root, f).split(sep).join('/') })).sort((a, b) => (a.r < b.r ? -1 : a.r > b.r ? 1 : 0));
    for (const { f, r } of rel) {
      const bytes = readFileSync(f);
      h.update(`${r}\0${bytes.length}\0`); h.update(bytes); h.update('\0');
    }
    return h.digest('hex');
  } catch {
    return undefined;
  }
}

/** Set by `startServer({ buildHash })` (test hook); `null` simulates an uncomputable hash. */
let buildHashOverride: string | null | undefined;
function engineStamp(): EngineStamp {
  if (stampCache) return stampCache;
  let gitSha = process.env.GIT_SHA?.trim().slice(0, 40) || undefined;
  if (!gitSha) {
    try { gitSha = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: here, stdio: ['ignore', 'pipe', 'ignore'], timeout: 2000 }).toString().trim() || undefined; } catch { /* not a checkout (e.g. container) */ }
  }
  const buildHash = buildHashOverride === undefined ? computeBuildHash() : (buildHashOverride ?? undefined);
  if (!buildHash) console.warn('could not compute the engine/data/server build hash: the replay-verdict cache is disabled (every table is replayed on load)');
  stampCache = { specVersion: SPEC_VERSION, dataHash: DATA_HASH, ...(buildHash ? { buildHash } : {}), ...(gitSha ? { gitSha } : {}) };
  return stampCache;
}

/**
 * NEW-4 (R5): outbound backpressure. A socket whose unsent queue (`bufferedAmount`: bytes queued in `ws` plus the
 * kernel-refused tail) would exceed this is a slow or non-reading consumer: it gets nothing more and is closed with
 * 1013 (the client reconnects and resyncs from a fresh `welcome`). Default 4 MiB ≈ 100+ full-state frames.
 */
let maxBufferedBytes = 4 * 1024 * 1024;
const SLOW_CONSUMER_GRACE_MS = 10_000;
let slowConsumerCloses = 0;
/** Test hook: sockets closed as slow consumers in this process. */
export function slowConsumerClosesForTests(): number { return slowConsumerCloses; }
function sendText(socket: WebSocket, text: string): void {
  if (socket.readyState !== 1) return;
  if (socket.bufferedAmount + Buffer.byteLength(text) > maxBufferedBytes) {
    slowConsumerCloses += 1;
    console.warn(`closing slow websocket consumer (${socket.bufferedAmount} bytes unsent)`);
    socket.close(1013, 'slow consumer');
    // The close frame queues behind the unsent data; a peer that still does not read is cut off.
    setTimeout(() => { if (socket.readyState !== 3) socket.terminate(); }, SLOW_CONSUMER_GRACE_MS).unref();
    return;
  }
  socket.send(text);
}
function send(socket: WebSocket, payload: unknown): void {
  if (socket.readyState === 1) sendText(socket, JSON.stringify(payload));
}

/**
 * NEW-11 (R5, partial): per-socket token bucket over every inbound message (commands, pings, junk). Over the
 * limit a message is answered `RATE_LIMITED` and dropped; a socket that keeps sending until its deficit reaches
 * the bucket capacity is closed 1008. Off with RATE_LIMIT=off / `rateLimit: false` unless `wsRateLimit` is given.
 */
let wsRateLimit: RateLimitOptions | null = { capacity: 40, refillPerSecond: 20 };
const wsBuckets = new WeakMap<WebSocket, { tokens: number; at: number }>();
/** true ⇒ process the message; false ⇒ already answered (or the socket closed). */
function wsAdmit(ws: WebSocket): boolean {
  if (!wsRateLimit) return true;
  const now = Date.now();
  const b = wsBuckets.get(ws) ?? { tokens: wsRateLimit.capacity, at: now };
  b.tokens = Math.min(wsRateLimit.capacity, b.tokens + ((now - b.at) / 1000) * wsRateLimit.refillPerSecond);
  b.at = now;
  b.tokens -= 1;
  wsBuckets.set(ws, b);
  if (b.tokens >= 0) return true;
  if (b.tokens <= -wsRateLimit.capacity) { ws.close(1008, 'message rate limit'); return false; }
  send(ws, { type: 'error', code: 'RATE_LIMITED', message: 'Too many messages; slow down.' });
  return false;
}

/**
 * Per-viewer outbound events. Routed through the engine's own `project()` so
 * live events get exactly the same visibility filter and payload sanitiser as
 * the projected log (A2): we project a view of the current state whose log
 * holds only the new events.
 */
export function outboundEvents(state: GameState | null, viewer: Seat | 'observer', events: GameEvent[]): GameEvent[] {
  if (!state || !events.length) return [];
  return project({ ...state, log: { ...state.log, events } }, viewer).log.events as GameEvent[];
}

/** Deterministic uniform sample of `count` items keyed by `key` (sha256-driven Fisher-Yates). */
function seededPick<T>(items: readonly T[], count: number, key: string): T[] {
  const arr = [...items];
  let counter = 0;
  const rand = (n: number): number => {
    const h = createHash('sha256').update(`${key}:${counter++}`).digest();
    return h.readUInt32BE(0) % n;
  };
  for (let i = arr.length - 1; i > 0; i--) { const j = rand(i + 1); [arr[i], arr[j]] = [arr[j]!, arr[i]!]; }
  return arr.slice(0, Math.max(0, count));
}

export function defaultCommandFor(table: TableRecord): { seat: Seat | 'spectator'; command: Command } | null {
  const state = table.state;
  if (!state || state.meta.status === 'ended') return null;
  const phase = state.phase;
  if (phase.kind === 'setup') return { seat: 'world', command: { type: 'FinishOpeningPlacement' } };
  if (phase.kind === 'day' && state.activeSeat) return { seat: state.activeSeat, command: { type: 'Pass' } };
  if (phase.kind === 'dusk') {
    if (phase.stage === 'discard') {
      const need = (['world', 'troupe'] as Seat[]).filter((s) => state.players[s].hand.length > 7 && !(state.pending as any).dusk?.submitted?.[s]);
      if (need.length === 0) return { seat: 'troupe', command: { type: 'DeclineEndeavour' } };
      const seat = need[0]!;
      // DEC-GAME-07: discard uniformly at random (deterministic from the game seed + seq), never "first N".
      return { seat, command: { type: 'SubmitDiscards', cardIds: seededPick(state.players[seat].hand, state.players[seat].hand.length - 7, `${table.seed ?? state.meta.gameId}:timer-discard:${seat}:${state.log.seq}`) } };
    }
    return { seat: 'troupe', command: { type: 'DeclineEndeavour' } };
  }
  if (phase.kind === 'aftermath' && state.aftermath) {
    const am = state.aftermath;
    if (am.step === 1 && !am.decision) return { seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'endStep1' } } };
    const d = am.decision;
    if (!d) return null;
    if (d.kind === 'troupeReward') return { seat: 'troupe', command: { type: 'AftermathChoice', choice: { kind: 'troupeReward' } } };
    // DEC-GAME-07: reward placement, cap selection and sacrifice are strategic
    // choices; the timer never makes them (no default -> no deadline).
    return null;
  }
  if (phase.kind === 'dawn') {
    // DEC-GAME-07: refill choice is seeded-random between the two offered queue cards.
    if (phase.stage === 'refill' && state.queue.length) return { seat: 'world', command: { type: 'ChooseDawnRefill', queueCardId: seededPick(state.queue.slice(0, 2), 1, `${table.seed ?? state.meta.gameId}:timer-refill:${state.log.seq}`)[0]! } };
    if (phase.stage === 'recovery' && state.pending.recovery) {
      const rec = state.pending.recovery;
      if (!rec.placed) return { seat: 'world', command: { type: 'PlaceReservedPermanents', assignments: [] } };
      const waiting = (['troupe', 'world'] as Seat[]).find((s) => rec.plans[s] === null);
      if (waiting) return { seat: waiting, command: { type: 'RecoveryPlanDestinations', assignments: [] } };
    }
    return null;
  }
  if (phase.kind === 'night' && state.night) {
    const attempt = state.pending.attempt;
    // NEW-1 (R5): a Night Reconnoitre/Regroup opens a Troupe Reply window (`pending.nightAction`, no attempt).
    // Its decline is DeclineReply; Withdraw is not the answer to that window (and is refused once no beat is left).
    if (!attempt && state.pending.nightAction) return { seat: 'troupe', command: { type: 'DeclineReply' } };
    if (!attempt) {
      // Withdraw is the "decline Night" default; the engine picks the fatigued person.
      const person = state.players.troupe.creatures.find((c) => state.night!.party.includes(c.id));
      return person ? { seat: 'troupe', command: { type: 'NightAction', action: { kind: 'Withdraw' } } } : null;
    }
    // DEC-GAME-07 / protocol §9.3: only decline windows are auto-submitted.
    // Forced choices (2b), source allocation (5) and concede-or-fail (7) are
    // never chosen for a player.
    if (attempt.step === '1b') return { seat: 'troupe', command: { type: 'FinishStep1bIntel' } };
    if (attempt.step === 2) return { seat: 'world', command: { type: 'DeclineIntervention' } };
    if (attempt.step === 3) return { seat: 'troupe', command: { type: 'DeclineReply' } };
    return null;
  }
  return null;
}

/**
 * DEC-GAME-07 decline windows, tried in order when the phase default is missing or refused: each is a pure
 * "do nothing" answer to an open window and never a strategic or hidden choice.
 */
const DECLINE_FALLBACKS: readonly { seat: Seat; command: Command }[] = [
  { seat: 'troupe', command: { type: 'DeclineReply' } },
  { seat: 'world', command: { type: 'DeclineIntervention' } },
  { seat: 'troupe', command: { type: 'FinishStep1bIntel' } },
];

/**
 * The command the timer will submit, already dry-run through `reduce` (pure): the phase default from
 * `defaultCommandFor` if the engine accepts it, else the first legal DEC-GAME-07 decline. `null` only when no
 * non-inventive answer is legal — then no deadline is armed (NEW-1: a timer game is never left without a
 * deadline while a legal decline exists).
 */
export function timerDefaultFor(table: TableRecord): { seat: Seat | 'spectator'; command: Command } | null {
  const state = table.state;
  if (!state || state.meta.status === 'ended') return null;
  const primary = defaultCommandFor(table);
  const tries = primary ? [primary, ...DECLINE_FALLBACKS] : DECLINE_FALLBACKS;
  for (const next of tries) {
    if (reduce(ctx, state, next.command, next.seat === 'spectator' ? undefined : next.seat).ok) return next;
  }
  return null;
}

function clearTimer(tableId: string): void {
  const existing = timers.get(tableId);
  if (existing) clearTimeout(existing);
  timers.delete(tableId);
  const table = tables.get(tableId);
  if (table) table.deadlineAt = null;
}

function scheduleTimer(table: TableRecord): void {
  clearTimer(table.id);
  if (!table.timerSeconds || !table.state || table.state.meta.status === 'ended' || table.legacy) return;
  // The default is dry-run inside timerDefaultFor (reduce is pure): never arm a deadline the engine would refuse.
  if (!timerDefaultFor(table)) return;
  const deadline = Date.now() + table.timerSeconds * 1000;
  table.deadlineAt = new Date(deadline).toISOString();
  timers.set(table.id, setTimeout(() => {
    const current = tables.get(table.id);
    if (!current || !current.state || current.legacy) return;
    const late = timerDefaultFor(current);
    if (!late) { clearTimer(current.id); broadcast(current, []); return; }
    const result = reduce(ctx, current.state, late.command, late.seat === 'spectator' ? undefined : late.seat);
    if (result.ok) {
      const candidate: TableRecord = { ...current, state: result.state, commands: appendCommand(current, late.seat === 'spectator' ? null : late.seat, late.command, 'timer') };
      if (save(candidate)) {
        Object.assign(current, candidate);
        scheduleTimer(current);
        broadcast(current, result.events);
        return;
      }
      console.error('timer command could not be persisted; state not broadcast');
    } else {
      console.error(`timer default ${late.command.type} was rejected: ${result.error.code} ${result.error.message}; timer disarmed`);
      clearTimer(current.id);
      broadcast(current, []); // carries deadlineAt: null so clients clear the countdown
      return;
    }
    scheduleTimer(current);
  }, table.timerSeconds * 1000));
}

function broadcast(table: TableRecord, events: GameEvent[]): void {
  const map = getSockets(table.id);
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const set = map.get(seat);
    if (!set?.size) continue;
    const payload = JSON.stringify({
      type: 'events', seq: table.state?.log.seq ?? 0, events: outboundEvents(table.state, seat, events), deadlineAt: table.deadlineAt ?? null,
      state: table.state ? project(table.state, seat) : null,
      legal: table.state ? legalFor(db, table.state, seat) : [],
    });
    for (const socket of set) sendText(socket, payload);
  }
  const observers = map.get('observer' as unknown as Seat);
  if (observers?.size) {
    const payload = JSON.stringify({ type: 'events', seq: table.state?.log.seq ?? 0, events: outboundEvents(table.state, 'observer', events), deadlineAt: table.deadlineAt ?? null, state: table.state ? project(table.state, 'observer') : null, legal: [] });
    for (const socket of observers) sendText(socket, payload);
  }
}

function authorize(table: TableRecord, seat: Seat, command: Command): CommandError | null {
  const state = table.state;
  if (!state) return { code: 'WRONG_PHASE', message: 'The game has not started.' };
  if (command.type === 'Ping') return null;
  if (state.phase.kind === 'setup') {
    if (command.type === 'PlaceOpeningSpecialist' && seat !== 'world') return { code: 'NOT_YOUR_TURN', message: 'The World places opening specialists.' };
    if (command.type === 'FinishOpeningPlacement') return seat === 'world' ? null : { code: 'NOT_YOUR_TURN', message: 'Only the World may finish opening placement.' };
  }
  if (state.phase.kind === 'day' && command.type === 'Pass' && seat !== state.activeSeat) return { code: 'NOT_YOUR_TURN', message: 'Only the active player may pass.' };
  return null;
}

async function handleApi(req: IncomingMessage, res: ServerResponse, url: URL): Promise<boolean> {
  if (req.method === 'OPTIONS') { res.writeHead(204, { 'cache-control': 'no-store' }); res.end(); return true; }
  if (url.pathname === '/api/data' && (req.method === 'GET' || req.method === 'HEAD')) {
    // NEW-5 (R5): serialised once at boot; strong ETag (304 on If-None-Match) and gzip when accepted.
    const common = { 'cache-control': 'public, max-age=300', etag: DATA_PAYLOAD.etag, vary: 'accept-encoding', 'x-content-type-options': 'nosniff' };
    if (etagMatches(req.headers['if-none-match'], DATA_PAYLOAD.etag)) { res.writeHead(304, common); res.end(); return true; }
    const gzip = acceptsGzip(req.headers['accept-encoding']);
    const bytes = gzip ? DATA_PAYLOAD.gzip : DATA_PAYLOAD.raw;
    res.writeHead(200, { ...common, 'content-type': 'application/json; charset=utf-8', 'content-length': bytes.length, ...(gzip ? { 'content-encoding': 'gzip' } : {}) });
    res.end(req.method === 'HEAD' ? undefined : bytes);
    return true;
  }
  if (url.pathname === '/health') { json(res, 200, { ok: true, tables: tables.size, specVersion: SPEC_VERSION, schemaVersion: SCHEMA_VERSION }); return true; }
  if (url.pathname === '/api/tables' && req.method === 'POST') {
    if (rateLimited(req, 'create')) return tooMany(res);
    const input = await body(req);
    // NEW-7 (R5): typed body fields; no truthiness coercion (`allowSpectators: "false"` must not enable spectators).
    if (input.name !== undefined && input.name !== null && typeof input.name !== 'string') { json(res, 400, { error: 'name must be a string' }); return true; }
    if (input.allowSpectators !== undefined && input.allowSpectators !== null && typeof input.allowSpectators !== 'boolean') { json(res, 400, { error: 'allowSpectators must be a boolean' }); return true; }
    const rawTimer = input.timerSeconds ?? 0;
    if (typeof rawTimer !== 'number' || !Number.isInteger(rawTimer) || rawTimer < 0 || rawTimer > 300) { json(res, 400, { error: 'timerSeconds must be an integer from 0 to 300' }); return true; }
    const name = (input.name ?? 'Host').slice(0, 40);
    const id = randomUUID();
    const timerSeconds = rawTimer;
    const troupeToken = newToken();
    const troupeReclaim = newToken().slice(0, 8).toUpperCase();
    const table: TableRecord = { id, inviteCode: newInvite(), createdAt: new Date().toISOString(), seats: { troupe: { name, token: troupeToken, reclaimCode: troupeReclaim }, world: null }, state: null, schemaVersion: SCHEMA_VERSION, engine: engineStamp(), commands: [], allowSpectators: input.allowSpectators === true, spectatorTokens: [], timerSeconds, deadlineAt: null };
    if (!save(table)) { json(res, 500, { error: 'could not persist table' }); return true; }
    tables.set(id, table);
    json(res, 201, { gameId: id, inviteCode: table.inviteCode, seat: 'troupe', token: table.seats.troupe!.token, reclaimCode: table.seats.troupe!.reclaimCode });
    return true;
  }
  const join = url.pathname.match(/^\/api\/tables\/([^/]+)\/join$/);
  if (join && req.method === 'POST') {
    if (rateLimited(req, 'join')) return tooMany(res);
    const table = tableFor(join[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    const input = await body(req);
    if (input.name !== undefined && input.name !== null && typeof input.name !== 'string') { json(res, 400, { error: 'name must be a string' }); return true; }
    if (!safeEqual(String(input.inviteCode ?? '').toUpperCase(), table.inviteCode)) { json(res, 403, { error: 'invalid invite code' }); return true; }
    if (table.seats.world) { json(res, 409, { error: 'world seat already taken' }); return true; }
    const worldReclaim = newToken().slice(0, 8).toUpperCase();
    table.seats.world = { name: (input.name ?? 'World').slice(0, 40), token: newToken(), reclaimCode: worldReclaim };
    if (!save(table)) { table.seats.world = null; json(res, 500, { error: 'could not persist seat' }); return true; }
    json(res, 200, { gameId: table.id, seat: 'world', token: table.seats.world.token, reclaimCode: worldReclaim });
    return true;
  }
  const start = url.pathname.match(/^\/api\/tables\/([^/]+)\/start$/);
  if (start && req.method === 'POST') {
    const table = tableFor(start[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    const input = await body(req);
    const seat = seatOf(table, input.token);
    if (!seat) { json(res, 403, { error: 'invalid seat token' }); return true; }
    if (!table.seats.world) { json(res, 409, { error: 'waiting for the second player' }); return true; }
    if (table.state) { json(res, 409, { error: 'game already started' }); return true; }
    if (table.legacy) { json(res, 409, { error: `table is view-only (legacy): ${table.legacyReason ?? ''}` }); return true; }
    // B3 test hook: a caller-chosen seed only when the operator opted in (ALLOW_TEST_SEED=1); never in production.
    if (input.seed !== undefined && !allowTestSeed) { json(res, 400, { error: 'seed is not accepted by this server (test-only: ALLOW_TEST_SEED=1)' }); return true; }
    if (input.seed !== undefined && (typeof input.seed !== 'string' || !input.seed || input.seed.length > 128)) { json(res, 400, { error: 'seed must be a non-empty string of at most 128 characters' }); return true; }
    const seed: string = input.seed ?? randomBytes(16).toString('hex');
    const setup: CreateGameOptions = { gameId: table.id, seed, players: { troupe: table.seats.troupe!.name, world: table.seats.world.name } };
    const created = createGame(ctx, setup);
    const candidate: TableRecord = { ...table, seed, state: created.state, schemaVersion: SCHEMA_VERSION, engine: engineStamp(), setup, commands: [] };
    if (!save(candidate)) { json(res, 500, { error: 'could not persist game start' }); return true; }
    Object.assign(table, candidate);
    scheduleTimer(table);
    broadcast(table, created.events);
    json(res, 200, { gameId: table.id, snapshot: project(created.state, seat), legal: legalFor(db, created.state, seat), deadlineAt: table.deadlineAt });
    return true;
  }
  const stateRoute = url.pathname.match(/^\/api\/tables\/([^/]+)\/state$/);
  if (stateRoute && req.method === 'GET') {
    const table = tableFor(stateRoute[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    const viewer = viewerOf(table, url.searchParams.get('token'));
    if (!viewer) { json(res, 403, { error: 'invalid seat token' }); return true; }
    json(res, 200, { gameId: table.id, seq: table.state?.log.seq ?? 0, deadlineAt: table.deadlineAt ?? null, ...legacyFields(table), state: table.state ? project(table.state, viewer) : null, legal: table.state && viewer !== 'observer' && !table.legacy ? legalFor(db, table.state, viewer) : [] });
    return true;
  }
  const replayRoute = url.pathname.match(/^\/api\/tables\/([^/]+)\/replay$/);
  if (replayRoute && req.method === 'GET') {
    const table = tableFor(replayRoute[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    const viewer = viewerOf(table, url.searchParams.get('token'));
    if (!viewer) { json(res, 403, { error: 'invalid seat token' }); return true; }
    // A2: the replay log is the engine-projected log (filtered + sanitised per viewer).
    const finalState = table.state ? project(table.state, viewer) : null;
    json(res, 200, { gameId: table.id, seq: table.state?.log.seq ?? 0, viewer, ...legacyFields(table), events: finalState?.log.events ?? [], finalState });
    return true;
  }
  const reclaimRoute = url.pathname.match(/^\/api\/tables\/([^/]+)\/reclaim$/);
  if (reclaimRoute && req.method === 'POST') {
    if (rateLimited(req, 'reclaim')) return tooMany(res);
    const table = tableFor(reclaimRoute[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    const input = await body(req);
    const seat = input.seat === 'troupe' || input.seat === 'world' ? input.seat as Seat : null;
    if (!seat) { json(res, 400, { error: 'seat must be troupe or world' }); return true; }
    const record = table.seats[seat];
    if (!record || !safeEqual(record.reclaimCode, String(input.reclaimCode ?? '').toUpperCase())) { json(res, 403, { error: 'invalid reclaim code' }); return true; }
    const previous = record.token;
    const previousCode = record.reclaimCode;
    record.token = newToken();
    // SRV-P1-1: the reclaim code is single-use; a fresh one is issued with the new token.
    record.reclaimCode = newToken().slice(0, 8).toUpperCase();
    if (!save(table)) { record.token = previous; record.reclaimCode = previousCode; json(res, 500, { error: 'could not persist seat recovery' }); return true; }
    // A3: sockets authenticated with the old token lose the seat.
    const seatSockets = getSockets(table.id).get(seat);
    for (const ws of [...(seatSockets ?? [])]) {
      if (socketTokens.get(ws) === record.token) continue;
      seatSockets!.delete(ws);
      send(ws, { type: 'error', code: 'SEAT_RECLAIMED', message: 'This seat was reclaimed with a new token.' });
      ws.close(4001, 'seat reclaimed');
    }
    json(res, 200, { gameId: table.id, seat, token: record.token, reclaimCode: record.reclaimCode });
    return true;
  }
  const spectateRoute = url.pathname.match(/^\/api\/tables\/([^/]+)\/spectate$/);
  if (spectateRoute && req.method === 'POST') {
    if (rateLimited(req, 'spectate')) return tooMany(res);
    const table = tableFor(spectateRoute[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    // NEW-8 (R5): the body is read (and size-capped: 413 over 1 MB) like every other POST, though it carries nothing.
    await body(req);
    if (!table.allowSpectators) { json(res, 403, { error: 'spectators are disabled for this table' }); return true; }
    if (!table.state) { json(res, 409, { error: 'game has not started' }); return true; }
    const connected = getSockets(table.id).get(OBSERVER) ?? new Set<WebSocket>();
    if (connected.size >= MAX_SPECTATORS_PER_TABLE) { json(res, 409, { error: 'spectator limit reached for this table' }); return true; }
    const previousTokens = table.spectatorTokens ?? [];
    const live = new Set([...connected].map((ws) => socketTokens.get(ws)));
    const kept = [...previousTokens];
    while (kept.length >= MAX_SPECTATOR_TOKENS) {
      const idx = kept.findIndex((t) => !live.has(t));
      if (idx < 0) break;
      kept.splice(idx, 1);
    }
    const token = newToken();
    table.spectatorTokens = [...kept, token];
    if (!save(table)) { table.spectatorTokens = previousTokens; json(res, 500, { error: 'could not persist spectator' }); return true; }
    json(res, 200, { gameId: table.id, viewer: 'observer', token, state: project(table.state, 'observer') });
    return true;
  }
  const get = url.pathname.match(/^\/api\/tables\/([^/]+)$/);
  if (get && req.method === 'GET') {
    const table = tableFor(get[1]!);
    if (!table) { json(res, 404, { error: 'unknown table' }); return true; }
    json(res, 200, publicTable(table));
    return true;
  }
  return false;
}

const MIME: Record<string, string> = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon' };

const BASE_SECURITY_HEADERS = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'no-referrer',
  'x-frame-options': 'DENY',
} as const;

/**
 * B3: CSP for served HTML. The built client is external module scripts + one stylesheet from /assets; inline
 * scripts (the /dev page) are allowed by sha256 hash, computed from the file actually served. Styles allow
 * 'unsafe-inline' (inline style attributes in the dev page; low risk). WebSocket is same-origin ('self').
 */
export function contentSecurityPolicy(html: string): string {
  const hashes = [...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)]
    .map((m) => `'sha256-${createHash('sha256').update(m[1] ?? '').digest('base64')}'`);
  return [
    "default-src 'self'",
    `script-src 'self'${hashes.length ? ` ${[...new Set(hashes)].join(' ')}` : ''}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self' data:",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join('; ');
}

function sendHtml(req: IncomingMessage, res: ServerResponse, html: Buffer): void {
  res.writeHead(200, {
    'content-type': MIME['.html']!, 'content-length': html.length, 'cache-control': 'no-cache',
    'content-security-policy': contentSecurityPolicy(html.toString('utf8')), ...BASE_SECURITY_HEADERS,
  });
  res.end(req.method === 'HEAD' ? undefined : html);
}

function serveStatic(req: IncomingMessage, res: ServerResponse, url: URL): boolean {
  if (req.method !== 'GET' && req.method !== 'HEAD') return false;
  // Development table (single-file, no build required).
  if (url.pathname === '/dev') {
    const file = join(webRoot, 'index.html');
    if (!existsSync(file)) { res.writeHead(404); res.end('dev UI missing'); return true; }
    sendHtml(req, res, readFileSync(file));
    return true;
  }
  // Production React client (apps/web/dist); falls back to the plain dev page if not built.
  if (url.pathname === '/' || url.pathname.startsWith('/assets/') || url.pathname === '/index.html') {
    const built = resolve(webDist, url.pathname === '/' ? 'index.html' : url.pathname.replace(/^\//, ''));
    if (built.startsWith(webDist + sep) && existsSync(built)) {
      const data = readFileSync(built);
      const ext = built.slice(built.lastIndexOf('.'));
      if (ext === '.html') { sendHtml(req, res, data); return true; }
      // Vite content-hashes every /assets file name, so they never change in place.
      const cache = url.pathname.startsWith('/assets/') ? 'public, max-age=31536000, immutable' : 'no-cache';
      res.writeHead(200, { 'content-type': MIME[ext] ?? 'application/octet-stream', 'content-length': data.length, 'cache-control': cache, ...BASE_SECURITY_HEADERS });
      res.end(req.method === 'HEAD' ? undefined : data);
      return true;
    }
    if (url.pathname === '/') {
      const fallback = join(webRoot, 'index.html');
      if (!existsSync(fallback)) { res.writeHead(404); res.end('client not built'); return true; }
      sendHtml(req, res, readFileSync(fallback));
      return true;
    }
    res.writeHead(404, { 'cache-control': 'no-store', ...BASE_SECURITY_HEADERS }); res.end('not found'); return true;
  }
  return false;
}

export interface StartOptions {
  port?: number; host?: string; dataDir?: string;
  /** Per-IP limit on create/join/spectate/reclaim; `false` disables. Env RATE_LIMIT=off also disables. */
  rateLimit?: RateLimitOptions | false;
  /** DAT-P1-2 test hook: replaces the startup data validation gate. */
  validateData?: () => DataValidationResult;
  /** Use the trusted proxy's X-Forwarded-For hop for rate limiting (DEC-GAME-08). Default: env TRUST_PROXY=1. */
  trustProxy?: boolean;
  /** Accept `seed` on `/start` (test-only). Default: env ALLOW_TEST_SEED=1. */
  allowTestSeed?: boolean;
  /** WebSocket heartbeat interval (ms); a socket that misses one pong is terminated. Default 25 000. */
  heartbeatMs?: number;
  /** fsync table files and the data directory on every save. Default true; env FSYNC=off disables (dev/test only). */
  fsync?: boolean;
  /** Test hook: directory of the built client (default apps/web/dist). */
  webDistDir?: string;
  /**
   * Test hook: replaces the computed engine/data/server build hash used in the replay-verdict cache key
   * (DEC-STACK-11); `null` simulates an uncomputable hash (cache disabled). Omit to compute it from the sources.
   */
  buildHash?: string | null;
  /**
   * Per-socket inbound message bucket (NEW-11); `false` disables. Default `{capacity: 40, refillPerSecond: 20}`,
   * disabled whenever the lobby rate limit is (`rateLimit: false` / RATE_LIMIT=off) unless given explicitly.
   */
  wsRateLimit?: RateLimitOptions | false;
  /** Outbound backpressure cap per socket in bytes (NEW-4); default 4 MiB. */
  maxBufferedBytes?: number;
}

let dataValidated = false;
/** Fail-fast data gate: the bundled card/situation data must pass validation before the server listens. */
function checkData(validator?: () => DataValidationResult): void {
  if (!validator && dataValidated) return;
  const result = (validator ?? validateData)();
  if (!result.ok) throw new Error(`data validation failed; refusing to start:\n  ${result.errors.join('\n  ')}`);
  if (!validator) dataValidated = true;
}

/** Strict port parse for the entrypoint: an integer 0..65535, else undefined. */
export function parsePort(raw: string | undefined, fallback = 3000): number | undefined {
  if (raw === undefined || raw.trim() === '') return fallback;
  if (!/^\d+$/.test(raw.trim())) return undefined;
  const n = Number(raw);
  return n <= 65535 ? n : undefined;
}

export async function startServer(options: StartOptions = {}): Promise<{ server: ReturnType<typeof createServer>; port: number; close: () => Promise<void> }> {
  const listenPort = options.port ?? 3000;
  if (!Number.isInteger(listenPort) || listenPort < 0 || listenPort > 65535) throw new Error(`invalid port: ${String(options.port)}`);
  checkData(options.validateData);
  // Module state (data dir, rate limit, persisted tables, re-armed timers) changes only once the
  // listen succeeds, so a rejected start (bad data, EADDRINUSE) leaves a running server untouched.
  // The 'listening' callback runs before any connection on this server is handled.
  const nextDataRoot = options.dataDir ? resolve(options.dataDir) : dataRoot;
  const nextRateLimit = options.rateLimit !== undefined ? (options.rateLimit || null)
    : process.env.RATE_LIMIT === 'off' ? null : rateLimit;
  const nextTrustProxy = options.trustProxy ?? process.env.TRUST_PROXY === '1';
  const nextAllowTestSeed = options.allowTestSeed ?? process.env.ALLOW_TEST_SEED === '1';
  const heartbeatMs = options.heartbeatMs ?? 25_000;
  const nextDurable = options.fsync ?? process.env.FSYNC !== 'off';
  const nextWebDist = options.webDistDir ? resolve(options.webDistDir) : webDist;
  const nextWsRateLimit = options.wsRateLimit !== undefined ? (options.wsRateLimit || null)
    : nextRateLimit === null ? null : { capacity: 40, refillPerSecond: 20 };
  const nextMaxBuffered = options.maxBufferedBytes ?? 4 * 1024 * 1024;
  const server = createServer(async (req, res) => {
    try {
      // SRV-P0-1: fixed base (never the client's Host header), parsed inside the try.
      let url: URL;
      try { url = new URL(req.url ?? '/', 'http://localhost'); } catch { throw new HttpError(400, 'malformed request target'); }
      if (serveStatic(req, res, url)) return;
      if (await handleApi(req, res, url)) return;
      json(res, 404, { error: 'not found' });
    } catch (err) {
      if (!(err instanceof HttpError)) console.error(err);
      if (!res.headersSent) json(res, err instanceof HttpError ? err.statusCode : 500, { error: err instanceof HttpError ? err.message : 'internal error' });
    }
  });
  // NEW-11 (R5): bound slow/idle HTTP clients (Node's defaults are 300 s / 60 s). WebSocket upgrades leave the
  // HTTP machinery once handled, so these do not affect game sockets.
  server.requestTimeout = 30_000;
  server.headersTimeout = 10_000;
  // B3: every frame carries the full projected state (~35 KB mid-game); permessage-deflate with context takeover
  // shrinks it ~7×. Frames under 1 KB (pong, small errors) are sent uncompressed.
  const wss = new WebSocketServer({ noServer: true, maxPayload: 1_000_000, perMessageDeflate: { threshold: 1024, concurrencyLimit: 10, zlibDeflateOptions: { level: 6 } } });
  // A1: a socket/server error (e.g. oversized frame, 1009) must never crash the process.
  wss.on('error', (err) => console.error('websocket server error', err));
  server.on('upgrade', (req, socket, head) => {
    // SRV-P0-1: nothing in the upgrade path may throw out of this listener (it would kill the process).
    try { handleUpgradeRequest(req, socket, head); } catch (err) {
      console.warn('websocket upgrade rejected:', err instanceof Error ? err.message : err);
      socket.destroy();
    }
  });
  function handleUpgradeRequest(req: IncomingMessage, socket: Duplex, head: Buffer): void {
    socket.on('error', () => socket.destroy());
    const url = new URL(req.url ?? '/', 'http://localhost');
    const match = url.pathname.match(/^\/api\/tables\/([^/]+)\/socket$/);
    if (!match) { socket.destroy(); return; }
    const table = tableFor(match[1]!);
    if (!table) { socket.destroy(); return; }
    const viewer = viewerOf(table, url.searchParams.get('token'));
    if (!viewer) { socket.destroy(); return; }
    wss.handleUpgrade(req, socket, head, (ws) => {
      alive.set(ws, true);
      ws.on('pong', () => alive.set(ws, true));
      ws.on('error', (err) => {
        console.warn(`websocket error on table ${table.id}: ${err.message}`);
        ws.terminate();
      });
      socketTokens.set(ws, url.searchParams.get('token')!);
      if (viewer === 'observer') {
        if ((getSockets(table.id).get(OBSERVER)?.size ?? 0) >= MAX_SPECTATORS_PER_TABLE) {
          send(ws, { type: 'error', code: 'SPECTATOR_LIMIT', message: 'spectator limit reached for this table' });
          ws.close(1013, 'spectator limit');
          return;
        }
        getSockets(table.id).set(OBSERVER, new Set([...(getSockets(table.id).get(OBSERVER) ?? []), ws]));
        send(ws, { type: 'welcome', gameId: table.id, seat: 'observer', seq: table.state?.log.seq ?? 0, deadlineAt: table.deadlineAt ?? null, ...legacyFields(table), state: table.state ? project(table.state, 'observer') : null, legal: [] });
        ws.on('message', (raw) => {
          if (!wsAdmit(ws)) return;
          // NEW-8 (R5): Ping is a transport keepalive for every viewer (protocol §1); anything else is refused.
          let msg: any;
          try { msg = JSON.parse(raw.toString()); } catch { msg = null; }
          if (msg && typeof msg === 'object' && msg.type === 'command' && msg.command?.type === 'Ping') return send(ws, { type: 'pong' });
          send(ws, { type: 'error', code: 'ILLEGAL_COMMAND', message: 'observers cannot issue commands' });
        });
        ws.on('close', () => removeSocket(table.id, OBSERVER, ws));
        return;
      }
      const seat: Seat = viewer;
      const token = url.searchParams.get('token')!;
      getSockets(table.id).set(seat, new Set([...(getSockets(table.id).get(seat) ?? []), ws]));
      send(ws, {
        type: 'welcome', gameId: table.id, seat, seq: table.state?.log.seq ?? 0, deadlineAt: table.deadlineAt ?? null, ...legacyFields(table),
        state: table.state ? project(table.state, seat) : null,
        legal: table.state && !table.legacy ? legalFor(db, table.state, seat) : [],
      });
      ws.on('message', (raw) => {
        if (!wsAdmit(ws)) return;
        try {
          let msg: any;
          try { msg = JSON.parse(raw.toString()); } catch { return send(ws, { type: 'error', code: 'BAD_REQUEST', message: 'invalid json' }); }
          if (!msg || typeof msg !== 'object' || Array.isArray(msg) || msg.type !== 'command' || !msg.command || typeof msg.command !== 'object' || typeof msg.command.type !== 'string') {
            return send(ws, { type: 'error', code: 'BAD_REQUEST', message: 'expected {type:"command", command:{type}}' });
          }
          // NEW-2 (R5): bound what a seat can append to the immutable command log.
          if (Buffer.byteLength(JSON.stringify(msg.command)) > MAX_COMMAND_BYTES) {
            return send(ws, { type: 'error', commandId: typeof msg.commandId === 'string' ? msg.commandId : undefined, code: 'BAD_REQUEST', message: `command too large (max ${MAX_COMMAND_BYTES} bytes)` });
          }
          // Ping is a transport keepalive: never persisted, never consumes a seq.
          if (msg.command.type === 'Ping') return send(ws, { type: 'pong' });
          const current = tableFor(table.id);
          // A3: a socket whose token has been rotated by reclaim is no longer authorised.
          if (!current || seatOf(current, token) !== seat) {
            send(ws, { type: 'error', code: 'SEAT_RECLAIMED', message: 'This seat token is no longer valid.' });
            ws.close(4001, 'seat token invalid');
            return;
          }
          if (!current.state) { return send(ws, { type: 'error', code: 'WRONG_PHASE', message: 'game not started' }); }
          if (current.legacy) {
            return send(ws, { type: 'error', commandId: typeof msg.commandId === 'string' ? msg.commandId : undefined, code: 'LEGACY_TABLE', message: `This table is view-only: it was recorded by an incompatible server version (${current.legacyReason ?? 'unverifiable record'}).` });
          }
          if (msg.commandId !== undefined && (typeof msg.commandId !== 'string' || msg.commandId.length > 128)) {
            return send(ws, { type: 'error', code: 'BAD_REQUEST', message: 'commandId must be a string of at most 128 characters' });
          }
          // Idempotency is checked before seq: a client retrying the same
          // command after the first copy applied must not get STALE_STATE.
          // Keyed by seat + commandId (A5); reuse with a different body is rejected.
          const hash = msg.commandId ? commandHash(msg.command) : '';
          const prior = msg.commandId ? (current.commandLog ?? []).find((c) => c.seat === seat && c.commandId === msg.commandId) : undefined;
          if (prior && prior.hash !== hash) {
            return send(ws, { type: 'error', commandId: msg.commandId, code: 'BAD_REQUEST', message: 'commandId was already used for a different command' });
          }
          if (prior) {
            return send(ws, {
              type: 'events', commandId: msg.commandId, seq: current.state.log.seq, events: [],
              deadlineAt: current.deadlineAt ?? null, state: project(current.state, seat),
              legal: legalFor(db, current.state, seat),
            });
          }
          if (msg.expectedSeq !== undefined && msg.expectedSeq !== current.state.log.seq) {
            return send(ws, { type: 'error', commandId: msg.commandId, code: 'STALE_STATE', message: 'State advanced; resync required.', expectedSeq: current.state.log.seq, state: project(current.state, seat), legal: legalFor(db, current.state, seat) });
          }
          const auth = authorize(current, seat, msg.command as Command);
          if (auth) { return send(ws, { type: 'error', commandId: msg.commandId, ...auth }); }
          const result = reduce(ctx, current.state, msg.command as Command, seat);
          if (!result.ok) { return send(ws, { type: 'error', commandId: msg.commandId, ...result.error }); }
          const nextCommandLog = msg.commandId ? [...(current.commandLog ?? []), { seat, commandId: msg.commandId, hash }].slice(-400) : current.commandLog;
          const candidate: TableRecord = {
            ...current,
            state: result.state,
            commands: appendCommand(current, seat, canonicalCommand(current.state, msg.command as Command, seat, result.state), 'player'),
            commandLog: nextCommandLog,
          };
          if (!save(candidate)) {
            return send(ws, { type: 'error', commandId: msg.commandId, code: 'INTERNAL_INVARIANT', message: 'Command accepted but could not be persisted; state was not broadcast.' });
          }
          Object.assign(current, candidate);
          // A4a: arm the next timer first so the broadcast carries the fresh deadlineAt.
          scheduleTimer(current);
          broadcast(current, result.events);
        } catch (err) {
          console.error('websocket command failed', err);
          send(ws, { type: 'error', code: 'INTERNAL_INVARIANT', message: 'Command failed safely.' });
        }
      });
      ws.on('close', () => removeSocket(table.id, seat, ws));
    });
  }
  return new Promise((resolveP, rejectP) => {
    // SRV-P3-5: a listen failure (EADDRINUSE, EACCES) rejects instead of crashing the process.
    const onListenError = (err: Error) => { wss.close(); rejectP(err); };
    server.once('error', onListenError);
    const listenHost = options.host ?? '127.0.0.1';
    server.listen(listenPort, listenHost, () => {
      server.off('error', onListenError);
      dataRoot = nextDataRoot;
      rateLimit = nextRateLimit;
      trustProxy = nextTrustProxy;
      allowTestSeed = nextAllowTestSeed;
      durableWrites = nextDurable;
      webDist = nextWebDist;
      wsRateLimit = nextWsRateLimit;
      maxBufferedBytes = nextMaxBuffered;
      if (options.buildHash !== undefined || buildHashOverride !== undefined) { buildHashOverride = options.buildHash; stampCache = undefined; }
      loadPersistedTables();
      // B3: heartbeat. A socket that has not answered the previous ping is terminated; its 'close' handler
      // removes it from the seat/observer sets, so dead observers stop counting toward the spectator cap.
      const heartbeat = setInterval(() => {
        for (const ws of wss.clients) {
          if (alive.get(ws) === false) { ws.terminate(); continue; }
          alive.set(ws, false);
          try { ws.ping(); } catch { ws.terminate(); }
        }
      }, heartbeatMs);
      heartbeat.unref();
      server.on('error', (err) => console.error('http server error', err));
      const address = server.address();
      const port = typeof address === 'object' && address ? address.port : listenPort;
      console.log(`Night Over Wernford RC1.0 server listening on http://${listenHost.includes(':') ? `[${listenHost}]` : listenHost}:${port}`);
      async function close() {
        clearInterval(heartbeat);
        for (const id of [...timers.keys()]) clearTimer(id);
        for (const ws of wss.clients) ws.terminate();
        await new Promise<void>((r) => wss.close(() => r()));
        server.closeAllConnections?.();
        await new Promise<void>((r) => server.close(() => r()));
      }
      resolveP({ server, port, close });
    });
  });
}

const isMain = process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  // SRV-P3-5: a stray exception is logged and the process exits non-zero (state may be inconsistent);
  // a stray rejection is logged and the server keeps serving.
  process.on('uncaughtException', (err) => { console.error('FATAL uncaught exception:', err); process.exit(1); });
  process.on('unhandledRejection', (reason) => { console.error('unhandled promise rejection:', reason); });
  const port = parsePort(process.env.PORT);
  if (port === undefined) { console.error(`invalid PORT ${JSON.stringify(process.env.PORT)}: expected an integer 0-65535`); process.exit(1); }
  // HOST: default 127.0.0.1 (dev); containers set HOST=0.0.0.0 (see DEPLOY.md).
  startServer({ port, host: process.env.HOST || undefined, dataDir: process.env.DATA_DIR || undefined }).then(({ close }) => {
    let closing = false;
    const shutdown = (signal: string) => {
      if (closing) return;
      closing = true;
      console.log(`${signal} received; closing server`);
      const force = setTimeout(() => process.exit(1), 10_000);
      force.unref();
      close().then(() => process.exit(0), (err) => { console.error('shutdown failed', err); process.exit(1); });
    };
    process.on('SIGTERM', () => shutdown('SIGTERM'));
    process.on('SIGINT', () => shutdown('SIGINT'));
  }, (err) => { console.error('server failed to start:', err instanceof Error ? err.message : err); process.exit(1); });
}
