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

**Playable witness.** At turn start the Runner uses Tracker to choose HQ. HQ is protected only by a rezzed Ice Wall. The Runner uses Tracker’s paid ability to run HQ, encounters the ice and leaves its single subroutine unbroken. No other effect applies. At the whole-subroutine interrupt window Tracker prevents that subroutine from resolving. Section 9.8.10b skips the remaining steps before even the first instruction becomes imminent. The subroutine remains unbroken (§9.8.5). [Tracker](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tracker.json) · [Ice Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ice_wall.json)

**First different step.** Section 6.9.3d returns to c, whose eligibility test asks whether an unbroken subroutine has yet resolved this encounter. A fresh evaluation finds the same subroutine eligible. Tracker’s first opportunity is spent (§9.9.5a), so a second attempt ends the run. An ordered pass that consumes the attempted subroutine (§9.8.7b) instead finishes the encounter and reaches movement. As a control, run the same server using a basic action. In both readings Ice Wall ends that run on the first attempt.

**Suggested question.** After prevention at §9.8.10b, should §6.9.3c advance past that subroutine while retaining its unbroken and unresolved status for other card effects? If so, specify selection or attempted resolution as the encounter-loop bookkeeping event. The pinned corpus has no Tracker ruling record and our public search located no publisher decision settling this retry. Keep both traces visible pending clarification.

## F-007 — Does uniqueness cleanup reach an unrezzed copy?

**Editorial alignment.** Section 10.1.1 introduces uniqueness as a limit on active cards, but its next sentence directs trashing any other card sharing the newly active card’s name. Inactive Corp cards retain that name (§1.8.4b). The checkpoint predicate at §10.3.1d requires at least two active unique cards of the same name and selects only among them. The latter gives a determinate procedure.

**Witness.** Install one Caprice Nisei in the root of HQ and a second in the root of R&D. Both are unrezzed. In a legal rez window, pay two credits to rez the HQ copy. At the next checkpoint after activation only the HQ copy is active (§1.8.3c). Applying §10.3.1d leaves the R&D copy installed facedown. Reading the trash instruction of §10.1.1 without the active qualifier removes that second copy, changing both the board and what the Runner can infer about it. For a control, proceed from the checkpoint with both installed and later rez the R&D copy. Now there are two active copies and the older HQ copy is trashed. [Caprice Nisei, pinned card](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/caprice_nisei.json)

**Suggested edit.** Qualify the other copies in §10.1.1 as active and refer to §10.3.1d for selection. Use the checkpoint predicate for the baseline. The pinned Caprice rulings discuss rez timing for its run ability. Our publisher search did not locate a separate ruling on this wording. [Caprice rulings](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/caprice_nisei.json)

## F-008 — Where does a new subroutine enter Street Magic’s declared order?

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

## Resolved locally

**Draw shortage.** Daily Business Show with one card remaining in R&D ends play at the set-aside step. Keep the [derivation](README.md#ruling-triage) and the case as a regression witness. It does not require a question to the rules team.
