One target for two fixed player policies
========================================

The previous transfer study applied one fixed ×0.35 Veteran opponent to several released player checkpoints. Here the fixed players are Rookie and Veteran. The question is whether a separate opponent weight multiplier chosen once for each player delivers a common 25% outright opponent win rate. The target band is [0.21, 0.29]. Draws count separately. The arena is the v5 presentation board throughout. Every seed is played with the player in both deployments.

Use the published middle_v5 policies pack for all source weights. Build every candidate with the stock scale_checkpoint.py and attach it as Target. In the stock demo.py --calibrate command, select the player checkpoint using --reference-checkpoint and --reference-key. Use the same tiers lineup, checkpoint names and game engine for tuning, qualification and the live example.

Scale selection
---------------

Use the 256 tuning seeds 901470000 through 901470255 inclusive. For Rookie's opponent, measure ×0.00, ×0.18 and ×0.35. For Veteran's opponent, measure ×0.35, ×0.68 and ×1.00. These grids go downward and upward from the prior comparator in the directions suggested by the earlier transfer study. Play all 3,072 tuning games before selecting a scale. Do not pool historical games into these estimates.

For each player, take the outright counts (512 games per grid point). Exactly 128 wins selects that grid point, taking the smallest scale if more than one qualifies. Otherwise use the first adjacent interval, scanning upward in scale, whose counts straddle 128 in either direction. Linearly interpolate in integer hundredths of scale to 128 wins and round to the nearest hundredth, ties upward. With no straddling interval choose the measured grid point closest to 128 wins, ties to the smaller scale. Keep the two resulting choices regardless of the tuning estimates or their similarity to each other. Write the tuning outputs and selected scale record before starting qualification.

Qualification
-------------

Use the independent 2,048 consecutive seeds 912580000 through 912582047 inclusive. Measure the selected scale and comparator ×0.35 against each player on all these seeds in both deployments. If the selected scale equals the comparator, reuse its identical qualification output. Each distinct matchup supplies 4,096 games; at most 16,384 qualification games, 19,456 games in total. No subsequent tuning or extra seeds. Candidate and comparator counts and rate differences are descriptive. Retain every aggregate, including both deployment splits and the endpoints of each range.

For each selected scale, treat the fraction of wins in its two deployments per seed (0, 0.5 or 1) as the independent bounded observation. Around its pooled win rate compute a two-sided Hoeffding interval with radius sqrt(log(80)/(2*2048)), clipped to [0,1]. This affords at least 95% simultaneous coverage over both selected settings by Bonferroni, conditional on the tuning cohort and the independent seed-block assumption. The primary test passes only if both simultaneous intervals are wholly inside the closed target band. Report each setting as inside, disjoint, or overlapping the target band. Intervals that overlap an edge leave qualification inconclusive. The stock command's individual 95% intervals are secondary. Report the earlier fixed ×0.35 comparison with each player's new cohort, including draws and losses. No evidence about human difficulty, other boards, or additional player policies follows.

Inspect the selected Veteran-player fixture at the first qualification seed with player west, regardless of result. Use the extracted distribution's real viewer or CLI replay and check the attached models, winner, terminal reason, rounds and decision count against the command's representative fixture. State how to reproduce the observed first action and the final result.
