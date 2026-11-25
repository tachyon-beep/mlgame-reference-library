# Unprotected remote from admission to victory

[Independent expectations](EXPECTATIONS.md) · [TLA+ model](RemoteVictoryMC.tla) · [TLC configuration](RemoteVictoryMC.cfg) · [Clause proof map](../clause-proof-map.csv)

The ordinary worked deal begins with empty score areas and the same admitted decks used by the turn model. In each of four defender turns, the defender draws and spends their first action to install the next two-point agenda from HQ into a new remote. The attacker runs that remote on their first action, then accesses and steals its only card. Earlier turns return through their remaining actions, discard and draw boundaries. The fourth steal ends the game.

| Defender and attacker turn IDs | Physical agenda | Installed object | Score object | Attacker points | Result |
|---|---:|---:|---:|---:|---|
| 1 and 2 | 1 | 101 | 201 | 2 | Empty remote retires and successful run returns |
| 3 and 4 | 2 | 102 | 202 | 4 | Empty remote retires and successful run returns |
| 5 and 6 | 3 | 103 | 203 | 6 | Empty remote retires and successful run returns |
| 7 and 8 | 4 | 104 | 204 | 8 | Attacker wins at the next checkpoint's victory step |

## Checked boundaries

- **Install and spending.** The current defender action and its click payment authorize an agenda in the live HQ. Staging creates a new object for the same physical card and removes it from HQ. A root agenda has no install cost. The checked install barrier therefore requires no install-payment checkpoint. The action's click payment still uses its own checkpoint. The fresh server enters the registry when the facedown card installs at §8.5.16e. The agenda has no legal rez option. The covered timing follows the detailed installation procedure under F-004. [Ruling register](../../coverage/UPSTREAM-FEEDBACK.md#f-004--when-is-a-new-remote-created-during-installation)
- **Run and windows.** The target menu contains HQ, R&D, Archives and the newly installed remote. Choosing the remote consumes one click and opens a run nested under that action. The empty ice layout gives no starting ice position, approach or encounter with ice, ice pass event, or pass-all-ice event. The checked §9 paid window projections bind the two receptions and passes at §§6.9.1e, 6.9.4b and 6.9.4e. The attacker continues at the jack-out decision and approaches the server.
- **Breach and access.** Success precedes the rules breach. The recovered menu must resolve to exactly the one installed root object. The projected attacker menu exposes one facedown root slot and no random HQ option. Before access the defender can see the front. During access both seats can see it, while the object remains facedown. The mid-access options contain no legal payable basic trash and there is no additional steal cost, so the agenda must be stolen.
- **Score transfer and checkpoint.** The steal moves the accessed physical card to a new public score object and ends its access immediately. The attached event identifies the old and new objects, the card, that access and that turn. The recovered §10.3.1c operator derives points from the score objects. The first three steals reach §10.3.1h, retire the empty server, retain the successful result, and end the breach and run before returning to their action. At eight points the fourth checkpoint terminates at c with its remote still registered, the run and breach unfinished, and the action still nested. The shared flow records the attacker as winner. The checked balances are 13 defender credits, 14 attacker credits, and three unspent attacker clicks.

**Bounds.** This is one legal path with a fixed ordinary deal. The other actions gain credits. The model selects the first ordinary turn and discard variants, four new unprotected remote targets, and continuation at each jack-out decision. The admitted agendas have no printed effects in the fixture. The model keeps installed and scored agendas in an object table and uses the inherited ordered zones for the rest of the cards. It checks physical partition and score provenance at every step. Hidden-information evidence covers the selected trace's two seat projections. Paired alternative worlds and full menus for other branches are open obligations. Empty timing boundaries are summarized under the fixture's absence of applicable interrupts, conditional abilities, modifiers, nested reactions and bad publicity. Checkpoint stages a and b have empty effects here. The purpose of the checkpoint comparison is the precise victory and empty-remote ordering. General checkpoint recognition and cleanup, actual activation of a rez target, defender advancement and scoring, jack-out and other unsuccessful routes, protected and central runs, replacements, hosting and multiple access candidates remain outside this slice. Progress assumes weak fairness.

## Reproduction

From the repository root, run the following with the path to the recovered specification directory and the pinned TLC JAR. The [script](check-game.sh) stages and checks all 25 inputs against the [SHA-256 manifest](game-inputs.sha256) in a new temporary directory. A run from this layout reproduced 570 generated and 566 distinct states, depth 566, with safety and eventual victory passing. A trial with the 1.7.4 JAR stopped before Java started.

~~~sh
spec/formal/remote/check-game.sh /path/to/recovered/spec /path/to/tla2tools.jar
~~~

Use the scratch directory and TLC v1.8.0 build `bc1b506` from the [defender discard receipt](../discard/README.md). Add the current [attacker round module](../attacker/AttackerRoundMC.tla), the model and configuration in this directory, and these additional unchanged modules from the [verified recovery](../../coverage/RECOVERY-ASSESSMENT.md).

| Recovered dependency | SHA-256 |
|---|---|
| Section9.tla | `b9b147778060c8341c2c5e90e6e3c66653ef00253d648b81c9b82b7b56fa8463` |
| Section10.tla | `b2559c864444a589db34f2bb2ce940a858b98b274757be36615a00fcda5f3cb7` |
| Section10LinkFacts.tla | `55d7916208d4a4a47801a6c35c4be361ba524e8771d981d1e1aea12ea444935d` |
| Section10DividendFacts.tla | `10853906decdcc4f1792a91413b4eac4bc4bf85638dd4b90e9770cb0be73f38d` |

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config RemoteVictoryMC.cfg RemoteVictoryMC
~~~

The run found one initial state and completed safety and eventual victory with 570 states generated, 566 distinct, depth 566 and zero queued states. The optional `-dump round-states` argument exports positions for inspecting the four steals.

Three controls use separate scratch copies and the same configuration.

- In `AccessMenu`, replace the empty prohibited-object set in `BreachCandidates7` by `{InPlayId}`. `RemoteObservations` fails at state 105 because the only legal root slot disappeared.
- In `CheckStealVictory`, additionally set `!.servers=IF result="Playing" THEN @ ELSE RemoveKey(@,FixtureServer)` in the new `remote` record. `RemoteTimeline` fails at state 566 because removing the fourth empty remote bypasses the victory cutoff.
- In `CloseRun`, store `drainedBreach` in `!.breach` instead of `returnedBreach`. `RemoteTimeline` fails at state 112 because the run and action advance without a published return from the child breach. All three controls return TLC exit 12.

| Checked source | SHA-256 |
|---|---|
| RemoteVictoryMC.tla | `13277d3a48fedde4667252eb54b2fec12be5cc9a520fe891d0d169f92281b35d` |
| RemoteVictoryMC.cfg | `eca6e72698db06fd58123f07b75127856df19491d2316a9ecfe6a0aa370e5e9d` |
| AttackerRoundMC.tla | `353368b406e8b2910de8fbf4da53cfcb663f7e0e51f6855778527e6fe9cf6ca2` |

[Pinned comprehensive rules v26.03, §§1.7, 1.16–1.17, 4.5–4.6, 5.2–5.7, 6.9, 7.1–7.5, 8.5, 9.2 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
