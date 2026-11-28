# Breaching a destination and accessing cards

A run normally gives the attacker a breach at the destination they successfully reached. An effect can also instruct the attacker to breach directly, or to access individual cards without a breach. Keep track of which instruction is in progress so play can return to it.

## Begin the breach (§§7.3.1–5, 7.5.1–3)

Recognise effects that trigger when the breach begins. For the defender's discard destination, turn all cards already in that discard pile faceup once. Cards entering facedown later stay facedown until another instruction changes them.

For the hand or deck destination, determine how many cards the attacker may select from that zone. Start at one, apply the relevant additional-access modifiers and retain that limit for the whole breach. The attacker may interleave selections from the root with selections from the zone. Only selecting from the hand or deck uses the allowance.

| Destination | Available selections in addition to eligible cards installed in its root |
|---|---|
| Defender hand | Request a random eligible hand card. If an effect gives the defender the choice of hand card, the attacker still chooses between the root and the hand each time. |
| Defender deck | At the start of the breach, the top card is the deck candidate, subject to access prohibitions. An effect can instead start with the bottom card. Only one deck candidate is available at a time. |
| Defender discard | Choose among eligible cards in the discard pile. |
| Remote | Choose from the root alone. Protecting cards are outside the root at every destination. |

Present a facedown root card by its public installed position and installation history. For a hand selection, offer the random choice without identifying eligible hand cards. With Dedicated Neural Net the defender chooses the hand card only after the attacker opts for the hand. Offer the next deck selection without revealing its front to either player. A faceup discard card is identifiable before selection. A facedown discard arrival is selectable without revealing its front to the attacker. A separate applicable look or reveal ability can change who can see a front. [Zone visibility](ZONES.md)

A second breach during the same run can access the very same deck card if it is still eligible. An ability counting how many times the attacker accessed a deck card counts both accesses. If a restriction from an earlier breach of the same deck still applies during this run, the initial menu can depend on whether the same object may be accessed again and whether a prohibited top card can be skipped immediately. [Conditional case and controls](../formal/DECK-TOP-ELIGIBILITY.md)

## Choose the next card (§§7.3.4–6, 7.4, 7.5.4–6)

The attacker must select one eligible candidate if any remain. Retire the chosen object from this breach's candidates, even if a cost to access it is declined or another effect replaces the access. A randomly selected hand card and a hand card nominated by the defender both count as the attacker’s selection. Count a hand or deck selection against its allowance at selection. Count an actual access for access-dependent effects only when it occurs. For example, if the only hand selection is replaced, the attacker may still access eligible root cards but cannot request a second hand card.

Reconsider candidates after each access and whenever the position changes.

- Exclude prohibited objects while the prohibition applies. When it expires, restore only objects that otherwise qualify and have not already been selected. A restriction against accessing more than one card during a run starts to matter after the first actual access anywhere in that run. It can remove candidates while leaving the hand or deck allowance intact.
- Remove each departing object. If the same physical card moves and becomes a new object at an eligible location, evaluate it there afresh.
- At the checkpoint step for newly arrived root cards, the attacker decides separately whether to include each one. Excluding a new root object lasts for this breach.
- Add eligible hand or discard arrivals under the ordinary rules for that zone. For a deck selection, arrival, departure or reorder, find the first eligible deck card again in the current search direction. Once the hand or deck allowance is spent, further arrivals there cannot be selected.

## Access one card (§§7.1–7.2)

When access begins, the attacker may inspect the card immediately. The defender may inspect it through this access too, except when it is in the defender's deck. Both seats can therefore inspect a card installed in the deck destination's root. Resolve reactions to the access before continuing. A card can have a reaction to its own access even while inactive. During a breach, the attacker can continue to identify the accessed object for the rest of that breach. This permission attaches to the accessed object, not to its name or every copy of that name. For example, if the defender installs a card from hand later in the same breach, the attacker can tell whether it was one they accessed. A facedown card added to the defender's discard after the initial flip stays facedown even when the attacker inspects it during access.

If access continues, the attacker gets one opportunity to use a mid-access ability. The ordinary option pays the accessed card's trash cost and trashes it. Every asset and upgrade has a trash cost. Some ice and operations also have one. A printed cost of zero is payable. A card with no trash cost offers no ordinary option, and a card already in the discard pile cannot be trashed or have its trash cost paid during access. If an installed card requires the attacker to trash it if able, the attacker must use one of their affordable mid-access abilities that trashes it. If none is affordable they may pass or use another legal ability. A different effect requires the attacker to reveal the first card with a trash cost they access each turn and pay that cost to trash it if able. Neutralize All Threats requires the basic trash ability when it is payable. If it cannot be paid, the attacker may pass or use another legal mid-access ability. Mumbad Virtual Tour, by contrast, requires any available affordable way to trash it when accessed while installed.

If the attacker is still accessing an agenda, steal it unless prohibited. The attacker may decline an additional steal cost and cannot steal if unable to pay it. Without an additional cost or a relevant prohibition, stealing is compulsory. Move the stolen agenda faceup to the attacker's score area. Moving the accessed object to another location ends its access immediately. On ordinary completion recognise access-ending conditions and return to the enclosing instruction. [Victory timing](VICTORY.md)

## Finish or interrupt the procedure (§§7.1.7–10, 7.3.7–8, 7.5.7)

After resolving a selection, return to the breach's selection step. When there are no candidates left, complete the breach and recognise breach-ending conditions. An effect requesting another breach during this one waits through an attacker-controlled conditional ability until this one ends. If the run ends, a priority window being finished during the run-ending procedure cannot start a new timing structure, including this delayed breach.

When an instruction ends a run in progress, it also ends the current breach and access, if any. Move immediately to the run-ending procedure. Outside a run, the same instruction ends an ongoing encounter and any access or breach begun during that encounter. An access or breach already underway when that encounter opened continues afterward. With neither a run nor an encounter in progress, the instruction has no effect.

A replacement can specify individual accesses instead of a breach. If it instructs the attacker to access cards in a chosen pile in any order, resolve a separate access for each in the order the attacker chooses. Another replacement borrows the breach selection procedure but sets a total selection budget across the destination and removes its ordinary hand or deck limit. Whether that replacement also produces the breach-complete event is an open interpretation in this edition. [Source cases and feedback](../coverage/UPSTREAM-FEEDBACK.md#f-003--does-counter-surveillance-emit-a-breach-complete-event)

**Leaving a revealed card on top of the deck.** Suppose a deck card requires both players to see it throughout its access. If the attacker leaves it in place, the defender’s permission from that reveal ends when access ends. The attacker can still inspect that object for the remainder of this breach. Once the breach ends, both players can remember what they saw. Either player needs a new permission to inspect the card again.
