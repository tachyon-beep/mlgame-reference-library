# Lead review — cross-cutting findings (draft, pre-merge)

Baseline verified: `npm run typecheck` clean (but see L-06: it checks no `.tsx`), `npm run validate:data` 20/20, `npm test` 275/275. All findings below were executed/confirmed by the Lead.

## L-01 [P0] Unauthenticated remote crash: unguarded `new URL()` in HTTP + WS upgrade handlers
- `apps/server/src/index.ts:420` (HTTP handler) and `:432` (upgrade handler) construct `new URL(req.url, 'http://' + req.headers.host)` **outside any try/catch** (HTTP) / with no try/catch at all (upgrade).
- Repro A: send `GET http://[bad HTTP/1.1` → uncaught `TypeError: Invalid URL` at `index.ts:420`, process exits.
- Repro B: send a WebSocket upgrade with `Host: [bad` → uncaught `TypeError` at `index.ts:432`, process exits.
- Any machine that can reach the port can kill the authoritative game server (all tables lost from memory; only persisted commands survive). Audit S1 fixed only the *message* handler, not URL parsing.
- Fix: wrap both in try/catch → 400/destroy socket; also add `server.on('clientError')`, and `ws.on('error', ...)` listeners.
- Repros: `review/repros/server-crash.ts`, `review/repros/server-crash2.ts`.

## L-02 [P1, privacy] Dusk secret discards leak through projected state
- Rules: `manual.md:449` — "Both players choose any excess cards face down, then reveal them together".
- Engine correctly hides `CardsDiscarded` events until both submit (`phases.ts:852-877`), but stores submitted picks in `state.pending.dusk.discarded`, and `project()` never redacts it (`packages/engine/src/project.ts:42-89`).
- Repro: grow both hands to 10; Troupe submits 3 discards; `project(state,'world')` and `project(state,'observer')` both return `pending.dusk.discarded.troupe = ['the-last-contingency', ...]` while `submitted.world === false`. So the opponent/spectator can perfectly predict the hidden discard and the Dusk identity leak is visible in the broadcast snapshot, not just in a debug endpoint.
- Fix: in `project`, redact the other seat's `pending.dusk.discarded` unless `submitted[seat]` and `submitted[other]` (or simply empty it; retain count). Add redaction-fuzz assertions.
- Repro: `review/repros/dusk-leak.ts`.

## L-03 [P1, rules/deviation] Hidden World creature activated as an intervention is never revealed
- Rules: `manual.md:517` ("A face-down power is revealed as it is chosen, before payment") and `:798` ("Reveal it before it activates").
- `handleDeclareIntervention` sets `source.used = true` / pays, but never sets `source.face = 'up'` and never emits `PowerRevealed` / `SpecialistRevealed` for the power, specialist, or world-grog branches (`packages/engine/src/challenge.ts:384-610`).
- Repro: set seed power face down; reach a Challenge; World declares a `power` intervention. After the command the power is still `face:'down'`, the Troupe's projection hides the slot identity, but `pending.attempt.intervention.definitionId` is unredacted and the public `InterventionInvoked` event payload carries `definitionId` (because `sourceId` is not in the event sanitizer's id-key list, `project.ts:21`). The two projections therefore disagree with each other and with the rulebook.
- Fix: flip + emit reveal before payment/effects; extend event sanitizer to all identifier keys (`sourceId`, `hostId`, `leaderId`, `personId`, ...) or generically any key ending `Id`/`Ids`; redact `pending.attempt` fields for the opposing viewer as defence in depth.
- Repro: `review/repros/intervention-reveal.ts`.

## L-04 [P1, rules/deployment] Hidden power deployment is not implemented at all
- Rules: `manual.md:54` ("places powers, face up or hidden"), `:790` ("a power Deployed from hand may be hidden, with the profile or card chosen privately").
- `DayAction.DeployCard` has no face/hidden field (`types.ts:260`), the handler hard-codes `face: 'up'` (`phases.ts:263`), and the client always deploys face up. World hidden-information play (a core asymmetry of the game) is therefore partially unavailable; the `PowerDeployed` event publishes the card id.
- Fix: add `face?: 'up'|'down'` to the command, mirror `RecruitSpecialist`, redact events for face-down entry, client toggle; add vectors.

## L-05 [P1, client] Merchant/Visitor intervention composers are dead code
- `Game.tsx:348-349` computes `replace`/`exchange` flags but the returned object at `:350` omits them; `:627-628` JSX reads `interventionInfo?.replace` / `?.exchange` (always undefined) and `:370-371` never runs, so `choices.replaceCapability/newCapability/firstCapability/secondCapability` are never sent.
- Result: engine supports these interventions, but a human can never declare them through the production client — they get `ILLEGAL_TARGET` for missing choices. This directly contradicts `systems/AUDIT-FIX-LOG.md:61,66` ("client forms added").
- Fix: add both keys to the returned object (+ the TS errors disappear).

## L-06 [P1, tooling] Client TSX is never typechecked — 6 live type errors
- Root `tsconfig.json` includes `packages/**/*.ts`, `apps/**/*.ts` (not `**/*.tsx`); `npx tsc -p tsconfig.json --listFiles | grep .tsx` returns **0**. `npm run typecheck`, `npm run build` and CI therefore never check the React app; `vite build` is esbuild-only.
- `npx tsc -p apps/web/tsconfig.json --noEmit` reports 6 errors in `Game.tsx`, including the L-05 dead branches and an `undefined` index type (`:340`); the `seat === 'observer'` comparison at `:406` is unreachable after the early return at `:377`.
- Fix: add `npm run typecheck:web` (`tsc -p apps/web/tsconfig.json --noEmit`) to `typecheck`/CI; include `e2e/` in a typecheck project; fix the errors.

## L-07 [P2, robustness] `reduce` throws on malformed command payloads
- Fuzzing 27 malformed commands × 2 seats against a started state threw twice: `{type:'DayAction'}` and `{type:'DayAction', action:null}` → `TypeError: Cannot read properties of undefined (reading 'kind')` at `phases.ts:183`.
- The public contract is `reduce(...) → ReduceResult | error` (never throw). The server's try/catch stops the crash but returns `INTERNAL_INVARIANT` instead of a typed rejection; any other consumer (replay tooling, tests) crashes.
- Fix: validate/normalise the outer command shape in `reduce` (or a small schema check at the transport boundary), add an "arbitrary payload never throws" fuzz test.
- Repro: `review/repros/engine-fuzz.ts`.

## L-08 [P2, client] `STALE_STATE` is never resynced
- Server returns `{type:'error', code:'STALE_STATE', state, legal}` (`index.ts:475`); `Game.tsx:90` only sets an error string and ignores the snapshot. `CLIENT-API-53` requires resync + one retry; as written the client keeps sending the stale `expectedSeq` until some unrelated broadcast arrives, so a desync can leave a player unable to act (worst case a timer-enabled game stalls).
- Fix: on STALE_STATE apply `data.state`/`data.legal` and update `seqs.current`, then drop the draft.

## L-09 [P2, server persistence/ops] Restart loses timers; dev/e2e data dir grows without bound
- `loadPersistedTables()` (`index.ts:37-53`) never calls `scheduleTimer`, so a table with `timerSeconds`/`deadlineAt` loaded after restart has no active timeout → timeout enforcement silently disappears for the rest of the game (the persisted `deadlineAt` is stale in the meantime).
- There is no `DATA_DIR` env var; `npm run dev:server` and the Playwright `webServer` always write to `apps/server/data/`. That directory currently holds **934** table JSONs (gitignored) and every one is loaded into memory at boot; every command rewrites a growing full-state file. Add `DATABASE_DIR`/`DATA_DIR` support, temp dirs in e2e/dev, retention/GC, and reconstruct timers on load.
- Also: corrupt table files are silently ignored (`catch {}`), no structured warning.

## L-10 [P2, protocol deviation] Welcome/resync shape and REST surface drift from frozen protocol §9.3
- `systems/protocol.md:202-204` freezes `welcome = {type, gameId, seat, seq, state, legal[], pendingDecision?, serverTime, specVersion}` plus `deadlineAt`; implementation sends `{type,gameId,seat,seq,state,legal}` (flat, no specVersion/serverTime/pendingDecision, no deadlineAt on welcome), so the reconnecting client cannot render the countdown until the next event.
- `GET /tables/:id/resync` and `POST /tables/:id/hotseat` are listed as REST additions but not implemented (hot-seat works via create+join instead); §2.1 endpoint names omit the `/api` prefix the server uses.
- `protocol.md` §1 says "every accepted command produces ≥1 event"; `Ping` returns a non-persisted pong (fine, but document the transport carve-out); §4 says `replayHash(events)` while the engine hashes state.

## L-11 [P2, defence in depth] Event redaction is deny-list based and un-fuzzed
- `project.ts:21` only redacts payloads whose keys are in a fixed list (`permanentId, pieceId, powerId, tokenId, itemId, targetId, attachmentId`). `sourceId` (and any future id key) leaks; protocol §5.6 requires a per-event-type redaction fuzz test — none exists.
- Fix: generic id-key scan (`/Id$|Ids$/`) plus a whitelist test asserting every event payload with a hidden reference is redacted, for every event type.

## L-12 [P3, spec drift] RNG algorithm/streams differ from the frozen decisions
- `systems/decisions.md:12` / `rules/core-loop.md:410` specify xoshiro128**/PCG32 with domain-separated streams (`setup.minorPool`, `setup.remainingPool`, `troupe.deck`, `world.deck`); the engine uses sfc32 with one `seed` stream for all setup shuffles and one shared `${seed}:decks` stream for both decks (`setup.ts:119,127`; `reduce.ts:36,39`). Determinism is preserved today (verified: identical seeds → identical hashes, replay hash equality), but any added shuffle will reorder every downstream stream, hurting replay compatibility. Update the decision log or the code; prefer per-domain streams.

## L-13 [P3, API] `replay()` helper cannot replay commands that need an explicit actor
- `index.ts:16-28` reduces with no actor, relying on `actorDefault` (`reduce.ts:74-82`), which maps every `AftermathChoice` to `world` even when the decision owner is the Troupe (`troupeReward`) and uses `activeSeat` for Dusk/Intel commands. Such recordings fail with `NOT_YOUR_TURN`/`WRONG_PHASE`. Change the helper to accept `{ command, actor }[]` (or return/consume the event log), and add a replay-of-recorded-game test.

## Verified sound (Lead spot checks)
- Determinism: same seed → same initial `replayHash`; replaying the recorded commands reproduces the live final hash; `reduce` does not mutate its input state (JSON snapshot before/after identical).
- `project` strips the RNG seed, private/server events, both decks/hand contents, aside, hidden reserve pieces and recovery-plan secrets (existing tests + spot checks).
- Data validator 20/20, typecheck (non-TSX) clean, 275 tests green at baseline.
