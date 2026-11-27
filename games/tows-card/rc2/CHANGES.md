# RC2 changes

RC1 is the set at main `a2900e0`. This file lists what the `rc2` branch changes on top of it. The branch is prepared for a later merge and is not part of RC1.

## RC2-01 The finale

**Rule.** Three finale programs (P10, P28, P30) sit face up beside the listings from setup and stay out of the shuffle. The first time the crew Secures or Salvages a program with a Familiar mark in its header, at any position, the World books one finale and the other two leave the match. From Dawn 3 a booked finale takes the first empty place before any listing. If no finale has entered by the Dawn 5 refill, the World books one and it enters then, as a sixth program if the board is full. A finale can't be bumped and never books another.

**Why.** In RC1, P28 The Reunion Arrives is among the 12 unseen programs in 12 deals out of 25.

**Cards.**

- P10, P28 and P30 are marked Finale and run three positions: Ratings at II, Secured 3, Airs 3. P28 and P30 are tight from II with harder alternative routes at I. P10 is tight from I.
- P02, P05 and P19 gain "Familiar from III" and P16 gains "Familiar from II". Eight marked programs remain in the shuffle: P02, P03, P05, P24 (minors) and P12, P16, P19, P27 (majors).
- Setup shuffles 22 programs after the opening five, lists 13 and puts 9 away.

**Engine.** `FINALE` is added to the shared engine terms. Each game supplies its finale cards, trigger and two Dawns as data, or has none.

**Web table.** Finales zone, the World's booking step, refill and bump checks, the Dawn 5 entry, a logged table option in which the World bumping a marked program also books a finale, and finale fields in the game log.

**Evidence and its limits.** A one-Night solver (fresh three-friend parties, one carried item, two World helper raises) gives these shares of parties that can force a Secure:

| Finale | I | II | III |
|---|---|---|---|
| P28 | 85% | 60% | 10% |
| P30 | 80% | 60% | 10% |
| P10 | 70% | 70% | 25% |

A toy board-flow simulation suggested the timing and the number of marks. Neither models hands, Plans or a choosing World, and no human game has been played with this rule. The solver and simulation scripts are kept with the project files, not in this repository.

**Open for playtest.** Finale difficulty at I, whether a finale that enters on the Dawn 5 schedule should enter at II, the bump option, and whether C13, S04 and W34 need a change now that more programs are marked.

**Not yet done.** The printed rulebook, card sheets and Card Reference are not rebuilt. `playtest/deal.md` and the worked examples record matches played under earlier rules and are unchanged.
