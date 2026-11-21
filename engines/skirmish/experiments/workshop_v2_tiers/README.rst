Do the three difficulty tiers transfer to fresh Workshop v2 maps?
================================================================

Yes, against the frozen Reference. Rookie scored 38.0%, Regular 54.8%, and Veteran 67.4% across 64 previously unused maps. Both adjacent improvements cleared the preregistered five-point threshold and remained positive in simultaneous layout-bootstrap intervals. Each map hosted the same three matchups with the same 24 seeds and both starting seats.

=================  =====  =====  ======  =====  =======
Tier vs Reference   Wins  Draws  Losses  Win %  Score %
=================  =====  =====  ======  =====  =======
Rookie               199  1,936     937    6.5     38.0
Regular              764  1,839     469   24.9     54.8
Veteran            1,250  1,638     184   40.7     67.4
=================  =====  =====  ======  =====  =======

Each tier played 3,072 games. Score awards one point for a win and half for a draw. More than half of each tier’s games ended in draws.

=================================  =====  ============  ======================================
Paired difference, percent points  Gain   95% interval  Multiplicity-adjusted interval
=================================  =====  ============  ======================================
Regular − Rookie, score            +16.8  +15.3, +18.4  +15.1, +18.6
Veteran − Regular, score           +12.5  +11.1, +14.0  +10.9, +14.2
Regular − Rookie, win rate         +18.4  +17.0, +19.9  Secondary outcome
Veteran − Regular, win rate        +15.8  +13.8, +17.8  Secondary outcome
=================================  =====  ============  ======================================

The bootstrap resampled whole maps 20,000 times, keeping all seeds, both seats and all tiers together. The two primary score contrasts use 97.5% intervals for simultaneous 95% coverage by Bonferroni adjustment. Mean scores also rose in order within each Reference seat: 38.2%, 54.5%, 68.2% with Reference on side zero and 37.8%, 55.1%, 66.5% with Reference on side one.

All 64 boards have different geometry and policy-visible tables, including when compared with the nine boards used to fit the released opponents. The 64 represent 54 movement graphs, and three reuse a movement graph from tier training. The `layout identity audit <../layout_identity/README.rst>`_ checks station relabellings, rigid transforms and seat swaps.

Variation by map
----------------

Regular beat Rookie on both score and outright win count on every map. Veteran’s score exceeded Regular’s on 62 maps, tied on one, and fell below it on one. By outright wins, Veteran led Regular on 60, tied on two and fell behind on two. On the one score reversal, workshop-v2-29471023, Regular went 11/30/7 (wins/draws/losses) and Veteran went 10/31/7. That half-point difference in 48 games illustrates the precision of an individual map estimate. The experiment measures these frozen checkpoints against one opponent and one layout generator. It provides no training-replica uncertainty or estimate of difficulty against human players.

Reproduction
------------

From the repository root, run the standard-library evaluator::

    python3 -m experiments.workshop_v2_tiers.validate_tiers --output /tmp/tiers-reproduction

The fixed inputs, endpoints and decision criteria are in `protocol.rst <protocol.rst>`_. All games use the spectator Match interface. For four predetermined map/seed combinations, all three tiers and both seats also matched a direct engine rollout’s full terminal state (24 comparisons). The scripts use one CPU worker. A second run reproduced all four machine-readable result files byte for byte.

`matches.csv <matches.csv>`_ has one row per map/seed and six tier-perspective outcome codes. A column ending in ref0 places Reference on side zero. `per_layout.csv <per_layout.csv>`_ has every map’s counts and contrasts. `results.json <results.json>`_ records the statistics and engine and checkpoint fingerprints. `reconciliation.json <reconciliation.json>`_ contains the terminal-state checks. To regenerate the tables and bootstrap from the saved outcomes, run the same command with ``--analyze-only`` and the corresponding output directory.
