# Spec gaps and integration resolutions

**Status:** v0.1 · owner: Lead · **RC1.0 is frozen** — a gap is resolved by an implementation default or flagged for a rules clarification; the manuals are not edited in this phase.
**Sources:** each domain spec carries its own complete `SPEC-GAP-*` register with line references and a recommended default (`rules/core-loop.md`, `rules/situations.md`, `rules/creatures-powers.md`, `rules/holdings-intel-tags.md`, `rules/aftermath-scoring.md`, `rules/reference-apparatus.md`, `data/validation.md`, `client/*`). This file is the triage layer.

## 1. Policy

- **No gap blocks implementation.** Each has a deterministic default; defaults are tagged `DEC-*` in the owning spec and repeated here where cross-cutting.
- **Rulebook change is out of scope:** a gap is not "fixed" in `manual.md` during this build. If a default proves wrong in playtest, log a `RC1.1` rule change through the normal spec process (spec → vectors → engine).
- **Precedence:** frozen interface (`protocol.md` §9) > domain spec > this file's summary. If two specs disagree, the Lead adjudicates and both files are corrected.

## 2. Integration resolutions (closed)

| Gap | Resolution |
|---|---|
| Command/event naming conflict (UPPER_SNAKE vs PascalCase; CORE vs protocol) | `protocol.md` §9 freezes PascalCase in-game commands and the canonical event names; CORE/CREAT/AFT tables map 1:1 |
| Missing setup placement command | `PlaceOpeningSpecialist` + `FinishOpeningPlacement`; placement public, profile `private:world` |
| Missing Day-turn Intel and non-Challenge Night Reply commands | `SpendIntel` (window-based) and `InvokeReply` |
| Missing Aftermath choices (discharge, rewards, panel, cap, sacrifice) | `AftermathChoice` discriminated union |
| Recovery command payload mismatch (`RECOVERY_PLACEMENT` vs `PlaceReservedPermanents`) | canonical `PlaceReservedPermanents {assignments}`; alias deprecated |
| Face-down identity visibility marked `server` | corrected to `private:world` in `domain-model.md` §9 (owner sees its record; other seat/observers redacted) |
| `HoldingState.role` conflated lifetime/provenance/muster | replaced by orthogonal `lifetime`, `provenance`, `isMusterPoint` in `domain-model.md` |
| `escalatedArrivalsResolved` contradicted repeat arrivals | field removed; arrivals fire on each advance into a position, derived from movement events |
| `Keyword` type undefined; Engineering module-only | `Keyword = string` closed vocabulary; Engineering carries `moduleOnly:true` data flag |
| `permanentRef` lacked card/token marker | added `isToken`, `rulesName`; Unique identity by `rulesName` |
| "Enfeeble" in a task brief had no RC1.0 referent | not a game term; spec implements **Stun** only |
| Client gaps: spectator/hot-seat auth, resync, CommandDescriptor, welcome/resync shape, deadlines, hidden-entry metadata, typed payloads, Challenge timers | resolved in `protocol.md` §9.3; remaining UI assumptions are `DECISION CLI-*` in `client/api-usage.md` |
| Card data single-line Window entries, `sameAs` panels, per-panel keywords, token profiles, module flag | resolved in `data/validation.md` (parse rules + aliases `rulesName`, `tokenCopy`, `powerTokenDefinitions`, `securedReward`, `worldConcludedReward`, `holdEffects`) |
| Stale “bound Plan” wordings in RC1.0 | corrected in both manuals to “placed at a Situation” (editorial only); canonical state remains `placed`/`unbound` |
| `steeredToday` stored on Situation | corrected: `dailySteerUsed` is a World player flag reset at Dawn; Situation stores no steer record |
| Protocol naming drift vs CORE/AFT/UI specs | frozen in `protocol.md` §9 (PascalCase commands; canonical event names; aliases deprecated) |

## 3. Remaining review gaps (Minor/Info) — defaults chosen

| Gap | Owner spec | Default / disposition |
|---|---|---|
| Step-2b forced choice may have **no legal option** after step-2 Drives/breaks | CORE-01 | record `skipped` with no effect; paid costs and intervening state stand; `DEC-CORE-01` |
| Base Cast trigger for external contribution-Plan Magic | CORE-02 | no base card produces this; engine treats only person/tool Magic as base Cast; latent, documented |
| World-Plan reveal wording (revealed at step 2 vs invocation) | CORE-05 | reveal at payment/invocation per RC1.0 `:584`; `DEC-CORE-05` |
| Introduce vs immediate drift/arrival | CORE-06 | arrival resolves immediately at position I; drift occurs at next Dawn; `DEC-CORE-06` |
| Panel-effect taxonomy / `sameAs` panels | SIT-02/SIT-06 | effects are typed data (`panelEffect` union, `sameAs` resolved at parse time); data validation enforces |
| Generic printed forward move vs "advance" arrival trigger | SIT-03 | any forward position change fires arrivals immediately; `DEC-SIT-03` |
| Hard-route constancy, temporary-vs-existing holding capacity, arrival-step boundary | SIT-01/04/05 | data-derived hard routes; capacity checked at arrival; one arrival step per movement event; defaults in `rules/situations.md` |
| Holding role enum | HOLD-01 | fixed in domain model (orthogonal fields); holding spec uses the same shape |
| `escalatedArrivalsResolved` | HOLD-04/CRE-07 | removed; see §2 |
| Keyword definition/module flag | HOLD-07 | closed keyword vocabulary + `moduleOnly` data flag; `Engineering` appears only in the optional module |
| Point-event naming (`PointRecorded` vs others) | AFT-16 | `PointRecorded` is canonical single ledger event; protocol §9.2 lists it |
| World-conclusion "printed effect" | AFT-07 | none exists in base data (RC1.0 removed it); rewards are the only payload; engine ignores the phrase |
| 2 World Plans print Window + effect on one line | REF-01 | parser stores both `window` and `behaviour`; consumers use `behaviour.primitives` |
| Non-standard keyword "Cheap (its own intervention) 1" | REF-03 | normalized to `cheap.ownIntervention:1` data flag; interpretation in card catalogue |
| Potent-effective prose values | REF-04 | resolved: engine applies printed Potent N to qualifying +1 intervention effects at declaration (data also carries effective values); raw prose retained in `rulesText` |
| Situations duplicated in `cards.json` index | REF-07 | accepted: situations are indexed by both datasets for lookup convenience; single source of truth is `situations.json` |
| Default power windows / Bailiff's New Posting / forced-choice step 2b | REF-08/09/10 | handled in `card-catalogue.md` primitives; cross-spec step 2b frozen in protocol §9 |
| Practical Deputy module flag | REF-11 | `moduleOnly:true`; base behaviour is the printed Force option |
| UI remaining assumptions (store shape, countdown UI, animations) | CLI-* | defaults in `client/api-usage.md`; non-blocking |

## 4. Escalation rule for build time

When implementation discovers a case not answered here or in the domain specs:

1. Stop and write a `SPEC-GAP` record with the exact scenario, affected rule IDs, and two candidate readings.
2. The Lead chooses a default that matches RC1.0 most closely; record it as `DECISION DEC-BUILD-nn`.
3. Add a vector reproducing the case **before** implementing; if the choice changes visible play, flag it for a future RC1.1 rule change.
4. Never patch `manual.md` in this build phase; spec changes are versioned with the engine.
