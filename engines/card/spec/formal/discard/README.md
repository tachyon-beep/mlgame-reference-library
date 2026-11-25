# Defender discard and attacker handoff verification

[Rulebook](../../rules/DEFENDER-DISCARD.md) · [Independent expectations](EXPECTATIONS.md) · [Executable model](DefenderDiscardMC.tla) · [TLC configuration](DefenderDiscardMC.cfg) · [Defender action receipt](../action/README.md)

The model extends `DefenderActionMC` and takes the actual live board at `DiscardEntry` (§5.6.3a). An opening draw loss remains terminal. The successor `RunnerEntry` supplies the same board and accumulated turn counts at §5.7.1a, after the checkpoint outside the completed defender structures. The attacker is active and has yet to take the allotment step or formally begin their turn.

| Clauses | Check and bounded observation |
|---|---|
| DD-01–02, §§1.2.4, 5.5.2–4, 5.6.3a | `DiscardFromHQ` enumerates legal physical subsets on the live hand and checks the resulting transfer, maximum and batch event against `CorpDiscardAtStep5`. `DiscardMovement` checks cardinality, cause, facing, simultaneous transfer, remaining hand order and retention of the prior Archives. `DiscardPosition` checks inventory and independent resources. The model uses five as the standard limit and supplies further fixtures for equality, below the limit, skip and −1. At −1 all available HQ cards move and play continues. Skip leaves the original hand intact. The facing check passes the previous-visibility flag to the recovered §4 oracle. |
| DD-03–04, §§5.6.3b–c, 9.2.7, 10.3.3 | `FinalPaidWindow` checks defender-first priority, a checkpoint at each reception and two consecutive passes to close. The option set permits paid abilities and defender non-ice rez. The rez probes cover asset, upgrade, ice and agenda for both seats. Scoring is absent from the option set. The live Effects fixture allows actual eligible hosted-credit expenditure. `DiscardTiming` checks residual clicks survive the window and are cleared before either end event. |
| DD-05–06, §§5.1.4, 5.6.3d–e, 9.11.2, 10.3.2, 10.3.6 | `DiscardTiming` requires both end events at d on the same turn, the end checkpoint and reaction drain while the defender is active, then e and the outer checkpoint with the attacker active. The Effects fixture resolves one synthetic turn-end gain. |
| DD-05, SETUP-05, §§1.5.2b, 5.6.3d | On the admitted Méliès U profiles, `ResolveDefenderDiscardEnd` converts the live discard-phase-end event into the existing secret-choice procedure. The acting defender receives the available physical copies including the current one. Resolution writes the chosen common-front copy and the remaining outside set to the live board. `SecretChoicePrivacy` compares the exported attacker view across every possible choice on the same board and checks the defender's menu and known reverse. The comparison includes status, turn, timing step, hand and Archives counts, pools and the identity observation. |
| §§1.7.1, 8.4.5 | An inherited mandatory draw shortage retains its winning seat, position and set-aside cards. `TerminalPosition` checks that there is no enabled non-stuttering successor. `ReachesRunnerOrTerminal` checks progress from equipment admission under weak fairness for the non-stuttering moves. |

## Reproduction

Use an empty scratch directory with the transitive sources from the [setup receipt](../setup/README.md) and [opening receipt](../opening/README.md), the current `DefenderActionMC.tla`, and the model and configuration from this directory. Use OpenJDK 11.0.32 and the TLC v1.8.0 JAR, build `bc1b506` (SHA-256 `fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713`).

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 2 -seed 1 -fp 0 -config DefenderDiscardMC.cfg DefenderDiscardMC
~~~

Add `-dump final-states.dump` before the main module name to reproduce the witness export. On the 14 inherited initial positions, TLC generated 85,515 states, checked 77,811 distinct states to depth 103, and passed safety and progress. The two-worker export finished in 37 seconds. The preceding serial run on the same release passed with the same counts. TLC v1.7.4 aborted with an internal `ArrayIndexOutOfBoundsException` after about 32,000 generated states both with and without a state export.

The state export contained 15,160 distinct attacker entries and 20 distinct terminal draw positions. It contained all six one-card choices from HQ cards 1–6 and all 126 four-card choices from HQ cards 1–9 at the default limit. In the four larger-hand sizes from six to nine, the equal and below-limit fixtures discarded zero, the skip fixture kept the oversized hand, and the −1 fixture moved the entire hand. All nine initial/final Méliès combinations reached attacker entry. Effects profiles entered the final window with zero, one or two clicks. At each balance, witnesses showed neither seat using the paid option, either seat using it alone, and both seats using it in either order. The terminal positions split evenly between the empty-deck and partial-draw modes.

**Distinguishing controls.** In separate scratch copies, make the following changes and run the same TLC command with one worker.

- Replace the branch for `DiscardTurnReaction` with a direct setting of the cursor to `OpenRunnerProcedure5(OpenTurn5(Runner,cursor.turn.id+1,cursor.turn.begunCounts))` and the status to `DiscardHandoffCheckpoint`, preserving board and discard state. TLC rejects it with `DiscardTiming` at trace state 49, before either end reaction.
- After the phase-end reaction, overwrite the attacker identity observation's menu with `{b.identity[Corp]}`. TLC rejects it with `SecretChoicePrivacy` at trace state 78, after the resolved secret choice.

| Local transitive input | SHA-256 |
|---|---|
| DefenderDiscardMC.cfg | `7261b7889f5dd53b0625f08a5f991dd5d7cefd3b3caea4b55c561c11c2b207b1` |
| DefenderDiscardMC.tla | `1af3692fe1ecdd8ad8f7f881481e9ba90409371a2448915d14151a7fc058a562` |
| DefenderActionMC.tla | `9b369cf05b967429586b765cfcc8e5bda7aa4e0778d79b684a8d79a788b6fb74` |
| OpeningDrawMC.tla | `08584b6223382cb7434ac12fe32de5858634f2962c74c184d9a8afa13ce88588` |
| DrawOracle.tla | `36e967e5ed8973b1fbd5dcdcb79a303e318839517dc7c8b4aed9cff579414d3a` |
| SetupHandoffMC.tla | `c23203a18c3ef0f88d479adea2f52cb085ca0de96ced3d5a20e0aae1cf997d59` |
| SetupProfiles.tla | `cd73b7501589f90f83d0eeba52993b9d84d167e6c7e85085d4460987be0c30e6` |
| SecretSet.tla | `14c92f7223ca9678e9e5bd13d57ee7e6ca8d5d78b2cff8b5584204742c4f56d5` |
| Equipment.tla | `5ff20702a8aae7c2e9b1f0a709e7352a38b8fde4bd2b75da5637bb24a3fe3a18` |

## Scope

The hand-size and skip effects are supplied fixture conditions. The paid window has no installed defender rez target, so rez checks concern permission only. The opening-turn histories have no earlier access to the discarded HQ cards. The visibility comparison exercises the recovered destination-face relation directly with the flag set. Archive facing on cards moved by the opening shortage fixture remains outside these checks. The preceding action and opening receipts describe the inherited board and transaction bounds.

The scheduler summarizes empty interrupts and checkpoints where the fixture supplies no applicable effects. The first paid-priority checkpoint represents the checkpoint following a checked discard step as well as the empty reception check. Click loss, formal end and the outer handoff have explicit checkpoints. The turn-end reaction and the Méliès reaction occur on separate profiles. General simultaneous reaction ordering, arbitrary interrupts and state-based victory during the final window require shared procedure semantics. The three-copy Méliès profiles are the connected fixtures. The single-copy case and all seven nonempty copy sets are exercised by the [isolated SecretSetMC check](../setup/README.md). The privacy proof concerns the listed observation projection on a fixed public position.
