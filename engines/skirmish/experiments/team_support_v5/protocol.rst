Frozen team policy and recovery assistance, rules v5
===================================================

Protocol fixed before generating any match or inspecting an actor's choice for
this study. The sample is 512 complete games on the fixed demo board: every
integer seed from 4187600000 through 4187600255 inclusive, each played with
Reference in seat 0 and seat 1 against the shipped tiers-lineup Veteran. Both
sides supply recovery states. These are fresh match seeds; the board is familiar.
The three external Gym actors (516101, 516103, 516107) are evaluated offline.
Each actor's initial and trained checkpoints see exactly the same masked public
team observation. Neither checkpoint influences the sampling games.
The actors.json SHA-256 is
80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef.

Count all recovery menus and all menus offering both solo and helper choices.
Take the first such menu per game, irrespective of side, helper choice,
subsequent dice, or outcome. This weights games equally within the eligible
sample. The number of eligible games depends on play. A helper is any legal
recover action with a non-null target; a null target means solo recovery.
Choosing an injury die after recovery is a separate decision.

For each sampled menu and actor, compare the total probability on helper
actions after and before training. Primary estimate: average the three paired
probability differences per menu, then average over menus. Report both
probability levels, the signed change, per-replica differences, and a 95%
percentile interval from 5000 resamples of the 256 seed clusters (two seats
together, including clusters with no sampled games), NumPy RNG seed 761105.
A shift of at least five percentage points in either direction with interval
excluding zero in that direction qualifies as a material shift on these states.
The interval describes sampling of match states conditional on these actors.
No match-level benefit, policy coordination mechanism or generalization to new
boards is tested.

Verify the first eligible game in seed/Reference-seat order independently using
the public spectator match, exported replay and decision observation inspector.
Check legal action order and masked observations, report the actual decision
and each actor's paired helper probabilities. No training or game changes.
