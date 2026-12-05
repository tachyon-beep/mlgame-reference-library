# Gemini Carbon feedback: Docket 0002 pre-lock review

Reviewed against repository commit `62d479f`, Docket and both game books at
`0002.20261205T0830Z`. Corrections are prepared as `0002.20261205T1900Z`;
serial 0002 remains open. This report is analysis, not a new rules authority.
Licence: CC BY 4.0.

## Evidence and disposition

The supplied feedback correctly identifies the current 0830Z builds and the
preceding conformance errata. Its claim that all compiled Card-DSL files,
minimax proofs and 5,400 simulated matches remain valid cannot be verified:
the attachment supplies none of those artifacts, configurations or logs.
Unchanged rules do not establish that an external implementation was faithful
to those rules in the first place. No simulation or full-conformance claim is
adopted here. Existing Netrunner formal evidence concerns a different ruleset.

| Finding | Verdict | Action |
|---|---|---|
| PP-12 describes revealing a face-down Disperse target | Correct redundant/unreachable sentence. Its targets are specialists, helpers and attachments; HI-02 and PE-10 make them public. Powers are not targets. | Remove that sentence only. Preserve the legal targets and costs. TOWS Clear Out and Alice Shoo already name them correctly. |
| Alice Place #55 Tea-Table has no entry source | Correct for this stock: no Door arrival, Sentence reward or deck installer supplies this Wonderland Place. GD-01 does not require every available profile or feature to be exercised. | Record it as unused stock, not a conformance violation. Do not invent an arrival, installer or new rule to make the profile appear. |
| Guest #56 is therefore unreachable | Incorrect. PL-04's residue places the opening Door's faction helper directly, without a holding. Alice can legally decline both rounds, or finish in a muddle. | Clarify the Guest's opening-bonus entry in the profile reference; preserve card data. |
| Prepared Alice Retorts need an explicit location restriction | Correct omission in the preparation summary and quick reference; the full Retort step implied locality through its payment sentence without clearly excluding another Door. | State “from hand or prepared at this Door” in the Try and table reference, and restrict a prepared Retort to its Door in the preparation action. PP-05 and CH-04 supply the authority. |
| Overruled's generic effect is fused with Overruled!'s heart condition | Correct presentation issue in the keyword table and general step-5 summaries. The stock card itself has the intended condition. | Distinguish the generic Negate timing from the named card's active-heart condition. Keep the card, its recheck, and worked examples intact. |
| Round-one prologues have guaranteed clean finishes | Confirmed for both games by the concrete strategies below. This is a guarantee available to the Solver, not an inevitable result of every legal play. | Record reproducible witnesses and assess each game's design merits separately. No balance change is justified merely by the existence of a winning strategy. |

The duplicate Tea-Table name identifies a Quarter and a Place in different
columns and card types; it does not grant an extra rule or make the objects
interchangeable. A rename would be optional editorial work, not a mechanical fix.

### Guest reachability witness

Alice declines both prologue rounds. Deal D15, The Hatter's Watch, among the
opening Little Doors. It belongs to the Tea-Table Quarter. Place the residue
Guest there in a free support space, using PL-04 and the manual's setup step 5.
During a stage Try there, Wonderland spends one Objection and one Comfit for
the Guest's permitted raise. The Guest is Once Only and leaves at attempt close.
No Tea-Table Place is needed. This is a legal path, irrespective of whether an
optimal Alice would choose it; reachability and optimal play are different questions.

## Checked round-one strategies

Run from the repository root:

```sh
python docs/reviews/check_0002_prologue_witnesses.py
```

The checker reads current member profiles and opener routes from the manuscripts.
It checks the fixed strategy against every pass or legal one-clause helper raise
at each of its three attempts, for one, two and three local helpers. That covers
every way the two extra helpers can affect the chosen opener. Each response costs
one of the three responses and Supplies; helpers are each usable once. There
are no cards, external sources or hidden information in this round.

It enforces member effort, one capability per contributing member, one assistant,
and at most one push per attempt from a member who is not already fatigued. It
also rejects a deliberately weakened contribution as a negative control. This
checks two winning witnesses, not every strategy, the second round, main-game
balance, or a complete referee. It does not reproduce Gemini's minimax results.

| Game and target | Three attempts | Why every helper response can be met |
|---|---|---|
| Alice O2 “EAT ME”; Curious Alice and Nine Feet High | B: Curious gives Curiosity 2. A: Curious gives Curiosity 2, pushing if raised to 3. A: Nine Feet gives Tall 2, pushing if raised to 3. | The first raise reaches only Curiosity 2. Each later raise can be met by a different fresh member's push. Curious spends 2 Composure and Nine Feet spends 1. |
| TOWS O2 The Listings in the Window; Nadia and Devon | B: Nadia gives Hands 2. B: Devon gives Memory 2, pushing if raised to 3. A: Nadia leads with Hands 2 and Devon assists with Memory 2. | The first raise reaches only Hands 2. The second may require Devon's push. At the last stage, both printed requirements are 1 and only one can rise to 2. Each friend spends 2 effort. |

Alice passes 4, 7 and 8 response sequences with one, two and three local helpers;
TOWS passes 5, 10 and 12. These counts enumerate responses to the stated strategy,
not a sample of matches and not a measured win rate. Both finishes take three
ticks and award their printed head start. Both games still permit a muddle,
decline or failure under other choices.

## TOWS: lore and gameplay merits

**Lore.** The clean Listings ending earns a modest, credible success. The friends
replace anonymous instructions with listings carrying a name and a phone number.
The shopkeeper still answers the station; she checks with the crew first. If the friends follow another trail, the Listings card’s Left Behind text
still gives Booking the shopkeeper’s number. This is
local accountability, not defeating Channel 47 or undoing its return. It fits the
setting's genuine help, ordinary work and gradual dependence. The prelude brings
the friends to the station regardless of the result; success does not close the
story's central conflict.

**Gameplay.** Nadia and Devon's line teaches complementary capabilities, choosing
routes, spending effort, responding to a raise with a push, and combining two
people on the final stage. It provides a safe first competence experience. The
prelude design record expressly anticipates experienced players always Securing
something; this is not a newly discovered contradiction of its stated purpose.

The limitation is real: once the line is known, World placement and interventions
cannot prevent this head start. The effort and Fatigue they impose are cleared
before setup, so those costs exert no continuing pressure. Other head starts
(an extra Day action or starting Supplies) can still motivate other opener
choices. The witness does not establish that O2's extra opening card is best.
There is an incentive to reuse a known safe line, and a mandatory repeated
exercise can become a chore rather than an adversarial contest.

**Recommendation.** Keep the guarantee for 0002 as a deliberate introductory
success, with the solved strategy documented for researchers. Its narrative
payoff is sound. Do not present this opening as evidence of balanced competitive
play. Later human sessions should compare first-time learning with repeated
expert play, including the World's sense of agency.

## Alice: lore and gameplay merits

**Lore.** Curiosity followed by reaching at Nine Feet High expresses one girl's
changing ways of dealing with Wonderland. These are aspects of Alice, not two
independent people. The clean ending retains the cake's strange change of scale:
she drops a currant and wonders how far it will fall. A clean mechanical result
does not explain Wonderland or give Alice lasting control over it. Earning a
single-use Cake is a proportionate success, not the trial's final victory.

**Gameplay.** The line teaches choosing a sufficient capability, two responses
to pressure with different fresh aspects, and changing the leader. The manual's
“Try the cake” example already teaches most of it. That supports its use as a
learnable exercise, although this three-attempt line does not teach assistance
or mixed requirements. Its instructional coverage is narrower than TOWS's line.

Once learned, Wonderland cannot deny the Cake through any legal helper placement
or response. The two potential pushes consume resources that setup clears.
The Bottle and extra-Turn openers offer different bonuses, but this check does
not compare their value or prove that Cake is the best strategic choice. The
risk is repeatedly selecting the familiar cake lesson rather than encountering
new decisions. Any claim that repeated play remains enjoyable needs human evidence.

**Recommendation.** Keep it for 0002 as an explicit teaching success; its fiction
and reward make sense. Treat the case for compulsory repetition as weaker than
the case for its first use. Do not repair that concern by silently strengthening
the Dripping Creatures or changing the shared prologue. An experienced-player
shortcut or revised opener would be a separate design proposal with conformance
and balance consequences, not an erratum authorised by this review.

## ML interpretation and release scope

These witnesses are useful correctness controls: a suitably informed policy
should find a guaranteed clean finish. They are weak measures of general playing
strength. Benchmark reports should separate prologue decisions and head starts
from main-game results, and identify whether the policy received a taught line.
An experiment starting after the prologue must specify its starting bonus and
state construction; it is a declared scenario, not an unannounced rules change.

No card panels, rewards, decks, member capabilities or prologue rules change in
this correction. No human playtest or full-game proof is claimed. No serial is
closed. The separate ML-contract work remains necessary before broader claims.

## Build validation

The Docket PDF matched the manuscript in the builder’s 13,414-word check. The
101-page Alice manual passed the print-area, text and card-sheet checks. The
extracted words on all 27 standalone sheets also matched the 0830Z sheets.
The TOWS web table passed 41 tests and its census check. The Alice suite ran
110 tests with three skips.

The Alice renderer serves temporary print assets over loopback HTTP so Chromium
can render them in workspaces with local file navigation disabled. The TOWS print
layout gives the Years Later paragraphs a wider measure to preserve their page
count with the available Chromium renderer.

Both TOWS A4 editions passed the 103-page release check with matching text,
345 internal links and 26 current plates each. Both kit manifests and all nine
published artifact checksums verified. The Letter edition carries an existing
contents-page reference to “Night and sign-off” printed as `??` in both 0830Z
and 1900Z. This affects navigation in that edition.
