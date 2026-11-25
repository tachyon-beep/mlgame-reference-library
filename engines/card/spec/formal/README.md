# Proof obligations for NSG Comprehensive Rules v26.03

The text pass covers 1,420 clauses. The recovered snapshot supplies 52 configurations. Of the 52 recovered configurations, 43 have a completed local bounded run. The [recovery audit](recovery-audit/README.md) attempted all 24 outstanding configurations, reproduced 15 and recorded compatible-tool wall-time limits for nine. The archived and fresh temporal access checks have different state counts; the cause remains unresolved. Historical receipts are evidence about their own inputs. The [local theorem suite](LOCAL-PROOFS.md) checks properties of individual operators at arbitrary input sizes. Composition and refinement of the assembled game remain open. [Clause proof map](clause-proof-map.csv) · [Recovered checks](recovered-checks.csv) · [Local executions](../coverage/README.md) · [Snapshot identity and limits](../coverage/RECOVERY-ASSESSMENT.md)

The [execution plan](EXECUTION-PLAN.md) orders the remaining rulebook, integration and proof work and lists the recovery run queue.

To check the links locally, run `python spec/formal/check_proof_map.py`. Supplying `--recovery /path/to/recovered/spec` also checks the numbered TLA+ references against the SHA-256-pinned source files. The verifier resolves module-qualified witness names in the working tree. Establishing that a named check exercises the promised rule still requires inspecting the assertion and its execution.

The [position trace](position-install/README.md) tests the shared checkpoint during installation. The [paid-ability comparison](paid-interrupt/README.md) follows a changed damage instruction and an unchanged one through return to their original action window (§9.5.7d–e).

The [second-instruction comparison](later-targets/README.md) checks how an earlier interrupt changes the later target menu (§9.5.7g). The [printed installation check](epiphany/README.md) follows a private look and the later installation decision. The [general ability ledger](ability-audit/general.csv) and [play-ability audit](ability-audit/play.md) identify the assertions and assumptions behind the §9.1 and §9.7 entries.

Every chapter 5 and chapter 9 row now has evidence more specific than a recovered family. The [subroutine](ability-audit/subroutines.csv) and [interrupt and effect](ability-audit/interrupts-and-effects.csv) ledgers describe where permission or choice is supplied. The [trace audit](trace-audit/README.md) identifies the difference between paying zero and declining even when scores and wallets agree.

## How to use the map

Look up a clause, read its concrete obligation at the `text_review` locator, then inspect the named TLA+ check and any narrower witness. For example, §8.4.5a has a passing recovered draw check and a local probe showing precisely where the model stops before the text predicts a card transfer. That row remains open. A query for §10.3.1e leads to the legalizing-trash-set operator and F-012. Ordinary cleanup can be checked now. A unique continuation when no such set exists is the disputed part.

| Strongest evidence linked in this pass | Clauses | What the link establishes |
|---|---:|---|
| Reviewed static mapping | 8 | Includes role and zone headings, a terminology equivalence and the absence of a universal upper bound in the standard deck-size check. [Zone names](zone-names/README.md) |
| Family only | 0 | The recovered assertion family for the rule block has been identified. Clause-specific branch and output coverage still need inspection. |
| Design linked | 81 | Recovered design prose explicitly references the clause or a range including it. |
| Contract linked | 110 | The clause has an identified implementation operator. A caller can satisfy a local operator with assumed inputs that the real game could never produce. |
| Step linked | 30 | A recovered fixture uses the exact step ID in executable source. The trace still needs checking for the right event, choices and visibility at that step. |
| Bounded example | 802 | The row identifies a recovered assertion and the particular property it exercises. Other parts of that clause can remain open. |
| Known limit | 8 | A missing guard, source discrepancy, observation gap, model warning or trace difference has an identified consequence. |
| New bounded case | 381 | New fixtures check joint equipment admission, setup through handoff and secret-choice observations, the [opening draw phase](opening/README.md) the [defender action phase](action/README.md), [defender discard](discard/README.md), [attacker turn](attacker/README.md) and [remote game to victory](remote/README.md). |

The [printed symbol check](symbols/README.md) compares eight lookup entries to the clean symbol table. The recovered memory token lacks the context needed to distinguish bare memory from a number of units.

The chapter 5 audit now links basic operation and event play to their different action returns. The phase ordering checks cover both seats, including the discard and formal turn-end distinction. The Subcontract and IPO comparison exercises early termination of the parent action. [Chapter 5 audit](turns-audit/README.md) · [Operation play](action-payment/README.md) · [Event play](stimhack/README.md) · [Forced ending](subcontract-terminal/README.md)

The §9.2 review traced 39 further clauses to particular assertions within the recovered priority checks. For example, §9.2.8f cancels the remaining mandatory encounter-begin reaction when a bypass ends the encounter. A same-numbered access window and a different encounter are negative controls. Run the pinned Section9MC module with its original Section9MC.cfg to repeat the check. The whole configuration replayed 12 distinct states at depth one; the window comparisons are assertions within those states, with several input records supplied by the fixture.

For 83 chapter 9–10 clauses, `named_fixture_leads` also points from a named example in the pinned PDF to a matching card ID in the recovered block catalogue and an occurrence in its model-checking module. The locator can lead to fixture setup. Trace the card occurrence to the asserted result before upgrading the row. The recovered card catalogue uses revision 6ff8807; the current review uses 92d6c9a. A matching name alone cannot establish equivalent card text.

All 1,420 numbered rows now have evidence more specific than an assertion family alone. Of those, 81 cite design prose, 110 cite an operator, and 30 cite a timing step as their strongest link. These 221 rows still need a distinguishing execution or an independently checked argument. A bounded witness elsewhere can leave legal alternatives, hidden information or cross-procedure returns unverified. The eight known-limit rows record specific discrepancies or assumptions. [Timing charts](../coverage/TIMING-CHARTS.md) · [Run conformance example](run-announcement/README.md)

The `clean_procedure` column now gives all 1,420 numbered clauses a location in the neutral rulebook. Paths and line numbers there are relative to `spec/rules/` and identify the relevant procedure or subsection. A locator does not establish that every exception has been represented or verified.

`text_review` locations are relative to `spec/coverage/`. Recovered module names, design documents and line numbers refer to the [hash-identified snapshot](../coverage/RECOVERY-ASSESSMENT.md). The configuration catalogue records the main module separately because several configurations run the same module with different temporal specifications. Its section column gives principal lookup locations. For an exact bound, inspect the configuration's constants, model's initial states, enabled transitions and any fairness conditions. A `source inventory` entry needs a matched source/configuration receipt before receiving fresh-run credit.

The [host-placement check](objects/README.md) reproduces the historical invalid host and tests a guarded placement on valid and invalid destinations. The [signed-memory comparison](rulings/README.md) distinguishes the candidate menus at F-012.

The [defender discard receipt](discard/README.md) binds the secret choice to the actual phase end. The [attacker round receipt](attacker/README.md) checks an ordinary round through the following mandatory draw. The [ruling comparisons](rulings/README.md) exercise conditional outcomes for the first five open questions.

The [victory check](victory/README.md) exercises both seats reaching the threshold together and the boundary on either side of seven. The [first cycle assessment](FIRST-CYCLE-ASSESSMENT.md) distinguishes completed joins from remaining obligations.

All 60 chapter 7 rows now identify particular bounded examples. These include access order and permissions, breach choices, all 19 candidate-selection clauses in §7.4, and return to the caller. Most examples come from the recovered Section7MC configuration. Its five starting states evaluate five assertion blocks. In block four, prepared boards distinguish a spent selection allowance from a remaining root choice, a pending root from an admitted one, and a new deck object from a selected one. The current referee still has to supply the live movement and selection history for those cases. A [finite-sequence argument](breach/DECK-SELECTION.md) gives the cardinality bound for §7.4.7 at arbitrary finite deck length. [Clean breach chapter](../rules/BREACH-AND-ACCESS.md) · [Shared procedure contracts](SHARED-CONTRACTS.md)

The [installation menu check](install/README.md) compares enabled destination declarations against the legal choices. The [independent remote review](remote/INDEPENDENT-REVIEW.md) reproduced the corrected return of a breach to its parent.

The [identity regression](identity/README.md) distinguishes historical access to a physical card from current permission to inspect its reinstalled incarnation. Both branches begin on an admitted board, with the bounce and reinstallation instructions supplied for the second branch.

The [checkpoint repair cases](checkpoint/README.md) check the difference between minimal and smallest repairs, and who chooses, for every three-object legality table.

The [protected run](protected/README.md) checks the approach, paid rez, encounter, withdrawal and return. The [paired root observations](visibility/README.md) check that an affordable private rez option does not disclose the hidden card to the attacker.

The [defender scoring fixture](scoring/README.md) checks the optional score after the last paid advance and the later windows where ordinary scoring is unavailable. The [granted interface case](breaker/README.md) isolates why a catalog rule requiring a printed interface cannot admit every genuine icebreaker.

## Which decisions need Null Signal?

Seven findings affect which continuation can be called the unique RAW outcome. The map flags the 24 clauses directly involved. A downstream caller inherits the dependency when execution reaches the disputed case. An unrelated use of that same clause remains testable. These statuses reflect the project’s feedback register. No response from Null Signal is assumed. [Questions, witnesses and controls](../coverage/UPSTREAM-FEEDBACK.md)

| Finding | Disputed observation | Work that can proceed now |
|---|---|---|
| F-003, Counter Surveillance | After the replaced breach’s last access, does Aumakua gain a counter? | Check the selection budget, access sequence and ordinary breach-completion control. Keep the replacement’s boundary events explicit. |
| F-006, Tracker | Once Tracker prevents Ice Wall’s sole subroutine, does the encounter advance or try it again? | Preserve unbroken and unresolved status, consume the prevention opportunity, and test both choices of next subroutine. |
| F-008, Street Magic | Where does a newly gained subroutine enter an order already declared by the Runner? | Preserve the identity of each pending entry. Check the declaration and the control where no new entry appears. |
| F-012, Bad Times | At negative memory capacity, can a zero-MU program stay installed, what limit remains visible, and can cleanup finish? | Test the control at zero and enumerate every candidate trash set. Keep the empty family of legalizing sets observable. |
| F-018, Lotus Haze | When the moved upgrade protects a different server from the attacked server, which server is excluded? | Check the scored source, rezzed upgrade and paid window. Exercise both destination menus and the control where the servers coincide. |
| F-022, Shiro, Hudson and Seidr | May the previously accessed deck object be accessed again in a second breach, including below a new prohibited top card? | [Check all four interpretation pairs with two controls](DECK-TOP-ELIGIBILITY.md). |
| F-025, Political Graffiti | Does an agenda swap preserve a hosted physical card’s conversion into a condition counter? | Compare the Runner’s one-point agenda and hosted counter with a two-point agenda and the reverted event in the heap. |

Record the pre-state and alternative traces for each question. A proof about all interpretations can already cover facts on which those traces agree. A proof selecting one trace needs a recorded premise until a ruling settles it. F-001, F-004, F-005, F-007, F-009–011, F-013–017 and F-019–020 have an identified textual baseline or editorial correction. F-002 and F-021 concern superseded or conflicting historical card data. Preserve those regression cases while continuing the proof. The oversized Corp draw is a separate recovered-model divergence with an existing textual derivation.

## What would finish the proof?

1. **State a property per obligation.** Use the clause consequence to specify a precondition, acting seat, permitted choices, state change, emitted events and permitted disclosures. For definitions and display-only fields the property can be static or establish that changing the display preserves gameplay. Link the exact operator, checked assertion, bounds and a distinguishing control. A shared section fixture is a starting point for this work.
2. **Connect setup and the referee.** Establish an initial-state predicate over physical cards, object incarnations, zones, roles and hidden information. Bind deck legality and extra-card requirements to the selected identities and card data. Carry those admitted inventories into setup. Prove that every permitted transition preserves the applicable invariants, including unique physical location, valid host relationships and terminal absorption. The recovered MintHost counterexample is an early preservation test.
3. **Discharge the assumptions at procedure boundaries.** Local relations accept facts such as a paid cost, a legal target, a completed checkpoint or a selected card's current characteristics. For each fact identify the producing transition, bind it to the same object and procedure instance, and prove the consumer cannot act early or reuse a stale receipt. Compose actions, priority, runs, breaches, accesses, reactions and checkpoints. Compare traces through nested returns, particularly the available card in a terminal draw.
4. **Prove both directions of the move contract.** Every referee transition needs a rule or card permission. Every legal player option and chance outcome needs a corresponding transition. Validate card-specific effects against pinned text. Pair hidden worlds to check what each player sees, including legal-action menus and priority offers. Check progress of mandatory procedures under stated fairness and player-choice assumptions. Voluntary loops and legal repeated actions preclude a blanket theorem that every game eventually ends.
5. **Separate finite and general evidence in the release.** Reproduce bounded configurations and negative controls, then prove the parameterized properties with induction or another recorded machine-checked argument, or state and justify a finite reduction. Bind each result to the exact specification, card corpus, assumptions and tool version. A complete translation of the English text still requires human semantic review. Its disputed premises remain visible alongside any machine-checked results.

## First uncovered case — §1.1.2 equipment admission

In source order, §1.1.1 already has a positive role assignment and a duplicate-role rejection in the recovery. For §1.1.2 the recovery checks identity presentation, deck legality and provisions for individual identities separately. We found no joint admission assertion covering both seats, their supplies and their specific physical cards. That determines the starting case for this pass. [Contract](setup/Equipment.tla) · [Fixture](setup/EquipmentMC.tla) · [Configuration](setup/EquipmentMC.cfg)

The new predicate validates both decks against the profiles keyed by their selected identities, checks physical inventory separation, invokes the applicable extras policy, and requires both seats to have access to token markers. Access can be shared and substitutes are permitted. The fixture uses synthetic card metadata, a 40-card Corp deck with 18 agenda points, and a two-card Runner minimum with Adam’s three-differently-named-directives requirement. Those small identity parameters are deliberately confined to the fixture. The recovered identity, deck and directive operators execute on the supplied inputs.

TLC checked the full product of two Corp deck states, two Runner deck states, three Runner identity choices, three directive pools and four marker-access scenarios. **All 144 combinations agreed with the independent expectation; four were admitted.** The negative control removed only the per-seat token guard. TLC then rejected the invariant with legal decks, valid identities, three distinct directives, and the Corp lacking access to markers. The first differing observation is permission to enter setup. No cards have moved. The fixture tests admission only. A production proof still needs authoritative card metadata and policies, generalization over identities and decks, and an initial-state theorem for all admitted supplies. The [setup handoff checks](setup/README.md) now execute that transition on four profiles.

For reproduction, put the three files from `setup/` alongside unchanged `Section1Setup.tla` and `Section1Static.tla` in a scratch directory. The recovered files have SHA-256 digests `5c4b5b55b3ec9e7d78a6efa300a81f33f211f4b9762fa5bd9ee7a1bbe263b3f4` and `a83d5d36e068469c055733a563fba909e613787e697a853c7fbd564d8c1645ed`, respectively. Run the following with the v1.7.4 JAR identified in the [local checks](../coverage/README.md). The normal run produced 288 generated states, 144 distinct, at depth one. To reproduce the negative control in a second scratch copy, remove the single conjunct `/\ tokenAccess[p]` from Equipment and repeat.

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config EquipmentMC.cfg EquipmentMC
~~~

The [central runs](centrals/README.md) exercise all three central destinations, including payment or decline on the installed root. The 234 orders include reaccess to a trashed root on its fresh Archives incarnation. The [printed subtype check](card-parts/README.md) compares the finite menu for every printed type with the pinned catalogue.

Chapter 2 now has a clause-specific evidence link for every row. F-015 preserves both the recovered rejection and the checked printed-card treatment. The structural verifier checks pinned IDs, review and rulebook locations, and evidence totals on each run. [Printed admission](admission/README.md) · [Run the verifier with Python](check_proof_map.py)

The [Chisel and Tithonium check](checkpoint/README.md) follows a paid rez into checkpoint e and distinguishes a hosted card in an illegal location from its legally installed host. The separate F-012 memory ruling remains open.

The [connected reaction checks](reactions/README.md) exercise mandatory and optional instances across a nested instruction checkpoint. The four optional outcomes return to the same parent with its pending sibling preserved.

The optional `local_argument` field identifies a mathematical argument about a named operator. The [agenda-range argument](admission/AGENDA-RANGE-ARGUMENT.md) covers standard defender deck sizes of at least 40 and arbitrary integer point totals. The [deck-selection argument](breach/DECK-SELECTION.md) bounds the number of deck choices for an arbitrary finite deck. The [zone-movement argument](objects/ZONE-MOVE-ARGUMENT.md) proves the unique membership update preserves all unrelated cards for any finite partition when the move is authorized. Each argument states the assumptions its caller still has to establish.

The [install verification checks](install/README.md#verifying-an-installed-facedown-card) distinguish a genuine verification need from a gratuitous reveal in five positions, including a declined Archer rez.

[F-023](../coverage/UPSTREAM-FEEDBACK.md#f-023--comparing-two-ice-while-an-inward-position-is-vacant) records a reachable disagreement about ice rank. The [comparison](objects/VacantRankMC.tla) exercises both definitions. A printed legal choice with different outcomes has not been established.

The [central agenda checks](central-steal/README.md) start from empty score areas and carry a fourth-turn HQ or R&D run through compulsory steal, optional paid steal or return to the action. Victory is tested both before and after the agenda moves.

The optional `machine_proof` field names a TLAPS theorem about a specific consequence within the row. Its scope and the source-link verification command are recorded in the [local proof suite](LOCAL-PROOFS.md). The [Compile and Mayfly check](source-loss/README.md) demonstrates both legal run-end orders and detects reuse of a stale card reference.
