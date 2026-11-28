# Playing the attacker’s turn

*ML Game Reference Library · NSG reference v26.03 · AT*

Keep the position left by the defender. The attacker is now active. Their turn has two phases, Action and Discard. They receive no mandatory draw. [Defender discard and handoff](DEFENDER-DISCARD.md)

## Action phase

1. **Gain clicks and offer paid abilities (AT-01, §§5.3.3 and 5.7.1a–b).** Add the attacker’s current allotment, ordinarily four clicks. Open a paid window with the attacker first. An eligible paid ability can be used by either seat with priority. The defender may also activate eligible non-ice cards when they have priority. The defender cannot score in any of the attacker’s ordinary turn windows.
2. **Refill and begin (AT-02, §§1.10.5 and 5.7.1c–d).** Refill credits on the attacker’s applicable active recurring sources to their recurring values. Leave any excess in place. The attacker’s turn now formally begins. Resolve conditions for that event, with the attacker first in the reaction window.
3. **Open the loop’s paid window (AT-03, §§5.7.1e and 9.2.7).** Give the attacker the first opportunity again. This is a fresh window even if both players passed in step 1. Resolve the usual checkpoint before each opportunity, keep priority with a player after they use an option, and close after consecutive passes.
4. **Choose and finish an action (AT-04, §§5.2 and 5.7.1f–g).** After the window, check the attacker’s unspent clicks. With any remaining they must choose a legal action, pay its costs, resolve cost reactions and complete the action. If the action initiates a run, finish the run and any remaining instructions of the action before resolving action-completion reactions. After ordinary completion, return to step 3, including after spending the final click. If an ability forces the phase to end mid-action, stop the action and follow the forced-ending procedure in step 5. With no clicks left at this decision, proceed to step 5.
5. **End Action (AT-05, §§5.4 and 5.7.1h–i).** Recognise conditions related to the phase ending, finish the resulting reactions and enter Discard. If an instruction explicitly forces the phase to end, follow the forced-ending procedure, including its ending checkpoint and restrictions. [Forced endings](DEFENDER-ACTIONS.md)

| Basic action (§5.2.7) | Cost |
|---|---|
| Gain one credit or draw one card | One click for the chosen action |
| Install a program, resource or hardware from hand | One click, plus applicable installation costs |
| Play an event from hand | One click, plus applicable play costs |
| Run a server | One click, plus any applicable additional costs |
| Remove one tag | One click and two credits |

## Discard phase

1. **Check the current hand limit (AT-06, §§1.7.2b, 5.5 and 5.7.2a).** If this discard step happens, check for flatline before moving cards. A maximum hand size below zero makes the defender win immediately, even if the attacker has an empty hand. A maximum of zero permits play to continue. Core damage reduces the attacker’s maximum by one per point; other modifiers also apply. If an effect skips the discard step, skip both this check and its discards.
2. **Discard the excess together (AT-07, §§4.4.7 and 5.5.4).** If the hand exceeds its current maximum, the attacker chooses exactly the excess and discards those cards simultaneously. Both players may inspect the attacker’s discard pile. A hand at or below the limit remains unchanged.
3. **Close the turn (AT-08, §5.7.2b–e).** Open a paid window with the attacker first and the same permissions as the earlier attacker windows. After it closes, remove any unspent attacker clicks. Formally end the turn, recognising the turn-end and discard-phase-end conditions together. Resolve the ensuing reactions. Complete the discard phase and turn, and hand the current board to the defender’s next draw phase. A card added to hand after the discard step stays there unless another instruction moves it. [Defender draw phase](OPENING-DRAW.md)

## Worked positions

- The attacker starts with five cards. Both players pass in the first paid window and the attacker has no turn-begin effects. The hand still contains five cards at the second paid window. Spending four one-click actions gives four actions, one pre-begin window and five action-loop windows.
- With a maximum of zero and one card in hand, the attacker discards that card faceup and continues. With a maximum of minus one the defender wins before the card moves. If an effect skips that step, the attacker instead reaches the paid window with the card still in hand.
- The attacker discards down to five. A discard-phase-end ability then returns a card to their hand. They hand the turn to the defender with six cards.

[Comprehensive Rules v26.03, §§1.7, 4.4, 5.2–5.7 and 9.2](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

[Worked model positions and bounds](../formal/attacker/README.md)

**Two end-of-turn returns.** An attacker effect installed a program and will return it to the top of the deck if it is still installed when the turn ends. The program itself must return to hand when the discard phase ends. Both conditions occur together. The attacker chooses which pending ability to resolve first. Returning the program to hand leaves the delayed ability with nothing to move. Returning it to the deck first makes the program’s own pending ability inactive. Both orders are legal. [Checked example](../formal/test-run/README.md)
