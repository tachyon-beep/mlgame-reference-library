# Potential feedback for the Null Signal Games rules team

These notes refer to [Comprehensive Rules v26.03](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf). Entries distinguish requests for editorial alignment from cases requiring a choice between unresolved game outcomes. Witnesses are hand-derived. Nothing has been sent upstream.

## F-001 — Outer ice disappears before the first approach

**Classification:** editorial alignment candidate, with a playable witness. The detailed timing sequence supplies the likely intended play. The overview gives a different test. No change to game balance is proposed.

**Position.** HQ has two protecting ice. The outermost is a rezzed Pop-up Window at strength zero; the inner ice remains installed. The Runner has Self-modifying Code installed, Parasite in the stack, sufficient credits and memory, and no interfering restrictions. These card texts are available in the [versioned card corpus](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards).

1. Run HQ. Step 6.9.1d establishes the Runner’s position at the outer ice.
2. In the paid window at 6.9.1e, use Self-modifying Code to install Parasite on the rezzed outer ice. Parasite trashes its zero-strength host. Hosting cleanup does not move the Runner. Rules 6.2.4, 6.2.7e and 10.3.1i leave the Runner in the now-vacant outer position.
3. At 6.9.1f that position contains no ice. Proceed to Movement. Step 6.9.4a passes no ice, 6.9.4b opens a paid window, and 6.9.4c offers withdrawal before the Runner approaches the inner ice.
4. Reading 6.3.5 alone, the server still has protecting ice, so the Runner would be placed at the now-outermost ice and proceed directly to Approach. The inner ice’s approach and rez opportunity would occur before that withdrawal decision. This difference is observable to both seats even if the Runner ultimately continues.

**Suggested feedback.** Could §6.3.5 refer to the position established at §6.9.1d and branch on whether it still contains ice after §6.9.1e, as §6.9.1f does? That would preserve the detailed timing and remove the apparent second assignment of position. The shorthand in §11.4(1)(f) already asks about the Runner’s position. The prior search of the pinned card-rulings corpus for initiation-phase wording and a public search for the two rule numbers yielded no ruling on this specific divergence.

**Control.** With both ice still installed and the Runner still in the occupied outer position, both descriptions select Approach. The gap requires the visible change during the initiation window.

## F-002 — Dedicated Neural Net gives conflicting selection instructions across public records

**Classification:** legacy ruling metadata. The v26.03 baseline is determinate. In the pinned card-data corpus the 2017 Legwork answer describes preselecting a set of hand cards and allowing the Runner to order their accesses. Its verification flag is false. Section 7.3.4b instead has the Corp select a candidate each time the Runner requests a hand access. [Legacy entry](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/dedicated_neural_net.json)

**Witness.** Use Legwork on HQ with Dedicated Neural Net scored, unequal secret bids, three eligible cards in hand and no root choices. Include an agenda and a non-agenda. The first different decision is visible before any card is revealed. Under §7.3.4b the Corp designates just the first hand card. Under the legacy answer the Corp designates all three and the Runner chooses which facedown member to access first. This changes who controls access order even though the number of hand accesses agrees. With one eligible hand card and one selection the two traces yield the same first card.

**Suggested feedback.** Mark that answer as historical or superseded and point readers to §7.3.4b. No new game ruling is needed.

## F-003 — Does Counter Surveillance emit a breach-complete event?

[Executable comparison and control](../formal/rulings/README.md)

**Classification:** narrowly scoped clarification candidate. The normal breach is explicitly replaced. The remaining question is which events its substitute procedure emits. Section 7.1.10 imports the normal breach procedure with two stated exceptions. That procedure includes steps recognising breach beginning and completion (§§7.5.1, 7.5.7). The card instructs the Runner to access cards. It gives no separate explicit instruction to breach. The wording in §7.1.10 describing the card as not mentioning a breach also sits awkwardly with the replacement wording in the pinned card text. [Counter Surveillance](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/counter_surveillance.json) · [Aumakua](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/aumakua.json)

**Witness.** Install Aumakua, have one tag and at least one credit, and successfully run HQ using Counter Surveillance. HQ has one operation with no trash cost and an empty root. Pay one, choose one, and access the operation. No exposure, steal or trash occurs. Both readings agree on all choices through that access. If the replacement borrows only the selection/access machinery, it finishes without a breach-end condition and Aumakua gains zero counters. If the procedure includes §7.5.7 with its normal event, Aumakua gains one. A normal successful HQ run accessing the same operation supplies the positive control: it finishes a breach and awards one counter.

**Suggested question.** Does completing the access procedure under §7.1.10 satisfy Aumakua’s breach-completion condition? If the event is suppressed, specify whether both breach boundary events are omitted. If it is emitted, state that the substitute procedure itself counts as a breach. The indexed rulings for these cards address insufficient payment and ordinary accesses, respectively. Neither resolves this combination. This is a hand-derived candidate for clarification, not a claim about the intended answer.

## F-004 — When is a new remote created during installation?

**Classification:** editorial timing discrepancy. Section 4.6.8b describes creating the server by declaring the destination. The install procedure separates declaration (§8.5.16b) from creation and installation (§8.5.16e). A cost-paid checkpoint lies between them at §8.5.16d. The default price for the first protective ice is zero, which can be paid (§§1.16.1d, 8.5.11a). Section 9.11.2a explicitly uses installation as its example of an instruction with a checkpoint at that step.

**Witness.** The Corp is Near-Earth Hub: Broadcast Center, has already taken its mandatory draw, has an empty R&D and has created no remote this turn. Spend a click to install a piece of ice protecting a new remote. Assume no cost modifiers, replacement effects or other triggers. The identity requires a draw on the first remote creation this turn. [Identity text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/near_earth_hub_broadcast_center.json)

- Under the **declaration reading**, creation occurs at b. Its trigger becomes pending at the cost-paid checkpoint at d. The resulting draw from empty R&D ends the game with the ice still in the installation process.
- Under the **detailed procedure**, b declares the intended destination. At d there is no creation trigger to resolve. Step e creates the remote and installs the ice; the subsequent checkpoint recognises the trigger. The draw still ends the game, but the ice is installed and installation has completed.

The distinguishing observation is whether the ice became installed before the mandatory identity draw. The same winner under both readings would mask the discrepancy in a results-only test. As a control, install into an existing remote: neither reading creates a server or triggers the draw.

**Suggested feedback.** Could §4.6.8b say that the Corp *declares a new remote as the destination* and refer to §8.5.16e for creation? Use e for the baseline. The install-in-progress protection in §§8.5.9 and 10.3.1h preserves an existing destination through cleanup; it does not say when a new remote’s creation trigger fires. The pinned rulings search and targeted public search did not locate a decision addressing this ordering.

## F-005 — Hosted objects at the cost-paid checkpoint for a forfeited source

**Editorial scope.** Section 9.5.5 expressly reserves hosted objects for a paid ability when its trigger cost forfeits its source. Section 9.5.7b places a checkpoint after payment, before the first instruction becomes imminent and the ability starts resolving (§9.1.2b). For an uninstalled host, §10.3.1g explicitly exempts objects reserved under §9.5.5. The parallel score-area cleanup in §10.3.1f omits that exception. Sections 1.13.13 and 8.2.5 also prescribe cleanup on the agenda’s departure.

**Synthetic witness.** Give a scored agenda one agenda counter and a paid ability whose cost forfeits that agenda and whose effect gains one credit per counter hosted on it. Activate it with both players below the victory threshold. At payment, set the counter aside. At the cost-paid checkpoint, applying f literally trashes the counter before the ability can count it, yielding zero credits. Honouring the reservation through that checkpoint yields one credit, followed by cleanup. The Reconstruction Contract example under §9.5.5 explicitly preserves counters across payment in the uninstall case. This fixture tests the forfeit branch the rule specifies. The pinned card-data search did not identify a printed card with this combination.

**Suggested edit.** Extend the set-aside exception in g to f, and state in §9.5.5 that the reservation runs from payment through resolution. The detailed ability rule supports retaining the counter for the baseline. No tournament outcome or published ruling is claimed.

## F-006 — Does the encounter retry a prevented subroutine?

[Executable comparison and control](../formal/rulings/README.md)

**Playable witness.** At turn start the Runner uses Tracker to choose HQ. HQ is protected only by a rezzed Ice Wall. The Runner uses Tracker’s paid ability to run HQ, encounters the ice and leaves its single subroutine unbroken. No other effect applies. At the whole-subroutine interrupt window Tracker prevents that subroutine from resolving. Section 9.8.10b skips the remaining steps before even the first instruction becomes imminent. The subroutine remains unbroken (§9.8.5). [Tracker](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tracker.json) · [Ice Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ice_wall.json)

**First different step.** Section 6.9.3d returns to c, whose eligibility test asks whether an unbroken subroutine has yet resolved this encounter. A fresh evaluation finds the same subroutine eligible. Tracker’s first opportunity is spent (§9.9.5a), so a second attempt ends the run. An ordered pass that consumes the attempted subroutine (§9.8.7b) instead finishes the encounter and reaches movement. As a control, run the same server using a basic action. In both readings Ice Wall ends that run on the first attempt.

**Suggested question.** After prevention at §9.8.10b, should §6.9.3c advance past that subroutine while retaining its unbroken and unresolved status for other card effects? If so, specify selection or attempted resolution as the encounter-loop bookkeeping event. The pinned corpus has no Tracker ruling record and our public search located no publisher decision settling this retry. Keep both traces visible pending clarification.

## F-007 — Does uniqueness cleanup reach an unrezzed copy?

**Editorial alignment.** Section 10.1.1 introduces uniqueness as a limit on active cards, but its next sentence directs trashing any other card sharing the newly active card’s name. Inactive Corp cards retain that name (§1.8.4b). The checkpoint predicate at §10.3.1d requires at least two active unique cards of the same name and selects only among them. The latter gives a determinate procedure.

**Witness.** Install one Caprice Nisei in the root of HQ and a second in the root of R&D. Both are unrezzed. In a legal rez window, pay two credits to rez the HQ copy. At the next checkpoint after activation only the HQ copy is active (§1.8.3c). Applying §10.3.1d leaves the R&D copy installed facedown. Reading the trash instruction of §10.1.1 without the active qualifier removes that second copy, changing both the board and what the Runner can infer about it. For a control, proceed from the checkpoint with both installed and later rez the R&D copy. Now there are two active copies and the older HQ copy is trashed. [Caprice Nisei, pinned card](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/caprice_nisei.json)

**Suggested edit.** Qualify the other copies in §10.1.1 as active and refer to §10.3.1d for selection. Use the checkpoint predicate for the baseline. The pinned Caprice rulings discuss rez timing for its run ability. Our publisher search did not locate a separate ruling on this wording. [Caprice rulings](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/caprice_nisei.json)

## F-008 — Where does a new subroutine enter Street Magic’s declared order?

[Executable comparison and control](../formal/rulings/README.md)

**Chapter 9 follow-up.** Street Magic fixes the Runner’s chosen resolution order before the first subroutine fires (§9.8.7d). During the encounter, a new subroutine starts unbroken (§9.8.4b). Sections 9.8.2–3 place it on the ice, but §9.8.7d gives no insertion procedure for the previously declared resolution order. The pinned historical ruling confirms the initial declaration and discusses only the subroutines present at that time. [Street Magic ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/street_magic.json)

**Witness.** The Runner has Street Magic installed and encounters NEXT Opal with Sub Boost hosted on it. Opal is the only rezzed NEXT ice. Amazon Industrial Zone is rezzed in the protected server. The Corp has sufficient credits, NEXT Bronze and an installable asset in HQ. The Runner leaves both subroutines unbroken and declares the install first and the run-ending subroutine second. With the install, the Corp installs Bronze protecting the same server. Amazon Industrial Zone rezzes it during the ensuing reaction. Opal gains a second installation subroutine before the encounter loop selects its next subroutine. [Pinned card texts](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards)

**First different decision.** In ordinary order, §9.8.3d places the extra install before the Sub Boost subroutine in §9.8.3e. If the new entry is inserted there, the Corp may install the asset. If the referee finishes the remaining declared list first, the run ends and that option never appears. Declining to rez Bronze is a control with the same declared order and no new entry.

**Suggested question.** When an unbroken subroutine first exists after the §9.8.7d declaration, who places it relative to the outstanding declared entries, and when? Both the Runner’s declaration and the ice’s ordinary order are known. Their interaction here needs clarification.

## F-009 — Which ice may the Corp rez in the approach window?

**Chart edit.** In §11.4(2)(b) the additional rez permission is expressed without identifying its target. Sections 6.4.3, 6.9.2b and 9.2.7e all identify the approached ice. The R symbol supplies the ordinary non-ice permission separately.

**Witness.** Install two unrezzed copies of Ice Wall protecting HQ. Give the Corp enough credits for either and assume no other rez effects. When the Runner approaches the outer copy and passes priority, the Corp can rez the outer copy. Offering the inner copy as a second legal target at this step changes the Corp’s action menu and lets it reveal a defence early. If the Runner reaches the inner copy still unrezzed, that copy becomes eligible at its own approach window.

**Suggested edit.** Specify the approached ice as the additional rez target. The detailed clauses settle play. [Publisher rules](https://rules.nullsignal.games/)

## F-010 — Movement after the encountered ice has left play

**Chart edit.** Section 11.4(4)(a) tests the phase from which Movement was reached. Section 6.9.4a tests whether ice occupies the Runner’s position. Arrival from Encounter alone cannot establish a pass event. Section 8.5.10 explicitly handles passing the vacated position.

**Witness.** Run HQ with Bravado. Its only protecting ice is a rezzed Ice Wall with no advancement counters. The Runner has Hippo available for its first qualifying break this turn and a breaker that fully breaks Ice Wall. Use Hippo to trash Ice Wall during the encounter. Finish the open paid window and enter Movement under §§6.2.7c and 8.5.10. At §6.9.4a the position is vacant, so there is no ice-pass event. Jack out at §6.9.4c. Bravado awards **6 credits**. Counting a pass because Movement followed Encounter would award **7**. As a control, decline Hippo, pass the broken ice normally and jack out. Bravado awards 7. Section 1.12.6 counts actual historical passes even when ice later leaves play, which is why trashing before or after the pass matters. [Bravado](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/bravado.json) · [Hippo](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hippo.json)

**Suggested edit.** Test occupancy at the pass step, as §6.9.4a does. F-001 concerns an earlier branch, before the first approach. Here both traces enter Movement from Encounter and diverge only when recognising the pass.

## F-011 — A central selection limit and a completed-access count can differ

**Chart edit.** Section 11.5(3) describes determining the number of accesses. Section 7.5.3 sets the maximum number of candidate choices from the hand or deck. Section 7.3.5 fixes that limit at breach start. Sections 7.3.5c and 7.3.6 distinguish a selection from a performed access.

**Witness.** Legwork breaches HQ with an empty root and only Bacterial Programming in hand. The Runner starts at zero points and steals it on the first access. The selection limit was three at step (3). If the Corp uses the agenda’s ability to add two ordinary operations from R&D to HQ, both become candidates (§7.4.6b) and the Runner accesses both. If the Corp declines, the breach ends after one access. These continuations have the same state at step (3) and different final counts. A referee that fixes the actual number at one there would incorrectly skip the second selection in the first branch. [Legwork](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/legwork.json) · [Bacterial Programming](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/bacterial_programming.json)

**Suggested edit.** Label this step as setting the random access limit. The candidate loop then determines how many accesses occur.

## F-012 — A memory reduction can leave no set of programs that restores legality

**Ruling requested.** The tagged Runner has the ordinary 4 MU, only Consume installed (0 MU), and no other memory effects. The Corp starts its action phase with three Bad Times in HQ, three clicks and twelve credits. Each play costs four and reduces the limit by two until the end of the turn. After the first two plays the limits are 2 and 0. Consume remains legal. The third play takes the limit to −2 if the reductions stack arithmetically. Section 1.1.3 permits signed quantities in general. Sections 1.20 and 3.9.3 specify no floor here. [Bad Times](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/bad_times.json) · [Consume](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/consume.json)

**First difference.** At the next checkpoint §3.9.3c requires trashing programs until their total cost fits. Keeping Consume and trashing Consume both leave a total cost of zero, above −2. Section 10.3.1e tests the legality of the remaining objects, which might permit removing the last program by vacuity, while the numerical postcondition in §3.9.3c still fails. Partial performance under §1.2.4 does not specify whether trashing a card that frees no memory counts as progress. A referee that floors the limit at zero keeps Consume installed. One that removes every program puts it in the heap. Simply enumerating numerically legalizing choices yields none. Which limit should a subsequent calculation see, does Consume move, and how does step e complete?

**Control and prior ruling.** Stop after two plays with Consume and Corroder (1 MU) initially installed. Only Corroder must leave at the second checkpoint. That matches the ordinary Bad Times example under §10.3.1e. The pinned legacy FAQ entry lets the Runner choose which memory source loses MU. This witness has a single source. The entry is marked unverified by NSG, and we found no published decision about reducing that single source below zero. The recovered BND-01 design note independently identifies the no-legalizing-set case as an implementation limit. [Card ruling record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/bad_times.json) · [Comprehensive rules](https://rules.nullsignal.games/)

The [executable memory comparison](../formal/rulings/README.md) checks all 16 bounded positions against the recovered arithmetic and checkpoint choice operators.

## F-013 — The basic advance action creates a host relationship

**Editorial scope.** Install Hostile Takeover. With one click and one credit, take the basic advance action under §5.2.6f. Sections 1.18.1 and 1.18.3 permit placing an advancement counter on the installed agenda. Under §1.13.1 that placement creates a host relationship. Section 1.13.6, read literally, requires a card ability to create or permit it. Section 9.1.1b and §5.2.6a identify the source here as a basic action. No card ability supplies the permission. A universal card-ability check would reject the placement. The advance procedure instead leaves one counter on the agenda.

**Suggested edit.** Qualify §1.13.6 to account for placement explicitly authorized by the rules. Its restrictions on installing a card onto another card can then be applied in their intended context.

## F-014 — The additional-cost pointer leads to nested costs

**Editorial cross-reference.** On PDF page 16, §1.16.2b points readers to §1.16.11 for additional costs. Section 1.16.10 covers additional costs, including simultaneous payment in §1.16.10b. Section 1.16.11 covers nested costs.

**Witness.** Use the §1.16.10b example of Obokata Protocol, Ben Musashi and Predictive Algorithm. With six cards in grip, one available credit, and no prevention, the Runner cannot pay any part of the steal cost. With two credits the Runner may accept both damage costs and pay both credits to steal. Looking up a nested choice would miss the rule against partial payment. Change the pointer to §1.16.10. The recovered RAW-01 note independently identifies the same citation error.

## F-015 — Neutral identities and an unbounded influence limit

**Editorial correction, §§2.12.1–2, 2.13.1–3 and 1.4.1,5.** Null Signal lists Ampère under Neutral. The published identity shows a 45-card minimum and ∞ influence. Its abilities specify singleton construction and an exception for faction agendas. Neither assigns one of the ten factions or a finite influence budget. Section 2.13.3 says every identity has a faction. Section 2.12.1 describes the limit as a number, and §1.1.3 describes game numbers as integers. The card itself settles which interpretation the validator needs. [Publisher card face](https://nullsignal.games/wp-content/uploads/2022/11/33128-oemignskk7.png) · [Publisher release catalogue](https://nullsignal.games/blog/parhelion-is-out-now/) · [Pinned card data](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ampere_cybernetics_for_anyone.json)

**Witness.** Select Ampère as the Corp identity. A strict ten-faction validator rejects the identity before any cards can be added. A reader that substitutes zero for the unbounded limit rejects even a singleton Hedge Fund plus a singleton Biotic Labor on the influence test (Biotic Labor has positive influence). These are partial deck-construction checks. Minimum size, agenda points and singleton limits still apply independently. As a control, a factional identity with a printed finite limit rejects a deck exceeding that limit by one. The recovered `StandardIdentityFactionValid` and `InfluenceLimitMetadataValid` reproduce the overly narrow input contracts. [Biotic Labor](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/biotic_labor.json)

The complete-deck comparison admits Ampère with 45 cards and 20 agenda points against both Nova and the Professor. Restoring numeric zero for infinity rejects the legal Ampère–Nova setup. Adding one influence to the Professor deck independently changes its admission result. [Configurations and receipt](../formal/admission/README.md)

**Suggested edit.** Explicitly allow an identity with no faction and define ∞ as imposing no upper bound on total influence. Keep out-of-faction eligibility, printed copy limits and card-specific exceptions in force. This also gives a reader an unambiguous interpretation for Nova Initiumia. [Nova’s record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/nova_initiumia_catalyst_impetus.json)

## F-016 — Baba Yaga has no printed interface ability

**Editorial correction, §§3.9.5a,e.** Both clauses describe interface abilities as a characteristic of all icebreakers. Baba Yaga has the printed subtypes icebreaker and AI and strength 0. Its own text permits hosting and grants it the paid abilities of hosted icebreakers. Neither printed ability has an interface flag. NSG’s card text update and the pinned card record agree. [Publisher rules, p. 29](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=29) · [Publisher card text, p. 9](https://nullsignal.games/wp-content/uploads/2022/12/Null-Signal-Games-Netrunner-Card-Text-Updates-v22.12.pdf#page=9) · [Baba Yaga](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/baba_yaga.json)

**Witness and control.** The Runner encounters an unadvanced, rezzed Ice Wall with only an empty Baba Yaga installed. At §6.9.3b Baba Yaga supplies no interface ability. In the control the Runner installs Corroder on Baba Yaga before the run and has two credits available at the encounter. Using the abilities gained by Baba Yaga, spend one credit to raise its strength from 0 to 1, then one to break Ice Wall’s barrier subroutine. Corroder also retains its own abilities. The first observable difference is which abilities appear on Baba Yaga. The recovered `PrintedIcebreakerInterfacesValid` would already reject the genuine card at catalog admission because its printed ability sequence contains no interface flag. `ProgramChecks3` positively enforces that rejection for synthetic metadata. [Corroder](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/corroder.json) · [Ice Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ice_wall.json)

**Suggested edit.** Say that icebreakers typically have interface abilities and can gain them from other cards. Keep the timing, targeting and strength gates on actual interface abilities. The published card text settles play.

## F-017 — Does the general move rule reveal a found card before the deck is shuffled?

**Editorial timing.** An attribute-restricted move out of a hidden zone requires a prior reveal under §4.1.2a. Its only express exception concerns installation. Finding a matching card during a deck search actually moves that card to Set Aside under §§4.8.2, 4.8.4 and 8.7.2. Section 8.7.2c gives a different disclosure time and condition. Apply the specific search procedure for the baseline. [CR v26.03, pp. 30, 36, 61](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Witness.** After a Runner turn without a successful HQ run, the Corp legally plays Digital Rights Management and finds an agenda in R&D with other cards remaining. Reading §4.1.2a in isolation, the Runner sees the agenda before it leaves R&D. Under §8.7.2c it leaves R&D facedown, the Corp shuffles, and the Runner first sees the agenda when the operation resumes. Its eventual arrival in HQ agrees. A reveal leaves the card's face status unchanged (§1.21.3a), so comparing only zone and orientation would miss the difference. The pinned Digital Rights Management ruling addresses its first-turn play restriction. [Card](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/digital_rights_management.json) · [Ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/digital_rights_management.json)

**Controls and edit.** Failing to find an agenda leaves nothing to reveal on either reading. For an ordinary move, the Clone Suffrage Movement example under §4.1.2a still reveals a facedown operation in Archives before it is added to HQ. For a search without a reveal instruction, Consulting Visit finds a playable operation. Its identity becomes public when played, but the search itself supplies no reveal under §8.7.2c. Add a search exception to §4.1.2a referring to §8.7.2c, scoped to moving found cards into Set Aside. [Consulting Visit](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/consulting_visit.json)

## F-018 — Which server does Lotus Haze exclude when moving an upgrade?

**Clarification request.** Section 4.6.6j names the ability source's server, a server chosen for a linked ability, and the attacked server as reference points for “another server.” Lotus Haze's paid ability is on an agenda in the Corp's score area. Its sentence identifies a rezzed upgrade to move and naturally reads “another” relative to that upgrade. Scoring previously changed the agenda's zone and made it a new object (§1.12.1). Neither this paid ability's trigger cost nor its effect moves the agenda, so §4.6.6i supplies no retained server from scoring. The archived rules corpus has no card-specific Lotus Haze ruling entry. [Lotus Haze](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/lotus_haze.json) · [CR v26.03, pp. 10, 34](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Witness.** The Corp has a scored Lotus Haze with a counter and a rezzed Crisium Grid in the root of HQ and no other region in R&D. No other effects or root restrictions interfere. During a paid window in a run on R&D, the Corp wants to spend the counter and move the upgrade into the root of R&D. Taking the upgrade's current server as the reference permits the move. Invoking the literal run fallback excludes R&D. The distinction changes where the upgrade can be before the run becomes successful. In a paid window outside a run, the natural reading still permits HQ to R&D while the three listed cases yield no usable reference. No claim about tournament practice is needed. [Crisium Grid](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/crisium_grid.json)

**Control and question.** During a run on HQ with the upgrade still in HQ, both the moved-upgrade reading and the run fallback permit moving it to R&D. Could §4.6.6j or Lotus Haze's own wording expressly anchor this movement to the upgrade's originating server? The recovered Section4 operators classify source, linked choice and run cases, leaving the moved object's server unrepresented. This is a request to clarify the referent, not a proposed change to which servers can host upgrades.

The [executable menu comparison](../formal/rulings/README.md#f-018--which-server-does-the-paid-move-exclude) checks the differing run, matching run and outside-run positions on the recovered server-reference operators.

## F-019 — Turn ownership and first mid-access priority (§§5.1.1, 9.2.10a)

**Editorial correction.** Section 5.1.1 describes the turn owner as receiving priority first during priority windows. Section 9.2.10a gives mid-access priority only to the Runner. These players can differ.

**Playable witness.** During the Corp’s own paid window at §5.6.2a, the Corp scores a legally advanced agenda with Gang Sign installed. The Runner breaches HQ and accesses the only card in HQ, PAD Campaign. Give the Runner four credits to pay its trash cost. At §7.2.2 the Corp remains the active player. The Runner receives priority directly and can pay four to trash PAD Campaign. Giving the Corp first priority instead inserts a spurious Corp reception and associated §9.2.4e checkpoint. On a normal Runner-turn run accessing the same card, both descriptions give the Runner first priority. [Gang Sign](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/gang_sign.json) · [PAD Campaign](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/pad_campaign.json)

**Suggested edit.** Qualify §5.1.1 by referring to each window’s recipient rule, or explicitly except mid-access windows. Section5’s TurnFirstPriority5 returns the turn owner unconditionally. Section9’s NewPriorityWindow9 selects Runner specifically for MidAccess, preserving the correct rule at actual window creation. This is separate from the older paid mid-access use-marker repair.

## F-020 — Card-directed discards outside the discard phase (§§5.5.2, 9.8.3d)

**Editorial correction.** Section 5.5.2 defines discarding only as movement during the player’s own discard phase when they exceed their maximum hand size. The §9.8.3d Ashigaru example explicitly discards during an encounter, even with just three cards in HQ. The example and Utopia Shard decide the play under §1.2.1.

**Playable witness.** In an encounter on the Runner’s turn, the Corp has three in HQ and the Runner has an installed Utopia Shard. Break the first of Ashigaru’s three subroutines, then trash the Shard to use its paid ability. The Corp discards two random cards facedown to Archives. Ashigaru now has one subroutine, already broken. Treating §5.5.2 as a permission gate leaves three in HQ and two unbroken subroutines. As a control, decline to use the Shard. The two unbroken subroutines remain. The Runner trashes the Shard as a cost, and that trash is distinct from the two Corp discards. [Utopia Shard](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/utopia_shard.json) · [Ashigaru](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ashigaru.json)

**Suggested edit.** Define the verb as moving a card from hand to its owner's discard pile when instructed to discard. Specify the ordinary maximum-hand-size discard in §5.5.4. Preserve the §5.5.2a destination face and the distinction from trashing in §§5.5.2b and 1.19.3. Section5.DiscardStep5 models the ordinary turn step and is correctly guarded there. Reusing that timing guard for every discard effect would reject the printed example.

## F-021 — Superseded MirrorMorph ruling (card data and legacy release notes only)

The April 2019 Downfall notes and their pinned JSON entry answer yes when asked if MirrorMorph can take a bonus action after a Terminal operation as its third different action. The July 2019 publisher correction addresses that exact situation and allows only the credit. In v26.03 §5.4.3c marks the terminated action complete, §5.4.3d prohibits actions during the ending reaction window, and §5.4.3e then enters Discard. The corpus labels the old entry unverified. Link it to the superseding notice or mark it obsolete to prevent it being presented as current. No new rules-team ruling is needed. [Original release notes](https://nullsignal.games/products/Downfall/DFReleaseNotes/) · [Pinned ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/mirrormorph_endless_iteration.json) · [Publisher’s express July correction](https://nullsignal.games/blog/cr-1-3-update/)

For a controlled reproduction, give the Corp sufficient credits, rezzable or installable cards as needed, and both IPO and Hedge Fund available. As MirrorMorph, take basic Draw, basic GainCredit, then basic Play for IPO. The identity can gain a credit and cannot take another action. If Hedge Fund replaces IPO, the third action is still different from the first two and the identity may take a fourth, different action, e.g. a legal discounted basic install. The recovered ordinary scheduler samples no Terminal actions. Its forced-ending relation separately preserves completion records and disallows actions while ending.

## F-022 — Repeat access during a second breach of the deck

Shiro causes an R&D breach before the Runner reaches Hudson 1.0. The Runner accesses operation A and leaves it on top. At Hudson the Runner loses a click to break one subroutine. Seidr Laboratories can place operation B from Archives on top of A. Hudson’s other subroutine resolves. The run succeeds and the ordinary R&D breach begins. It has an empty root and its own one-card selection allowance.

1. If Seidr declined its placement and A is still on top, may the Runner access A again? Section 7.4.2b refers to other cards. The §7.3.6 example treats the prohibition as applying after one actual access. Section 7.4.3 excludes a selected object for the duration of its breach.
2. **Only if A remains eligible**, does initial candidate selection skip the now-prohibited B to reach A? Section 7.4.1c starts with the top card. Section 7.4.7a describes searching for the first eligible card after changes during the breach. No such change has occurred in the second breach.

The 2022 Psych Mike ruling establishes the control. Break both Hudson subroutines and decline Seidr. If both breaches access A, Psych Mike can pay two credits when this first successful R&D run ends. With the Hudson limit active, the payout would distinguish the one-access and two-access readings. [NSG-verified Psych Mike ruling, updated 21 June 2022](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/psych_mike.json)

The first question can settle the example without needing the second. Breaking both Hudson subroutines instead leaves B accessible under every reading. We found no publisher decision settling this combination. The fixture checks the distinct initial menus using an explicit premise for each reading. The connected check also executes both encounters, tracks the same physical deck card across both breaches, and compares the public one- or two-credit payout. [Connected run and result matrix](../formal/central-repeat/README.md) [Position, sources and controls](../formal/DECK-TOP-ELIGIBILITY.md) · [TLA+ comparison](../formal/breach/RepeatDeckAccessMC.tla)

## F-023 — Comparing two ice while an inward position is vacant

**Definition clarification for §§4.6.9c and 6.2.3.** HQ has outer ice and a rezzed inner Pop-up Window. R&D has one ice. The attacker encounters Pop-up Window and uses Self-modifying Code to install Parasite on it. At strength zero it is trashed. Under §6.2.4 the attacker still occupies the vacant inner position. Compare the surviving outer HQ ice with the sole R&D ice.

- Counting inward **pieces of ice** under §4.6.9c gives zero on each side. The ice match.
- Counting inward **positions** under §6.2.3 gives one at HQ and zero at R&D. They differ.

Before the trash the two comparisons both reject the match. After the attacker leaves the retained position both accept it. The reviewed printed abilities have no demonstrated choice between the two targets during that interval. Should comparisons between servers consistently count positions, including retained vacancies? The answer would define what a referee should report about this board. [Printed-card sequence and rulings reviewed](../formal/objects/ICE-POSITION-REVIEW.md) · [Executable comparison and controls](../formal/objects/README.md#comparing-ranks-with-a-vacant-protecting-position)

## F-024 — The Cleaners in the static value example

**Editorial correction, §9.4.5.** The example pairs Flare with The Cleaners to illustrate preserving the unpreventability of two damage when the amount rises to three. It calls the increase a static ability. The pinned card text makes it a conditional interrupt, and §9.9.7a of the same rulebook explicitly triggers two copies in an interrupt window. [Pinned card record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/the_cleaners.json)

With one scored copy and Flare’s unpreventable damage imminent, the written example gives the right final amount. The procedural difference is observable before damage resolves. A continuous modifier would already contribute to the expected amount; the printed interrupt instead has an instance that must be handled in the interrupt window. Could the example use a genuinely static modifier, or describe the value-preservation rule with an anonymous static effect? The pinned text and §9.9.7a settle how to play the card. No ruling on the outcome is required. [Source and proof scope](../formal/static/README.md)

## Resolved locally

**Draw shortage.** Daily Business Show with one card remaining in R&D ends play at the set-aside step. Keep the [derivation](README.md#ruling-triage) and the case as a regression witness. It does not require a question to the rules team.

## F-025 — Political Graffiti on an agenda exchanged between score areas

**Ruling requested.** A tagged Runner has an agenda in their score area. The Corp has a printed two-point agenda with Political Graffiti hosted on it as a condition counter. Both players are below the victory threshold. The Corp uses Exchange of Information to swap those agendas. After the swap, is the Runner's newly received agenda worth one point with Political Graffiti still hosted, or two points with the event in the heap?

Section 8.8.4c retains hosted objects on their respective agendas. Sections 1.13.13 and 10.3.1f exempt this move from ordinary host-departure cleanup. Each score area is a separate zone. Section 10.1.4 ends a card-to-counter conversion when that counter changes zones and directs the reverted card to be trashed. Does the special rule for the swap also preserve the conversion? The ordinary agenda counter in the §1.13.13 example has no card to revert to. Both readings retain that ordinary counter. [Pinned v26.03 rules](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Card texts and ruling search](../formal/chapter-one-audit/control.md#exchange-of-information-and-political-graffiti)

The historical Turntable guidance supports retaining hosted objects generally. The archived Political Graffiti ruling establishes its point modifier while it is hosted. Neither source explicitly addresses conversion expiry during this swap. The recovered transfer proof checks that the host relationships survive its relocation operator. Its bounded score-transfer fixture uses ordinary counters without physical card identities. A converted event adds a separate lifetime obligation. [Transfer proof](../formal/hosting/SCORE-PROOF.md)

The [paired model and receipt](../formal/rulings/GRAFFITI-SWAP.md) reproduce both score totals, the event’s location, and an ordinary counter remaining hosted in both branches.
