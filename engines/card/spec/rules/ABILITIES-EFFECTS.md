# Interrupts, lasting effects and choices

## Interrupt an instruction (§§9.9.1–4)

An instruction is **imminent** after any targets are declared and before its effects occur. Start with the expected outcome of the text under the active static abilities. Apply already-active replacements, then identify the active relevant conditional interrupts and mark them pending for this window. Paid or conditional abilities with the interrupt flag or the timing words *prevent*, *avoid* or *would* are interrupts.

A relevant interrupt could stop part of the current outcome, change an associated value, introduce an applicable replacement, or meet a “would” condition even if it leaves the original effect intact. Re-evaluate relevance against the updated outcome after every interrupt. A conditional interrupt that only became active after this window opened cannot become pending here. One already pending may become unusable because its expected event disappeared. A paid interrupt that becomes active during this window can be used if relevant and payable. Resolve each interrupt fully before offering another choice. When the window closes, carry out the final expected effects. [Who receives priority](ABILITIES.md)

## Prevent or change the amount (§§9.9.5–7)

Avoiding and preventing have the same effect on occurrence. An ordinary trigger counting damage does not count prevented damage. A trigger referring to the *first time damage would occur* counts that imminence even when the damage is ultimately prevented or replaced.

| Change | How to resolve it |
|---|---|
| Subtract a number from damage or tags | Keep the full running value, including a negative result. A later increase can make it positive again. Apply damage or take tags only if the final amount is positive. Apply §§1.2.3–4 to the rest. Resolve the possible parts of an ordinary instruction. If “if able” requires the entire instruction and a required part cannot occur, skip the whole instruction. |
| Prevent all or any amount of damage, or avoid all or any number of tags | This form of prevention removes the damage or tag component. A later effect cannot increase a removed component. |
| Set the amount | Follow the specific text. Bio-Modeled Network requires at least two expected net damage, sets the amount to one and discards prior modifiers. Later modifiers still apply. |
| Modify a cost or base trace strength | Determine a cost under its normal payment rules, including a floor of zero. A trace still occurs if its modified base strength is zero or negative. |
| Change an amount subject to a restriction | Carry its restriction through the modification. Increasing unpreventable damage leaves the entire revised amount unpreventable. |

If an ability checks whether its own object prevented damage, check the actual change caused by that object's interrupt. For Guru Davinder, positive damage immediately before its interrupt must be reduced or removed. Removing an already zero amount does not qualify for its follow-up.

## Apply competing replacements (§§9.9.8–11)

An applicable established replacement automatically substitutes its effect for the portion named. A static ability can supply one continuously; another instruction can create a lingering replacement in advance. An interrupt can also create a replacement for the currently imminent instruction. Apply that replacement immediately when the interrupt resolves. The next player sees the revised outcome. A continuous replacement of a static effect or a lingering duration applies while both the replacement and original effect remain active. If the old duration returns and has already elapsed, remove the expired effect at the checkpoint.

**Who orders them?** If several replacements would apply to an effect acting on a targeted card, that card's controller chooses the order. For other effects the controller of the base effect chooses. After each replacement, test what remains. A replacement cannot apply a second time to the same effect, even if the revised outcome again matches its condition.

For example, two abilities might each replace the same breach with a different effect. Apply one and the breach disappears, so the second cannot apply. Changing which end of the deck the breach accesses preserves the breach, allowing another effect to replace it entirely. Testing the original list once and executing all matches would produce an extra effect. Changing only how a card reaches a score area can likewise preserve a steal and its triggers. [Breach and access](BREACH-AND-ACCESS.md) · [Card movement](CARD-MOVEMENT-AND-DRAW.md)

## Track durations and remembered choices (§9.10)

A lingering effect continues independently of its source for its specified duration. Checkpoint step 10.3.1b removes it once expired. Some maintain a delayed conditional or a choice to which other abilities on the same source object refer. A choice used only by another lingering effect lasts as long as that effect. If a turn-beginning conditional does nothing except make a choice, remember it until that turn ends or its source becomes inactive, whichever comes first. Otherwise retain a choice of this kind until its source object becomes inactive.

If the named timing structure does not exist when the effect is created, its duration expires immediately; remove it at the next checkpoint. A paid ability on an icebreaker modifying its own strength has an implicit encounter duration. A stated duration adds a second expiration. Remove the modification only when both durations have expired (§3.9.5b–d). For example, a paid boost that lasts for the current run still applies through an encounter outside a run. The encounter supplies its own duration. If neither a run nor an encounter is in progress when the boost is created, entering one later cannot revive it. An effect extending a duration extends applicable lingering effects. A static bonus on the same object still varies immediately with its underlying condition.

**Which choice survives?** Suppose a card lets you choose a destination when your turn begins, and another ability on that card rewards a successful visit there. If you chose the hand last turn and decline to choose this turn, visiting the hand earns no reward from that choice. Now suppose an installed program chose a particular piece of ice when it entered play. Its choice can survive a turn boundary. If that ice leaves play and returns as a new object, the program still remembers the old object. The returning ice gains no benefit or penalty from that choice.

## Find the next checkpoint (§9.11)

Ordinarily each sentence giving directions is one instruction. Finish it, process its checkpoint and reactions, then declare the next targets before the next interrupt window. Every step of a timing structure is an instruction. Numbered substeps of other procedures do not each generate a checkpoint. For example, when installing, a payable install cost has a checkpoint before the card is installed. There is no checkpoint between substeps of a checkpoint.

**Inside an instruction** a cost payment has an immediate checkpoint; an opened timing structure runs its own checkpoints; a draw has one while its cards are set aside; a played card has one at §8.6.7e, after activation and recognition of triggers for playing it; a trace has one at §10.8.6b. Finish the intervening work and return to the interrupted instruction.

**Exceptions to sentence boundaries (§9.11.4–5).**

- Explanations and trigger restrictions that give no directions are outside the instruction sequence. A sentence solely selecting targets joins the next sentence that acts on them.
- To install, play or access several cards, each after the first starts a new instruction. Finish each procedure before proceeding.
- Searching and shuffling finish an instruction before acting on found cards, even where older wording combines them. Similarly, when older text tells a player to inspect or reveal cards and then act on them, process a checkpoint once the cards become visible before the later action.
- A choice about paying a nested cost finishes an instruction. Carry out the part enabled by paying or declining in the next instruction. Choosing between effects likewise finishes an instruction; its checkpoint precedes the chosen effect becoming imminent.
- If text opens a timing structure and other text operates during that structure, treat the latter as a separate ability even if printed alongside the opening instruction. [Playing, searching and swapping](PLAY-SEARCH-AND-SWAP.md)

## Simultaneous effects, amounts and dependencies (§§9.12.1–2)

Start with the default numerical value, apply effects that set it, then increases, then decreases. For subtypes, count the printed instance and each grant against each removal; the subtype remains if grants including the printed instance outnumber removals. When both players receive the same indivisible decision, the active player chooses; carry out the other parts of both effects.

For overlapping static and lingering modifications to objects, start from printed characteristics. One effect depends on another if the latter changes its activity, which objects it applies to or what it does. Apply an effect with no dependency on any still waiting. If several qualify, any of them may go next. The rules expect each permitted order to produce the same final characteristics. Skip an effect from a static ability already removed or inactive. If every remaining effect depends on another, disregard a hosted object's dependency on its host's effects to break the loop. For example, a hosted program and its host may each remove the other's ability. If those are the only two effects left, apply the hosted effect first. Then check whether the host still has an active ability to apply. If a third, independent effect is waiting, apply it before using the hosting exception and assess the dependencies again.

One instruction acting on a set for one purpose acts on the whole set simultaneously. Trashing two cards at once satisfies a trigger for each card twice and a trigger for trashing at least one card once. For quantities calculated by wording such as “for each”, aggregate into one instance only if **all** linked effects belong to this list:

- Gain, lose or spend credits or clicks.
- Take, remove or prevent tags or bad publicity.
- Look at or reveal cards from a specified location, draw cards, trash cards from specified locations (including damage), or shuffle cards from a discard pile into its owner's deck.

For example, two net damage plus one per advancement counter, with three counters, is a single instance of five net damage. An interrupt that applies once to that instance gets one opportunity. By contrast, if the same calculation directs the defender to gain credits and derez each of two cards, derezzing falls outside the list. Resolve the two gains separately with their respective derezzes.

Omit a component whose aggregated value is zero or less. If any linked component falls outside the list, do not aggregate the repetitions. A test for *all* members of an empty set succeeds at the earliest point when it could succeed for a nonempty set. An inactive or unevaluable definition of X yields zero.

## Mandatory choices and repetitions (§§9.12.3–4)

If an instruction requires an outcome without specifying the means, make any choices needed to produce it, including using available abilities. If it specifies the means, only that route is compulsory. For example, if the attacker must trash the accessed card, a legal trash ability or eligible recurring credits can meet the requirement even when the credit pool alone falls short. If the instruction requires paying the trash cost, an ability that trashes without payment is outside that requirement.

For a mandatory choice among effects, offer only alternatives that could fully resolve. If none qualify, the ability does nothing. Test at the decision. An interrupt can subsequently prevent or replace the chosen effect without reopening the decision. For example, if the attacker must take a tag or end the run, the attacker can choose the tag and then avoid it. The run continues. An additional cost on a single mandatory effect may be declined. A player selecting among mandatory alternatives cannot evade a fully feasible alternative by choosing to decline an additional cost on another.

For “repeat this process” with no count, resolve the ability again, including the repeat direction if it still applies. For a count, determine it after the first complete resolution and before the first repetition. Repeat the rest of the ability that many further times. Process a checkpoint after every resolution and let each repetition make its own choices.

## Persistence and modal abilities (§§9.12.5–6)

If the attacker trashes a rezzed defender card while accessing it, a lingering effect maintains its abilities marked **persistent**. They continue uninterrupted; their text did not just become active. If the trash occurs outside a run, the duration has already expired (§9.10.4). Remove the lingering effect at the next checkpoint. During a run, new instances can be created through the checkpoint after step 6.9.6d of that run. The abilities remain active for their existing instances through the following reaction window, then expire when it closes. If another run begins in that window, the first run's persistent ability can still resolve an old instance but cannot create one from the second run.

For a modal ability, each bullet is one mode. Choose the next mode, then make its first instruction imminent. Resolve that mode before choosing another; any order is allowed. “Up to” allows stopping early or taking no modes. Stop at the maximum and continue after the list. Each mode can be used once per resolution unless the text explicitly allows repeats.

**An interrupt source enters play during a window.** The attacker would take two tags and pays to avoid one. A reaction to avoiding the first tag lets the attacker install a card before returning to that interrupt window. A newly installed paid ability can now avoid the remaining tag if it is relevant and payable. A newly installed conditional interrupt for the original tag instruction missed the point when its instances were marked pending. Resolve the install and the nested reaction before giving the attacker another choice in the original window.
