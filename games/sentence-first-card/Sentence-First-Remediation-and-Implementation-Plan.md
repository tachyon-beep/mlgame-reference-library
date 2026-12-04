# Sentence First
## Docket and Alice 0001 remediation and multiplayer implementation plan

**Decision.** Reset Alice against the issued Docket standard, preserve the current game economy for the first tests, and build a two-player referee that records what each seat could see and what actually happened. The first delivery is a pair of playtest-ready rulesets. The second is a working online playtest table with replay and analysis exports. Gold requires evidence from independent players.

### Delivery sequence

| Work | Accountable role | Depends on | Evidence for completion |
|---|---|---|---|
| 1. Establish the source pair | Rules editor | Supplied editions and owning sources | Immutable inputs, serial pins, differences and disposition for every rule |
| 2. Produce both 0001 resets | Docket owner and Alice editor | Agreed rulings and content | Conformance record, reconciled book and sheets, table walkthrough |
| 3. Build the referee | Rules engineer | Pinned rules and card data | A replayable game from prologue through ending, with all stocked effects covered |
| 4. Open the two-seat table | Web and research leads | Referee, player views and event contract | Two remote browsers can finish, reconnect and export a reconstructable match |
| 5. Test and revise | Playtest lead | Frozen paper or digital build per cohort | Independent play records, issue dispositions and fresh-candidate confirmation |
| 6. Promote the gold candidate | Serial owners | Evidence accepted for the exact pair | Docket 0002 and Alice 0002 point to the accepted content and its test history |

Paper testing can start when work 2 passes. Interface studies and event-schema design can proceed alongside the rules audit. Competitive digital sessions start once the entire base game and data exports pass integration tests.

### Version policy

Use **Docket 0001.&lt;timestamp&gt;** and **Alice 0001.&lt;timestamp&gt;** for every issued revision before gold. Follow the established UTC spelling, for example the actual Docket input is **0001.20261128T1215Z**. Each serial has its own history. Record both exact pins on every build and match. “0001 final” is a playtest-readiness status on a specific pair. “Gold” is a later decision. A version that changes during testing gets a new timestamp and its own evidence.

**Review scope.** The rules, card data and design system remain at the supplied versions. This plan draws on independent reviews of game rules, simulation and literary design. The investigation prompt records the earlier commission. Its publication, marketing and expansion requests do not define the acceptance criteria for this project.

---
# 1. Establish the right baseline

**The two files called “playtest edition 5” have different contents.** The current Alice book is the reset input. The investigation is evidence about a separately identified book. Some of its highest-priority fixes are already visible in the current pack.

| Source | Identity and use |
|---|---|
| Docket reference PDF | 27 pages. Version 0001.20261128T1215Z, source commit 9cefae5. Title page identifies the source text and checksum. AU-01 names this issued text as the highest available mechanical authority for this serial. |
| Alice playtest pack | Illustrated PDF, 94 pages, 18,282,134 bytes, SHA-256 beginning 62d5229e2948753b. The 27 replacement sheets match illustrated pp. 68–94 in text and rendered appearance. Print either set once. |
| Investigation and Evidence ZIP | The 90-page report identifies a 17,330,570-byte illustrated PDF, SHA-256 beginning 5acf4803a3db5503. It supplies local models, case data and critical readings. Its source PDF is absent from the evidence archive. |
| Workbook, registers and protocol | The 16 workbook tabs summarise the evidence. The standalone 13-item register matches the CSV in the archive. The 11-page protocol and Alice p. 66 are blank instruments. There are no completed human sessions in the submission. |
| Sentence First design system | Manifest v3, 21 listed components, HTML previews, tokens, styles and nine illustration PNGs. The title-page preview identifies human edition 4. This is a visual and editorial reference for print and screen. |

**What carried across.** Direct comparison found the same required capabilities and levels in all 711 cut-sheet vectors: 648 ordinary, 27 Trial and 36 opener. The 675 ordinary and Trial guide vectors also agree. Names and flavour on all 80 draw-deck copies matched in a normalised comparison. Wording differed in 26 of 72 compared non-Personage card-copy rule fields. A numeric match therefore supports reuse of the corresponding vector fixtures only. For example, check the current *Speak Roughly to Your Little Boy* eligibility text before implementing Shushed.

**First work item.** Recover the owning Docket Markdown and register, Alice’s editable rules, card and lore sources, and the list of consuming games. The workspace supplied for the review contained no implementation. The project link in Alice’s credits did not yield the pinned sources on inspection. If Alice’s editable source cannot be recovered, transcribe the supplied book and sheets into a clearly identified working source, and have a second reader reconcile it before issue. A recovered Docket source must match its printed checksum.

**Exit evidence.** Retain immutable originals and full digests. Create a manifest joining both rules pins, lore pin where available, card-data hash, design package, export hashes, web build, schema and variant. Retain historical test outputs under their original identities. Match full multiline entries, captions, costs, eligibility, effects, endings, layouts and the two sheet exports separately.

---
# 2. Make Docket authoritative in practice

**Default ruling.** Treat a mechanical departure from the pinned Docket as a suspected Alice error. Check the GD-03 setting data and AU-06 card exceptions first. Reconstruct the same position under both readings, using the prior Alice wording, fix history or regression case if available. If Docket gives one consistent result, bring Alice into line. The older mandatory-sounding Objection aid is an example: CH-02 permits passing, and current Alice p. 65 restores that option.

**When Alice may have found a Docket bug.** Show a contradiction or failure in Docket itself, identify the intended result and use the Alice fix as a candidate regression case. Record the evidence for each direction and seek the Docket owner’s ruling if intent is uncertain. A change to agreed mechanics goes through GD-04. For this project it must benefit every consumer and disrupt none. Keep the upstream proposal in a separate commit from Alice-specific corrections.

### Review three possible errata

**Main setup and the prologue.** SU-02–08 deal the board and hands before SU-09 directs the reader to play the prologue. PL-02 starts without a queue, decks or powers, and PL-04 calls for main setup after clearing the opening. Alice pp. 3–6 already give a playable order. Propose that all consumers choose roles, play and clear the prologue, perform main setup once, apply the bonus once and begin the first refresh. Alice’s acceptance trace reaches Morning 1 with six cards and eight Comfits per seat, with a fifth Alice Turn only for the Fan and Gloves head start. Neither seat sees the main deal during the opener.

**Optional hold and zero awards.** PR-07 permits a zero conclusion award. PR-08 permits no hold, then directs the reader to mark one of the award tokens. Seek an editorial clarification that places the printed token count and marks exactly one only on a problem with a hold. Exercise zero award/no hold, positive award/no hold and positive award/hold. Reject hold plus zero award as invalid data. Check other settings for their actual use before classifying this as an erratum.

**Public choices and simultaneous decisions.** OB-09 describes choices as public. CM-01 and DR-03 expressly conceal choices until joint disclosure. Alice p. 17 already states the exception. Apply the specific rules in the referee. Consider a Docket cross-reference if it improves other consumers’ reading of the rule. Compare each seat’s view before either submission, after one, and after both.

### Cross-game decision and conformance record

1. Inventory consumers and pins. Record each disputed rule ID, text, competing readings, witness state, Alice ruling and affected consumers. Check source, examples and tests.
2. Run before-and-after traces with actual consumer fixtures. Compare legal choices, observation rights, resource changes, terminal results and timing. An editorial fix should preserve the agreed play of every consumer. For a proposed mechanical improvement, record its demonstrated cross-game benefit and each consumer’s compatibility result. Also exercise a neutral fixture with different names, roster size and finale count to expose Alice assumptions in the engine.
3. If a consumer would break, or evidence for safe adoption is missing, hold the upstream proposal open. Continue Alice work on the last verified Docket pin wherever the disputed rule has an agreed reading. A rule that still determines two different legal outcomes needs an owner ruling before either is encoded as standard.
4. Maintain the AU-03 term map and rule crosswalk, the serial register and outstanding flow-back record. For example, Setter is Wonderland, a Plan is a Notion, and a Docket specialist is an Alice Figure. Docket’s broader “figure” type includes several piece types. Preserve the distinction in code and logs. Record the card and AU-06 basis for each local exception.

**Exit evidence.** Record an owner, Alice locator and test or stock-coverage gap for every core rule. Put exact pins in the manifest, session details and exports.

---
# 3. Reset the Alice book, cards and table aids

Work from the current illustrated pages. Keep the original register IDs so findings can be followed back to the report. The following dispositions apply to the supplied files.

| Register | Reset action and evidence |
|---|---|
| 1, 2, 4, 6 • already incorporated in substance | P. 62 now has four aligned columns for each Trial. P. 65 explicitly permits an Objection pass. D25 has revised clean and muddled endings on pp. 59 and 92. All six markers on p. 85 include loose location and revealed name. Retain these as regression cases. Verify accessible header order, pass → matching Retort, both D25 final routes × both outcomes, and known-name persistence into hand. |
| 3, 7, 11 • teaching and state | Pilot a reusable attempt strip against the present aid. Mark the declared route, lead, target, pocket, paid sources and current step. Use p. 9 “read the encounter entry” and allow speech, pointing or selection. Nine of 27 current ordinary entries are declarative. Keep Overruled in the comprehensive rules and synthetic tests. Flag its dormant status on first-play materials only if the current stock audit confirms it. |
| 8 • access | Test the dense cards and tracker at actual A4 size and make a reflowable large-text reference available to testers. Give meaningful scene descriptions to the four generic figure descriptions on pp. 36, 39, 46 and 56 where the art carries information. Check tagged reading order on visually corrected pages, accessible form labels, keyboard completion, and card identification without colour. |
| 5, 9, 10 • playtest hypotheses | Measure prologue control and bonus use, repeated Trial choice and Figure concentration, and the cost, timing and value of D03’s zero-point clean and eventual Companion. Keep stock requirements, prices and awards for the baseline. Test changes only against replicated problems with plausible counterplay. |
| 12, 13 • deferred | Retain credits and a per-asset record for anything used by testers. Manufacturing, sales forecasts and expansion design belong to later decisions. Four Doors v1 has a checkbox but its separate rules sheet was not supplied. Offer the base game first. Open placement is a documented, separately identifiable condition. |

**Additional corrections.** On p. 65 give the action-price reference its page numbers, pp. 8–9. Retain the revised single-recovery instruction on p. 5. On p. 66 or an observer supplement split Sentence offered/paid/lost from Notice offered/paid/deferred. A shared total cannot reconstruct the crowded Prize-Giving on p. 13. Label the supplemental form and match build so selecting an unavailable variant cannot contaminate base data.

**Paper acceptance.** Collate two 40-card decks, six aspects, 18 Little and nine Grand ordinary Doors, three Trials, three openers, the public profiles, setup copies and markers. Compare the guide and both sheet outputs field by field. A fresh pair must be able to set up the three-page prologue, transfer to a main Chapter, resolve a late retreat and record the score using the candidate materials. Record any facilitator correction and the page that prompted it.

---
# 4. Preserve the literary game in the web design

**The choice to retry or Let It Pass is the centre of play.** Alice’s six aspects let one girl meet a demand in different ways. Wonderland chooses which demands to press and can benefit when Alice goes elsewhere. Show what each route means, which requirement went unmet, who gained the point, and what the printed ending says happened. Each seat needs a consequential decision and an opportunity to give its own account of it.

| Scene | What the reset and web client must preserve |
|---|---|
| D13, A Mad Tea-Party | At II, Tight normally fixes A/B/B. Show the printed caption with the available route. When eligible, *No Room! No Room!* can consume a Minute and release the reserved Composure. Use current p. 47 text. The design preview’s “Test the invitation” differs from the actual “Point out the empty chairs.” |
| D17, Painting the Roses Red | On the roses example, Alice can retry after the Soldier has spent its use or concede Tall now. The gardeners can escape in a muddle while Wonderland scores. Present the fictional outcome beside the separate score consequences. Test what each seat thinks it obtained. Alice pp. 11–12, 51 and 66. |
| D25, the recital | Try both “Stop the recital” and “Finish the stanza” after clean play and after an earlier concession. Keep the revised self-listening clean line and the Gryphon’s muddled reply. Record a contradiction only when the actual route and current wording support one. Alice pp. 59 and 92. |
| The court and ending | Booking names the case. Commitment to it triggers its entry text. A finish or Sentence gets its outcome at Prize-Giving. A still-live Trial adds its own line after the ordinary ending. A muddle lets Alice identify a conceded requirement before Wonderland’s line. Allow a selection, silent reading or speech. Support the distinct draw ending. Alice pp. 13–14 and 62–64. |

**Apply the supplied system.** Reuse its claret on white, Libre Caslon Text and Source Sans 3, labelled capability grids, route captions, and plain HTML component styles. Keep cards art-free. Show who acts in words. Render ordinary Doors, Trials and openers from typed content with their own row/route counts and endings. The examples illustrate layout: the sample Cook omits the loss of a Comfit, and the tracker omits the current concession, hand-Notion and clock-use flags. Populate all three from verified state.

**Where interaction adds work.** Provide separate seat hands, explicit pending decisions and passes, a compact attempt history, text equivalents to all marks, keyboard actions, visible focus and a readable zoomed layout. Use the printed grid for comparison and a reflowed current-stage view for play. Keep available actions free of strategic hints in the baseline study. Record assisted modes separately. Test a narrow viewport, keyboard-only use and actual assistive-technology play.

**Illustration scope.** The style pack documents nine Tenniel PNGs. The illustrated book credits Tenniel and ten new AI plates. Identify each selected image and placement in the release manifest. A screen edition can use the design-system artwork with its own credits. No art or improvised answer determines a legal move.

---
# 5. Implement one referee and verify it independently

**Build the Docket rules engine first, with Alice as content.** Use a deterministic, server-side state transition for a seat’s command. Validate the actor, phase, targets, timing, costs and capacity before committing any change. Resolve ordered compulsory events and return the next decision, visible outcomes and updated state. The same implementation should serve web play, replay and later policy experiments. The archived models serve as independent comparison cases.

| Increment | Inputs and output | Acceptance examples |
|---|---|---|
| Content and setup | Typed card definitions and copy counts, effects and windows, zones, routes, requirements, encounters, profiles, marks and prose. Keep persistent physical identities distinct from shared definitions. | Check all 711 vectors, 80 draw copies and guide/kit equivalence. Setup items never enter a deck. Separate ordered public Hall, private hands and unseen set-asides. Exercise all three head starts and the residue. |
| Through a complete Chapter | Implement all five phases, alternating Wandering actions, simultaneous hand trim, commitments, a six-Minute visit and all eight settlement steps. | Replay D17, the 10–10 draw on p. 13, a decline, a sixth-Minute finish, Slip Away and Late. Check unpaid Sentence tokens are lost while unpaid Notices remain on surviving Doors. |
| All card interactions | Model card-specific windows and legal targets, prepayment, bargain choices, reserve vs payment, cancellation, compulsory Peeves, and changed rows. Freeze targets and paid choices at their printed steps. | Mouse retreat before and after payment, retained Figure effect, D02 pocket restriction, Retort after a pass, keyed Nerve vs Retort Nerve, Turned Away vs synthetic Overruled, Shushed and copied/replaced pieces. Exercise each shipped effect in a legal window and a relevant ineligible one. |
| Departures, recovery and finales | Distinguish clean, muddled, Sentenced and Shut. Resolve departures, arrivals and recovery in order. Keep known identities and prepaid amounts through legal moves. | Loose Notions redeploy simultaneously, a known reclaimed card counts toward seven, an early printed heart books once, a due Trial enters from Morning 3 or by Morning 5 even on a full board, and it cannot be Shut. |

**Build through complete games.** Treat intervening rules on cards as explicit data with scoped effects. Run at least one legal full-match history from each seat through the web entry point. Use arranged positions for rare cases, clearly identified as such. Run invariants after each transition: finite supply where applicable, zone capacity, valid owners, single-use marks, bounded resources, committed costs and correct victory timing. Compare independent table rulings, historical solver witnesses and replay results. Save the first divergent event when a trace disagrees.

**Why the archived kernel cannot be the authority.** In the supplied timing_kernel.py, a reused Objection source can raise an error after the window has been spent and a payment event logged. This behaviour was reproduced. Test rejects and repeat delivery against before/after state, event count and costs. A rejected command must leave the decision available. A duplicate of an accepted command must return its existing receipt.

---
# 6. Deliver a two-player web table that produces usable data

**Smallest complete playtest service.** A host creates a private room and shares a join link. Two participants take distinct seats, see the study terms, start the same pinned match, play to an ending, and can reconnect to their own seat. Store each accepted command, its ordered effects and resulting revision atomically. Rebuild the view after refresh or server restart. Route stale inputs back to the current decision without double spending. Keep an interrupted session resumable and distinguish abandonment from Wake Up Early, which actually awards the match.

**Information boundary.** The server owns hidden identities, deck order, randomness and unrevealed simultaneous selections. Send an allowlisted public view plus each seat’s private additions. Everyone may see the Hall order, markers and prices. A hidden card deducible from price still counts as unrevealed. A known Notion may remain face down, move loose or return publicly known to hand. Hold both secret choices until joint resolution. Empty-hand or unaffordable response windows must not reveal private cards by a different public prompt or automatic skip.

### Data contract for each match

| Record | Minimum fields and use |
|---|---|
| Match and participant context | Match, pair and pseudonymous seat IDs, seat order, previous plays, medium and aid, both exact serial versions, content hash, engine/UI build, event-schema and protocol versions, variant. Protect the setup seed or dealt order and generator version for restricted replay. |
| Ordered decisions | Event and command ID, sequence/revision, parent cause, Chapter, phase, Minute and attempt step, actor, prompt, targets and declared choices, visibility, random result where relevant. Capture what each seat could legally know when acting. Retain pauses, disconnects and assistance separately from decision time. |
| Research facts | Offered Hall choices and chosen order, defence placement, opener/bonus and actual use, destination/party/kit, passes, Retorts, pocket and paid sources, before/after row, contribution locks, gaps, retry or concession, reasons for departures, income by source and age, court booking/entry/visit/end-live, score and termination. |
| Optional reports from each seat | Door also considered, intended deterrence, why retry or concede, whether an entered Trial changed a specific choice, reading before/after the close, lookup or assistance and willingness to replay. Collect privately at a safe time, allow missing answers and keep predictions hidden until disclosure can no longer affect play. |

**Export and custody.** Supply machine-readable ordered events (for example JSONL), a data dictionary, match/Chapter/attempt summaries (CSV), and distinctly permissioned public, seat and analyst replays. Analysts can reconstruct the p. 13 ledger, including an unpaid Notice, from the event export alone. Record pseudonymisation, consent, agreed retention and deletion, and separate contact information. Live players receive only the data their seat may see. Optional free text, recordings and quotations have separate handling.

**Integration acceptance.** Two browsers on separate connections complete a game. Disconnect before a Retort and during a simultaneous private choice, then resume. Offer Wake Up Early in every phase, including the prologue. Submit the same payment twice, race two inputs, retry after a dropped acknowledgment and recover after server restart. Compare canonical state, per-seat views and totals at every boundary. Two concealed identities with the same public state produce identical public messages until a lawful disclosure. Re-import the exported match and reproduce the winner, every payment and both observation histories.

---
# 7. Use human evidence to decide what changes

**Keep a reproducible numerical baseline.** The archived 35 tests and 4,797 baseline party/row comparisons passed again. The exact opener search found a way to force each named first-round head start in each of the six defender layouts. Restricted full-match policies on the same 3,000 deals produced Alice win / draw / Wonderland win counts of 2,921 / 64 / 15 when targeting immediate margin and 1,160 / 397 / 1,443 when prioritising the oldest clearable Door. The opposing policy passed, and the tested strategies omitted many legal plays. These are fixtures for policy sensitivity. Human seat balance, pace and enjoyment remain open.

| Study and proposed size | Decision it can support |
|---|---|
| Blind paper teach, 12 independent pairs | Follow the supplied target of at least 10/12 completing unaided with no repeated consequential error after one lookup. Seek 80% correct on each transfer and pocket distinction. Score assisted continuations separately. Offer the attempt strip in counterbalanced conditions on the same rules. Retain it if it reduces consequential errors with acceptable added time. |
| Competitive pilot, 24 pairs × four games | Randomise first seat, reverse seats within blocks, and use fresh private deals. Reuse a matched public opening across different pairs where useful. Stratify experience and familiarity with Carroll. Compare first/return plays and paper/web conditions separately. Record UI version and aid availability. Report Alice wins, draws, Wonderland wins, margin, time and incomplete sessions. |
| Adversarial and access work | Use the protocol’s six experienced pairs and at least six access sessions as proposed cohorts. Challenge a repeated Figure or Trial pick with a named counter-policy on other deals. Compare A4 print, reflow, keyboard and screen-reader tasks with their actual users. Test whether the web referee masks a misunderstood rule by asking for a prediction before revealing its result. |
| Independent confirmation | Freeze one candidate and use fresh participants. Predeclare the meaningful balance band, critical error classes, target precision and stopping rule from pilot variance and draw rates. Estimate uncertainty at pair level. Four games from one pair give repeated measures. Keep interrupted sessions visible. |

**Questions that deserve action.** For the prologue, record who could secure the desired bonus, time, downstream use and repeat interest. For T2 and repeated Figures, measure eligible choices, forgone targets and counterplay. For D03, trace cost to the first useful Companion contribution or denial. For D17, ask what happened before revealing the ending. For Wonderland, ask what Alice was meant to avoid, including Doors she never visited. Use an opt-in prompt for intent. An event log alone cannot tell why a player passed.

**Promotion decision.** At 0001 playtest readiness, the specific rules pair, paper kit and conformance checks are usable and traceable. Open the digital cohort when the web acceptance cases pass. At gold, close consequential adjudication, secrecy, replay and access defects for the tested scope, report unresolved empirical questions, confirm material revisions with fresh players, and obtain the serial owners’ acceptance. Promote the same tested rules and content to **Docket 0002 and Alice 0002**, with a mapping from the two exact 0001 timestamps and the evidence bundle. An editorial or mechanical intervention that affects the results receives another 0001 timestamp and targeted retesting first. Preserve historical match pins and replays.

**First implementation step after this plan.** Establish the source manifest and consumer list, resolve the Docket setup wording with its owner, and take the resulting rule-to-Alice crosswalk into a paper walkthrough. This unlocks the reset and the referee without committing either serial to an untested balance change.

---
# Appendix. Close every reported defect against the current pack

The earlier report supplies leads and test cases. For each lead, ask whether the same defect can be reproduced in the current pack, in which surface, and under which Docket rule. Preserve the pack’s later corrections and fix every surviving defect in its owning source. Regenerate only the affected outputs, then verify all surfaces that repeat the changed material.

### One disposition per finding

Reconcile the 13 numbered items in the issue register and Revision Checklist with the detailed rules, adversarial and production registers, encounter/card/reader assessments, workbook and the report’s narrative. Link duplicates. Record the historical locator, current page or piece, observed result, expected rule or intended copy, classification, owner, patch destination, acceptance test and exact build where verified. Each entry must end as fixed and verified, already fixed and regression-tested, a measurement pending human play, or deferred with a reason. A legal tactic or editorial hypothesis can enter a study without changing play.

| Additional finding or test | Follow-through |
|---|---|
| Opener recovery, reference and unused hooks | The current p. 5 explicitly preserves a Flustered Alice’s remaining Composure and restarts at the first stage. Verify the round-II trace and its teaching before recutting. Check the p. 12 Peek window against the current Retort stock and the edition’s generic Sentence reward/Overruled hooks. Give a set-specific reminder only where a reader would otherwise seek a nonexistent card. |
| Physical and digital state | Check Shushed on members and items, loose pieces, departure pending at Morning, and the identity of a known card beside the hand. Trial header placement is visually corrected, but plain text extraction puts the final header after the footer. Inspect semantic reading order and test with an assistive reader. Verify a screen and a print proof separately. |
| Copy lost in extraction or design examples | D10’s entry includes a second line asking how Alice will get the baby out. The historical structured entry omits it. D12’s revised clean ending accommodates choosing a path. Check full strings by encounter ID and surface, then run a reader walkthrough. Test examples from the style archive against the current rulebook before putting them in the client. |
| Legal pressure and counterplay | Record repeated second-Hall choices, early invented rules that preserve a future route, repeated arrivals after a rewind, concentrated Figures, and a sixth Door that is subsequently Shut. Reproduce the opponent’s response and the next Chapter’s consequences. A legal denial or a frequent selection alone cannot justify an upstream change. |
| Access and production | Test actual-size text, tick boxes, sleeves, component collation and the usability of the larger-text alternative. Check rights and credits for assets included in the private test build, distinguish card data from prose and illustrations, and keep the commercial production work deferred. |

**Evidence to retain.** Keep the original report, workbook and source archive intact. Link numerical fixtures by table and model assumptions. The archive’s visit solver covers bounded local choices, the income model projects a passive policy, and the public policy model omits most private-hand tactics. Use the playtest protocol for observations that only people can supply. Report the rule, event or player observation that changed a decision.
