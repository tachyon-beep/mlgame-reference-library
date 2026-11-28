East quay, decision two
=======================

Question
--------

At the seed-11 opening, if B1 spends its last action holding East quay or moving to East barricade, how often does it fire in the next eight decisions when the same two released policies play on? This is one specified position, deployment and pair of policies. The two public opening clips and their first ten decisions were already known when this question was set.

Position and intervention
-------------------------

Use the v5 fixed demo arena, shipped Reference west and Veteran ×1 east, in both arms. Start the live game with seed 11. Sample decision one naturally. Require B1 to reach East quay, ready to spend its remaining action, and match the post-decision state and legal menu of the ×0 preset. At decision two consume the normal ×1 sampler draw with the original seed-11 stream in each arm. Record the actual pick. Replace it with one specified legal action in each arm: Hold or move to East barricade. Both actions must have positive ×1 probability. The ×0 policy takes no further part in the experiment.

Continuations
-------------

Run 2,048 pairs with continuation IDs 931240000 through 931242047 inclusive. Each pair begins at the same authentic seed-11 state with the same natural decision-two draw. Immediately before applying the chosen legal action, initialize independent pseudo-random streams for future game dice, Reference choices and Veteran choices using Python Random with seeds 8 × continuation ID, 8 × ID + 1 and 8 × ID + 2 respectively. Hold and barricade receive identical initial streams within each pair. Use sequential draws on demand. Divergent action sequences may consume different numbers of draws. Each side uses the released sampler for every subsequent decision. Play both arms to the engine’s natural endpoint. These are randomized futures of one reached position. A continuation ID is not an opening seed or spectator replay.

Separately replay native seed 11 without replacing any stream. Verify the natural ×1 match and the control branch imposing the same action agree decision by decision. Also play the alternate legal action with the original streams and the same ×1 policy afterward. Exclude these two illustrative paths from counts and intervals. Recheck both arms of the first eight registered continuation pairs through the spectator Match controller, including their full decision and outcome traces.

Measurements and reporting
--------------------------

Primary measure: fraction of complete continuations where B1 itself (east fighter ID 2) attempts at least one ranged attack at decisions 3 through 10 inclusive, counting a Shoot or Blind Fire event even on a miss. Count a game once. No shot before an early terminal state counts as no. Other fighters’ shots do not count. Report arm numerators/denominators, both discordant paired counts, and barricade minus hold in percentage points. For the terminal outcome report Veteran’s win, draw and loss counts, a paired 3 × 3 table and the win-rate difference using the same orientation. Estimate Monte Carlo uncertainty in each difference with the paired sample standard deviation divided by the square root of 2,048, times 1.96. These intervals describe continuation sampling at this position. There is no pass/fail threshold, tuning, seed exclusion or position-wide strength claim. Report either sign. Retain the paired ledger and a short presenter interpretation.
