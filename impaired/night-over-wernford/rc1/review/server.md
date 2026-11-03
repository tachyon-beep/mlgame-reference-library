# Server / protocol review — `apps/server`

**Reviewer:** server-reviewer (independent review, read-only)
**Scope:** `apps/server/src/index.ts` (514 lines), `apps/server/test/server.test.ts` (280 lines), vs `systems/protocol.md`, `systems/architecture.md`, `systems/decisions.md`, `systems/domain-model.md`.
**Date:** 2026-11-03
**Method:** full code read + black-box probes against child server processes started with `startServer({ port: 0 | 34xx, dataDir: /tmp/... })`, using `ws`/`fetch`/raw TCP, plus engine-level reduction of the exact command shapes the server builds. No source files were modified; the only repo write is this file. Scratch scripts lived in `/tmp` (sandbox `/tmp` is per-command, so probes were self-contained).

## Baseline

- Lead-verified baseline (given): `npm run typecheck` clean, `npm run validate:data` 20/20, `npm test` 275/275.
- Re-run for this review: `npx vitest run apps/server/test/server.test.ts` → **15/15 passed** (4.92 s).
- Also observed at probe startup: the default data dir `apps/server/data/` (gitignored) contains **937 persisted tables** from previous dev/e2e runs; `loadPersistedTables()` loads all of them into memory on every start (see SRV-P3-6).

## Known-issue cross-check

`systems/AUDIT-FIX-LOG.md` round 1 marks S1 (WS crash guard), S7 (atomic persistence), S8 (size limits/crypto), S9 (dedupe-before-seq) fixed. This review finds those fixes are real but **incomplete**: two distinct crash paths remain (P0-1, P0-2), and S8's residual gaps (no rate limits, tokens in query strings) are still open. Known items still present are labelled `[known, still present]`; everything else is a new finding.

---

# P0 — exploitable crash / data loss / privacy leak

## SRV-P0-1 — Unauthenticated one-request process crash: request URL parsed with attacker-controlled `Host` outside try/catch

- **Location:** `apps/server/src/index.ts:420` (request handler), `apps/server/src/index.ts:432` (WebSocket upgrade handler)
- **Category:** BUG (crash / availability)
- **Confidence:** 1.0 (reproduced both paths)
- **Evidence:**

```ts
// apps/server/src/index.ts:419-423
const server = createServer(async (req, res) => {
  const url = new URL(req.url ?? '/', `http://${req.headers.host ?? 'localhost'}`);   // line 420 — outside try
  try { ... } catch (err) { ... }
```

`Host` is attacker-controlled and is not validated by Node's HTTP parser. `new URL('/api/tables/x', 'http://[')` throws `TypeError [ERR_INVALID_URL]` **before** the `try` block, inside the HTTP server's request callback → uncaught exception → process exit.

Repro (verified, server process exits with `ERR_INVALID_URL` at `index.ts:420`):

```bash
printf 'GET /api/tables/x HTTP/1.1\r\nHost: [\r\nConnection: close\r\n\r\n' | nc 127.0.0.1 3412
# stderr: TypeError: Invalid URL  at new URL (node:internal/url:840:25)
#         at Server.<anonymous> (/home/john/amrunner/apps/server/src/index.ts:420:17)
# process exits; subsequent GET /health → ECONNREFUSED
```

The upgrade handler has the same flaw with **no** enclosing try/catch at all (`new URL` at line 432, `server.on('upgrade', ...)` at 431); malformed `Host: [` there also killed the process (verified: `ERR_INVALID_URL`, `input: '/api/tables/x/socket'`, `base: 'http://['`, exit code 1). Contrast: a malformed `Host` on a normal request is *not* caught because the try starts after the URL parse; a valid URL with a bad path is caught fine.

- **Impact:** Any unauthenticated network client (or an attacker sending a raw request, or a proxy/health-checker with a malformed Host) kills the single server process, terminating **all** games. This is a 1-packet, no-auth availability kill on the only authority/transport process. Existing S1 fix covered only the WS `message` callback.
- **Fix:** Wrap the entire handler body (including URL parsing) in `try/catch`; parse with a fixed base (`new URL(req.url ?? '/', 'http://localhost')`) and only use `Host` for display; validate Host if needed. In the upgrade handler wrap in try/catch and `socket.destroy()` on error. Add regression tests for `Host: [` on both HTTP and WS upgrade.

## SRV-P0-2 — Authenticated seat/spectator process crash: WebSocket `'error'` event has no listener (maxPayload / protocol errors)

- **Location:** `apps/server/src/index.ts:430` (`new WebSocketServer({ noServer: true, maxPayload: 1_000_000 })`), socket setup `439-500`; file has **zero** `ws.on('error')`, `wss.on('error')`, or `server.on('error')` handlers (`grep -n "on('error'" apps/server/src/index.ts` → only unrelated line 431).
- **Category:** BUG (crash / availability)
- **Confidence:** 1.0 (two independent repros)
- **Evidence:** `ws` emits `'error'` on the server-side socket for receiver/protocol failures (`node_modules/ws/lib/websocket.js:1220 receiverOnError` → `websocket.emit('error', err)`). An `'error'` event with no listener throws in `EventEmitter`, and the surrounding scripts have no `uncaughtException` guard, so the process exits:

1. Seat send of a 2 MB frame (maxPayload is 1 MB) → `WS_ERR_UNSUPPORTED_MESSAGE_LENGTH` / status 1009 → server process exits (`health → ECONNREFUSED`).
2. Minimal invalid frame over raw TCP after a valid upgrade: masked text frame with RSV1 set (`0xC1 0x81 ...`) → `WS_ERR_UNEXPECTED_RSV_1` / 1002 → server process exits.

Both repros are 1–2 messages from any connected seat. If the table has `allowSpectators: true`, anyone can `POST /api/tables/:id/spectate` (no approval, no rate limit) and crash the server without a seat. The observer path attaches no message/error listeners either (`441-445`), and the seat path attaches `message`/`close` only (`454`, `499`).

- **Impact:** Any player (or unauthenticated observer where spectators are enabled) can kill the server and all tables with one oversized/invalid WebSocket frame. The `maxPayload` limit added for S8 hardening created this error path without a handler.
- **Fix:** Attach `ws.on('error', (err) => { log; try { ws.terminate(); } catch {} })` to every accepted socket (seat and observer), `wss.on('error', ...)`, and `server.on('error', ...)`. Also add `process.on('uncaughtException'/'unhandledRejection')` last-resort logging (not a substitute). Regression tests: oversize frame, RSV frame, truncated frame, abrupt destroy. Consider per-socket connection limits.

---

# P1 — high severity

## SRV-P1-1 — Seat reclaim rotates the token but does not revoke the old WebSocket session

- **Location:** `apps/server/src/index.ts:342-355` (reclaim endpoint); socket auth is snapshot at upgrade `437-448`; seat is the map key used later (`106-111`, `241-242`, `448`, `499`)
- **Category:** BUG (authorization / session hijack persistence)
- **Confidence:** 1.0 (reproduced)
- **Evidence:** `POST /reclaim` only sets `record.token = newToken()` (line 351). An already-open WS connection remains in `sockets.get(gameId).get('world')` and executes commands as that seat. Probe result:

```
reclaimStatus: 200,
oldTokenHttpStatus: 403,          # old token rejected for REST — good
oldSocketReply: "events",         # old socket's FinishOpeningPlacement ACCEPTED
phaseAfterOldSocketCommand: "day" # game advanced; old session is still authoritative
```

`reclaimCode` is also never rotated (line 351 only rotates `token`), so the same 8-hex code can repeatedly kick the player forever.
- **Impact:** Reclaim is the recovery path for a leaked/shared device or suspected seat theft. After reclaim, the attacker's live socket keeps full command authority — recovery cannot evict them; the legitimate player may lose the game. Combined with the 32-bit reclaim code and no rate limiting (SRV-P2-4), this is a practical griefing/takeover chain.
- **Fix:** On reclaim (and any token rotation), close/terminate all sockets for that seat: `for (const ws of sockets.get(id)?.get(seat) ?? []) ws.close(4401, 'session replaced')`. Additionally store the token used at upgrade on the socket and revalidate `seatOf(table, socketToken)` before every command; rotate `reclaimCode` on successful reclaim and rate-limit/expire it.

## SRV-P1-2 — Timer default for World aftermath rewards is always illegal when a free holding zone exists, and timer command failures are silent and retried forever

- **Location:** `apps/server/src/index.ts:159-160` (default built with `situationId: null`); `apps/server/src/index.ts:220-236` (timer callback: `if (!late) return; ... if (result.ok) {...} scheduleTimer(current)` — no log/backoff on `!ok`)
- **Category:** BUG (feature-breaking soft-lock) + DEVIATION (`systems/protocol.md:125`, §6 timer semantics)
- **Confidence:** 0.95 (engine reduction of the exact default; reachability from data; code path read)
- **Evidence:** The server builds, for an open `worldRewards` decision:

```ts
// index.ts:159-160
if (d.kind === 'worldRewards') return { seat: 'world', command: { type: 'AftermathChoice',
  choice: { kind: 'worldRewards', placements: d.rewards.map((definitionId) => ({ definitionId, situationId: null })) } } };
```

Engine validation (`packages/engine/src/phases.ts:994-1003`, post-Round-8 rule) requires rewards to fill free live zones before the reserve. Reducing the server's exact default against a fresh setup state (5 live Situations, 3 free holding zones, reward `the-bailiffs-flying-office`) returns:

```
{"code":"ILLEGAL_TARGET","message":"Rewards must use free live zones before the reserve."}
```

A legal alternative (place in a free zone) reduces `{ok:true}`. 5 of 30 Situations carry `worldConcludedReward` (so the decision is reachable in normal play whenever a World-concluded Situation with a reward resolves and any live Situation has a free holding slot — the common case). On failure the timer callback does nothing except `scheduleTimer(current)` (line 235): no log, no seat notification, no deadline change except a new one, so it **loops every `timerSeconds` forever**, repeatedly cloning state and failing. The game stalls in Aftermath until a human sends a manual command; clients see a countdown repeatedly re-armed to another expired/advancing deadline but the board never changes.
- **Impact:** With turn timers enabled (a shipped feature, `timerSeconds` 1–300 s), a normal game can hard-stop in Aftermath. This is a rules-legal-state soft-lock that no test covers (`server.test.ts:173-190` only checks that *some* timer game reaches cycle 2; it never exercises `worldRewards`).
- **Fix:** Build a legal default: place each reward into the first free live zone (then reserve only when no zone is free), mirroring `placeHoldingReward` (`packages/engine/src/phases.ts:1145-1160`); or do not schedule a timer for decision types that are genuine choices (World reward placement is a strategic decision — protocol §6 says "never a hidden choice"). Regardless, on `!result.ok` log `{gameId, seat, command, error.code}`, stop retrying the same default in a tight loop (backoff/abort after N failures), and expose the failure (health/log). Add a test that runs `defaultCommandFor(state)` through `reduce` for every decision kind and asserts `ok` or an explicit "no default" result.

---

# P2 — medium

## SRV-P2-1 — Persistence failures leave REST mutations applied in memory (no rollback)

- **Location:** `apps/server/src/index.ts:296-300` (join), `313-316` (start), `350-352` (reclaim), `362-364` (spectate)
- **Category:** BUG (data loss / inconsistent state on storage failure)
- **Confidence:** 0.9 (reproduced with a read-only data dir)
- **Evidence:** All these handlers mutate the shared `TableRecord` **before** `save()`, then return 500 if save fails without reverting. Probe (data dir chmod 0555, then restore):

```
start:   500 {"error":"could not persist game start"}   → GET state: 200, phase "setup" (game is started in memory)
         retry start → 409 {"error":"game already started"}; no timer scheduled, no broadcast
join:    500                                            → retry join → 409 {"error":"world seat already taken"}
```

WS commands do it correctly (candidate copy → save → `Object.assign` only on success, `482-491`); the REST paths do not.
- **Impact:** On disk-full/permission/IO failures, games enter a state the client was told failed: the host cannot restart, the World seat is consumed, the token rotation can be half-applied. A subsequent restart silently rolls the game back (or loses the seat), and the error is only a 500.
- **Fix:** Use the same copy-then-commit pattern as the WS path for join/start/reclaim/spectate (build `next`, `save(next)`, then assign), and add fault-injection tests (inject a failing store/save) asserting no mutation on failure.

## SRV-P2-2 — All server state is module-global; `startServer()` instances share tables, sockets, timers and `dataRoot`

- **Location:** `apps/server/src/index.ts:16` (`let dataRoot`), `34` (`tables`), `35` (`timers`), `54` (`sockets`), `417-418` (second `startServer` overwrites `dataRoot` and merges tables), `507` (any instance's `close()` clears **all** timers)
- **Category:** BUG (state isolation / testability) — latent in single-instance prod, actively wrong in tests and any embedding/multi-instance use
- **Confidence:** 1.0 (reproduced with two `startServer` calls in one process)
- **Evidence:** Two servers A(dataDirA), B(dataDirB): table created via A is served by B (`tableViaA:200, tableViaB:200`); starting a game via B persists **A's table into B's data dir** (`jsonFilesInADir:0, jsonFilesInBDir:1` — the last-started server's `dataRoot` wins globally). Closing server D (unrelated) cleared server C's timer: C's table had advanced (`seqBefore 12 → seqAfterTick 16`) and then **froze** (`seqAfterClosingOtherServer 16`, `seqLater 16`, timerStillRunning false).
- **Impact:** (a) `server.test.ts:145-158` ("reloads persisted tables after a restart") can pass without any real reload because the table never leaves the module-global map — a false-positive test for a core persistence claim; (b) starting the documented second server/instance cross-writes other instances' data dirs; (c) closing one instance silently disables timers of another.
- **Fix:** Encapsulate `dataRoot`, `tables`, `sockets`, `timers` in a `ServerState` object created per `startServer()` and thread it through helpers (or a `Server` class). Tests that need a real restart should run the server in a child process or explicitly reset module state.

## SRV-P2-3 — No bound on `commandId` size/type: a single accepted command can balloon the persisted table (~950 KB each, up to ~190 MB)

- **Location:** `apps/server/src/index.ts:458-459` (shape check does not validate `commandId`), `467` (any truthy value keyed), `481` (`[...(current.commandIds ?? []), msg.commandId].slice(-200)`), `68` (whole record persisted)
- **Category:** BUG (DoS / storage amplification) — new
- **Confidence:** 1.0 (reproduced)
- **Evidence:** In setup, the World sent a legal `FinishOpeningPlacement` with a 950,000-character `commandId` (total WS frame < 1 MB `maxPayload`). Command accepted; table file grew from **15,391 → 969,360 bytes** (`persistedCommandIdLengths: [950000]`). With `slice(-200)`, the theoretical per-table ceiling is ≈200 MB, and every subsequent command rewrites the whole record synchronously.
- **Impact:** A seated player (or, with spectators enabled, an observer can't — but any seat) can inflate memory/disk and make each command O(1 MB+) sync I/O, degrading the shared process for both seats; disk-fill DoS. `commandIds` are never exposed in projections, so this is pure resource abuse.
- **Fix:** Validate `commandId` as a UUID/short token (`typeof === 'string' && /^[A-Za-z0-9_-]{1,128}$/`) before use; reject otherwise with `BAD_REQUEST`. Consider storing only a hash of the id.

## SRV-P2-4 — No rate limiting or lockout on create/join/spectate/reclaim/WS commands; unbounded table & spectator growth `[known, still present]`

- **Location:** `apps/server/src/index.ts:276-289` (create), `290-302` (join), `356-367` (spectate — token array grows unbounded and is persisted per write, line 363), `342-355` (reclaim), whole WS handler
- **Category:** IMPROVEMENT / security (known S8 residual: the fix log explicitly calls S8 "partial" and lists rate limits)
- **Confidence:** 0.95 (read + partial repro)
- **Evidence:** Invite codes are 6 hex chars = 24 bits (`newInvite()` line 126 → `randomBytes(3)`); reclaim codes are 8 hex = 32 bits (`282-283`, `297`) and never expire/rotate; both comparisons are constant-time (good) but there is no per-IP/token attempt limit or lockout, so a leaked game link permits brute-forcing the invite to steal the empty World seat, and a reclaim code allows repeated seat takeover. Table creation is unauthenticated and unlimited — `apps/server/data/` contains **937** accumulated tables (loaded by `/health tables` on probe startup, and the whole set is loaded into memory). `POST /spectate` appends unlimited tokens to `spectatorTokens` (persisted, so the record grows and every later save writes them all).
- **Impact:** disk/memory exhaustion via create/spectate flood; seat theft via online brute force if a game id leaks; no cost to abusive clients.
- **Fix:** In-memory token-bucket rate limits per IP (and per seat token) for lobby endpoints, WS commands and upgrade attempts; invite/reclaim attempt lockout (e.g. 10/min, exponential backoff, invalidate after N); rotate+expire reclaim codes; cap spectator tokens and tables (TTL/eviction, SRV-P3-6); consider longer invite codes (e.g. 8–10 chars) given online guesses.

## SRV-P2-5 — Timer defaults make strategic/hidden decisions; protocol §6 only allows PASS / DECLINE_NIGHT / aftermath default `[known, still present]`

- **Location:** `apps/server/src/index.ts:139-203` (`defaultCommandFor`), e.g. Dusk first-N discards `147-150`, Dawn refill `queue[0]` `174`, Night `Withdraw` ends the whole endeavour `186-188`, Challenge `ConcedeOrFail('fail')` `199`, empty recovery destinations `177-179`, World reward placement `159-160`
- **Category:** DEVIATION (`systems/protocol.md:125`: "on expiry server submits the default legal command (`PASS`, `DECLINE_NIGHT`, or `AFTERMATH_CHOICE` default) — never a hidden choice"; `systems/protocol.md:206`)
- **Confidence:** 0.95 (code read; called out as a client-side note in `AUDIT-2026-11-03.md:137`, still unfixed server-side)
- **Evidence:** Timer defaults include choices the rules give to a player: which cards to discard to hand limit, which of the two refill cards to take, whether to withdraw (ending the Night/endeavour and taking Fatigue), allocation/concede defaults. These are not "PASS/decline"; the Withdraw default in particular ends the attempt rather than declining.
- **Impact:** In a timer-enabled online game a player who steps away can lose the game by auto-discard/auto-withdraw/auto-fail. This is both a protocol deviation and a play-experience/agency bug.
- **Fix:** Restrict timer defaults to the protocol's non-strategic set; where the phase requires a decision, either pause the timer at that decision or use a player-configured default; document in `decisions.md` (DEC-GAME-02) and `protocol.md`.

## SRV-P2-6 — Restart semantics: timers are never rescheduled, and the persisted `deadlineAt` is stale (shows an expired deadline after restart) `[known, still present, new detail]`

- **Location:** `apps/server/src/index.ts:37-53` (`loadPersistedTables` never calls `scheduleTimer`), `205-211` (`clearTimer` clears `deadlineAt` in memory only, not persisted), `62-72` (`save` persists current `deadlineAt`), `213-237`
- **Category:** BUG (restart/clock semantics)
- **Confidence:** 1.0 (two-process restart repro)
- **Evidence:** With `timerSeconds: 1`, before restart: live in-memory deadline `2026-11-03T05:45:34.838Z`, persisted file deadline `2026-11-03T05:45:33.836Z` (one schedule behind: `save` runs before `scheduleTimer`). After a real process restart on the same data dir: `GET /state` returns `deadlineAt: 2026-11-03T05:45:33.836Z` (already in the past), and the seq does not advance over 2 s (`timerRescheduled: false`) — timers are dead until a player acts. `AUDIT-2026-11-03.md:137` noted "Timers aren't rescheduled after a restart"; the stale-deadline persistence detail and expired countdown are new.
- **Impact:** After any deploy/crash/restart, timer-enabled tables silently stop auto-playing and clients show a negative/expired countdown; games wait forever. Reported `deadlineAt` is also wrong even without restart for one broadcast window.
- **Fix:** On load, recompute/reschedule timers (or if the deadline is in the past, either apply the missed default immediately once or clear it with a notice); do not persist `deadlineAt` (derive it on load); save the new deadline after scheduling rather than relying on the next command.

## SRV-P2-7 — No command/request observability (NFR unmet)

- **Location:** `apps/server/src/index.ts` — no logging in the WS command path (`479-493`) or REST handlers; only `console.error` on save failure (71, 232) and WS exception (495); `/health` line 275 reports only `{ok, tables, specVersion}`
- **Category:** DEVIATION (IMPLEMENTATION vs `systems/architecture.md:145`: "Observability: every command logged with game/seat/seq; invariant failures preserve the log") and IMPROVEMENT
- **Confidence:** 1.0 (code read)
- **Evidence:** Grep shows no logger; accepted/rejected commands, persistence failures on REST, timer decisions and auth 403s leave no trace. The only post-hoc signal after an incident is the persisted state (no error/audit trail).
- **Impact:** Live incidents (e.g. SRV-P1-2 timer stall, SRV-P2-1 drift) are undiagnosable in production; no way to see who issued what, when, or which commands were rejected and why.
- **Fix:** Add a structured logger (pino) with fields `{gameId, seat, seq, commandId, commandType, outcome, code, durationMs}` at command intake/accept/reject, persistence failures, timer fires/failures, auth failures, and server lifecycle. Add `GET /health` detail (uptime, timer count, last save error, table count) and optionally a `/metrics` endpoint. Log request lines for lobby endpoints without tokens.

---

# P3 — minor / nit / deviations

## SRV-P3-1 — Protocol deviations (grouped; `systems/protocol.md` is normative)

| # | Deviation | Code | Spec |
|---|---|---|---|
| a | `welcome` lacks `specVersion`, `serverTime`, `pendingDecision`, `deadlineAt`; no version negotiation and `VERSION_MISMATCH` (§7) is never used | `index.ts:442`, `449-453` (keys verified: `gameId, legal, seat, seq, state, type`) | `protocol.md:127` (reject mismatched clients), `:202-203` |
| b | Accepted-command broadcasts carry **no `commandId`**, so a client cannot correlate an ack with its command (the duplicate path does include it) | `index.ts:243-247` vs `467-472` | `protocol.md:15-29` |
| c | Duplicate `commandId` returns **empty events**, not the original outcome | `index.ts:467-472` | `protocol.md:29` "duplicate returns the original outcome" |
| d | Stale-seq reply is `{type:'error', code:'STALE_STATE', expectedSeq: <actual>, state, legal}`; spec says `{type:'rejected', code:'STALE_STATE', actualSeq}` | `index.ts:474-476` | `protocol.md:26` |
| e | `BAD_REQUEST` error code is not in the §7 code list | `index.ts:457-460` | `protocol.md:131-135` |
| f | `expectedSeq`/`commandId` are optional: a command with neither is applied blindly (verified: `{type:'command',command:{type:'Pass'}}` accepted) | `index.ts:467-476` | `protocol.md:10` "clients send the last seq they have applied" |
| g | Missing routes: `GET /tables/:id/resync?seq`, `POST /tables/:id/concede`, `POST /tables/:id/hotseat`; `ACK_STATE` treated as `BAD_REQUEST` | no match in `handleApi` `267-376`; WS shape check `458` | `protocol.md:179`, `:70` |
| h | REST shape drift: create body uses `name` (not `hostName`/config); join response has no `snapshot`; start body uses `token` (not `seatToken`); **either seat may start** (verified World token → 200) though `StartGame` is host-only | `276-287`, `300`, `303-320` | `protocol.md:41-48`, `:55` |
| i | Observer `events` broadcasts omit `deadlineAt` while seat broadcasts include it | `index.ts:250-252` vs `244` | `protocol.md:203` (optional but inconsistent) |
| j | `Ping` is PascalCase (fine per §9) but `pong`/`ACK_STATE` are not part of the frozen message set | `index.ts:462` | `protocol.md:70`, `:177` |

(**Not** a deviation: per-event `seq` **is** present — engine events carry `seq` and replay cells verified `replayFirstEventHasSeq: true`.)

## SRV-P3-2 — Persistence durability & performance

- `index.ts:62-72`: no `fsync` after `writeFileSync`/`renameSync`, so a power loss can lose the last acknowledged command even though it was broadcast; pretty-printing doubles size (the WS command path is also sync-blocking every client on the write). Events are (correctly) not stored twice. With SRV-P2-3 this is ~1 MB synchronous writes per command.
- Fix (also roadmap IMP-4): write to a `TableStore` abstraction; SQLite WAL or append-only event log with periodic snapshot; `fsync`/`fdatasync` before acknowledging; append-only encoding instead of full-state pretty JSON.

## SRV-P3-3 — Invalid JSON bodies are silently treated as `{}`

- `index.ts:95-96`: `try { return JSON.parse(...) } catch { return {}; }`. Verified: `POST /api/tables` with body `not json at all` returns **201** and creates a default-named table; for other endpoints this turns a client bug into `{}` (e.g. `403 invalid token` instead of `400`).
- Fix: throw `new HttpError(400, 'invalid json')` on parse failure; validate bodies against small zod schemas.

## SRV-P3-4 — HTTP/CORS/cache hygiene

- Token-bearing GETs (`/api/tables/:id/state`, `/replay`) return `access-control-allow-origin: *` and **no `Cache-Control: no-store`** (verified headers) — any origin with a leaked URL token can read private state, and intermediaries/browser caches may store it.
- `/api/data` sets no ACAO at all (verified `null`) — inconsistent with everything else; CORS preflight `OPTIONS` returns `204` with `content-length: 2` and a JSON content-type (malformed 204).
- Static client has no `X-Content-Type-Options`/CSP/Referrer-Policy; no gzip/ETag for the ~1 MB `/api/data` payload.
- Fix: drop wildcard CORS (same-origin app + Vite proxy), add `Cache-Control: no-store` to all token endpoints, add security headers to static responses, gzip/ETag `/api/data`.

## SRV-P3-5 — Listen/shutdown robustness

- `index.ts:502-510`: no `server.on('error')`, so `EADDRINUSE` (or EACCES) is an uncaught error event that **exits the process** instead of rejecting the `startServer()` promise (verified: second `startServer` on the same port → `Error: listen EADDRINUSE`, exit 1).
- `index.ts:513-514`: main entry has no `DATA_DIR` env support (the `StartOptions.dataDir` exists but is unreachable from the CLI — the task's "data dir env?" question: **no**), and `Number(process.env.PORT ?? 3000)` produces `NaN`/`0` for a malformed PORT; no SIGTERM/SIGINT handler (timers and sockets are just dropped; the last save is atomic so state is not corrupted).
- Fix: reject the promise on `listen` error; support `DATA_DIR`/`HOST`; validate PORT; add SIGTERM handler that clears timers, closes sockets and the server.

## SRV-P3-6 — No table lifecycle / retention: unbounded memory & disk

- `index.ts:34`, `37-53`, `54-60`: all tables, sockets maps, timers and full projected state live in process memory forever; there is no DELETE endpoint, TTL, archival or eviction, and startup eagerly loads every `*.json` (probe: 937 tables loaded). `sockets`/`observer` empty sets are never removed after last close. `spectatorTokens` grows unbounded.
- Fix: load tables on demand by id; TTL/archive finished games; cap tables and spectator tokens; delete empty socket sets; expose a dev/admin delete. (Roadmap IMP-11.)

## SRV-P3-7 — WebSocket lifecycle: no heartbeat, no backpressure guard, seat typing hack

- `index.ts:131-133`: `send()` checks only `readyState === 1`; no `socket.bufferedAmount` guard — a slow/malicious client that stops reading can accumulate the full projected state (sent to it on every command) in the server's send buffer; no ping/pong heartbeat means half-open sockets linger in `sockets` until TCP timeout.
- Observers are stored under `'observer' as unknown as Seat` (`441`, `444`, `250`) and the map is typed `Map<Seat, Set<WebSocket>>` — a real `'observer'` key should be part of the key type (`Seat | 'observer'`).
- Fix: heartbeat (`ws.isAlive`, ping every 30 s, terminate dead), skip/close consumers with large `bufferedAmount`, and model the observer key in types. (Roadmap IMP-10.)

## SRV-P3-8 — `authorize()` is a partial allowlist that silently depends on engine actor checks

- `index.ts:255-265`: only `Ping`, setup `PlaceOpeningSpecialist`/`FinishOpeningPlacement` and Day `Pass` are checked server-side; everything else is delegated to `reduce(..., seat)`. Today the engine checks actors per command (audit E7 made the server pass explicit seats), so no bypass is known — but a newly added command, or the engine's `actorDefault` fallback (`packages/engine/src/reduce.ts:74-82`) reached by a future refactor, would be an authorization hole with no server-side guard. Unknown command types are rejected by the engine (`ILLEGAL_COMMAND`) and cannot crash.
- Fix: validate `command.type` against a constant allowlist and derive the acting seat from the table record (never from the message); convert unknown types to `BAD_REQUEST`/`ILLEGAL_COMMAND` with a `STEP_MISMATCH`-style detail.

## SRV-P3-9 — Test-suite gaps enable the above regressions

- `server.test.ts:145-158`: the "reload persisted tables after restart" test starts a second `startServer` **in the same process** while the suite server is live. Because `tables` is module-global (SRV-P2-2) it passes even if `loadPersistedTables()`/`save()` were broken; it also leaves the global `dataRoot` pointing at a deleted temp dir (later saves recreate it). Make it a child-process test.
- No tests for: malformed `Host`/HTTP parse crash, oversized/invalid WS frames, `ws` error path, save-failure rollback on REST, reclaim socket revocation, timer-default legality (SRV-P1-2), oversized `commandId`, invalid-JSON body handling, HEAD/OPTIONS/CORS.
- Existing positive coverage is good: setup day flow, spectator public-only projection, dedupe + stale-seq, malformed WS message survival, no invite leak, persistence reload, seat checks (`server.test.ts:36-280`).

## SRV-P3-10 — Credentials at rest and in URLs

- `index.ts:68`: seat tokens and reclaim codes are stored plaintext in per-table JSON (default file mode 0644); tokens travel in URL query strings for `/state`, `/replay`, and the WS upgrade (known S8 residual), which puts them in proxy/browser history/logs. `reclaimCode` is never rotated (SRV-P1-1).
- Fix: store hashes (SHA-256/HMAC) of tokens and reclaim codes; rotate reclaim code on use; browser WS should use a short-lived one-time ticket (`POST /api/tables/:id/socket-ticket`) or `Sec-WebSocket-Protocol`; REST should accept `Authorization: Bearer`; add token expiry (known open gap in `systems/BUILD-LOG.md:109` and `FEATURE-COMPLETENESS.md:51`).

---

# Improvement roadmap

| ID | Enhancement | Impact | Effort | Files touched |
|---|---|---|---|---|
| IMP-1 | Safe URL/header parsing + complete error handlers: HTTP handler try/catch around URL parse, upgrade try/catch, `ws.on('error')` per socket, `wss.on('error')`, `server.on('error')`, last-resort process handlers | Closes both remaining P0 crash paths (unauthenticated & authenticated one-shot kills) | S (0.5 d) | `apps/server/src/index.ts`, `apps/server/test/*` |
| IMP-2 | Session store: per-socket token revalidation, revoke sockets on reclaim/rotation, rotate+expire reclaim codes, token expiry | Fixes P1 session-hijack persistence; enables safe multi-device/reclaim | M (1–2 d) | `apps/server/src/index.ts`, `apps/web/src/api.ts`, `systems/protocol.md` |
| IMP-3 | Timer service: legal default selection via `legalFor`/engine validation, non-strategic-only defaults, retry/backoff + abort + logging, reschedule on load, don't persist deadline, broadcast **after** scheduling | Fixes P1-2 soft-lock, P2-5 deviations, P2-6 restart behaviour, stale-deadline broadcast | M (1–2 d) | `apps/server/src/index.ts`, optional engine helper, tests |
| IMP-4 | Persistence abstraction (`TableStore`): SQLite WAL or append-only event log + snapshots, fsync-before-ack, schema version/migrations, in-memory store for tests | Removes full-record sync rewrite, gives durability and atomic multi-table handling; aligns with `DEC-STACK-05` M4 SQLite plan | M/L (3–5 d) | new `apps/server/src/store*.ts`, `index.ts`, `systems/architecture.md` |
| IMP-5 | Instance-scoped server state (closure/`Server` class) instead of module globals | Correct test isolation, embeddability, foundation for multi-game workers | M (1–2 d) | `apps/server/src/index.ts`, `apps/server/test/server.test.ts` |
| IMP-6 | Auth hardening & rate limits: token buckets per IP/seat for lobby/WS/upgrade, invite/reclaim lockout, hashed secrets, WS ticket, longer invite codes | Removes brute-force/DoS exposure (P2-4) and query-string token exposure | M (2 d) | `apps/server/src/index.ts`, `apps/web/src/api.ts`, docs |
| IMP-7 | Boundary schemas (zod) for REST bodies and WS envelopes; require `expectedSeq`, validate `commandId` (UUID/≤128), reject invalid JSON with 400, unknown fields strict | Fixes P2-3, P3-1f, P3-3; clearer client errors | S/M (1 d) | `apps/server/src/index.ts`, `packages/engine/src/types.ts` |
| IMP-8 | Observability: structured logger (gameId/seat/seq/commandId/outcome/code/duration), request logs, `job`/`table` lifecycle logs, richer `/health`, metrics counters | Meets architecture §10; makes incidents diagnosable | S/M (1 d) | `apps/server/src/index.ts` |
| IMP-9 | Protocol conformance pass: `welcome{specVersion,serverTime,pendingDecision,deadlineAt}`, version negotiation + `VERSION_MISMATCH`, `rejected`/`actualSeq`, `commandId` on acks, `/resync`, `ACK_STATE`, join snapshot, host-only start; contract tests generated from `protocol.md` | Removes P3-1 drift; gives clients a stable contract | M (2 d) | `apps/server/src/index.ts`, `apps/web/src/api.ts`, `systems/protocol.md` (or fix spec) |
| IMP-10 | WS scale/robustness: heartbeat + idle reaping, `bufferedAmount` guard/close slow consumers, socket/observer types, per-table/connection caps | Fixes P3-7 leaks, bounded memory under slow clients | S (0.5–1 d) | `apps/server/src/index.ts` |
| IMP-11 | Table lifecycle: on-demand load by game id, TTL/archive, max tables, spectator-token pruning, dev delete endpoint | Bounds memory/disk (937-checked) and removes startup cost | M (1–2 d) | `apps/server/src/index.ts`, store |
| IMP-12 | Test harness: child-process restart test, WS error/fuzz tests, save-failure injection, timer-default property test, reclaim/rotation tests, timer deadline tests | Prevents regressions of every P0/P1/P2 above; kills current false-positive persistence test | M (1–2 d) | `apps/server/test/server.test.ts`, new test helpers |
| IMP-13 | HTTP hygiene: same-origin CORS or none, `no-store` on token endpoints, security headers/CSP, gzip/ETag for `/api/data`, correct 204 preflight | Fixes P3-4; safer default posture | S (0.5 d) | `apps/server/src/index.ts`, `apps/web` build config |
| IMP-14 | Multi-instance readiness (explicitly deferred today): game→worker ownership or Redis pub/sub for sockets/timers, sticky routing, shared store | Required for any horizontal scaling or zero-downtime deploys | L (1–2 wk) | new infra; `systems/architecture.md` §8 |
| IMP-15 | Docs sync: record this review's remaining crash paths in `AUDIT-FIX-LOG.md`/`BUILD-LOG.md`, add a code-vs-protocol deviation table, note `DATA_DIR` absence and timer-default deviation in `decisions.md` | Avoids repeating the "green suite overstates correctness" pattern | S (0.5 d) | `systems/*.md`, `README.md` |

---

# Verified sound (negative results)

Checked by code read and/or probe; **no issue found**:

1. **Save-before-broadcast for WS commands.** With a read-only data dir, a legal WS command returns `{type:'error', code:'INTERNAL_INVARIANT'}`; no events are broadcast and state/seq are unchanged (`phaseStill: "setup"`, `seqStill: 12`, welcome seq 12). The candidate-copy → `save` → `Object.assign` pattern (`index.ts:482-491`) is correct.
2. **`commandId` dedupe happens before `expectedSeq`** (S9 fix real): a retry after the first applied copy returns the current seq rather than `STALE_STATE`; duplicate produces no double effect (`events: []`, same seq). (Scope/size caveats in SRV-P2-3/P3-1c.)
3. **Hidden-information handling at the server boundary.** `/state`, `/replay`, `welcome` and `/api/data` contain no `meta.seed`/`"seed"` string; replay contains no `visibility:"server"` events; spectator replay contains **only** `public` events; observer welcome has empty hand and `legal: []`; observer commands return `ILLEGAL_COMMAND`; invalid seat/spectator tokens get 403 on `/state` and `/replay` (repo test + probes).
4. **Event sequencing is real.** Engine events carry per-event `seq` (verified in replay: `replayFirstEventHasSeq: true`, e.g. `specialistPlaced seq 12, resourcesSet seq 13, …`); `seq` is strictly increasing across state and `Ping` never consumes it (repo test).
5. **Persistence mechanics are atomic per table.** `writeFileSync(tmp)` + `renameSync` (same dir) means readers never see a partial file; `events` are not stored twice (`events: []` in the record); loader reconstructs from `state.log.events` `index.ts:46`; corrupt files are skipped, not fatal; a genuine two-process restart preserved `seq 17` and the full table (`restart` probe). (Durability caveat SRV-P3-2.)
6. **No path traversal.** Table ids are server-generated `randomUUID()`; `save` paths derive only from that id (`65`); static serving resolves only under `webDist`/`webRoot`, and probes `/assets/..%2f..%2fsrc%2findex.ts` and `/assets/%2e%2e/%2e%2e/package.json` both return 404. `dataRoot` only comes from `StartOptions` (not user input).
7. **Body/payload caps are enforced** — HTTP 1 MB (`84-97`, returns 413), ws `maxPayload` 1 MB (rejects with 1009). (Error-path crash is SRV-P0-2, not a cap bypass.)
8. **Timer happy paths work** for setup/day/dusk/dawn where defaults are legal: a timer-enabled game advanced a cycle in the repo test, and a probe observed the timer advancing state (`seq 12→16`) with save-before-broadcast; timers are cleared for ended games (`215`).
9. **Lobby auth basics.** Invalid invite → 403; second World join → 409; start before second seat → 409; duplicate start → 409; unknown table → 404; invalid seat token → 403; invite code is no longer exposed by `GET /api/tables/:id` (repo test, `121-123`).
10. **Setup authority.** Troupe `FinishOpeningPlacement` is rejected `NOT_YOUR_TURN` both in the server authorizer (`index.ts:260-261`) and engine; legal list for Troupe excludes it (repo tests).
11. **Malformed WS messages are handled safely** in the message callback: invalid JSON, non-object, missing `type`/`command.type`, unknown command types and engine throws are caught → `BAD_REQUEST`/`INTERNAL_INVARIANT`; the server keeps serving other commands (repo test, `index.ts:454-497`).
12. **Default bind is local-only** (`host: '127.0.0.1'`, `index.ts:503`) unless explicitly overridden; no wildcard binding by default (worth keeping for dev; a deployment needs an explicit host and TLS proxy).
13. **`Ping` handling** is transport-level: not persisted, not broadcast, no seq consumption (`index.ts:461-462`; test).
14. **`/health`, `/dev`, `/api/data`, static `/`** respond correctly; unknown routes return JSON 404; HEAD is handled for static files (`380-412`).

---

## Appendix — probe matrix (all against non-default/ephemeral ports and temp data dirs, no repo writes)

| Probe | Result |
|---|---|
| Raw HTTP `Host: [` → server | **process crash** (ERR_INVALID_URL at `index.ts:420`) |
| Raw WS upgrade `Host: [` → server | **process crash** (ERR_INVALID_URL at `index.ts:432`) |
| Seat sends 2 MB frame (maxPayload 1 MB) | **process crash** (WS_ERR_UNSUPPORTED_MESSAGE_LENGTH 1009, unhandled `'error'`) |
| Seat sends RSV1-masked frame (2 bytes) | **process crash** (WS_ERR_UNEXPECTED_RSV_1 1002, unhandled `'error'`) |
| Reclaim World seat, then old World socket sends command | **accepted** → phase advanced to Day (HTTP old token 403) |
| `chmod 0555` data dir, then `POST /start` | 500, but in-memory state started (`phase: setup`), retry 409 "already started"; join failure leaves World seat consumed |
| Two `startServer()` instances | table created on A served on B; A-table written to B's data dir; closing B freezes A's timer (seq 16 stays 16) |
| Legal setup command with 950 000-char `commandId` | accepted; persisted table 15 391 → 969 360 bytes |
| `defaultCommandFor` worldRewards → engine `reduce` | `ILLEGAL_TARGET` (3/5 free zones; 5/30 Situations have `worldConcludedReward`); timer then retries silently forever |
| Two-process restart with timerSeconds=1 | persisted deadline one schedule stale (05:45:33.836 vs live 05:45:34.838); after restart deadline in the past, seq frozen 2 s |
| `commandId` reused by other seat | swallowed as duplicate (table-global, not per-seat) |
| Command with no `commandId`/`expectedSeq` | applied blindly |
| `POST /api/tables` body `not json` | 201, table created |
| World seat calls `POST /start` | 200 (spec: host only) |
| CORS/cache headers | `/state`: ACAO `*`, no cache-control; `/api/data`: no ACAO; preflight 204 with body length |
| Two `startServer` on same port | uncaught EADDRINUSE, process exit 1 |
| Redaction probes | no seed/server-visibility leaks; spectator replay public-only; traversal 404s |
