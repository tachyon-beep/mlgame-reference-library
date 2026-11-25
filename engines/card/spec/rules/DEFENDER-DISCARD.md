# Ending the defender’s turn

*ML Game Reference Library · NSG reference v26.03 · DD*

Keep the board left by the action phase. The defender is still active. If an effect ended Action early, the defender can enter Discard with clicks remaining. [Defender actions](DEFENDER-ACTIONS.md)

1. **Choose excess cards (DD-01, §§5.5.2–4 and 5.6.3a).** Check the defender’s current maximum hand size, ordinarily five. If their hand exceeds that limit, the defender chooses exactly the excess and discards those cards together. If the limit is negative, discard all available cards. This hand-size check can only flatline the attacker during the attacker’s own discard step. If an effect skips this step, carry the entire hand to step 2.
2. **Place the discards (DD-02, §§4.4 and 5.5.2a–b).** Cards discarded from the defender’s hand this way enter their discard pile facedown, even if the attacker previously accessed one. Both players can count them. Only the defender can inspect their faces. Leave the existing faceup and facedown cards as they were. Discarding and trashing are distinct events. A condition that requires a card to be trashed does not trigger on this discard.
3. **Open the final paid window (DD-03, §§5.6.3b and 9.2.7).** The defender receives priority first. Both seats may use eligible paid abilities. The defender may also activate an eligible non-ice card. Scoring is unavailable in this window. Use the usual checkpoint before each opportunity and close after consecutive passes. Any unspent clicks are still present here.
4. **Remove remaining clicks (DD-04, §5.6.3c).** The defender loses any unspent clicks. Keep the rest of the board intact.
5. **Resolve end conditions (DD-05, §§5.6.3d, 9.2.8 and 10.3).** The defender’s turn formally ends. Conditions for the turn ending and conditions for the discard phase ending are met at the same timing point. Resolve pending reactions with the defender active. For the secret-reverse defender, if its front ability is active, secretly keep the current copy or choose another supplied copy. Show the same common front to the attacker. Resolve all resulting reactions before the handoff. [Secret-reverse procedure](SETUP.md)
6. **Hand over the turn (DD-06, §§5.1, 5.6.3e and 10.3.6).** The defender completes Discard and their turn. The checkpoint after the final timing step is outside the completed structure. Continue with the attacker’s opening action phase. The attacker gains their allotted clicks before the paid window that precedes their formal turn beginning.

| Table position | Result |
|---|---|
| The defender has six cards and a limit of five. One card was accessed last turn. | Any one of the six can be chosen. The opponent sees a hand of five and one more facedown discard, regardless of which card was chosen. |
| The defender has six cards and skips the discard step. | All six remain in hand. Open the final paid window. If nothing later moves a card, the defender finishes the turn with six. |
| An explicit ending left two defender clicks. Their front identity has a secret discard-phase-end choice. | The clicks are still there in the paid window. Remove them before resolving the private choice; the attacker’s turn opens only after that resolution. |

[Comprehensive Rules v26.03, §§4.4, 5.5–5.7, 9.2 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

Continue with [Playing the attacker’s turn](ATTACKER-TURN.md).

[Worked model positions and bounds](../formal/discard/README.md)
