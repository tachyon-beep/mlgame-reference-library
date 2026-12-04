# What The One Who Stayed can tell us about Alice

*The One Who Stayed* (TOWS) and *Sentence First* both use Docket 0001.20261128T1215Z. TOWS edition 0001.20261128T1434Z, p. 3, pins its RC2 game manuscript at commit `5dd1447`. Its embedded `edition-changes.json` records six wording alignments across the prelude, hand privacy and Stand Down. The edition record on pp. 104–105 says the printing retained card values, routes, scores and profiles. The embedded `Docket-flow-back.md` traces inherited changes relative to an earlier game, including effort, fatigue, the core prelude and the Finale. A claim that a particular TOWS card was tuned successfully in development would require earlier card versions and comparable play records. The supplied book establishes what its published cards do.

## How often does a clean visit need help at every stage?

**All four reported counts reproduce.** A case fixes one printed row and one unordered party. Six singles, 15 pairs and 20 triples give 41 parties per row. Both games have 27 ordinary targets plus three finales or Trials. TOWS has 116 main rows because ordinary P16 ends at III. Alice has 117. Each case has equal weight, including late rows and parties a player might rarely select.

| Unopposed, bare party | Row–parties | Clean possible | Minimum 3 effort | Minimum 4 | Minimum 5 | Minimum 6 |
|---|---:|---:|---:|---:|---:|---:|
| TOWS | 4,756 | 873 (18.4%) | 80 | 188 | 98 | **507** |
| Alice | 4,797 | 1,170 (24.4%) | 711 | 351 | 81 | **27** |

Each member begins fresh with 3 effort or Composure. At each of three stages, choose an open route and a leader who pays 1. One assistant may pay 1. Each contributes to at most one matching capability. Only one contributor per stage may boost, and a member can boost once per visit. The search minimizes total effort across the full visit with the row fixed, printed tight routes enforced, and no opposition, kit, seals or earlier expenditure. A failed attempt adds cost and cannot improve any subsequent choice in this model. A minimum of six means **two members must pay at every stage** on every bare clean line. That is 507/873 (58.1%) of feasible TOWS visits and 27/1,170 (2.3%) of feasible Alice visits. It measures minimum current spend. Actual play can choose a costlier line to preserve a particular member’s boost or next-day recovery.

The printed requirements explain much of the difference. At 296/348 TOWS stage positions, every open route requires at least two distinct capabilities, compared with 100/351 in Alice. The gap persists within party size. TOWS triples require six in 462/742 feasible cases, Alice triples in 27/905. For pairs the figures are 45/131 and 0/263. No TOWS solo clears a bare row. Two Alice solo cases do. The ordinary targets drive the aggregate difference. Among feasible finales or Trials, TOWS needs six in 18/25 and Alice in 12/16.

| One funded clause-satisfying Reply available for one stage | Feasible with card available | Newly feasible / previously infeasible | Previously feasible with lower minimum | Still infeasible |
|---|---:|---:|---:|---:|
| TOWS C17 *One More Clean Take* | 1,783/4,756 (37.5%) | **910/3,883** (23.4%) | 793/873 | 2,973 |
| Alice *“Begin at the Beginning”* | 2,494/4,797 (52.0%) | **1,324/3,627** (36.5%) | 459/1,170 | 2,303 |

Both decks have two copies at printed price 3. The comparison guarantees access to **one** copy, prepaid at the target or affordable from hand at current prices. The solver may invoke it after a pass, reserve the external slot and name one required capability at allocation. That whole clause counts as met, including a level 3 the party could never supply. The leader still pays. C17’s 910 conversions are 19.1% of all TOWS cases, a different denominator from the 23.4% of bare failures it rescues. A six-card sample from an unaltered 40-card deck contains at least one of the two copies 28.1% of the time. Availability, affordability and interest in spending the Reply all vary in play. Sources are TOWS pp. 15–18, 46, 52–53 and its embedded program tables, Alice pp. 10–12, 26, 30, 70, and Docket CH-02 and CH-04.

**Exactly one conceded clause.** Among bare completed visits, the minimum is exactly one conceded clause in all 910 TOWS conversions and all 1,324 Alice conversions. Remove the Reply from a clean line and keep the routes, leaders, contributions and boosts. Only the clause it named can now be unmet. A zero-gap line would already have counted as bare clean. Conversely, the funded Reply can satisfy the sole gap on any one-concession line. A separate search that directly minimized unmet clauses agreed case by case over all 9,553 positions. This counts clause occurrences across stages. Missing three levels of one capability still costs one concession point.

A player choosing that bare line completes a Salvage or Muddled Through, scores no clean reward, and gives the opposing role one immediate concession point. These counts include 84 TOWS Finale and 60 Alice Trial cases. Their single-route stages still permit concessions. TOWS anchors and Alice soft spots fail on any gap, clear no stage and are outside these counts. The openers are also excluded. The result minimizes concessions among finishes at the named row. A player may prefer to withdraw, pursue another target or spend a different card. See Docket CH-02 step 7 and OP-03, TOWS pp. 15–16 and 46, and Alice pp. 10–14 and 62. [Docket text](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/sentence-first-card/baseline/docket/source/engines/card/rules/card-engine-rules.md) · [Direct gap counts](study/visit-pressure-diagnostics.json)

For an example, Heather and Mara visit TOWS P01, row I. They take route B at Approach with Heather’s Wiring 2 and Mara’s Signal. At Undertaking B, Heather boosts Wiring to 3 and Mara supplies Memory 1. At Securing, neither friend has Hands for A or Voice for B. C17 can satisfy Hands on A while Mara supplies Signal 2. The card makes the clean ending possible for five effort plus its Supply price. (TOWS pp. 46 and 61.)

**Playtest implication.** TOWS’s ordinary panels give the second contributor frequent work. The very similar satisfaction card buys a larger *relative* rescue rate in Alice. Before changing stock, record the offered row, actual party, projected bare minimum, extra contributor chosen, Reply availability and spend, and next-Morning recovery. Ask both seats which other target or card use they considered. If Alice’s easy solo stages already create consequential timing or recovery choices while its Trials sustain pressure, there is little reason to raise every Door. If ordinary visits routinely leave the assistant idle and both seats report little need to plan, compare one named Door’s requirement on the same deals with the current card.

### What makes the TOWS visits need two contributors?

The six visitor profiles are mechanically identical under one renaming of the six capabilities. For example, Heather's Wiring 2 and Signal 1 become Ten Inches High's Small 2 and Curiosity 1. Mara's Signal 2 and Memory 1 become Curious Alice's Curiosity 2 and Lessons 1, and the same mapping covers the other four pairs. A change of roster alone cannot explain any difference in this fresh, unopposed model.

I compared each party with itself on the same row, holding its available routes fixed. In **467 of TOWS’s 507** six-effort cases and **22 of Alice’s 27**, every open route at all three stages has at least two distinct requirements. The second contributor is compulsory before the party’s particular capabilities even enter the calculation. The remaining six-effort cases have a single-clause route somewhere, but their party cannot make a cheaper clean line through the visit.

| Matched change to the requirements | TOWS original 507 still require six | Alice original 27 still require six | All cases now feasible, TOWS / Alice |
|---|---:|---:|---:|
| Keep all clauses together but reduce each level to 1 | 477 | 24 | 1,219 / 1,643 |
| Keep printed levels but allow any one clause on the chosen route to suffice | 0 | 0 | 3,562 / 2,447 |

Reducing levels makes more visits feasible, including some that need two contributors at all three stages. This is why the table follows the original 507 and 27 when measuring relief. Under the second diagnostic, TOWS overtakes Alice in total feasible visits. Its alternative capabilities become an advantage once players can choose between clauses previously required together. Altering that conjunction would be a major rules experiment.

**Which failures does one funded card repair?** The 910 TOWS and 1,324 Alice conversions split into three groups. First reduce every level to 1 while keeping all requirements and the party fixed. Where that suffices, restore printed levels and check each stage separately with fresh boosts. This identifies the earliest constraint that still defeats the bare party.

| Bare party’s obstacle | TOWS conversions with C17 | Alice conversions with *Begin* |
|---|---:|---:|
| Cannot cover the required capabilities even at level 1 | 654 | 948 |
| Can cover them at level 1, but at least one full-strength stage is impossible even when fresh | 158 | 292 |
| Can pass each full-strength stage fresh, but cannot share its available boosts across all three | 98 | 84 |

**Where does losing an assistant hurt?** In three separate runs, forbid the second contributor on one specified stage, keep every committed member eligible to lead, and let the player plan for that restriction. TOWS loses 648, 591 or 666 of its original 873 clean cases when the restriction falls on Approach, Undertaking or Securing respectively. Alice loses 133, 241 or 214 of its original 1,170 at the corresponding stages. The same case can appear in more than one count. A single funded clause-satisfying Reply preserves all originally feasible cases against any *one* of these isolated restrictions. Live Shush or Called Away can also remove a future leader and persist across stages. A playtest should record the stage, selected target, duration, other eligible leaders and card availability before comparing that effect with these results.

### Reproduce the counts

Run the study from the repository root in the Alice build environment. The TOWS argument accepts its PDF directly or a folder containing its three verified embedded manuscripts. The optional evidence ZIP compares every Alice case with the investigation’s original feasibility, minimum-Composure and funded-*Begin* results. All 4,797 matched. An independent stage-product enumeration also agreed on both bare and funded minimum costs in all 9,553 cases. [Study code](study/visit_pressure.py) · [Complete case results and summary](study/visit-pressure-results.zip) · [Matched diagnostics](study/visit_pressure_diagnostics.py) · [Diagnostic results](study/visit-pressure-diagnostics.json)

```sh
python3 webgame/study/visit_pressure.py '/path/to/TOWS-Comprehensive-Rulebook-0001(3).pdf' \
  --alice-evidence /path/to/Sentence-First-Evidence.zip --cases /tmp/visit-pressure.csv
python3 -m webgame.study.visit_pressure_diagnostics '/path/to/TOWS-Comprehensive-Rulebook-0001(3).pdf'
```

## The opening is still a solvable choice

I checked row I in both games with all 15 two-member parties at each opener. Both visitors begin with 3 effort/Composure, each can boost once, and only one can boost per attempt. The defender has three local helpers, three responses and three Supplies/Comfits. On every cue it may pass or raise any eligible clause by one after the route and lead are fixed. The solver allows the two contributions to adapt to that response. For the six-cue search it also allows a paid miss and retry. The rows are equally weighted local positions. The counts do not estimate what players will discover.

| Chosen opener | Alice parties forcing clean within 3 / 6 Minutes | TOWS parties forcing Secure within 3 / 6 cues | A TOWS three-cue witness |
|---|---:|---:|---|
| O1 | 1 / 3 | 1 / 3 | Heather and Sam, B/A/B |
| O2 | 2 / 4 | 1 / 4 | Devon and Nadia, B/B/A |
| O3 | 1 / 1 | 1 / 1 | Heather and Devon, A/A/B |

For TOWS O1, Sam’s Voice 2 covers the opening Voice 1 even when raised. In the middle Heather supplies Wiring 2 and Sam supplies Voice 2. Heather can boost if Wiring rises to 3. Sam keeps his own boost for the last Voice 2. No other response defeats this line. The underlying check used the investigation’s `data/prologue_solver.py::forced_in_one`, with TOWS’s two rows from the embedded `TOWS-prelude.md` and its friend profiles in the cyclic order Heather, Mara, Devon, Nadia, Sam, Travis. The faction helpers of these three openers share the ordinary single-clause +1 intervention. Sources are TOWS pp. 10–12, 52–53, 57 and Alice pp. 4–5, 63, 94.

TOWS awards an extra first-Day action, an extra opening card or a start at seven Supplies. Alice awards a set-out Bottle, a set-out Cake or an extra first-Day Turn. Test teaching time, intent, the chosen reward’s first actual use and both seats’ willingness to repeat. If experienced Wonderland players still value influencing the party while Alice controls the prize, a row rewrite has little support. If the introductory contest needs real denial, change one opener requirement in a labelled experiment and rerun the adverse-response search before recruiting players.

## Card-level precedents worth testing

| Alice question | What TOWS actually puts on the table | Test and decision |
|---|---|---|
| Does the Court affect decisions, and does T2 dominate? | TOWS P10, P28 and P30 share the 3/3 award, Notice-equivalent at II and final row III. Their arrivals, effects and rewards differ. P10 alters Plan prices at II/III and rewards a Secure with H22. P30 can reward the World with H09 when it airs. Alice’s T1–T3 currently have distinct demands, identical awards and no printed arrivals or rewards. TOWS pp. 71–72, 92, 94. Alice pp. 62–64. | Record the cases eligible and chosen, visible kit, visit or bypass, forgone target and the decision each seat says actually changed. Test T2 against a named counter-party across seat-swapped deals. If adverse choice persists, try one T2 requirement adjustment. A case-specific arrival is a larger, separately testable option. If another case is preferable in different eligible states, keep that conditional distinction. |
| Would more marked Doors fix late or inconsequential booking? | TOWS has eight marked ordinary programs out of 27, with four among its 19 Minor programs. Alice has six out of 27, with four among its 18 Little Doors. Under the published five-card setup the chance of any mark being dealt is 8,625/11,628 (74.2%) for TOWS and 6,566/8,568 (76.6%) for Alice. This counts availability only. Both permit booking before the printed mark activates. TOWS pp. 9–10, 60–94 and embedded flow-back A8–A9. Alice pp. 6, 13–14, 34–62. | Distinguish no mark offered, a marked Door bypassed, a failed visit, a clean/muddled booking and compulsory admission. Comparable initial mark exposure weakens a case for changing the count alone. Test a different mark location only if the observed constraint is access to an attainable target. |
| Does D03 repay the visit it costs? | D03 pays 0/1 and awards the Dodo’s Circle. Its later Call On costs a Turn and 1 Comfit for a Dodo supplying Manners 1 or Lessons 1. TOWS P05 pays 0/0, has no Ratings, changes the ordinary supply action at I and draw action at III for both players, and awards H18. Its later Ask costs 2 and fixes one capability at 1 for the Club Volunteer. Closing P05 can therefore end an economy effect as well as open a future option. TOWS pp. 58, 65. Alice pp. 28, 37. | Compare early D03 visits and declines on matched public boards. Trace alternative Door, denied income, Turns remaining, first useful Call On and first use of that helper. If low acquisition reflects a productive denial elsewhere or the Dodo covers a later gap, retain the card. If it repeatedly has no payoff before the game ends, test one change to the reward’s usefulness, with its score held fixed. |
| Is a single funded raise too easy to exhaust with a retry? | TOWS W13 adds Hands 1 normally and Hands 2 when prepared. Its C09 cancels the effect and frees the external contribution slot. W33 can end the Night while compensating the Crew with 2 points plus 1 per cleared stage. TOWS supports a stronger prepared threat and an expressly priced full stop on particular cards. TOWS pp. 24, 45, 49, 51. Alice pp. 10–12, 30, 32–33. | First compare eligible threat uses, retries, cancellations, conceded gaps, and what Wonderland persuaded Alice to leave alone. If free target selection or genuine deterrence already repays preparation, keep the baseline. If denial remains weak after players have learned the counters, vary one named Objection’s prepared effect and measure its effect on both seats. A general extra Objection, larger cap or shorter night changes many other choices. |

For the first playtests, keep Alice’s rules and stock fixed, pin the aid version, and include draws, unentered courts, interrupted sessions and zero-use rewards in the denominator appropriate to each question. Compare a single candidate with its unchanged baseline on fresh deals. Collect reasons from each seat after strategic disclosure is harmless. Candidate promotion needs a replicated improvement in its target measure and an acceptable effect on the other seat’s agency.
