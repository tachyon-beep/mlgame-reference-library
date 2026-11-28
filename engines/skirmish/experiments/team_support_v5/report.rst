Did the trained team policies call for help more often?
=======================================================

Across 137 real decision states where a teammate could assist, the three
external Gym actors gave help **52.10%** probability before training and
**51.35%** afterward. The paired change was **−0.75 percentage points**
(95% interval −0.83 to −0.66 across match seeds). The change fell below the
preregistered five-point threshold for a visibly different preference.

============  ==========  ==========  ===========
Replica       Initial     Trained     Change (pp)
============  ==========  ==========  ===========
516101        51.09%      52.95%      +1.86
516103        52.49%      51.45%      −1.04
516107        52.71%      49.65%      −3.06
============  ==========  ==========  ===========

Shipped Reference and Veteran played 512 matches on the fixed demo board.
Of 1,857 recovery menus, 1,635 allowed only solo recovery. The 222 menus
offering a choice occurred in 137 games (114 distinct match seeds). Each
checkpoint scored the same first eligible state per game, 82 on Reference's
turn and 55 on Veteran's. Both seat assignments stayed together in each
bootstrap resample. The interval describes variation in these match states
for these three checkpoints. The replicas shifted in opposite directions.
Only the immediate recovery decision was measured. These results leave open
whether a policy learned to position potential helpers or benefit from help.

A real recovery menu
--------------------

On seed 4187600002 with Reference west, Veteran fighter 3 had the option to
ask teammate 2 for help at decision 23 and chose solo recovery. The public
replay inspector reproduced the mask and all 48 feature rows. The only feature
that differed between the two legal rows was the assistance flag. Replica
516101 gave help 51.52% before and 54.08% after training. Replica 516107 went
from 51.84% to 48.81% on exactly the same inputs. The replay records Veteran's
sampled decision. The six checkpoint probabilities are offline comparisons.

Reproduce from the repository root with the project's NumPy-enabled Python::

    python experiments/team_support_v5/audit.py

Export the actual game's public observation to new paths with standard Python::

    python demo.py --rules-version 5 --lineup tiers --play veteran --seed 4187600002 --reference-side 0 --output /tmp/team-example-replay.json
    python demo.py --verify /tmp/team-example-replay.json --observation 23 --output /tmp/team-example-observation.json

The audit records the observation digest and all six probabilities in
`results.json`. The per-state paired data are in `sample.csv`.
