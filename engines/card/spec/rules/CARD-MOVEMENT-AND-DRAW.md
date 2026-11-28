# Turning cards faceup, moving them, and drawing

## Rez or derez a defender card (§8.1)

An installed facedown defender agenda, asset, upgrade or piece of ice is **unrezzed**. Only an installed faceup asset, upgrade or piece of ice is **rezzed**. An agenda can be unrezzed but cannot be rezzed; a faceup agenda has neither status. Attacker cards, operations, events and counters also have neither status.

To rez an asset or upgrade, the defender needs priority at a window that permits it. To rez ice in the ordinary course of a run, the defender needs priority in the approach window for that particular ice. A card ability can provide another opportunity. Pay the rez cost, including applicable modifiers and additional costs. Process the cost-paid checkpoint while the card is still facedown. Then turn it faceup. Conditions triggered by the rez are met when this process finishes. An ability must explicitly change or waive the cost to do so.

A card effect can **derez** a rezzed card. Turn it facedown immediately. Derezzing has no inherent cost or intermediate steps. Turning a card over preserves its identity as the same game object (§1.12.5).

An effect can install an attacker card facedown or turn an installed attacker card facedown. While installed facedown it has no characteristics and its abilities are inactive. Keep each card distinct. Both players are entitled to know when and how each was installed facedown, or which previously faceup card was turned down. Turning it facedown leaves it installed. Turning it faceup restores its printed characteristics and makes it active without an install trigger. If it enters the attacker's discard pile facedown, turn it faceup after it enters. [Installation](INSTALLATION.md)

## Identify the movement (§8.2)

The rules name ten movements. Use the instruction to identify which occurred, because abilities can trigger on a particular movement.

| Instruction | What happens |
|---|---|
| Arrange | Reposition an ordered group among its existing locations. |
| Draw | Take cards from the top of the drawing player's deck through the draw procedure below. |
| Forfeit | Move an agenda from a player's score area out of the game. Its points stop counting. Trash objects hosted on it, subject to the specific reservation when forfeiting a source to pay for its own ability (§9.5.5). |
| Install | Move a card into the play area through the installation procedure. |
| Play | Put an event or operation into play, resolve its play abilities, then normally trash it. |
| Search | Inspect the named zone and set aside any cards found. |
| Score or steal | Move an agenda to the defender's score area by scoring it, or to the attacker's score area by stealing it. |
| Swap | Exchange two cards' locations simultaneously. |
| Trash | Move a card to its owner's discard pile. |

Instructions to add, move, discard, set aside or remove cards direct the physical transfer shown. A discard goes to its owner's discard pile. Setting aside and removing from the game each have their own destination. For example, discarding and trashing can put a card in the same pile, but only trashing can trigger an ability that requires a trash. [Play, search and swap procedures](PLAY-SEARCH-AND-SWAP.md) · [Scoring, stealing and victory](VICTORY.md)

A replacement can modify only part of a movement. If a trash instruction still occurs but an effect changes its destination to turning the card facedown, trash conditions can still be met. If the entire trash was prevented or replaced, or could not happen at all, it meets no trash condition.

## Arrange cards (§8.3)

Arrange and rearrange mean the same thing. With zero or one card, the arrangement itself does nothing. With at least two, keep the cards within the locations being arranged and follow the method for those cards.

- **Installed ice.** Repeatedly choose two pieces of ice and make a legal swap until the ice is in the chosen order. Each stays installed and keeps its hosted objects. There is no checkpoint between these swaps. Abilities triggered during the arrangement become pending when the instruction finishes.
- **Cards from the top of a deck.** Set the cards aside facedown, secretly choose their order and return them to the top of the same deck. If you are arranging your opponent's deck, your opponent cannot inspect the set-aside cards. Carry out any earlier effects in the same instruction on the cards while they are set aside. Do not announce which original deck positions those effects used or which cards changed places. Every card returned as part of the arrangement becomes a new game object, including one returned to its former position. Its physical card remains the same.

## Draw one or more cards (§8.4)

1. Set aside the required number of cards from the top of the drawing player's deck, facedown, as one batch. They are now drawn. Their controller may look at them.
2. Process the draw checkpoint. Abilities triggered by cards being drawn can see and act on the batch. Other abilities subject to set-aside secrecy see the transfer from deck to hand without seeing the intermediate cards. Finish the resulting reactions before transferring the batch to hand.
3. Add the cards still belonging to the batch to their owner's hand. If an effect moved a drawn card elsewhere, leave it there; it has stopped being a drawn card. If an effect swaps a different card into the set-aside group, the incoming card counts as drawn. Later draw abilities can act on it, and it goes to hand if it remains.

**Example.** The defender draws two cards and sets them aside. A draw reaction swaps one with a card in the discard pile. A later reaction puts the incoming card on the bottom of the deck. Only the other original card goes to hand. The card moved to discard stays there. [Swaps involving set-aside cards](PLAY-SEARCH-AND-SWAP.md)

**Both players draw together.** When an ability directs simultaneous draws, both players carry out the procedure together and their draw-related abilities become pending in the same reaction window. If either draw is optional or its number is a choice, the active player announces their choice first, followed by the other player. Make all choices before setting any cards aside. If the defender declines an optional draw from an empty deck, the attacker can complete their own draw. If the defender accepts and cannot supply a required card, the attacker wins before either batch reaches a hand. Neither player gets a draw reaction in between. The exact final size of the attacker’s deck on that terminal step remains an interpretation question. [Simultaneous shortage](../formal/simultaneous-draw/EXPECTATIONS.md)

**A draw during another draw.** Keep the two groups distinguishable, even when the same player draws both times. Suppose the defender sets three cards aside, then installs one of them during the draw checkpoint. If that install causes another draw, set the new card aside in its own group. Finish that draw and put its remaining card into hand. The two cards from the first group stay aside until the first draw resumes and its reactions finish. If the new draw ends the game, neither group finishes moving to hand. [Set-aside groups](ZONES.md)

**A deck runs short.** If the defender must draw two with only one card left, set aside the one available card. The remaining required draw from the empty deck immediately awards the game to the attacker. The draw checkpoint, reactions and transfer to hand never occur. Drawing exactly the last card succeeds and completes normally. If the defender starts a required draw with an empty deck, the attacker wins without a card moving. The attacker has no corresponding loss for an empty deck; an ordinary attacker draw takes as many as are available. [Victory conditions](VICTORY.md) · [Opening draw examples](OPENING-DRAW.md) · [Pinned rules §§1.2.4, 1.7.1–2, 8.1–8.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Looking before arranging.** Suppose an operation tells the defender to look at the top five cards of their deck and arrange them. With one card, the defender sees it and the checkpoint after the look still occurs. Arranging it leaves the same object in place. With two available cards, the defender sees both, then may return them in either order. Even keeping the original order produces two new deck objects. The attacker sees neither the fronts nor which order was chosen. An empty deck has no cards to inspect or arrange. This instruction never requires a draw.
