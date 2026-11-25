# Damage, contests, information and special card instructions

## Unique cards, conversions and loops (§10.1)

A diamond before the name marks a unique card. When two or more active unique cards share a name, keep the one most recently made active and trash the other active copies at the next checkpoint. This trash cannot be prevented. The detailed checkpoint rule limits the comparison to active copies. The defender can **purge** virus counters as a basic three-click action or through a card ability. Return every virus counter hosted on a card to the bank. [Checkpoint procedure (§10.3)](CHECKPOINTS.md)

| When a card changes what it is | How long it lasts |
|---|---|
| An effect adds a card to a score area **as an agenda** | It has only the properties assigned by the effect. It remains converted when transferred between score areas. If it leaves both score areas, restore its printed characteristics and immediately trash it, except when it was forfeited. A forfeited card stays removed from the game. |
| A card becomes a **counter** | Give it only the assigned counter properties. When it moves to a different zone, restore the printed card and trash it. |

When a card names itself, read that name as the particular object providing the text. Wording referring to *a copy* permits another card with the same name.

**A loop with no way to stop.** The player resolving the compulsory infinite loop chooses how many times it repeats. Resolve that many repetitions instantaneously, then leave the loop and continue play.

**An optional infinite loop during a run.** The attacker must jack out unless a card ability prevents it. If withdrawal is forbidden, the defender must break the loop by letting the run proceed. This run-specific instruction applies when there is a choice to stop. [Run endings](RUNS.md)

## What each player is allowed to know (§10.2)

Information is hidden if at least one player has no access to it. Examples include cards in hands and decks, facedown installed cards and facedown cards in the defender's discard. Learn hidden information only through an applicable rule, effect or the other player's voluntary verbal disclosure. A player who chooses to tell the opponent about private information they know may bluff. Hearing that a facedown card is an agenda does not confer a right to inspect it.

Both players can verify open information at any time. Examples include the faceup cards in the discard piles, each hand and deck size, and the number of credits in each pool. Identify a continuing public choice when required and allow it to be checked later. For example, if an installed program designates a piece of ice, tell the defender which one and answer that question again on a later turn.

## Damage, tags and bad publicity (§§10.4–6)

The attacker suffers damage. When a defender card does damage, the defender and that card are responsible. When a card directs or allows the attacker to suffer damage, the attacker and that card are responsible, even when the defender controls it. For example, a bonus to meat damage done by the defender applies when the defender deals that damage. It leaves the amount unchanged when the attacker chooses to suffer it. Resolve the interrupt window before determining the type and amount actually suffered. Apply an already active replacement as the window opens. A replacement created by an interrupt applies when that interrupt resolves. If it changes net damage to core damage, check which abilities could prevent core damage before continuing. Reassess the remaining interrupts against the new expected damage. In a run on the attacker’s turn, the attacker receives first priority (§§9.2.9, 9.9.4, 9.9.9–10).

- **Meat or net damage.** The responsible player trashes one random card from the attacker's hand per point. If the damage exceeds the number held, the attacker flatlines and the defender wins immediately. Damage equal to hand size empties the hand and the attacker survives that damage.
- **Core damage.** Apply the same random hand loss. Give the attacker one core damage counter for each point suffered; each tracks a permanent reduction of one in maximum hand size. Older cards calling it *brain damage* refer to core damage.
- **Several points at once.** Trash the selected cards together. If another effect requires cards to be selected in sequence, follow that selection order, then make a single simultaneous transfer. The cards in an ordinary random damage batch become public when they enter the faceup discard pile. Choosing the batch gives the defender no permission to inspect the cards left in hand. A trashed card that lets the attacker draw in response to damage can do so after the batch if the attacker survives. It cannot rescue the attacker from lethal damage in that batch. [Preventing or modifying damage](ABILITIES-EFFECTS.md) · [Victory conditions](VICTORY.md)

When suffering damage is a cost, the player must be able to pay it in full. Optional interrupts cannot modify or cancel the payment. If static or mandatory interrupt prevention would stop the required damage, the cost is unpayable. For example, an agenda requires four net damage to steal. With four cards in hand the attacker can pay or decline. If an active ability requires all net damage to be prevented, paying is impossible even with four cards (§§1.16.1a–b, 1.16.10a).

A **tag** is a counter on the attacker. One or more makes the attacker tagged; card effects can also treat them as tagged. While tagged, the defender can spend one click and two credits as a basic action to trash an attacker resource. While tagged, the attacker can spend one click and two credits as a basic action to return one tag counter to the bank. Removing a counter does not cancel a separate effect treating the attacker as tagged.

**Bad publicity** is tracked on the defender. At run step 6.9.1b, the attacker places one bank credit per defender bad publicity into a separate fund they control. They can spend those credits during that run. Later changes in bad publicity do not adjust the amount already supplied. Return the unused balance at step 6.9.6b. The fund is separate from the attacker's credit pool.

## Resolve a trace (§§10.7–8)

The attacker's **link value** is the base link on their identity plus the link from installed cards. Other abilities can refer to that value. A trace compares trace strength with link strength, using open spending in this order:

1. Announce the trace and its stated base strength. Recognise abilities triggered by trace initiation. Process the checkpoint.
2. The defender can decline to spend, or openly commit an affordable amount. Add the amount spent to the base trace strength. An explicit payment of zero still has a cost-paid checkpoint under the payment rules. Declining creates no payment.
3. Knowing that number, the attacker has the same choice of declining or paying. Add the attacker's spend to their link value to obtain link strength for this trace.
4. If trace strength is strictly greater, declare success. Otherwise declare the trace unsuccessful. The appropriate result conditions occur, then the trace completes. A trace instruction with neither a success nor a failure qualifier is conditional on determining *either* result and still checks any other conditions it specifies.

**Example.** A base-two trace with one defender credit spent has strength three. An attacker with link one who spends two ties it and defeats the trace. A separate ability requiring a final trace strength of at least three can still qualify.

## Load, empty and charge (§§10.9–10)

To **load** a card, place the indicated counters on it. A condition for that card being **empty** refers to the type previously loaded by the linked ability on that card. A newly installed card at zero has not yet been loaded. After loading, other effects can add or remove counters of the same type; all count when checking whether any remain. Removing the last counter of a different, unrelated type cannot satisfy this condition.

To **charge**, add one power counter to a card that already hosts at least one. If an instruction offers a choice among cards, select eligible powered cards from that set as targets. If it names one particular card, check whether that card already hosts power when the instruction becomes imminent. If it does not, skip that part of the instruction.

## Identify a mark (§10.11)

The **mark** is one server shared by all abilities referring to a mark. Designation has no inherent reward. When told to identify the mark and there is none, select one of the three centrals with equal probability. For example, roll a fair six-sided die, assigning 1–2 to the hand server, 3–4 to the deck server and 5–6 to the discard server. Identifying again while a mark exists does nothing. The designation is a lingering effect and expires at turn end. There is then no mark until another identification resolves. Count mark-dependent occurrences only after designation. A successful run on the server earlier that turn cannot consume the first successful run on it *as the mark*.

## Sabotage and dividends (§§10.12–13)

To **sabotage N**, the defender chooses which cards in their hand to trash, then takes the remaining number from the top of their deck. If enough cards exist across both zones, exactly N must be trashed. Make all decisions before looking at any selected deck cards. Trash the entire selection simultaneously into the defender's discard facedown. If the two zones combined contain fewer than N, trash all cards in both. For example, with five in hand and two in deck, sabotage four requires at least two from hand. Emptying the defender's deck through sabotage causes no draw loss by itself.

**Dividends N** is a conditional ability on an agenda. When scoring begins, remember its effective advancement requirement and the advancement counters then on it. On resolving the scoring ability, place N agenda counters on the scored agenda per counter above that remembered requirement. With three advancement counters, an effective requirement of two and dividends one, gain one agenda counter even if the requirement changes after leaving the server. Stealing the agenda does not trigger dividends. [Score and victory timing](VICTORY.md)

## Secret bids and psi games (§10.14)

A bid is a secret commitment to spend credits. If one player bids, have that player record a definite number privately. If both bid, each commits without seeing the other's amount. Written numbers or concealed credit tokens work. Choose an amount you can legally spend; zero is always available. Include restricted credits only if their actual spending permission covers this bid.

After selection, continue the ability until it calls for the reveal. Spend the bid immediately upon reveal as a nested cost. There is no intervening choice to retract or reaction before payment. If both bid, a player with multiple payment sources chooses among them after seeing both amounts. If both have payment choices, the active player chooses sources first. Both spends occur simultaneously. Older instructions to spend secretly use the same procedure, and their spent/revealed conditions are recognised at the checkpoint after reveal and payment.

A **psi game** is one instruction. Each player secretly chooses an affordable bid of zero, one or two credits. Reveal both and spend immediately. There is no checkpoint between commitment, reveal and payment. Continue the ability after the payment checkpoint with its matching-bids branch if the numbers agree or its differing-bids branch if they do not. A pair of equal bids satisfies a match regardless of their size. [Pinned rules, chapter 10](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
