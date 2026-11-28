# Reanimation Protocol divides one install-and-rez discount

Reanimation Protocol costs two credits to play. Its ability installs and rezzes a piece of ice from Archives with a total discount of ten credits, then gives the Corp one bad publicity if it rezzed non-Liability ice. The fixture executes the Corp’s play action, derives the ice choices from Archives, and installs the selected card at a fresh outermost position over three existing pieces of ice. The prepared Archives also contains Hedge Fund, which the target menu excludes. [Reanimation Protocol](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/reanimation_protocol.json) · [Comprehensive Rules v26.03, §§1.16.2f, 8.5 and 8.6](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

At the start of step 8.5.16d, the Corp declares a nonnegative split summing to ten. The menu uses prospective install affordability. The chosen split is recorded before the install debit and bound to the source operation, installation procedure, and installed card instance. Each cost clamps to zero independently. The rez child uses the original rez share after the install payment and checkpoint. The two zero-credit payments still count as explicit announcements and run their checkpoints. [Comprehensive Rules v26.03, §§1.16.1d, 1.16.2a, 1.16.2f and 1.16.3a](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Ice and split | Checked outcome |
| --- | --- |
| Eli 1.0, install 4 and rez 6 | Both costs clamp to zero. Both payments occur and Eli rezzes. |
| Hadrian’s Wall, install 2 and rez 8 | The install costs one and the rez costs two. Three credits after play suffice. With two credits after play, the install occurs and the failed rez requires revealing the installed ice. |
| Hadrian’s Wall, install 4 and rez 6 | The install is free, but the rez costs four. Three credits after play cannot cover it. |
| Piranhas, install 3 and rez 7 | With zero credit costs, the Corp can take one bad publicity for the additional rez cost, remove an available Runner tag, or decline the additional cost. Decline leaves Piranhas installed and requires revealing it. Reanimation’s non-Liability consequence does not apply. |

The mutation refreshes the full ten-credit discount at the rez child. It incorrectly offers rez for Eli when all ten credits of discount were already assigned to install and the Corp has only two credits left. The checker rejects the menu at state 10. [Eli 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json) · [Hadrian’s Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hadrians_wall.json) · [Piranhas](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/piranhas.json)

## Bounds and reproduction

The four prepared Corp action states vary the pre-play pool between four and five credits and the Runner’s tags between zero and one. The fixture supplies the prior board and deck history. Its install branch retains all three existing ice and uses one existing remote destination. Other legal destinations, like-card trash choices, cost modifiers, and checkpoint reactions are outside its bound. The checker executes the play, install, rez, verification, and return procedures, including the atomic credit and additional rez payment. It tracks bad-publicity tokens and verifies the operation moves to Archives.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| ReanimationDiscountMC | 0 | 1,396 | 1,222 | 0 | 15 |
| FreshDiscountAtRez | 12 | 314 | 314 | 125 | 10 |

Copy the modules listed in the [receipt](receipt.json) into a clean directory and run the receipt command with the selected configuration. The receipt records seven reachability witnesses, the rejected rez menu, exact pinned card records and run hashes.
