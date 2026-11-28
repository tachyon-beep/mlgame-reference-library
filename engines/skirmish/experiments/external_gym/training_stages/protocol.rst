Does a halfway checkpoint give the exhibition player a third opponent difficulty?
=================================================================================

Freeze the v5 demo board and the released Gym player 516101:trained. Use the
same Gym network’s weights at updates 0, 24 and 48 as opponents. One policy
controls each side. This checks a practical alternative to scaling opponent
weights on this particular exhibition, with a single predetermined midpoint.

Reproduce the unmodified training schedule at 8898b2a, replica 516101 in
slot zero. Keep its original initialization, opponent and layout assignments,
optimizer and learning-rate decay across all 48 updates of 64 episodes.
Capture the weights after update 24 (1,536 games). Before evaluation, require
exact agreement of the initial and final parameters and all 48 trace rows
with the shipped run. Save the midpoint and identify the source update in
its manifest. The actor pack's trained field identifies a serialization slot.

Run 2,048 consecutive seeds starting at 3678500000 on the fixed demo board
with each opponent in both deployments, 12,288 games total. Use both teams'
ordinary live samplers. Freeze the seed set and the comparison before
running fixtures. Confirm a live trace for each stage against a measured
fixture. At most two workers with one numerical-library thread each.

For each opponent report wins, draws and losses and the score counting draws
as half a win. Use outright opponent wins for the two primary contrasts,
halfway minus initial and final minus halfway. For each seed keep both seats
and all stages together. Resample the 2,048 whole seeds 10,000 times using
NumPy PCG64(36785031). Use the 1.25th and 98.75th percentiles with linear
interpolation for each contrast (Bonferroni simultaneous coverage of at
least 95%). Recommend halfway as a separate difficulty only when both lower
bounds exceed three percentage points. Otherwise retain the current
exhibition lineup. Report the observed ordering, including any ties or
reversals. Do not search other updates on these seeds.

The final opponent has the same weights as the player. Check the paired
mirror outcomes and the implied 50% half-draw score. Interpret the results
conditional on this policy, board and training run. They do not establish
how often intermediate checkpoints work across new learners.
