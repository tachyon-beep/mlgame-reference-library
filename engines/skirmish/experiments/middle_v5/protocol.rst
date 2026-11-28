Can the v5 demo support a third difficulty?
===========================================

The published release has Rookie (update 1), Reference (8) and Veteran (64). Its earlier coarse calibration did not qualify a middle opponent. This follow-up tests five previously unexported actual training updates, 6, 7, 9, 10 and 11. The old reports motivate the question. They supply no new calibration or test games. All candidates face the same fixed v5 Reference with identical rules, features, action sampler and weights for their opponent. The claim concerns difficulty against this particular Reference.

Weight reconstruction
---------------------

Repeat the original three v5 training runs exactly, including opponent schedules and all 64 updates. Verify all previously exported per-replica checkpoints and training traces against the published training record, and verify the three released averaged weights exactly. The source policies SHA-256 is 637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af. As in the original training recipe, average the three same-update vectors componentwise. Only the five named updates can compete. Do not interpolate between updates or include Reference's own checkpoint.

Selection and freeze
--------------------

Compare Rookie, each candidate and Veteran versus Reference on 24 fresh workshop maps 880000 through 880023. All models play the same 32 seeds per map, each with Reference on both sides, for 1,536 games per model. The first match seed is 341000000 plus 10000 times the zero-based map index. A win scores one, a draw one half, a loss zero. Use opponent perspective throughout. For each candidate calculate the candidate-minus-Rookie and Veteran-minus-candidate gaps in outright wins and in score. Select the candidate maximizing the smallest of its four gaps; break exact ties by earlier update. All four calibration gaps must meet ten percentage points. If none qualifies, publish the result, leave the reserved games unopened and stop. Otherwise freeze a candidate pack and its checksum before starting any test games.

Confirmation on new terrain and the live board
---------------------------------------------

For the frozen Rookie, middle and Veteran opponents, reserve 48 fresh workshop maps 890000 through 890047. Evaluate 32 fresh match-seed pairs per map starting at 351000000 plus 10000 times the zero-based map index. Every seed is played in both seats for each tier, 3,072 games per tier. All four adjacent outright-win and score gaps must reach eight percentage points. Each must have a one-sided simultaneous 95% lower bound of at least four points. Record W/D/L and per-layout counts.

Independently sample 768 new fixed-demo seeds 361000000 through 361000767, using the live configuration with Reference on side zero. Require all four adjacent gaps to reach five percentage points with simultaneous one-sided 95% lower bounds strictly above zero. This corroborates the audience-facing claim for the one demo board. Both confirmation gates must pass before recommending a third tier. Report all contrasts even on failure, without adjusting weights, cases, labels or gates.

Within each confirmation family separately, use 4,000 bootstrap replicates with RNG seed 554093. Resample maps then complete paired seed groups with replacement. On the one fixed board, resample seeds only. Retain all tiers and seats within each seed group. Use the 50th smallest replicate (the 1.25th percentile, Bonferroni for four contrasts) as each lower confidence bound. Interpret these as approximate sampling bounds on the specified maps/seed populations. Report the first fixed-demo win, draw and loss seeds for each tier descriptively. The weights share a training history, so even positive results do not establish a general learning-curve law or guarantee a game's outcome.
