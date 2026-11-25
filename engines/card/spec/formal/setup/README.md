# Setup through the first turn

The [setup chapter](../../rules/SETUP.md) and [handoff model](SetupHandoffMC.tla) use the same test positions. Admission passes the selected identities, ordered decks and supplied extras straight into the recovered setup procedure. Each new state carries that board forward. At handoff the board still holds both hands, and the recovered turn procedure opens at §5.6.1a with the defender active.

| Rulebook position | Expected observation | Executable check |
|---|---|---|
| SETUP-01, equipment | Both 45-card decks pass admission. Each of the three secret-choice copies can be the defender's starting copy. | AllStarts checks all eight starting assignments, including both special identities together. PhysicalInventory accounts for each admitted physical card exactly once at every step. |
| SETUP-02, ordinary redraw | With the stated order the defender keeps cards 1–5. The attacker returns cards 46–50 and draws 51–55. Both finish with five credits, five cards in hand and 40 in deck. | DecisionOrder, ExampleResult and Opening. HandoffReached checks progress to the draw phase on every weakly fair path. The formal turn-begin event and mandatory draw are still ahead. |
| SETUP-03, starting directives | From A, A, B, C, D the attacker installs A, C, D. The second A and B stay outside. Three other copies of A remain among the 45 deck and hand cards. Both players keep in the fixed example. | AdamTiming and ExampleResult. The branching configuration explores every selection of three physical cards with distinct names, including either supplied A. The installed set represents faceup directives. |
| SETUP-05, hidden reverse | Hold the deal, redraws and directive choices fixed. Changing the presented physical copy among the three reverses yields the same attacker observations throughout setup. The defender can see their reverse and receives no secret-choice menu at handoff. | PrivateFront compares the resulting views on every visited board. All three choices are admitted and all setup actions preserve the selected defender identity. |
| SETUP-05, later resolution | At defender discard-phase end with the front faceup, keeping the current copy and switching to any available copy give the attacker identical observations and menus. A single supplied copy can be kept. | [SecretSetMC](SecretSetMC.tla) pairs executions and checks PairedPrivacy, TimingAndChoices and PresentationAndOwner. It supplies the event directly and exercises all seven nonempty subsets of the three backs. |

## Reproduce the checks

Copy this directory's TLA+ modules and configurations into an empty scratch directory. Add the six unchanged recovered modules listed below from the [verified snapshot](../../coverage/RECOVERY-ASSESSMENT.md). Place the v1.7.4 tools JAR there as `tla2tools.jar` (SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`). Run from that directory.

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 2 -seed 1 -fp 0 -config SetupExamples.cfg SetupHandoffMC
java -XX:+UseParallelGC -Xmx2g -cp tla2tools.jar tlc2.TLC -workers 3 -seed 1 -fp 0 -config SetupBranches.cfg SetupHandoffMC
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config SecretSetMC.cfg SecretSetMC
~~~

| Configuration | Generated | Distinct | Depth | Result |
|---|---:|---:|---:|---|
| SetupExamples | 104 | 96 | 12 | Passed, including literal expected hands and installed copies |
| SetupBranches | 5,368 | 4,216 | 12 | Passed, including eventual handoff |
| SecretSetMC | 84 | 60 | 4 | Passed, including 24 paired terminal outcomes |

**Distinguishing controls.** In a scratch copy of InstallDirectives, replace `installed' = chosen` with `installed' = DirectiveCopies` and rerun SetupExamples. PhysicalInventory fails at depth four when the unused cards are counted in two locations. In a separate scratch copy change the menu field of MeliesObservation to return `{identity.active}` at SecretSetResolved. PairedPrivacy fails at depth four after the attacker sees different physical identifiers for keep and swap. Both controls were executed.

| Recovered module | SHA-256 |
|---|---|
| Section1Setup | 5c4b5b55b3ec9e7d78a6efa300a81f33f211f4b9762fa5bd9ee7a1bbe263b3f4 |
| Section1Static | a83d5d36e068469c055733a563fba909e613787e697a853c7fbd564d8c1645ed |
| Section2 | c547a72de8a8cab068169dcbc89b8e47d3df5128ca38c1ac66013553779e2020 |
| Section3 | b8b7e1fde9838d9c7adf9c45c3ba34e7d9a59a29f2e0d49e5d50d811091dd6a9 |
| Section4 | 506e250512a124bf30ee4ae8bf6759bf57fc0e4fb0c36a90f7d3b840d0bfb2eb |
| Section5 | 54aed3b85a0c46ae5233d5a22101f9cd4eb4d74e9a22cf7b826d57f0e18f03d3 |

## Proof boundary

The four profiles use synthetic ordinary identities and filler, plus pinned special-card characteristics. Each opening shuffle and redraw has two witness orders per shuffling player, forward and reverse. Every keep/redraw combination is available in the branching run. Fairness assumes setup eventually takes an enabled step. The bank uses a readiness flag and per-seat credits. The attacker observation checks concern the hidden identity on a fixed deal. Checking a general seat API, arbitrary shuffles and card-defined setup modifiers remains open. The fixed-reverse defender and extra attacker identities in SETUP-04 and SETUP-06 are additional rulebook procedures outside these configurations. The later secret-choice fixture exercises the card's resolution on a supplied event. The [opening draw phase](../opening/README.md) now carries the setup board into Action. Connecting the later discard-end event to that same turn is still open.
