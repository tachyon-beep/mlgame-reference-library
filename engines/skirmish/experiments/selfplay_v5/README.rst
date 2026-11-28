Can a gang learn by playing itself from scratch?
================================================

Yes. All six self-play learners improved against the released Reference. Their average score rose from 36.94% at initialization to 63.08% after 6,144 games apiece. Outright wins rose from 4.82% to 33.18%. Training used only fresh policy weights, the existing v5 action features and the terminal win/draw/loss reward. The released Reference first appeared in evaluation.

Practicing against a fixed beginner did even better on the primary matchup. The control scored 69.92% against Reference and won 56.23% outright. All six controls outscored their paired self-play learner at the same training-game budget. These two findings answer separate questions. A game can supply a useful learning signal without a pretrained teacher. For this objective and budget, keeping the initial opponent frozen produced more outright wins.

Reserved results
----------------

Each row contains 4,608 final games, comprising six training replicas, 24 fresh workshop-v2 maps, 16 seeds per map and both possible learner seats. All comparisons use the same fixtures and frozen opponents. The score awards one for a win, half for a draw and zero for a loss.

===============  ==============  ====  =====  ======  =====  =======
Opponent         Learner         Wins  Draws  Losses  Win %  Score %
===============  ==============  ====  =====  ======  =====  =======
Reference        Initial         222   2960   1426    4.82   36.94
Reference        Self-play       1529  2755   324     33.18  63.08
Reference        Fixed opponent  2591  1262   755     56.23  69.92
Veteran          Initial         96    1893   2619    2.08   22.62
Veteran          Self-play       544   3253   811     11.81  47.10
Veteran          Fixed opponent  812   2220   1576    17.62  41.71
External 516101  Initial         183   3232   1193    3.97   39.04
External 516101  Self-play       1321  3032   255     28.67  61.57
External 516101  Fixed opponent  2563  1245   800     55.62  69.13
===============  ==============  ====  =====  ======  =====  =======

The preregistered self-play learning test required a ten-point score gain against Reference, a positive simultaneous 95% lower bound and improvement in at least five of the six replicas. Self-play gained **26.14 percentage points** with a simultaneous interval of **+20.74 to +31.54**. Every replica improved, by 16.1 to 29.9 points. The separate superiority test required a five-point gain over fixed-beginner practice under the same uncertainty and replica criteria. Self-play scored **6.85 points lower**, with an interval of **−12.29 to −1.41**. No replica favored self-play on that comparison. Its outright win rate was 23.05 points lower.

Self-play also improved over its own initialization against Veteran (+24.48 score points) and a previously trained external neural player (+22.53). Against Veteran, self-play scored 5.39 points more than the fixed-opponent control (secondary simultaneous interval +0.02 to +10.77) while winning 5.82 points fewer outright (interval −10.87 to −0.76). It lost 811 games against Veteran compared with the control's 1,576, and drew 3,253 compared with 2,220. Against the external player, fixed-opponent practice scored 7.56 points more than self-play. The best training opponent for one measured matchup can differ from the best for another.

What happened during training
-----------------------------

Both arms had the same six independent initializations, opponent architecture, 64 updates and 96-game batches. The only training intervention was whether the opposing weights followed the learner after each update or stayed at their shared beginning. Each game updated one balanced focal seat. Neither arm received action labels, demonstrations or bonuses for specific tactics. Both used the same engineered observations, legal actions and terminal reward. The following draw-adjusted scores come from a sealed panel of six separate validation layouts against Reference. No checkpoint selection or stopping decision used these curves.

======  =================  ======================
Update  Self-play score %  Fixed-opponent score %
======  =================  ======================
0       40.7               40.7
8       53.6               55.6
16      59.5               60.2
32      66.3               67.5
48      66.4               67.7
64      64.5               73.4
======  =================  ======================

Draws accounted for 74.4% of self-play training games and 35.0% of fixed-opponent training games. One self-play replica drew every game in its last eight training updates (768 games) and made the smallest held-out score gain against Reference (+16.1 points). Identifying why the draw rate changed would require a separate experiment.

Resource use was matched by complete games and optimizer updates. Self-play used 3,812,877 game decisions versus 3,131,613 for fixed-opponent practice because episodes had different lengths. Focal-side policy-gradient decisions were 1,904,411 versus 1,756,156, an 8.4% difference. The self-play arm used 21.8% more game decisions in total.

Scope and reproduction
----------------------

Uncertainty resamples paired training replicas and held-out maps independently, then matched seeds within sampled maps, keeping all seats, stages, metrics and opponent conditions together. Simultaneous intervals cover the two primary contrasts together and the ten secondary contrasts together. The study covers six independent small linear learners trained on three mirrored layouts per replica, one learning recipe, one terrain-generator family and three fixed anchors. Its conclusions concern those conditions. All training and held-out checkpoints remain research artifacts.

From the project root, with Python 3.14 and NumPy 2.5.5 available for the external checkpoint and statistics, use a fresh output directory::

    python -m experiments.selfplay_v5.fit --output /tmp/necro-selfplay-reproduction --workers 3
    python -m experiments.selfplay_v5.evaluate --output /tmp/necro-selfplay-reproduction --workers 3 --training-sha da43a677149012bbb18595e939abb3177adef747831a7e040eb8b5a0a99e1647
    diff -rq experiments/selfplay_v5/results /tmp/necro-selfplay-reproduction
    OPENBLAS_NUM_THREADS=1 python -m experiments.selfplay_v5.verify --output /tmp/necro-selfplay-reproduction

The frozen design is in protocol.rst. The 73,728 training games produced the checkpoints and full per-update traces in results/training.json. Validation used 6,336 games and the final test used 41,472 games. The files results/validation.json and results/heldout.json hold the per-seed outcomes from the learner's perspective. The file results/summary.json contains the learning curves, all wins, draws and losses, replica comparisons, grouped intervals and primary test decisions. The independent check recomputed all 126 validation/final score cells and paired replica contrasts, and reconciled 216 boundary games through the spectator (18,094 decisions). A separate clean fit of the first registered replica pair reproduced both entire training traces and all saved checkpoints exactly. Reanalysis of the saved seed ledger reproduced the uncertainty report byte for byte.
