# Playing the defender’s action phase

*ML Game Reference Library · NSG reference v26.03 · ACT*

Start with the hand, deck, installations, credits and unspent action counters left by the opening draw phase. Each action counter represents one click. The defender is still the active player. Open the first paid window even if the defender has zero clicks. [Opening draw phase](OPENING-DRAW.md)

1. **Give both seats a paid opportunity (ACT-01, §§5.6.2a and 9.2.7).** The defender receives priority first. Process a checkpoint before each player receives priority. Either player may use an eligible paid ability they control. The defender may also activate an eligible installed asset or upgrade, or score an eligible installed objective. After resolving an option, the same player receives priority again. A pass offers priority to the opponent. Close the window when the opponent passes straight back. A player who uses an option between those passes gives the other seat another opportunity.
2. **Check the defender’s clicks (ACT-02, §§5.6.2b and 5.4.2).** Read the balance after the window and its reactions finish. With any unspent clicks, the defender must choose one legal action and pay its full cost. With none, go to step 5. The attacker gets no choice of action at this step.
3. **Finish the chosen action (ACT-03, §§5.2.2 and 5.6.2b).** Resolve reactions to taking the action after its cost is paid and before its effects. Carry out its instructions. If an instruction opens another procedure, finish that procedure, including its own windows, then resume the action. Once the action completes, resolve reactions to its completion. Paying the last click leaves all of this work due.
4. **Return to step 1 (ACT-04, §5.6.2c).** Open a fresh paid window with the defender first. Both players get this opportunity even when the action just spent the last click. If an effect grants the defender a click in this window, check the new balance at step 2.
5. **End the phase (ACT-05, §§5.6.2d–e).** The defender’s action phase formally ends. Recognise conditions that trigger on its ending and resolve the associated reactions. Once the phase is complete, enter the defender’s discard phase at §5.6.3a. The hand-size check belongs to that next phase.

**If an instruction explicitly ends the action phase (ACT-06, §5.4.3).** Stop the current step and skip the remaining ordinary steps. Close open priority windows, clear the abilities pending in those windows, and remove priority. Resolving actions and abilities count as complete and their remaining instructions cease. Recognise the phase ending and process a checkpoint. Its reactions occur inside the action phase and cannot grant another action there. Once they finish, enter Discard. Unspent clicks can still be present at entry. An instruction to end a player’s action phase has no effect outside that player’s own action phase (§5.4.4).

## Choosing an action

In addition to actions granted by cards, the defender has the following basic actions. Pay any further costs imposed by the chosen card or procedure. Apply its targeting and play restrictions. (§§5.2.1–5.2.6)

| Cost | Effect |
|---|---|
| 1 click | Gain one credit. |
| 1 click | Draw one card. Use the usual set-aside, checkpoint and hand-entry procedure. |
| 1 click | Install an objective, asset, upgrade or ice from hand. |
| 1 click | Play an operation from hand. |
| 1 click and 1 credit | Place an advancement counter on an installed card eligible for advancement. |
| 1 click and 2 credits | If the attacker is tagged, trash an installed attacker resource. |
| 3 clicks | Purge virus counters. |

## Worked positions

| Starting position and choices | Result |
|---|---|
| **One click left.** Both seats pass. The defender spends the click to gain a credit. | At zero clicks, the defender still gains the credit. Resolve action-completion reactions, then open a fresh paid window. If both pass with the balance still zero, formally end Action. |
| **A click gained in the final window.** A legal paid ability grants one click while the balance is zero. | Finish the window. The defender now has one click and must take an action. That action leads to another paid window. Three initial clicks spent on one-click actions plus this extra click give four actions and five paid windows in this phase. |
| **Zero clicks on entry.** Neither player uses a paid ability. | The defender passes, then the attacker passes. The first decision finds zero clicks. No action occurs and the phase ends after one paid window. |
| **Explicit ending.** With three clicks, the defender spends one on an action whose instruction ends this phase. | The action counts as complete. Resolve the ending checkpoint and its reactions, then enter Discard with two unspent clicks. There is no intervening ordinary paid window. |

[Comprehensive Rules v26.03, §§5.2, 5.4, 5.6.2 and 9.2](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Executable examples and proof bounds](../formal/action/README.md)

Continue with [Ending the defender’s turn](DEFENDER-DISCARD.md).
