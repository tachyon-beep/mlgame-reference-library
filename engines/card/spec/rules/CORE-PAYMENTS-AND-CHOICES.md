# Targets, costs, agendas and information

Choose targets before the instruction becomes imminent. Recheck eligibility when the instruction resolves.

[Preparation and card activity](CORE.md) · [Objects and control](CORE-OBJECTS.md) · [Targets and costs](CORE-PAYMENTS-AND-CHOICES.md) · [Publisher chapter 1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=4)

## Choose and recheck targets (§1.15)

[Interrupted instructions](ABILITIES-REACTIONS.md)

**1.15.1 (a–b)** Count each object or subroutine chosen for the ability as a target, including an individual counter chosen to move. A search can begin without naming a card. Finding a card during the search does not make it a target of the search instruction. When asked to name a server, number, card type, subtype, card name, or one of several effects, let the player choose on resolution. Only objects and subroutines receive target announcements.

**1.15.2 (a–f)** Immediately before an instruction becomes imminent, have each designated chooser announce the targets of their choice in that instruction. Open the interrupt opportunity once announcements finish. Have the player identify the particular card clearly. Pointing out a facedown installed card leaves it facedown and in place. Require a candidate to meet the instruction’s targeting criteria or otherwise be something the instruction can act on. For an object with no zone specified, admit only an installed card or a counter in the play area. A program in grip cannot satisfy an unqualified instruction to trash a program. When one announcement chooses several cards together, apply the rules for effects on sets of cards under §9.12.2. Allow any selection order. Within each announcement require distinct targets and, if the requested count exceeds the eligible pool, choose every eligible target once. Close selection before interrupts. An object that becomes eligible during an interrupt cannot fill a vacant target slot.

**1.15.3** At resolution recheck the announced targets. Skip missing, ineligible, and unfilled targets without choosing replacements. Carry out the remaining possible parts under the Golden Rules. An “if able” instruction requires the whole instruction to be possible (§1.2.3).

**1.15.4** A later instruction of the same ability may follow its chosen card through a move or property change made by that ability without another announcement.

## Calculate and pay a cost (§1.16)

[Installation](INSTALLATION.md) · [Playing a card](PLAY-SEARCH-AND-SWAP.md) · [Paid abilities](ABILITIES.md)

**1.16.1 (a–d)** Before granting a paid effect, require its payer to meet every component together, using cards and counters they control. A cost may also require resolving an effect or satisfying another condition. Disallow an optional interrupt offered to alter or cancel payment, including an attempt to prevent trashing the card spent. Test the proposed payment steps as effects. If a static ability or mandatory conditional interrupt would prevent a step, refuse the payment. Check restrictions before payment and for the proposed payment method. Disallow spending a card whose loss would invalidate the restriction that permits the effect. Ask for an explicit payment declaration even when the final cost is zero. Moving no counters alone does not establish payment.

**1.16.2 (a–f)** Calculate the actual obligation from the current game state, including applicable abilities that change their own cost or costs matching their criteria. Start with the default quantity, apply all increases, then all reductions, and floor the final quantity at zero. Evaluate a calculated quantity at payment. Count the resulting amount as one payment instance for triggers and keep separately imposed additional costs distinct. See [F-014](../coverage/UPSTREAM-FEEDBACK.md) for the cross-reference. 

Before paying a cost containing X, have the payer announce a nonnegative integer satisfying all bounds on X. When inspecting the value of an unpaid cost outside payment, evaluate X as zero. An alternate payment method can satisfy some or all of the obligation. Keep the original cost value when determining how much the alternative covers. 

For an effect that installs and rezzes at a combined discount, the defender splits the whole discount into two nonnegative credit amounts, one for each cost. Choose the split at the start of §8.5.16d, before calculating the install cost. Apply each share to its own cost. For example, suppose installation costs three, rez costs ten, and an instruction gives a combined discount of ten. Allocating two to installation and eight to rez leaves payments of one and two. If the defender has two credits before installation, they can pay the one to install but cannot pay the two to rez. Allocating four to installation wastes one credit of discount.

**1.16.3 (a)** Resolve a checkpoint after payment before resuming the surrounding procedure. A declared payment of zero still opens the post-payment checkpoint.

**1.16.4 (a–d)** Identify whether the cost arises from installing, playing, rezzing, triggering a paid ability, an additional requirement, or a nested choice. This determines which cost-specific rules apply. Include the card’s inherent install, rez, or play cost whenever an ability performs that operation, subject to any exception in the ability. Preserve the instruction’s mandatory or optional character. An instruction requiring installation, rez, or play requires its inherent cost if payable, and the operation fails if the player cannot pay. Allow the player to decline an additional cost on a directed install, rez, or play. On refusal, skip that operation and charge none of its inherent cost. For an action whose entire effect is installing or playing cards, attribute each such card’s install or play payment to taking the original action, even across intervening steps.

**1.16.5 (a–c)** Apply a cost waiver within the scope specified by the ability performing the effect. Remove every component belonging to a named cost type. Collect any applicable cost of a type the waiver leaves in place. A credit-cost waiver removes credits wherever they appear, including in additional costs. Require the remaining noncredit components. Ignoring all costs removes every component, including additions. Treat the resulting payment as zero.

**1.16.6 (a–c)** Installing a card requires meeting its applicable install cost. For a program, resource, or hardware, read the base install cost from that card. For ice, charge one credit per piece of ice already protecting the destination server before the new ice arrives. Assets, upgrades, and agendas have no inherent install cost.

**1.16.7** To play an event or operation, start with the play cost listed on that card.

**1.16.8** To rez an asset, upgrade, or ice, start with the rez cost listed on that card.

**1.16.9** Read the portion before a paid ability’s colon as its trigger cost. Successful payment lets the player proceed to the effect after the colon.

**1.16.10 (a–c)** Include every additional cost imposed on the particular effect in the payment required to initiate it. Even when the underlying effect is compulsory and affordable, allow refusal of an additional cost. Refusal prevents the effect. Require one simultaneous commitment covering the base cost and all additions from every source. If the whole package is unaffordable, spend nothing and deny the effect. If an otherwise costless procedure gains an additional cost, collect it and resolve its checkpoint before starting the ordinary procedure. A payment trigger can therefore resolve before the agenda is scored.

**1.16.11 (a–d)** When an instruction demands payment during resolution, use that nested cost to determine which subsequent effects of the ability apply. In a “may … to” or “may … if you do” instruction, carry out the dependent instructions only when the designated player pays. In an “unless” or “may … if you do not” instruction, carry out the dependent instructions when payment is declined or impossible. Paying skips them. An “if you do” or “if you do not” following an instruction without a preceding “may” supplies no nested cost by itself. Bind “otherwise” to the opposite outcome of the same nested payment. For a pay-to-act instruction it is the unpaid branch, and for an unless instruction it is the paid branch. The word can also accompany an ordinary condition.

## Count points, score and steal (§1.17)

[Victory](VICTORY.md) · [Stealing during access](BREACH-AND-ACCESS.md)

**1.17.1 (a)** Total the agenda points of agendas currently in each player’s score area to obtain that player’s score. Use the higher of the two individual scores for threat. At scores of 3 and 4, threat is 4.

**1.17.2** A score of seven or more awards the win at the next checkpoint. Reaching seven during a procedure sets the timing of the win check.

**1.17.3 (a–f)** Offer the defender scoring in the designated paid ability windows of its turn. Handle the attacker’s steal during access and place the agenda in the corresponding player’s score area. Permit defender scoring only if the agenda’s hosted advancement count reaches its current advancement requirement. Allow an eligible agenda to stay installed. Meeting its advancement requirement imposes no scoring deadline. Scoring uses no click and does not count as taking an action. Require the attacker to steal an accessed agenda when permitted. An additional steal cost permits refusal, and inability to pay it prevents the steal. An effect that moves an agenda directly to a score area changes the score but creates neither a score event nor a steal event. When another card enters a score area as an agenda, count its assigned points without creating a score or steal event.

**1.17.4** Put every agenda into the score area faceup, including one that was facedown immediately before the move.

**1.17.5** When an installed agenda is scored or stolen, end its installed status and return its advancement counters to the bank.

**1.17.6** Mark abilities triggered by scoring as pending after the agenda has entered the defender’s score area.

**1.17.7** Mark abilities triggered by stealing as pending after the agenda has entered the attacker’s score area.

**1.17.8** For an ability triggered by the score or steal, use the advancement count immediately before the event wherever its effects refer to that count.

## Advance a card (§1.18)

[Defender actions](DEFENDER-ACTIONS.md)

**1.18.1** Advancing places a bank advancement counter on the card. The basic action and an ability can each cause an advance.

**1.18.2** Direct placement and moving an existing advancement counter can increase the hosted count without producing an advance event.

**1.18.3** Require an installed agenda or another installed card with permission to advance. Read that permission even while unrezzed. The rules impose no upper count.

**1.18.4** Test current hosted advancement counters for “advanced”. A directly placed counter satisfies this state test.

## Trash a card (§1.19)

[Breach and access](BREACH-AND-ACCESS.md)

**1.19.1** A trash moves the object to its owner’s discard pile. Apply the counter and hosting rules where relevant.

**1.19.2** Offer the attacker the basic trash ability for an eligible accessed card during its single mid-access opportunity, with payment under §7.1.5.

**1.19.3** Track discard and trash as separate events despite their common destination. A trash-prevention effect gives no protection against a discard.

**1.19.4 (a–b)** The trash symbol in a cost calls for trashing the source itself. Identify a trash ability from the trash symbol in its paid trigger cost. For alternative trigger costs, classify actual use from the branch paid. Choosing the other branch produces no trash-ability use.

## Allocate program memory (§1.20)

[Program installation](INSTALLATION.md) · [Memory correction](CHECKPOINTS.md)

**1.20.1** Measure space for installed attacker programs in memory units (MU).

**1.20.2** Start from the identity’s stated MU or four by default. Include applicable increases in the total.

**1.20.3** Apply the installed programs’ effective memory costs continuously. Recheck legality as costs, capacities and installed cards change (§3.9.3).

**1.20.4 (a–b)** Track the restriction and capacity of each source of dedicated MU. Include restricted MU when calculating the numerical memory limit and unused MU. Eligibility to fill a particular unit is a separate question. Test whether every demanded unit can be assigned to an eligible source within its capacity. One program may draw from multiple sources. An impossible assignment requires program trashing under §3.9.3. See [F-012](../coverage/UPSTREAM-FEEDBACK.md) if even an empty rig exceeds the limit.

## Look, reveal, expose or access (§1.21)

[Zones](ZONES.md) · [Access visibility](BREACH-AND-ACCESS.md)

**1.21.1 (a–b)** In public zones track card orientation. Both players may inspect a faceup card. Facedown cards conceal their fronts except where inspection is authorised. A card in a hidden or secret zone has neither faceup nor facedown status. Group facedown cards entering the same zone together through the same effect. Apply the specific host and set-aside grouping rules in §§1.13.7 and 4.8.7.

**1.21.2 (a)** Looking grants inspection of the front only to the authorised viewer or viewers. Preserve the opponent’s information boundary. A controller may inspect their own facedown cards at any time.

**1.21.3 (a)** A reveal shows the front to both players and restores the prior state. Revealing a facedown card preserves its orientation and produces no turn-faceup event.

**1.21.4** When an ability instructs the attacker to expose one or more cards, reveal each eligible card to both players. Only installed, unrezzed cards qualify.

**1.21.5** Distinguish look, reveal, expose and access when recording events and matching triggers.

**1.21.6** An ability’s look or reveal permission persists through the whole ability unless that card changes location first. Apply §7.3.1a separately for access during a breach.

**1.21.7** For an R&D access with mandatory reveal text, keep the card revealed throughout access. Treat the legacy conditional wording as the same static permission and obligation.

**Choosing credits for a restricted payment.** A strength increase costs three credits, including one from a stealth card. The attacker has three pool credits, a credit on a stealth card usable for this ability and a credit restricted to icebreaker abilities. They may spend the stealth credit with two pool credits, or with the other authorized hosted credit and one pool credit. A credit restricted to decoders cannot pay for this increase on a fracter. If the stealth credit is unavailable, the attacker cannot buy the increase. In this example neither hosted credit counts toward the pool, so both survive an instruction to lose all pool credits. If a card explicitly includes its hosted credits in the pool during a run, include them for that duration.

**Losing a credit and paying a credit.** Suppose an ability directs the defender to lose one credit, then gives the attacker a credit if the defender lost it. With one credit the defender must lose it and the attacker gains one. With an empty pool the defender loses nothing and the attacker gains nothing. There is no payment choice or payment-triggered reward in either case. An instruction that expressly requires a payment can also be mandatory. Its use of a cost, and whether the player can decline it, are separate questions. [Five checked examples](../formal/nested-branches/README.md)

**Stealing the winning agenda (§1.17.7).** Suppose the defender may respond when the attacker steals an agenda. Transfer the agenda to the attacker’s score area first. At the following checkpoint, identify the defender’s pending response. If the attacker now has seven points, the game ends before that response gets a window. If the attacker instead has six points and no other ending condition applies, the checkpoint can open the reaction window.
