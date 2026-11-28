One intermediate opponent or a lottery between two opponents?
=============================================================

The fixed-board scale study published 42 outright opponent wins in 1,024 games for Veteran ×0 and 439 in 1,024 for ×1, both against released Reference. The midpoint study noted the expectation identity for draw-weighted scores across other parents. Here test an actual per-match endpoint lottery against the one-in-four outright target. No new training, search, adjustment, engine mode or hidden policy identity.

Set the probability of selecting ×1 to exactly (256−42)/(439−42) = 214/397. Select ×0 otherwise. This number uses only the earlier fixed-board endpoint wins. Keep it fixed regardless of the observed endpoint counts or the achieved rate. Comparator A uses the previously qualified ×0.35 Veteran throughout. Strategy B samples one of the two original endpoints once before each game and retains that team policy until the terminal state. The player remains the released Reference for both strategies.

Games and selection
-------------------

Use the fixed rules-v5 presentation arena and 2,048 fresh match seeds 978260000 through 978262047 inclusive. In ascending seed order, play Reference west and then east. Generate all 4,096 lottery draws in that same order before play using Python random.Random(978265001).randrange(397); values 0 through 213 inclusive select ×1. These draws use a stream independent of all simulator and policy samplers. Do not stratify, rebalance, retry or omit draws. Export the integer and chosen endpoint for every fixture. Each seed and seat supplies one A and one B complete game using their native match, dice and policy samplers. Preserve all 8,192 outcomes. A matched seed block includes both seats, both strategies and the observed lottery assignments.

Primary endpoint and uncertainty
--------------------------------

Compute B's fraction of outright opponent wins. Draws count separately. B qualifies only if its two-sided 95% percentile interval lies wholly in [0.21,0.29]. Report inside, disjoint or overlapping. Use 20,000 whole-seed bootstrap resamples with replacement, NumPy default_rng(978266144), linear quantiles; include both deployments and both strategies unchanged within each block. Matched secondary comparison is B minus A in outright win rate, with a pointwise 95% percentile interval from the same resamples. Report A's W/D/L and rate, both deployment splits, B's endpoint selection counts and its observed W/D/L conditional on the selected endpoint. None of the secondary counts changes the primary decision. An equal marginal win rate does not establish equivalent play or equivalent per-match probability.

One descriptive measure of within-game behavior
----------------------------------------------

At the first opponent decision with at least two legal choices, verify that both strategies reached the same full pre-action snapshot and ordered legal menu. Compute each acting policy's normalized choice entropy, −sum(p log p)/log(number of legal actions), using its native probabilities. Zero probability contributes zero. One means a uniform menu. If neither game reaches a nonforced opponent decision, count that absence and omit it from this measure only. Treat an unexpected state mismatch as a failed consistency check. Report means for A, all B and B grouped by the sampled endpoint, plus B-minus-A mean entropy and a descriptive paired 95% interval from the same whole-seed bootstrap (ratio of total difference to eligible fixtures). This measures the probability spread at one decision; it does not measure a spectator's perception or entropy over an entire game.

Keep the full paired ledger, a reproducible runner, released model/pack fingerprints and the native exact ×0.35 file digest. Verify both A and the B endpoint selected on the first new seed, Reference west, through the sealed viewer's standard --play and replay verifier; check terminal identity, recorded opening probabilities, outcome and decision count. The two independently playable fixtures expose the actual policy identity. Interpret the result only for the named opponent pool, Reference, fixed board and balanced seats.

Bound to 8,192 games, at most two single-threaded workers and five minutes; expected cost roughly 20–45 seconds on the observed host. No other win target, lottery or gameplay metric will be fitted after seeing results.
