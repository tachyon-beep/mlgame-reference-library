# Test Run after its source is trashed

[Model](TestRunMC.tla) · [Configuration](TestRunMC.cfg) · [Receipt](receipt.json)

The Runner starts with two clicks remaining, three credits, Test Run and Scavenge in grip, one Corroder in the heap, another Corroder installed, a spare Corroder in grip and Sure Gamble on top of the stack. The Runner pays one click and three credits for Test Run, searches the heap and installs the selected Corroder without paying its install cost. The two installed copies fit within four MU. The delayed ability records the fresh installation and the current Runner turn. Test Run goes to the heap during play cleanup. The stack stays in its original order. [Pinned Test Run record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/test_run.json) · [Comprehensive Rules v26.03, §§8.6.4–6 and 9.6.2](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Last action | Board after the delayed ability resolves |
|---|---|
| Gain one credit | The original installation survived. Its physical card becomes a fresh facedown object atop the stack, ahead of Sure Gamble. |
| Scavenge, then install the spare Corroder from grip | The first Corroder stays in the heap. The spare stays installed and Sure Gamble stays on top. |
| Scavenge, then install the same physical Corroder from the heap | The fresh installation survives in the rig and Sure Gamble stays on top. |

In either Scavenge branch, trashing the first Corroder pays the event's additional cost. The program installs for zero credits after the two-credit discount. All three traces leave the other installed copy untouched and Test Run in the heap. The specific delayed ability becomes pending on the Runner's formal turn end and is consumed once. The fixture treats the uninstall condition as a requirement on the return instruction and checks it when that instruction resolves. [Pinned Scavenge record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/scavenge.json) · [Pinned Corroder record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/corroder.json)

The competition profile substitutes Chameleon for the Corroder in the heap and takes the gain-credit action after Test Run. The formal end step emits both \`DiscardPhaseEnds\` and \`TurnEnds\`. Chameleon and Test Run become mandatory members of the same reaction window, and the Runner can choose either first. [Pinned Chameleon record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/chameleon.json) · [Comprehensive Rules v26.03, §§5.7.2d and 9.6.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| First selected reaction | Shared scheduler outcome | Final destination |
|---|---|---|
| Test Run | Returning the program deactivates Chameleon's printed ability. Activity publication removes its pending instance. | Chameleon is on top of the stack, ahead of Sure Gamble. |
| Chameleon | Returning the program leaves Test Run's delayed ability pending. It resolves and retires without moving a card. | Chameleon is in grip. Sure Gamble remains on top of the stack. |

The recovered Runner procedure supplies the action-phase exit, discard and formal end events. The final paid window at 5.7.2b requires separate Runner and Corp receptions and passes before 5.7.2d. The model submits the resulting occurrences to the shared Section 9 checkpoint and pending-group operators. They check trigger matching, priority reception, selection, instruction entry and completion, activity changes, instruction checkpoint and option return, and the two closing passes. The turn-end checkpoint drains after both instances complete or lose eligibility and the reaction window closes.

**Bounds.** The model starts in the Runner's action phase with a fixed heap search. It supplies normalized instructions, settled play and install payments, and empty checkpoint receipts for final paid priority. Chameleon's subtype choice and other installation reactions are summarized. The Scavenge discount and physical return instructions are modeled in the fixture. Reaction instruction checkpoints contain no additional triggers. The check ends after the reaction window closes and before turn handoff.

## TLC results

TLC found 81 distinct states, emptied the queue and reached depth 22. The state dump contains each of the three Corroder outcomes and both Chameleon destinations. Inventory and DelayedReturn check physical-card conservation, the other installed copy, stack order, effect survival through cleanup, and the final board. FinalPaidOrder checks the final paid window. ReactionOrder checks that both players pass after the mandatory work completes or loses eligibility. Under weak fairness of Progress, every branch reaches Done.

| Configuration constant | First difference | TLC exit |
|---|---|---:|
| Mutation = "SourceLiveness" | State 12 omits the pending Test Run instance after its source leaves play. DelayedReturn fails. | 12 |
| Mutation = "StaleId" | State 21 follows the physical Corroder to its fresh installation and returns it atop the stack. DelayedReturn fails. | 12 |
| Mutation = "SkipCorpPass" | State 9 reaches formal turn end with the paid window open and priority with the Corp. FinalPaidOrder fails. | 12 |
| Mutation = "PassMandatoryReaction" | State 15 records a Runner reaction pass while a mandatory Test Run instance is still pending. ReactionOrder fails. | 12 |

To reproduce, put the model and configuration in a fresh directory with the hash-identified recovered modules listed in the receipt. Use TLC v1.8.0 build bc1b506. Set Mutation to the values above in separate runs for the controls.

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump TestRunMC-states \
  -config TestRunMC.cfg TestRunMC
~~~
