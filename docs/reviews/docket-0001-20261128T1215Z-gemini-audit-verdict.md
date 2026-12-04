# Gemini's Docket audit: verdict

4 December 2026

## Verdict

About a third of Gemini's report is new and correct: one real engine text defect, three book errata the RC2 book still carries, and two design ideas worth a test. Most of the rest repeats findings we already hold from the TOWS and Sentence First monographs, often with the same numbers. A handful of claims are wrong or overstated.

The two attached HTML files are byte-identical (same SHA-256). Gemini audited the right editions: Docket 0001.20261128T1215Z, TOWS 1434Z and Sentence First 1739Z, the same ones listed in the library's releases folder. So nothing here is wrong because of stale files, although RC2 has since fixed one item (the p. 102 prelude line).

Gemini's simulation figures (5,000 seeds, the 4-live win rates, the chart) cannot be checked: no code or logs came with the report. Its TOWS baseline (22% Solver wins) is the TOWS monograph's own figure. Treat its new numbers as claims, not evidence.

## New and worth adopting

None of these is in our two docs or in either monograph's bug list. All were checked against the source text.

| # | Finding | What I checked | Where it goes |
| --- | --- | --- | --- |
| N1 | **Setup and prologue loop.** SU-09 plays the prologue after setup steps SU-01 to SU-08, but PL-02 says "no queue, decks or powers yet" and PL-04 says "carry out setup (section 4)" when the prologue ends. Read literally, setup calls the prologue, which calls setup. | Docket lines SU-09, PL-02, PL-04. Both books already play prologue first, then setup, so only the engine text is wrong. | Engine erratum (a 0001 version). Move the prologue to a step before SU-02, or reword SU-09 as "Before step 2, play the prologue". |
| N2 | **TOWS RD-8 fossil.** RD-8 says to pick a specialist profile "public or private according to the entry procedure". HI-02 says specialists always enter face up. | Present in 1434Z and still on the rc2 branch (rules-desk.md line 73). | RC2 book erratum. |
| N3 | **Contain missing from the TOWS quick reference.** The World's Day action list on p. 102 gives steer, introduce, reroute, stand down, call in and seal, with costs, but no Contain (1 Supply). | Present in 1434Z and still in rc2 playtest/quick-reference.md line 18. | RC2 book erratum. |
| N4 | **PL-04 residue wording.** "That problem's own faction helper, at one of the five opening problems" puts the pronoun before its noun. It's meant as the faction helper of the opening problem the Setter picks, but it reads as if it points back to an opener. | Docket PL-04. Our reconciliation review marked the residue "resolved" but kept this wording. | Engine wording fix, same version as N1. |

Two smaller TOWS clarity points are correct but optional. RD-6 says "No Night action restores effort" while RD-4, a few lines above, says C16 restores 1 effort; AU-06 already settles that the card wins, but adding "unless a card says so" costs nothing. The p. 15 external slot list names "contribution Reply" but not the satisfaction Reply that CH-06 lists; C17 is handled by name instead. Both are data-correct, so leave them to the RC2 lane.

Two design proposals are new and worth a test, not an adoption:

- **A consolation for Salvage (Gemini P3).** CH-13 gives a Salvage no Solver points, seal bonus or reward. Gemini suggests +1 Supply or the problem's reward. Note a Salvage is not worthless today: it removes the problem before it pays the Setter and it can trigger the finale (FN-02). This is a balance change for GD-04, and it pairs naturally with T1 (four live problems).
- **Name the disabling effects as parameterised primitives (Gemini P5).** CH-09's seven effects (one of which, Modifier, isn't really a disabling effect) could be written as Block (scope: attempt or until refresh), Suppress, and Abort (before or after payment). I would not merge them as rules: Restriction, Barred and Stun differ in scope and target, so merging changes semantics, and your terminology rule fixes semantics. As notation inside the spec and the TLA+ model, it is a clean idea and costs nothing.

## Agrees with what we already have

These are correct, but we hold them already. Gemini adds weight, not news.

| Gemini item | Already in |
| --- | --- |
| TOWS p. 102 prints "Prelude (optional)" | TOWS monograph QA-03. Already fixed on rc2 (RC2-24, "Prelude (every match)"). |
| TOWS P10 finale text says "On Securing B" though a finale has one route | TOWS monograph QA-05. Still unfixed on rc2 (programme-endings.md line 91), so it should go in with N2 and N3. |
| Five live problems hand the Setter passive points; Solver wins about 22% in TOWS | TOWS monograph QA-01 (same 22% figure); Sentence First monograph. Our streamlining doc T1. |
| Four live problems as the fix (Gemini P1) | Streamlining doc T1. Gemini's "Cap 3" add-on cuts against R1: both monographs found the cap almost never binds, so tuning it does little. |
| Hold a mid-attempt rewind until the attempt closes (Gemini P4) | Streamlining doc T2. Gemini says it deletes all of RQ-05 with nothing lost. Corrected by the desk analysis: in current card data only breaks move the target mid-attempt, so RQ-05 would go dead. The cost is real but small: about one push per triggered break in TOWS, and Sentence First's Tantrum answer to Overruled!. |
| The prologue is solved in round 1 under best play | TOWS monograph (11 opener-pair wins against every World setup) and Sentence First monograph. The TOWS monograph adds what Gemini misses: most of those wins need a deliberate failed "feint" Take that new players aren't taught, so for humans the prologue isn't solved. |
| Sentence First's Tea-Table Place is never brought into play | Sentence First monograph; streamlining doc lists it as a game-data fix. |
| Hidden information barely matters; paid amounts narrow hidden cards | Streamlining doc T5. OB-09 already says a paid amount may narrow a hidden thing and is not a reveal, so this is by design. |

## Reject or downgrade

Gemini counts "fourteen implementation drifts". On checking, about half of the Sentence First ones are lawful game data or presentation, not rule drift.

| Gemini item | Verdict | Why |
| --- | --- | --- |
| Sentence First head-start cards (Cake, Bottle) sit outside the 40-card deck, breaking OB-02 | **Wrong** | OB-05 allows a card "from a deck or from setup", and a head start is game data under PL-01. "Keep it separate from the draw deck" and going to the discard pile on leaving play don't conflict. |
| Sentence First lacks the Docket pin, hash and term map | **Wrong** | The manuscript's title line pins Docket 0001.20261128T1215Z. AU-03 puts the term map in the game's conformance record, which exists (alice/conformance.md). Nothing asks for a hash in the book. |
| Sentence First omits the Rerun keyword | **Reject** | No Alice card uses it. A game needn't print a keyword its cards never carry. |
| Sentence First hardcodes Overruled! into step 5 instead of the general Negate | **Downgrade: presentation** | Alice has one Negate-type card, and naming it in the step is a legal way to teach it. It becomes a problem only when a second one is added. |
| Sentence First omits PP-05's rule that a Solver Plan prepared at one problem can be used only there | **Downgrade: implied, worth one sentence** | The book says a sleeved card is placed "at that Door" and is already paid "if she prepared it at this Door". Use elsewhere is never offered, but one explicit line would close it. |
| Sentence First's Call On costs a flat 1 Comfit instead of the Place's price | **Downgrade: data-equivalent** | Every Wonderland Place costs 1, so play is identical. Worth a note to the lane in case a pricier Place is ever added. |
| PP-12 and PP-16 have unreachable clauses (revealing a face-down figure, Contain not revealing) | **Correct but keep** | True for the bare engine. Both are guards for card text: under AU-06 a card could, for example, add Strain to a hidden power. Deleting them saves nothing and invites a later gap. |
| Serialise the secret discard (CM-01) and recovery placement (DR-03) in turn order (P6) | **Reject as a rule change** | Turn-order reveal lets the second role see the first's choice, which changes the game. An ML harness can collect both secret choices one at a time and reveal them together with no rule change. The free intel window (PP-02) is the same kind of harness question. |
| Flat 1 Supply deposit to prepare any Plan (P7) | **Set aside** | OB-09 makes the payment leak deliberate. Whether hidden play stays core is the T5 question, which should be settled first. |
| Start prologue members at 2 effort, or make the prologue an optional preset (P2) | **Reject the preset; set aside the tuning** | You ruled the prologue core. The tuning is a balance dial, and for new players the prologue isn't solved (see the feint finding above). |

## Decisions for John

Nothing has been applied. Rule changes are yours.

- [ ] N1 and N4: accept as a Docket 0001 wording version (prologue before setup; residue wording). Neither changes play.
- [ ] N2, N3 and the P10 "Securing B" line: hand to the RC2 lane as book errata (no rule change, so no ruling needed unless you want one).
- [ ] Salvage consolation: add to the T1 test run as a candidate, or drop.
- [ ] Disabling-effect primitives: use as notation in the spec and TLA+ model only, or drop.

Sources: Docket 0001.20261128T1215Z and TOWS 1434Z text in the library's releases folder; Sentence First manuscript 1739Z; the rc2 branch at 1c5b20e; the TOWS 0001 investigation monograph; our docs [card data vs fixed rules](https://claude.ai/artifact/UUXzGfPTGN1cVd35S3M1Sb) and [streamlining Docket](https://claude.ai/artifact/5QZPjpgeiKaE3oJksEBo99).
