Does one arena give the demo enough training variety?
=====================================================

======================  =============  ====  =====  ======  ======
Board set               Training maps  Wins  Draws  Losses  Score
======================  =============  ====  =====  ======  ======
40 fresh workshop maps              1  2050   2968     742  61.35%
40 fresh workshop maps              4  1867   3398     495  61.91%
Fixed demo                          1   260    396     112  59.64%
Fixed demo                          4   221    467      80  59.18%
======================  =============  ====  =====  ======  ======

Turning a whole board gave the gang exactly the same decisions. Four genuinely different training layouts improved the average held-out half-draw score by **0.56 percentage points** over training on one layout. The paired 95% interval runs from **−2.20 to +3.13 points**. The result is inconclusive against the preregistered three-point margin. For this demo, one training layout with randomized deployments is a defensible starting point. These results give little reason to author a large rotating arena solely for training.

All 40 test boards differ from every training board in physical geometry and in the movement, sight and cover tables used by the policies. They contain 39 distinct movement graphs; four of the 40 share a graph with at least one of the 24 boards in the combined training banks. The figure concerns whole-board transfer within this generator. See the `layout identity audit <../layout_identity/README.rst>`_.

Checking what the policy can see
--------------------------------

Whole-board rotations and reflections preserve the movement graph, distances, relative elevation, cover and sight lines used by the gang's 32 action features. The policy sees no absolute horizontal coordinates or compass direction. We recompiled every nonidentity quarter-turn/reflection combination on six base layouts with the real v5 geometry code. Every movement, distance, sight, range, crawl and assistance table agreed. In 84 matched pairs of complete games, all **48,559 legal rows, 8,498 decisions and 3,500 movement events** agreed exactly, including sampled routes and terminal results.

Distinct workshop-v2 layouts changed legal navigation routes in all 36 within-bank map pairs. With the same four fighters at the same starting stations, 33 of those 36 pairs also produced different opening menus or feature rows in at least one seat. Cropping a larger arena, changing connections, or moving cover could introduce genuine differences too. The reorientation check only covers moving the whole layout rigidly, including its terrain and deployment points. See the `full comparison <results/preflight.json>`_.

Learning and transfer
---------------------

Each of six paired training runs received a fresh four-board bank. In one arm the learner used its first board for every game; in the other it used all four equally. Each pair shared its initial weights, rollout seeds, learner seats, opponent schedule and optimizer. Each policy played 3,072 complete training games against Rookie and Veteran and then froze. Reference appeared only in the geometry check and evaluation. Each map uses the generator's ordinary randomized deployments.

=======================  ============  ====  =====  ======  ======
Board set                Map count     Wins  Draws  Losses  Score
=======================  ============  ====  =====  ======  ======
40 fresh workshop maps   1             2050   2968     742  61.35%
40 fresh workshop maps   4             1867   3398     495  61.91%
Fixed demo               1              260    396     112  59.64%
Fixed demo               4              221    467      80  59.18%
=======================  ============  ====  =====  ======  ======

Each generated-layout arm played 5,760 games against the same Reference. Four-map training produced 183 fewer wins and 247 fewer losses. Its outright win rate was 3.18 points lower (paired 95% interval −8.75 to +2.50). It scored higher in four of six training pairs and on 21 of 40 test maps, with one map tied. Training-pair score differences ranged from −3.13 to +3.18 points. On the one fixed presentation board, the descriptive score difference was −0.46 points across 768 games per arm.

The interval resamples matched training pairs, held-out layouts and paired match seeds while retaining both seats. Only six independent training pairs support inference about new training runs. Both arms used 18,432 training games, 192 optimizer updates in aggregate, and the same per-decision algorithm. Episode lengths differed. The one-map arm processed 1,737,130 total policy decisions and the four-map arm processed 1,767,730, about 1.8% more. The tested learning objective rewards a draw more than a loss; more drawn games can increase score while giving spectators fewer outright wins. This study measures neither presentation quality nor transfer to an unrelated generator.

Reproduction
------------

The `protocol <protocol.rst>`_ fixes the seed bands, budget and decision rule. The `training records <results/training.json>`_ include all initial/final parameters and per-update traces. The `evaluation <results/evaluation.json>`_ contains a W/D/L code for every frozen-policy fixture, per-replica counts, per-map differences and confidence intervals. No release model or game rule changed.

Run from the repository root in the project's Python 3.14 environment with NumPy 2.5.5. Gymnasium 1.4.0 is needed only for the independent public-interface check. Use a new output directory for a clean repeat::

   python -m experiments.layout_count_v5.run preflight --output /tmp/layout-count-v5
   python -m experiments.layout_count_v5.run fit --workers 2 --output /tmp/layout-count-v5
   python -m experiments.layout_count_v5.run evaluate --workers 2 --output /tmp/layout-count-v5
   python -m experiments.layout_count_v5.verify --output /tmp/layout-count-v5

The public-interface check replayed the first and last fixture seeds on the first and last holdout layouts and on the fixed board for all twelve policies, in both seats. Sampling from Gymnasium's float32 observations reproduced all 144 outcomes and used 6,410 learner decisions.

A clean repeat using two workers reproduced the saved preflight, training checkpoints and evaluation JSON byte for byte. The original run used three workers.
