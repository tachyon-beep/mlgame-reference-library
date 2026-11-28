Training arena variety protocol
===============================

Question
--------

At the same rollout budget, does rotating through more layouts improve a newly trained gang policy's score against the fixed Reference on fresh layouts drawn from workshop-v1?

Matched intervention
--------------------

* Train six independent pairs of rules-v3 linear softmax policies. Both members of each pair start with 28 zero weights. Each trains for exactly 64 updates of 96 games, or 6,144 games per policy and 73,728 total.
* For pair 0 through 5, create a bank of 96 consecutive workshop map seeds starting at 41000, 42000, 43000, 44000, 45000 and 46000 respectively. Shuffle each bank with its own fixed pool RNG (940100 plus pair index). The narrow arm uses the first three maps. The broad arm uses the entire bank. Nesting the small set makes additional map variety the intervention. Each pair gets a fresh three-map subset and bank.
* Each epoch shuffles the 96 slot indices with RNG seed 950100 plus pair index, continued across epochs. A broad-arm game uses that slot; a narrow-arm game uses its slot modulo three. Every narrow map appears 32 times per update and every broad map once. Both arms use the same sides, opponent, dice seed, policy-sampling seeds and optimizer settings for a given rollout. Outcomes can diverge after the first different decision.
* Training opponents are the unchanged production Rookie, Reference and Veteran. In every batch each appears 16 times on each side. Terrain is independent of match randomness. Training match seed ranges begin at 131 million plus one million per pair. Both arms use terminal returns of +1/0/-1 and the first 64 updates of the challenger experiment's policy-gradient/Adam schedule. No weights or prior games are imported from that experiment.
* There is no calibration, early stopping, ensembling or replica selection. Freeze every update-64 checkpoint before reserved or transfer evaluation. Only the registered training bank is used during fitting.

Primary evaluation
------------------

Use a new set of 48 workshop layouts with map seeds 70000–70047. On each layout each trained policy plays the frozen Reference for 16 distinct match seeds starting at 151 million plus 1,000 times layout index. Replay both starting sides for every seed. Use the same fixtures for all 12 policies (18,432 games).

The primary effect is the mean score difference between broad and narrow arms across the six paired replicas, 48 layouts, match seeds and both sides. Count a win as one and a draw as half. Calculate a 95% crossed bootstrap interval by resampling training pairs and test layouts independently and matched side-swapped seeds within each sampled layout. Report per-replica effects, layout effects, W/D/L and raw outcomes.

A gain of at least three score points per 100 games with lower bound above zero supports the broad arm. A loss of at least three points with upper bound below zero supports the narrow arm. If the full interval lies strictly inside a margin of ±3 percentage points, classify it as practically equivalent at this budget. Otherwise classify it as inconclusive. The interval is approximate with six independent training pairs.

Secondary transfer
------------------

After freezing, evaluate both arms on their pair's three shared familiar maps, with 32 new seed pairs per map from 161 million plus 100,000 times pair index and 1,000 times map index. This comparison measures extra repetition of the narrow arm's own maps. Also play 128 new live-board matches per policy against the same Reference, using seeds 171000000–171000127 and the presentation deployment (Reference on side 0). Report both descriptively and keep them out of model selection.

This study concerns final performance under a fixed number of games on one version of the workshop generator. It does not determine the best map count, the best generator, or the performance on other gameplay rules, architectures, or training budgets.
