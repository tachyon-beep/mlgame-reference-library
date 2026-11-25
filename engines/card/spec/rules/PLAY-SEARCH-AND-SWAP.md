# Playing events and operations, searching for cards, and swapping cards

## Play an event or operation (§8.6)

The attacker plays events. The defender plays operations. The basic play action spends a click to play one of those cards from hand. An ability can also instruct a player to play a card. Agendas, assets, upgrades, ice, hardware, programs, resources and identities can never be played. [Installing cards](INSTALLATION.md)

1. Put the chosen event or operation faceup in the play area. Both players can see it. At this point it is uninstalled and inactive.
2. Pay the play cost unless the effect waives it. If the cost includes X, choose its value within the card’s limits when paying and use that value throughout resolution. A payment, including a payment of zero, has a checkpoint.
3. The card becomes active. Effects triggered by playing it now meet their conditions. Process the checkpoint and its reactions before carrying out the card's play abilities.
4. Resolve the play abilities. If one of them starts a run or another timing structure, keep the card active in play until that structure finishes and any of the card's own abilities triggered by its end resolve. Then resume the card. A lasting effect or delayed ability that the card has already created can continue independently after the card finishes.
5. Normally, trash the card. If it has already left play, leave it in its new location. If it became a condition counter or was hosted during resolution, leave it hosted. If its text delays trashing until a specified effect occurs, create the lasting effect with that expiry. If the ability that played the card instructs its removal from the game after resolution, leave it in play for that conditional ability to remove.
6. Conditions for finishing or resolving the card now occur. The play effect completes.

If an effect plays several cards, choose and play one at a time. Each play is a separate instruction. Finish the first before choosing the second, so credits the first card gains can pay for the second. [Source §§8.6.1–7 and 9.11.4b](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Search a zone (§8.7)

Look through the specified zone. Every card you find must match the search instruction's criteria. Permission to search lets you inspect every card there until the search ends. Keep private cards concealed from the other player. Take the cards you find out of the zone and set them aside facedown.

| Search instruction | What you may find |
|---|---|
| Find a fixed number of cards with no selection criteria | Find that many. If the zone has fewer, find all of them. |
| Search a deck for cards meeting a stated criterion | You may find nothing, even when a match is present. |
| Find a card and install or play it | Choose a card you can legally install or play as directed, including its payment. If the only way to afford that card uses an available discount that requires trashing a card from your hand, choosing it commits you to that payment. The permission to find nothing still applies to a deck search with stated criteria. |

**Shuffle before revealing or using a find.** Whenever you finish searching a deck, shuffle the remaining deck immediately, even if you found nothing. Do this before dealing with any reaction to the search. At the following checkpoint, while the found cards are still set aside, abilities triggered by the search become pending. Resolve their reaction window before resuming the instruction that uses the found cards. This break still applies when older card text puts the search and what happens next in one sentence. The search itself grants no right to see the finds to the other player. Reveal them if the searching ability instructs you to do so, after the shuffle. A subsequent install can have its own verification requirement. [Installation verification](INSTALLATION.md) · [Source §§8.7.1–5 and 9.11.4d](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

A direction to find and install a card checks feasibility of the installation. If a subsequent rez is allowed to fail, its unaffordability alone does not bar the find. The publisher's Tucana example allows Pharos to be found and installed at zero credits when the install is affordable; the defender must reveal the ice when it cannot be rezzed. Contrast an install-and-rez instruction qualified by “if able” (§8.5.13d).

If you found nothing, skip effects that need a found card. Carry out as much of the rest of the ability as possible. For example, finding nothing in a deck search still causes the shuffle and can trigger a reaction to having searched.

## Swap two cards (§8.8)

Check both final locations before exchanging the cards. Each card must be allowed to occupy its destination under the rules and applicable card text. If no legal pair exists, neither card moves. For example, a swap cannot place an agenda into a remote root that would still contain an asset.

| Which cards are exchanged? | What happens to the cards and their attachments? |
|---|---|
| Two installed cards | Move both at once. They stay installed. Each takes its own hosted cards and counters with it. For example, a program hosted on a particular piece of ice follows that ice to its new position. |
| Cards from different zones | Move both at once and apply the ordinary entry state of each destination. A defender card entering the discard pile goes facedown unless it was visible to the attacker at the swap. A defender card entering play normally goes in unrezzed. |
| Only one card is installed | The outgoing card becomes uninstalled. Trash cards and counters hosted on it. The incoming card becomes installed in the precise vacated location, including the server, ice position or host as applicable. The swap omits the normal install procedure, including its install cost and its opportunity to trash other cards to make room. Recognise uninstall and install conditions at the next checkpoint. |
| One agenda from each player's score area | Exchange the agendas simultaneously. Each agenda keeps the cards and counters hosted on it. For a physical card converted into a counter, whether the conversion survives the change of zone is open under §10.1.4 (F-025). Recalculate each player's score from the agendas now in their area. The swap itself causes no score or steal event. |
| One card is set aside for an ability | The card entering the set-aside zone replaces the departing card in that ability's group. Apply subsequent instructions for that group to the incoming card. |

For example, a defender ability swaps the ice just passed with ice in hand and then grants credits in a later instruction. The incoming ice occupies the same protective position. Its installation can trigger a reaction at the checkpoint after the swap, before the defender gains those credits. [Hosting](HOSTING.md) · [Victory and score areas](VICTORY.md) · [Source §§8.8.1–4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
