# Changes that flow back to other games

*Companion to [card-engine-rules.md](card-engine-rules.md) · begun for serial 0001, 28 November 2026; sections F and G added for serial 0002*

The neutral card engine rules formalise the current game's closed card rules (The One Who Stayed RC2). The engine's earlier game was written before several of those rules changed, and it was used only as a secondary reference. Where the two differ, the current game's rule is the engine rule, and the earlier game adopts it at its next revision. This file lists those changes by mechanic, plus the points where the neutral text had to fill a gap or make a call.

Under the authority rule (card-engine-rules.md, AU-01), nothing here waits for a game to be updated: the engine rules already decide. This list is the work each game owes to catch up.

## A. Changes every older game adopts

| # | Mechanic | Engine rule now | Earlier game had | Rule |
|---|---|---|---|---|
| A1 | Member effort | Printed effort 3. Refresh raises available effort to 3; a Fatigued member gains none | Effort 2; a Fatigued member was raised to 1 | RF-02 |
| A2 | Fatigue duration | One marker, removed at the next refresh after effort is restored | Two ages of Fatigue ("new" and "old"), old cleared at the end of settlement | RF-02, PC-10 |
| A3 | Effort recovery during the operation | No operation action restores effort | A sixth operation action restored 1 effort to a party member | OP-02 |
| A4 | Rest | Restores 1 effort, up to 3. (It needs no Fatigue clause, because Fatigue never survives into the preparation phase) | Also removed Fatigue; cap 2 | PP-11 |
| A5 | Second resource and boost | One resource (Supplies) and one boost (push). The keyed capability (CH-11) records an event the cards can watch | A second, capped resource, a preparation action to make it, a second boost spending it, and a casting event tied to one capability | CH-08, CH-11 |
| A6 | Hidden pieces | Only Setter powers may enter face down. Specialists (free placements and Recruit) and helpers always enter face up | Specialists and helpers could also enter face down | HI-01, HI-02, PP-18, SU-06 |
| A7 | Hold income | Printed hold mark per problem, paid by moving a marked point token (an engine-level restatement of "award less one"; superseded by a hold flag in F2) | Hold defaulted to the position before final | PR-08 |
| A8 | Signature tag | A header mark "tag from position", in force at and past that position; the finale trigger reads the printed mark at any position | A word the current panel gave the problem | PR-14 |
| A9 | Finale | A core rule for every game. The game supplies at least two finale problems and the signature marks that trigger booking; the trigger and cycles 3 and 5 are fixed | Not in the rules (listed as unused in the shared engine-terms table). Backport agreed by John, 28 November | Section 13 |
| A10 | Prologue | Core: every game supplies opener data (John, 28 November 2026: the prologue is part of all three 0001 games) | Not present | Section 14 |
| A11 | Route labels | A game may print a short label beside each route; it changes no requirement | Not present | PR-05 |
| A12 | Recording points | Points go on the track the moment they arise; victory is checked only at settlement step 7. The result is identical to recording them and awarding all together at step 7 | Recorded, then awarded together | ST-02 |

A1 to A5 and A9 change play. A9 needs new card data in the earlier game: finale problems kept out of the shuffle, and signature marks on enough problems that the trigger fires in most games (the current game marks eight of the 27 in the shuffle). A6 changes what scouting can find. A7, A8 and A12 are the same result stated a different way and need only rewording, except that A8 changes which problems carry the tag if the earlier game's panel word comes and goes along a track. A8 is now required, because the finale reads the mark. A10 needs opener data in the earlier game. A11 costs nothing: leave the labels out.

**A5 is the largest change.** It removes a whole resource, an action and a boost from the earlier game. **John, 28 November 2026: detached.** Because of the earlier game's licence risk, its second resource and boost do not come into the engine, even as an optional module. To reach a serial, that game drops them. Otherwise it stays outside the serial system and may be released on its own. The question can be reopened later.

## B. Gaps filled from the secondary reference

The current game's rulebook is compressed and leaves these points implicit. The neutral text states them, taking the earlier game's fuller treatment where it agrees with everything the current game says. None changes a result in the current game's printed rules or rulings. Each is a candidate for the current game's next book revision, so its text says the same thing.

| Rule | What is now stated |
|---|---|
| OB-08 | Owner and controller, and that targeting changes neither |
| OB-09 | The full list of public and private information |
| OB-05 | Cards and tokens follow the same rules; a token stops existing when it leaves play |
| PP-05 | A Solver Plan prepared at one problem can be invoked only there |
| PP-18 | Recruit never places into the reserve |
| PK-08 | A Unique piece cannot be deployed, relocated or recovered into a zone while another of that name is in play |
| DR-03 | A Plan moved by recovery has not been "prepared there" for cards that reward preparation at a place |
| PE-12 | A summoned power's earlier events at its old problem do not follow it |
| CH-13 | Concession points are permanent, and the sixth-tick concession cases |
| AU-06 | Where a card and these rules conflict, the card wins for that card only (needed for cards that override a core rule) |
| PC-11 | Targets are rechecked at resolution; a lost target spends the effect with no new choice or refund; the meaning of "here". (Restates the current game's lookup chapter) |
| FN-03 | When the backstop books a finale, the unbooked ones leave, as when the trigger books one |
| ST-01 step 3 | A concluding problem's tokens are set aside with it for step 5 (the current game removes it at step 3 and pays at step 5 without saying where the tokens wait; superseded by F2, which notes the amount instead) |
| Minor clarifiers | No mulligan (SU-08); replacing a token power with its card readies nothing (PP-08); no core rule removes a tool, returns a discard or grants an action (PP-20); a face-down power is revealed before its intervention is paid (CH-03); Stun matching counts pending modifiers (CH-10); prepayment strengthens nothing unless a card says so (PK-03); duplicate keywords never add (PK-10); every card's own points are paid as printed (ST-03; the current game names only one such card; income has no cap since F1). None changes a result in the current game |

## C. Calls made in this draft (John to confirm or change)

| # | Call | Why |
|---|---|---|
| C1 | **Confirmed by John, 28 November 2026.** The two roles are **Solver** and **Setter**, called *roles*, not seats, because a game on this engine need not seat two people at a table (the Setter may be a program, a deck or the environment itself). The word was checked against all three 0001 games: in each, one role is a party of named protagonists and the other is the world they face, which is a role but not always a person | The shared engine-terms table says "defending seat" for the crew side, but the base reference spec in the same library folder uses "defender" for the other role. Solver and Setter avoid the clash and carry no setting |
| C2 | Phases are **Refresh, Preparation, Commitment, Operation, Settlement**; the six operation actions are **ticks** | Both games name phases after times of day, which assumes a setting. Settlement keeps the existing reference `PHASE_AFTERMATH` |
| C3 | Words both games already share (Approach, Secure, Seal, Steer, Supplies, Drive, Strain and so on) stay unchanged | They are already engine words in practice; renaming them would only add a mapping |
| C4 | **Prologue** becomes core engine (`PROLOGUE`), not an optional module (John, 28 November 2026) | It is a rules procedure, not setting, and all three 0001 games use it. No rule of the current game changes |
| C5 | A problem with a hold mark must have a conclusion award of at least 1 | Award less 1 must never fall below 0 (PR-08; the token model's reason before F2). Every current problem already satisfies this ("Ratings: none" is on the 0-point problems) |
| C6 | The engine's numbers (live count four, or three or five in the difficulty modes (FLOW-BACK E1), six ticks, three responses, four actions, effort 3, Supplies 3 and cap 12, hand seven, victory at 10 or after cycle 10, income uncapped (FLOW-BACK F1), three prepared Plans, party of one to three, two carried items, four holdings and three waiting helpers at the base, zone room, intel cap 2, opening deal and queue of 13) are engine rules, not game data | They are identical in both games today. A game that wants a different number is proposing an engine change |
| C7 | New engine references added in Appendix A (`ROLE_SOLVER`, `ROLE_SETTER`, `PROBLEM`, `PHASE_REFRESH` and the other phases, `TICK`, `MEMBER`, `BASE`, `RESERVE`, `INTEL`, `SCOUT`, `KEYED`, `PLAN_IMMEDIATE`, `PROLOGUE`, `SEED_POWER`, `POWER_SLOT`, `ACTION_GAIN`, `REPLY_SATISFACTION`, `FINALE_ROW`, `FRESH`, `RELOCATE`, `BUMP`, `NARROWED`) | The shared engine-terms table has none for these. It should gain them and point to the neutral rules as the authority. That file is outside this folder, so it is left for the owner of the current game's books |
| C8 | The finale's trigger and its cycles (3 and 5) are engine rules, not game data | John made the finale core (28 Nov). The shared engine-terms table had listed them as per-game data; fixing them keeps the rule one rule. A game still chooses its finale cards and which problems carry the mark |
| C9 | No Reply window in the preparation phase, so a Reply that answers scouting works only during the operation | The current game opens Reply windows only for operation actions; one card answers "Look In for Notes" without naming a phase. Its book should say the same |
| C10 | Key events belong to a role. Step 6 records a Solver key event, only from committed members and carried items; a Keyed Plan's event belongs to whoever invoked it; a Drive names whose events it watches | The current game's step 6 records a "crew transmission", and its Drives say "Crew transmits", while some Setter Plans also transmit. Read this way, a Setter's own transmitting Plan does not fire a Drive that watches the Solver |
| C11 | A carried helper is a carried item but not a tool; cards that mean both name both | The current game's cards always name both. Draft 1 had said a helper counts as a tool for every rule, which had no source |

Draft 1 also named the current game inside the rules (its term column, its numbers in section 16, a simulation note). Those are gone from serial 0001; the term mapping and data now live in the game's conformance record, `games/tows-card/ENGINE-CONFORMANCE.md`. C6's list of engine numbers now includes the move price of 2 for any power (PP-15) and decks of 40 cards (section 16).

## D. Open questions

1. Specialists in the current game intervene only on stage challenges. The earlier game let a specialist follow whatever window it printed, which could include anchors. The engine text follows the current game (CH-03). Confirm.
2. The finale's open playtest points (difficulty at I, whether a finale entering at cycle 5 should enter at II, and the option in which a Setter bump of a marked problem also books) stay open. Difficulty is card data. The other two would change FN-02 or FN-05 for every game.
3. **Resolved (John, 28 November 2026).** Stand Down works on a power in the reserve too, as Contain does (PP-17, "even in the reserve"). Removing it frees its Unique name under PK-08. The current game's book takes the same wording.
4. **Resolved (John, 28 November 2026).** C10 confirmed with no rule change: a Drive names whose key events it watches, so a Drive watching the Solver ignores the Setter's own Keyed Plans. A card meant to watch both says so ("any role").

## E. Engine changes within serial 0001 that every conforming game adopts

John's rulings of 4 December 2026, from the two investigation monographs and Gemini's audit ([verdict](../../../docs/reviews/docket-0001-20261128T1215Z-gemini-audit-verdict.md)). Both are engine changes under GD-04, made as version 0001.20261204T2000Z. Every conforming game takes them in the same change; neither changes any card text.

| # | Mechanic | Engine rule now | Was | Rule |
|---|---|---|---|---|
| E1 | Live count and difficulty modes | The board holds four live problems in the core game. Easy (three) and hard (five) are variants agreed before setup. The opening deal is I, II, III, I, II cut to the live count; refill, Introduce, the bump and the backstop all read the live count | Five live problems, fixed | OB-10, SU-02, SU-06, RF-01, PP-14, ST-01 step 6, FN-05, PL-04, VA-02, GD-02 |
| E2 | When a break rewinds | A power that breaks during an attempt stops obstructing at once, but its problem moves back only when the attempt closes. The attempt finishes against the panel it started on, so a break never forces a reread | The problem moved back at once and the attempt was reread from the new panel (RQ-05) | PC-08, CH-02 close, MV-02, RQ-05 |

C6's list of engine numbers now reads "live count four (three or five in the difficulty modes)" in place of "board of five". Hard mode plays as every game played before this version, except for E2.

Award and hold values were tuned for five live problems. Retuning each game's data for the core four is game-data work for each game's lane, after a test run (streamlining doc T1); it is not part of this change. Gemini's proposed consolation for a Salvage (+1 Supply) is listed for that test run only and is not adopted.

## F. Engine changes within serial 0002 that every conforming game adopts

John's rulings of 5 December 2026, from the streamlining proposals and the agent test games ([decision record](https://claude.ai/artifact/3chyimgPAsCXjjKeg3DYT7)). They are engine changes under GD-04, made as version 0002.20261205T0204Z. Every conforming game takes them in the same change. No card text changes.

| # | Mechanic | Engine rule now | Was | Rule |
|---|---|---|---|---|
| F1 | Settlement income | Every conclusion and hold is paid in full. A game's designer keeps single-settlement swings in check through its data | A combined cap of 4 points per settlement, with partial conclusions and waiting hold tokens | ST-01 step 5, ST-03, GD-02 |
| F2 | Hold flag | A problem with a hold mark carries one hold flag. A hold pays 1 and flips it; conclusion pays the printed award, less 1 if flipped | Point tokens for the whole conclusion award, one marked as the hold token | PR-08, SU-04, ST-01 steps 3 to 5, OB-09 |
| F3 | Seal | Still free, and changes no award | Each seal added 1 to the Solver's Secure award | PP-19, ST-01 step 3, ST-03, CH-13 |
| F4 | Revealed Plans | A revealed Plan stays revealed, including when it is re-placed at another problem; only a card that says so hides it again (superseded by G2: no card may) | Silent on re-placement | HI-04 |
| F5 | Teaching mode | The core live count stays four. Easy (three) is described as a teaching game | Easy was described as an easier game | OB-10, VA-02 |

Salvage +1 Supply (Gemini's consolation) was tested and is not adopted. Settling unbound Plans at departure (streamlining T3) stays parked.

## G. Reading rules within serial 0002 that every conforming game states

John's rulings of 5 December 2026, accepting P1 to P8 of the card-data review ([proposal](https://claude.ai/artifact/UUXzGfPTGN1cVd35S3M1Sb)) as the introduction to Docket 0002, made as version 0002.20261205T0415Z. They change how the text is read, not how either game plays: every card of both games was checked against the invariants before the change, and none breaks one.

| # | Proposal | Engine rule now | Rule |
|---|---|---|---|
| G1 | Four layers | Every printed word is an invariant, a fixed value, card data or presentation | LY-01 |
| G2 | Name the invariants (P1) | A closed list no card may override; a card printed against one is misprinted and corrected in the game's data. A revealed identity stays revealed, so HI-04 no longer lets a card hide a Plan again (no card in either game did) | LY-02, HI-04 |
| G3 | Bound card exceptions (P2) | A card's exception holds only while its own text is applied, only against the rule it contradicts. A Rerun Plan returns even at the three-Plan limit and then counts toward it | LY-05, AU-06 |
| G4 | Constants register (P3) | Every fixed number, with its rule and a `CODE` name, in Appendix B; the GD-02 table is replaced. Income cap gone, Seal free with no bonus, one hold flag, live count four with three and five as variants | LY-03, GD-02, Appendix B |
| G5 | Bounds for game data (P4) | Two to four openers, at least two members, at least two finales, decks of exactly 40, copy limit stated by each game | GD-03, PL-01 |
| G6 | Keywords are shorthand (P5) | A game keyword must read correctly if printed in full on each card | LY-06, PK-10 |
| G7 | One home for presentation (P6) | Names, titles, art, story, route labels, faction names and category codes give no rule | LY-07, AU-06, PR-05, PR-13 |
| G8 | Variants are table options (P7) | A game may recommend a variant but not require or forbid one; the difficulty modes fit | LY-08, VA-02 |
| G9 | Card-data fixes version the game (P8) | A card-data correction is a new game version, not an engine erratum | LY-09, AU-03 |

TOWS states these under *Cards and the rules* in its Rulebook; Sentence First under *When a card and the rules disagree* in its manual. Both conformance records list the cards that came closest to an invariant and why each passes.

