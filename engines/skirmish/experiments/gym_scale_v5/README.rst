Five settings of a trained Gym policy
=====================================

Increasing the output scale of Gym actor 516101 raised its observed score
against Reference at every step on both arena families. Two of the four
adjacent increases cleared the registered uncertainty threshold on the fixed
demo board. Three cleared it across Workshop layouts. Five distinguishable
levels required all four increases to clear the threshold within a family.

The study reused the released trained actor and multiplied its 16 output
coefficients by the selected scale. At ×0 it sampled all legal actions equally.
At ×1 it used its released parameters. Each live game kept one scale throughout.
Reference, the engine, the action mask and the sampler stayed fixed across scales.

Game outcomes
-------------

The Gym opponent earned one point per win and half a point per draw.
Each fixed-board row covers 1,024 games across 512 seeds and both deployments.
Each Workshop row covers 768 games across 24 layouts, 16 seeds per layout,
and both deployments.

.. csv-table::
   :header: "Scale", "Fixed wins", "Draws", "Losses", "Score", "Workshop wins", "Draws", "Losses", "Score"

   0, 46, 694, 284, 38.38%, 36, 518, 214, 38.41%
   0.25, 69, 685, 270, 40.19%, 55, 506, 207, 40.10%
   0.5, 123, 688, 213, 45.61%, 94, 504, 170, 45.05%
   0.75, 147, 673, 204, 47.22%, 150, 449, 169, 48.76%
   1, 200, 633, 191, 50.44%, 166, 470, 132, 52.21%

Registered comparisons
----------------------

Gaps and lower bounds below are percentage points of opponent score. A
positive bound clears the test. The last column counts Workshop layouts where
the higher scale scored better, tied or scored worse.

.. csv-table::
   :header: "Scale change", "Fixed gap", "Lower bound", "Workshop gap", "Lower bound", "Layouts better / tied / worse"

   0 → 0.25, +1.81, −0.54, +1.69, −0.85, 15 / 2 / 7
   0.25 → 0.5, +5.42, +2.93, +4.95, +2.47, 19 / 1 / 4
   0.5 → 0.75, +1.61, −0.98, +3.71, +0.33, 14 / 3 / 7
   0.75 → 1, +3.22, +0.59, +3.45, +0.52, 15 / 3 / 6

The analysis resampled 512 whole seeds on the fixed board and 24 whole
layouts on Workshop. All scales, deployments and matches in each cluster
stayed together. The 10,000 draws per family used bootstrap seeds 914372000
and 914372001 and a linearly interpolated 1.25th-percentile lower bound for
each gap (one-sided 95% simultaneous bounds within each family).

In the earlier linear Veteran study, all four fixed-board gaps and the
first three Workshop gaps cleared the same criterion. The increase from
×0 to ×1 was 30.08 points on the fixed board for linear Veteran and 12.06
for the Gym actor. Across Workshop the corresponding increases were 30.34
and 13.80 points. The studies used the same Reference and layouts with
different match seeds and samplers. These model comparisons are descriptive.
The Gym result covers one previously selected actor and one opponent.

Reproduce or show live
----------------------

Rebuild the scores and bounds from the retained ledger with
``python3 -m experiments.gym_scale_v5.analysis --check``. To repeat the
matches, use the project environment with NumPy installed::

    python -m experiments.gym_scale_v5.run --workers 2 --output /tmp/gym-scale-repeat
    python -m experiments.gym_scale_v5.analysis --ledger /tmp/gym-scale-repeat/matches.csv --output /tmp/gym-scale-repeat/summary.json
    diff experiments/gym_scale_v5/results/summary.json /tmp/gym-scale-repeat/summary.json

Open one setting in the live spectator with the local checkpoint option::

    python demo.py --checkpoint experiments/gym_scale_v5/results/checkpoints/gym-scale-0.25.json --policy-key 516101:trained

The five checkpoint files can each be used this way. Across the retained
8,960-game ledger, the runner checked uniform probabilities on 85,032
zero-scale Gym decisions. It also compared 40 endpoint games covering
4,155 decisions with the live spectator. The raw ledger, seat splits,
endpoint comparisons and model identities are in ``results/``.
