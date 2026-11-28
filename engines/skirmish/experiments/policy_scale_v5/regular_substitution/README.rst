Can scaled Veteran stand in for Regular?
========================================

**Yes, for the three outcome rates against Reference on the fixed v5 demo
board, within the registered five-percentage-point margin.** We replayed the
same 1,024 fresh seeds with Reference in each deployment against update-11
Regular and against Veteran ×0.35. Each setting played 2,048 games.
No policy was trained or selected in this comparison.

==============  ==============  ==============  ===========================
Outcome         Regular         Veteran ×0.35   Change in points (interval)
==============  ==============  ==============  ===========================
Opponent wins   508 (24.80%)    478 (23.34%)    −1.46 [−4.35, +1.42]
Draw            1,198 (58.50%)  1,227 (59.91%)  +1.42 [−2.05, +4.88]
Reference wins  342 (16.70%)    343 (16.75%)    +0.05 [−2.54, +2.69]
==============  ==============  ==============  ===========================

The intervals are simultaneous nominal 95% paired bootstrap intervals.
Every resample kept the four games for a seed together. The upper limit for
the draw-rate change was +4.883 points, close to the +5 boundary. These
intervals describe uncertainty across seeds for these particular opponents,
rules and arena. Similar overall rates can accompany visibly different
decisions within a game.

Watch the first registered pair
-------------------------------

Use Reference west and seed **3409217000**. Through decision 17 both matches
have the same actions and board states. At decision 18, round three, Regular's
B1 shoots A1 and misses (34.24% probability of choosing that shot).
The scaled policy's B1 takes aim (4.86% probability of choosing Aim).
The percentages refer to action selection. The example was the first
divergence in registered seed and deployment order.

From the extracted standard demo directory, use its supplied checkpoint to
make the comparison pack. These commands also work from the repository root::

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 0.35 --output veteran-0.35.json
    python3 demo.py --add-opponent Scaled veteran-0.35.json --series regular Scaled --seed 3409217000 --seeds 1 --output regular-vs-scaled.json
    python3 demo.py --add-opponent Scaled veteran-0.35.json --verify-series regular-vs-scaled.json
    python3 demo.py --add-opponent Scaled veteran-0.35.json

Open **Match series → Open results**, select the new results file, and use
**Inspect decision 18** under Reference west to play each opening. The
registered `portable fixture <results/viewer.json>`_ opens the same way.

Reproduce the full study
------------------------

Run from the repository root, passing a new or empty output directory::

    python3 -m experiments.policy_scale_v5.regular_substitution.run --output /tmp/regular-study
    python3 -m experiments.policy_scale_v5.regular_substitution.audit /tmp/regular-study
    diff -rq experiments/policy_scale_v5/regular_substitution/results /tmp/regular-study

The `frozen protocol <protocol.rst>`_ fixes the margins, streams, pairing and
fixture choice. The `ledger <results/matches.csv>`_ records all 4,096 games.
The `summary <results/summary.json>`_ identifies each checkpoint, each seat's
counts and the unrounded intervals. The `replay hashes <results/reconciliation.json>`_
cover the first eight seeds across both seats and opponents. Each of those 32
games was played through the spectator and replay-verified. The separate
audit checks the ledger schedule, both seats' counts, the three bootstrap
intervals and the four-game viewer fixture.
