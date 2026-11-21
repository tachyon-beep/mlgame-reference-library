Five difficulty settings from one trained policy
============================================

One trained Veteran policy produced five distinguishable score levels against
Reference on the fixed demo board. Its outright win rate rose from 4.1% at
scale 0 to 42.9% at scale 1. Across the 24 Workshop layouts, the first three
increases cleared the registered threshold. The final increase was too small
to establish a fifth level there.

The only change between settings was a multiplier on Veteran's 32 learned
weights. At zero, its team samples uniformly from the legal actions. At
positive scales it preserves its preference order in any given position.
A higher scale makes its preferred actions more likely. Each game used one
setting throughout, with the same Reference, rules and action sampler.

In the live East quay opening, B1 can hold or advance. A separate
`paired study <east_quay/README.rst>`_ tests that single decision while
keeping the same trained policy in both continuations.

A separate `held-out calibration test <target_win_rate/README.rst>`_ asked whether these measurements could predict a setting for one outright Veteran win in four. The interpolated setting missed its registered acceptance criterion.

Game outcomes
-------------

Wins, draws and losses are from the scaled opponent's perspective. Each fixed
board row covers 1,024 games and each Workshop row covers 768, with both
deployments equally represented. A win earns one point and a draw half a point.

.. csv-table::
   :header: "Veteran scale", "Fixed wins", "Draws", "Losses", "Score", "Workshop wins", "Draws", "Losses", "Score"

   0, 42, 700, 282, 38.28%, 29, 505, 234, 36.65%
   0.25, 178, 629, 217, 48.10%, 109, 515, 144, 47.72%
   0.5, 307, 584, 133, 58.50%, 232, 444, 92, 59.11%
   0.75, 408, 508, 108, 64.65%, 293, 427, 48, 65.95%
   1, 439, 522, 63, 68.36%, 298, 433, 37, 66.99%

Registered test
---------------

Each gap is higher-scale minus lower-scale score in percentage points. The
registered five-step claim required all four one-sided simultaneous 95% lower
bounds to exceed zero within the same arena family.

.. csv-table::
   :header: "Scale change", "Fixed gap (pp)", "Fixed lower bound", "Workshop gap (pp)", "Workshop lower bound"

   0 to 0.25, +9.81, +7.13, +11.07, +8.46
   0.25 to 0.5, +10.40, +7.28, +11.39, +7.29
   0.5 to 0.75, +6.15, +3.17, +6.84, +3.84
   0.75 to 1, +3.71, +0.93, +1.04, -2.02

The fixed-board analysis resampled the 512 matched seeds. The Workshop
analysis resampled whole layouts, keeping all 16 seeds for each selected
layout. Each of the 10,000 bootstrap draws kept both deployments and all five
scales paired. The seeds were 913762000 and 913762001 respectively. Each
lower bound uses the linearly interpolated 1.25th percentile, with a
Bonferroni adjustment for the four comparisons within its arena family.

Descriptively, the score estimates increased on each deployment in both
families. The final Workshop increase varied by board. Scale 1 scored higher
than 0.75 on nine layouts, tied on four and scored lower on eleven. These
results describe this trained opponent against one frozen Reference on these
boards. Workshop uses fresh match seeds on the same layouts as the midpoint
study. The increases in difficulty also vary in size.

Live demonstration
------------------

Run ``python3 demo.py --lineup scales`` to watch or compare any two settings
against Reference. To load one of the same policies through the standard
checkpoint interface, run the following from the repository root::

    python3 demo.py --checkpoint experiments/policy_scale_v5/results/policies.json --policy-key 0.5

For seed 11 with Reference west, ×0 and ×1 both move B1 to East quay first.
At decision two the legal choices and random draw still match. Under ×0 each
action has a 20% chance and B1 holds. Under ×1 the model puts 81.4% on East
barricade and 2.6% on Hold, and B1 advances. This opening was selected by
comparing the first two actions in ascending seed order. The final result
played no part in its selection.

Why did the barricade score higher?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

At decision two on seed 11, inspect Veteran ×1's sampled move to East
barricade alongside the next most probable move, East gantry. The model
assigned 81.4% to the barricade and 9.0% to the gantry.

==========================  ===================  ===============  =====================
Feature                     East barricade       East gantry      Score difference
==========================  ===================  ===============  =====================
Destination in cover        Yes                  No               +2.222
Links closer to enemy       1                    0                +0.497
Elevation                   0                    1                −0.513
==========================  ===================  ===============  =====================

The linear policy scores each legal action by multiplying its feature values
by the learned weights and adding the products. Both actions are moves, so
that part cancels. The barricade's net advantage of 2.205 score units makes
it about 9.07 times as likely to be sampled as the gantry. The five-action
menu determines each move's percentage. These numbers tell you what changed
the scores. B1 can still take either route.

Follow B1 past the opening
~~~~~~~~~~~~~~~~~~~~~~~~~~

Pause both games after decision nine. A1 has just climbed to West platform in
both games. At ×1, B1 is at East barricade and the model gives shooting A1 an
83.8% chance of selection. Step once and B1 pins A1 without wounding it.
At ×0, B1 is still at East quay. Shooting A1 is absent from its legal menu.
The rifle reaches five board units. West platform is 5.90 units from East quay
and 4.34 units from East barricade. Check **Available actions** while paused
at decision nine, then step. The ×0 fighter takes aim at decision ten.

For a later surprise, pause the ×0 game at decision 47. B1 is pinned at West
barricade below A1 on West gantry. At decision 48 it chooses Blind Fire with
one chance in six under the uniform policy. The dice then come up 6 to hit,
5 to wound and 6 for injury. A1 goes out. Both matches eventually draw, with
a different Reference fighter surviving in each. Subsequent choices and dice
also diverged after the opening. These two games illustrate a tactical
difference. The paired study above measures difficulty.

In the `fixed-board ladder study <ladder/README.rst>`_, either opponent fighter
used a ladder in 75.7% of ×0 games and 50.0% of ×1 games. The paired comparison
covered 512 seeds from both seats.

The checkpoint keys are ``0``, ``0.25``, ``0.5``, ``0.75`` and ``1``.

Reproduction
------------

From the repository root, verify the summary from the saved ledger with
``python3 -m experiments.policy_scale_v5.analysis --check``. To replay all
8,960 games into a fresh directory and compare the result, run::

    python3 -m experiments.policy_scale_v5.run --workers 2 --output /tmp/policy-scale-study
    python3 -m experiments.policy_scale_v5.analysis --ledger /tmp/policy-scale-study/matches.csv --output /tmp/policy-scale-study/summary.json
    diff experiments/policy_scale_v5/results/summary.json /tmp/policy-scale-study/summary.json

``results/matches.csv`` contains one outcome per game. ``results/summary.json``
includes both deployment splits and the per-contrast layout direction counts.
``results/reconciliation.json`` covers 40 endpoint games and 3,785 decisions
cross-checked against the live simulator. ``results/provenance.json`` records
the checkpoint, protocol, implementation and ledger identities.

One checkpoint in a game runtime
--------------------------------

For this policy, export-time scaling and multiplying the legal-action logits
immediately before sampling give the same mathematical distribution. If an
action has full-weight probability ``p[i]``, its probability at multiplier
``s`` is ``p[i] ** s / sum(p[j] ** s for j in legal)``. At zero, assign
uniform mass to all legal actions. For implementation, scale logits directly
so that tiny full-weight probabilities need not be rounded or exponentiated.
Keep invalid actions masked.

The check used seeds 11, 2170883519, 417082001 and 417082004, with Reference
in each seat against the full-weight Veteran. At each of the 733 decision
positions, compute the probability transformation above from the full-weight
model's unrounded distribution and compare all legal-action entries with each
of the five exported policies. Repeat on those same positions with the trained
Gym actor and its five output-layer variants. The largest absolute differences
were 2.78e-16 for the linear model and 1.67e-16 for the Gym actor. This checks
numerical agreement on the measured positions. Floating-point arithmetic can
still affect a sampled action at a cumulative-probability boundary.
