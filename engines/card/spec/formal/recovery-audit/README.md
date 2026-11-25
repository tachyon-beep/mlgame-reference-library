# Recovered configuration audit

This audit executes the 24 configurations recorded as source inventory at the start of Packet A. Each fresh run uses the configuration’s original properties, enabled profiles and deadlock setting. The results count configurations even where several select different specifications in one module. They give bounded comparison evidence against the recovered models.

Fifteen configurations completed with empty queues and no warnings. Nine reached their wall limits under the compatible TLC version. The configuration catalogue now records 43 of 52 with local bounded runs. The nine timed-out configurations retain their source-inventory status and are linked to their attempts below.

[Configuration catalogue](../recovered-checks.csv) · [Recovery provenance](../../coverage/RECOVERY-ASSESSMENT.md) · [Execution plan](../EXECUTION-PLAN.md)

## Reproduce a receipt

Verify the 123 top-level recovered TLA+ and CFG files against [source.sha256](source.sha256). The manifest SHA-256 is `3585e08f873bb3434d5fcc4c2d1b10696246d85adb4550ece8e2f1d0fc6be850`. The private recovered copy used here is `/home/john/netrunner-recovery-2026-11-22/spec`. Copy the top-level files into a fresh working directory for each run. Verify the JAR against the digest in the receipt. TLC v1.8.0 has SHA-256 `fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713`. TLC v1.7.4 has SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`. Run the Java command in the corresponding JSON receipt with the verified JAR at the recorded or substituted JAR path. The entry module and configuration are separate arguments.

The receipt records the recovered inputs TLC parsed and the configuration hash. Library modules come from the pinned JAR. The adjacent full log provides the state and warning evidence. Completion requires TLC exit zero, a recognized success message and an empty queue. The receipt records the wall limit and peak resident memory, when reported. The harness runs TLC with GNU timeout and allows up to 10 additional seconds for termination. Its exit 124 records expiration of the wall limit. A timed-out log may report an intermediate queue and state count. A completed run checks the configured properties for its finite fixtures.

TLC v1.8.0 stops on the recovered `Section1.tla:52` expression combining `UNION` and set difference. TLC v1.7.4 accepts the unchanged expression. Its fingerprint set opens an ephemeral local RMI socket, so its checks need an execution environment that permits this. The first v1.7.4 Access attempts reached that runtime dependency and returned exit 255. The later v1.7.4 receipts use the same input bytes in a runtime that permitted the socket.

The compatible replays for registry procedures and availability used one worker, a 768 MiB heap and a 150-second limit per run. Checkpoint and binding replays initially used one worker and a 1 GiB heap with a 150- or 180-second limit. The first Movement live-binding replay reached the initial state, then the execution channel ended before reporting the TLC child exit. Its elapsed time and exit remain unrecorded. The follow-up ran separately with an 896 MiB heap and a 75-second limit. More elapsed time or the historical JAR may be needed to finish the timed-out defaults. The available logs provide no observed out-of-memory failure and no completion-time estimate.

## What to compare

| Batch | Reuse and comparison |
|---|---|
| Charts | Compare the Corp and Runner handoff orders and the Run, Breach and Access chart paths against independently derived timing expectations. Pointwise checks evaluate six or seven prepared records. Temporal charts add safety and procedure return for their enabled profiles. |
| Timing and paid access | Compare the connected pass-only trace, synthetic paid-access probes, publication and bounded paid integration. The latter uses both configured amounts and movement choices. |
| Registry | Compare the static catalogue, connected paid operation, publication, pending and detached resolution and availability profiles. Each configured profile is listed in its receipt. |
| Checkpoints and binding | Compare Action, Run, Movement and Success return traces and the separate live-caller binding assertions. The recovered defaults select one ordinary profile each and supply their fixture totals, cost amounts and movement choices. |

## Scope

The archived Section 11 audit provides comparison counts from its own JAR and exact-input history. Its temporal Access run reported 1,310 generated and 1,190 distinct states at depth 25. The fresh recovered default passes at 1,444 generated and 1,278 distinct states at depth 27. The recovered snapshot and fresh JAR bind the latter result. The selected archive lacks the detailed historical input maps needed to isolate the source of the difference. The scenario where an initially prohibited top R&D card has a permitted card below it remains unresolved. The archived audit also records an intermediate payment/use gap in an older access adapter. A fresh passing configuration preserves those qualifications.

The three pointwise chart checks, paid-access probes and shared registry fixture evaluate prepared records. The other checks include explicit weak fairness on their own next action. Their liveness properties are scoped to the initial states, enabled profiles and child procedures actually modeled.

The A4 archival matrix, R1/R2 acceptance and the R3 pause describe separate historical campaigns. The R1 acceptance binds three top-level Run module/configuration inputs and the R2 acceptance binds 70 top-level module/configuration inputs, including both Movement defaults. All of those source hashes match the recovered snapshot. The archived campaigns use scoped fixtures and evidence bindings. Their acceptance can support historical comparison where a fresh replay reaches its resource limit. All 73 recovered top-level TLA+ and CFG paths named in the R3 pause inventory’s current owned/protected list match the pause inventory digests, including the two Success configurations. The surviving Success default checks `run-empty`. The surviving Binding default checks `run-empty` at `movement-return`. The R3 campaign paused after three accepted ordinary profiles and has no accepted continuation result. A default run here neither resumes that campaign nor supplies any of its outstanding profiles.

Before reusing a recovered contract, check its supplied inputs and same-instance bindings against the connected referee. The recovered card catalogue revision is 6ff8807. Compare the relevant card text with the revision used by the current review before adopting a card-specific expected result.

## Configurations

| Configuration | Result | Generated / distinct | Depth | Receipts |
|---|---|---:|---:|---|
| `ActionCheckpointIntegrationMC` | Timed out at 180s | 52 / 22 (0 queued, interim) | — | [exit 150](ActionCheckpointIntegrationMC-1024m.json) · [exit 124](ActionCheckpointIntegrationMC-tlc1.7.4-1024m.json) |
| `MovementCheckpointIntegrationMC` | Timed out at 180s | — | — | [exit 150](MovementCheckpointIntegrationMC-1024m.json) · [exit 124](MovementCheckpointIntegrationMC-tlc1.7.4-1024m.json) |
| `MovementLiveBindingMC` | Timed out at 75s | — | — | [exit 150](MovementLiveBindingMC-1024m.json) · [interrupted](MovementLiveBindingMC-tlc1.7.4-1024m.json) · [exit 124](MovementLiveBindingMC-tlc1.7.4-896m.json) |
| `RegistryActivityProceduresMC` | Completed | 30 / 24 | 7 | [exit 150](RegistryActivityProceduresMC-1024m.json) · [exit 0, TLC 1.7.4](RegistryActivityProceduresMC-tlc1.7.4-768m.json) |
| `RegistryDetachedProceduresMC` | Timed out at 150s | 94 / 37 (4 queued, interim) | — | [exit 150](RegistryDetachedProceduresMC-1024m.json) · [exit 124](RegistryDetachedProceduresMC-tlc1.7.4-768m.json) |
| `RegistryPendingProceduresMC` | Timed out at 500s with four workers | 240 / 83 (2 queued at depth 17, last report) | — | [exit 150](RegistryPendingProceduresMC-1024m.json) · [exit 124](RegistryPendingProceduresMC-tlc1.7.4-768m.json) · [500s attempt](RegistryPendingProceduresMC-tlc1.7.4-1000m-4workers.json) |
| `RunCheckpointIntegrationMC` | Timed out at 180s | — | — | [exit 150](RunCheckpointIntegrationMC-1024m.json) · [exit 124](RunCheckpointIntegrationMC-tlc1.7.4-1024m.json) |
| `SharedAbilityRegistryMC` | Completed | 22 / 11 | 1 | [exit 150](SharedAbilityRegistryMC-1024m.json) · [exit 0, TLC 1.7.4](SharedAbilityRegistryMC-tlc1.7.4-768m.json) |
| `SuccessBindingMC` | Timed out at 150s | — | — | [exit 150](SuccessBindingMC-1024m.json) · [exit 124](SuccessBindingMC-tlc1.7.4-1024m.json) |
| `SuccessCheckpointIntegrationMC` | Timed out at 150s | — | — | [exit 150](SuccessCheckpointIntegrationMC-1024m.json) · [exit 124](SuccessCheckpointIntegrationMC-tlc1.7.4-1024m.json) |
| `TimingAccessChecksMC` | Completed | 14 / 7 | 1 | [exit 150](TimingAccessChecksMC-1024m.json) · [exit 150](TimingAccessChecksMC-512m.json) · [exit 255](TimingAccessChecksMC-tlc1.7.4-1024m.json) · [exit 0, TLC 1.7.4](TimingAccessChecksMC-tlc1.7.4-768m.json) |
| `TimingAccessesMC` | Completed | 1,444 / 1,278 | 27 | [exit 150](TimingAccessesMC-1024m.json) · [exit 150](TimingAccessesMC-512m.json) · [exit 255](TimingAccessesMC-tlc1.7.4-1024m.json) · [exit 0, TLC 1.7.4](TimingAccessesMC-tlc1.7.4-768m.json) |
| `TimingBreachChecksMC` | Completed | 12 / 6 | 1 | [exit 0, TLC 1.8.0](TimingBreachChecksMC-512m.json) |
| `TimingBreachesMC` | Completed | 10,687 / 10,305 | 63 | [exit 0, TLC 1.8.0](TimingBreachesMC-512m.json) |
| `TimingCorpTurnsMC` | Completed | 6,664 / 6,328 | 100 | [exit 0, TLC 1.8.0](TimingCorpTurnsMC-512m.json) |
| `TimingIntegrationMC` | Completed | 152 / 148 | 148 | [exit 150](TimingIntegrationMC-1024m.json) · [exit 0, TLC 1.7.4](TimingIntegrationMC-tlc1.7.4-768m.json) |
| `TimingPaidAccessProbesMC` | Completed | 8 / 4 | 1 | [exit 150](TimingPaidAccessProbesMC-1024m.json) · [exit 0, TLC 1.7.4](TimingPaidAccessProbesMC-tlc1.7.4-768m.json) |
| `TimingPaidIntegrationMC` | Completed | 1,172 / 1,048 | 265 | [exit 150](TimingPaidIntegrationMC-1024m.json) · [exit 0, TLC 1.7.4](TimingPaidIntegrationMC-tlc1.7.4-768m.json) |
| `TimingPaidPublicationMC` | Completed | 60 / 50 | 25 | [exit 150](TimingPaidPublicationMC-1024m.json) · [exit 0, TLC 1.7.4](TimingPaidPublicationMC-tlc1.7.4-768m.json) |
| `TimingRegistryAvailabilityMC` | Timed out at 900s with four workers | 1,788 / 1,776 (16 queued, last reported by this attempt) | — | [exit 150](TimingRegistryAvailabilityMC-1024m.json) · [exit 124](TimingRegistryAvailabilityMC-tlc1.7.4-768m.json) · [900s attempt](TimingRegistryAvailabilityMC-tlc1.7.4-1536m-4workers.json) |
| `TimingRegistryIntegrationMC` | Completed | 1,172 / 1,048 | 265 | [exit 150](TimingRegistryIntegrationMC-1024m.json) · [exit 0, TLC 1.7.4](TimingRegistryIntegrationMC-tlc1.7.4-768m.json) |
| `TimingRunChecksMC` | Completed | 12 / 6 | 1 | [exit 0, TLC 1.8.0](TimingRunChecksMC-512m.json) |
| `TimingRunnerTurnsMC` | Completed | 13,728 / 13,056 | 114 | [exit 0, TLC 1.8.0](TimingRunnerTurnsMC-512m.json) |
| `TimingRunsMC` | Completed | 6,364 / 6,136 | 214 | [exit 0, TLC 1.8.0](TimingRunsMC-512m.json) |
