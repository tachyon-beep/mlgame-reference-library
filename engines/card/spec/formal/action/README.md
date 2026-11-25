# Defender action phase verification

[Rulebook](../../rules/DEFENDER-ACTIONS.md) · [Executable model](DefenderActionMC.tla) · [TLC configuration](DefenderActionMC.cfg) · [Clause proof map](../clause-proof-map.csv)

The start predicate runs the existing equipment admission, setup and opening draw. Only a live board at §5.6.2a starts a loop. An opening deck-out remains terminal. Each iteration resets the paid-window priority, passes and checkpoint history. Physical cards, installed directives, hidden identity, credit sources, previously used once-per-game options and unspent clicks carry forward.

| Question | Witness and comparison |
|---|---|
| Who can act before the click test? | WindowPermissions and PaidOrderAt check each reception, option class and two consecutive passes. The recovered CorpStepInfo5 supplies the site. The fixtures have no installed defender rez or score target. |
| When is the branch chosen? | CorpLatchDecision5 takes the live click balance after the window closes. LoopOrder keeps that decision through payment, effect resolution and the post-action reaction. CorpStepAdvance5 consumes it. |
| What happens to the board? | GainCredit changes the live pool. Basic Draw takes the actual top physical card through set-aside and checkpoint to hand, checked against the recovered §8 set-aside and hand-transfer relations. Inventory also checks the admitted cards throughout. ResourceBalance accounts separately for paid choices, completed actions and reactions. |
| Does the last action return to a paid window? | At ordinary Discard entry, the number of windows equals completed actions plus one. A zero-click entry that buys no click has one window and zero actions. Buying a click at zero with a three-click allotment can yield five windows for four actions. Each of these terminal signatures occurred in the exported state graph. |
| What can bypass the loop? | For an explicit ending the recovered ForceActionPhaseEnd5 marks the active action and ability complete. Its ending-checkpoint and drain relations lead to Discard. The fixture can finish its first action with just one window, two clicks still available and the phase-end reaction paid. Normal endings pass through §5.6.2e. |

**Fixture scope.** The plain profile permits a gain-credit or basic draw at every decision. On the ordinary fixed deal, choosing draw three times moves cards 7–9 into hand after card 6 from the mandatory draw. The Effects profile uses the synthetic ordinary identities from the opening fixture. It permits a zero- or three-click allotment, the existing paid option, a once-per-game paid purchase of a click at zero, and a one-click action that explicitly ends the phase. An ordinary action-completion reaction in this profile gives the attacker one credit. A phase-ending reaction gives the defender one credit before Discard. Other inherited modes use gain-credit actions on surviving boards. The terminal action is a fixture ability. These runs exercise the phase scheduler with representative actions. Full rez, score, install, operation execution, arbitrary nested reactions, forced closure with multiple pending windows and the discard procedure have separate proof obligations. Weak fairness assumes an enabled transition eventually runs. The bounded paid abilities cannot be repeated indefinitely.

## Reproduction

Use the scratch setup, recovered module hashes and v1.7.4 JAR described in the [opening receipt](../opening/README.md). Copy the files from this directory there and use the current OpeningDrawMC.tla. For the independent recovered checks add Section5MC and Section5TurnsMC and their matching configurations from the [verified recovery](../../coverage/RECOVERY-ASSESSMENT.md).

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 2 -seed 1 -fp 0 -config DefenderActionMC.cfg DefenderActionMC
~~~

Use the same command with each configuration and main module below. The optional TLC argument `-dump phase-states` writes the states for inspecting the worked positions. All five runs finished with the queue empty.

| Configuration | Main module | Generated | Distinct | Depth |
|---|---|---:|---:|---:|
| DefenderActionMC | DefenderActionMC | 6,373 | 6,011 | 89 |
| Section5MC | Section5MC | 14 | 7 | 1 |
| Section5TurnsMC | Section5TurnsMC | 1,365 | 1,329 | 129 |
| OpeningDrawMC | OpeningDrawMC | 658 | 620 | 36 |
| OpeningDeals | OpeningDrawMC | 638 | 602 | 25 |

The main run checked inventory, loop order, resource balances, physical draw transfers, boundary conditions and eventual Discard or an earlier terminal draw. The recovered checks agree on the last-click route and the separate forced-end procedure. No additional upstream ruling was needed.

**Distinguishing controls.** In a scratch copy, change CompletionReactions to substitute an End decision into CorpStepAdvance5 whenever the post-payment balance is zero and go directly to FormalEnd. AtBoundary fails at depth 44 because an ordinary completed action lost its return window. In a separate scratch copy change EndCheckpoint to go directly to EndDrained. ResourceBalance fails at depth 36 when the phase-ending reaction's expected credit is missing.
