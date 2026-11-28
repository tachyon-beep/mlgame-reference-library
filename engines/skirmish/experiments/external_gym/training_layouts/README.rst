Does the Gym team need four training boards for the fixed demo?
==============================================================

**Keep the existing training recipe.** Four training boards produced a
40.07% learner score against Veteran ×0.75 on the fixed presentation board.
One board produced 39.49%. The four-minus-one difference was **+0.59
percentage points (95% interval −2.25 to +3.45)**. The result leaves open a
four-board advantage just above the registered three-point margin. It also
leaves open a small advantage for one board. The test supports neither
changing to four for performance nor switching to one on grounds of
equivalent performance. The released Gym team's three-board recipe remains
available; this study compared one and four.

.. csv-table::
   :header: "Evaluation board(s)", "Training boards", "Learner wins", "Draws", "Losses", "Score"

   Fixed demo,1,377,1672,1023,39.49%
   Fixed demo,4,367,1728,977,40.07%
   16 unseen Workshop boards,1,348,1642,1082,38.05%
   16 unseen Workshop boards,4,343,1662,1067,38.22%

A win scores one point, a draw half. Each row contains 3,072 games.
Four-board teams won 10 fewer fixed-board games outright, drew 56 more,
and lost 46 fewer. The corresponding outright-win change was −0.33
percentage points. Five of the twelve training pairs scored higher on
the demo after four-board training, six scored lower and one tied.
Pair differences ranged from −5.08 to +5.86 points.

The separate unseen-Workshop score difference was **+0.16 points (95%
interval −2.56 to +2.88)**. Eight boards favored each arm. The demo
recommendation used its own interval, as specified before training.
These findings concern one team learner, its full 3,072-game training
budget, one evaluation opponent and two specific arena families.

What was matched
----------------

Each pair started with identical parameters. Both teams used the public
Gymnasium action mask and 32 float32 features per candidate, 16 trainable
hidden units, a terminal outcome reward, and the released optimizer. They
shared the same 48-update schedule, match seeds, training opponent and
deployment assignments. Each team played Rookie and Reference equally.
Each pair had a fresh bank of four Workshop-v1 layouts, and its one-board
arm repeated the first. Deployments remained randomized in both arms.
No learner saw the fixed board or qualification boards during fitting.
Every final model was retained before evaluation.

The 48 training layouts, 16 qualification layouts and presentation board
had distinct physical geometry and distinct policy-relevant tables after
allowing for station relabeling. All four boards within each training bank
had different route networks. Across banks some networks recurred. Four
qualification boards shared a typed route network with at least one training
board while differing in the full board-dependent rules.

Each arm played 36,864 training games. Training on one board took 1,874,139
learner decisions, including 1,800,737 discretionary decisions. The four-board
arm took 1,835,003 decisions, including 1,763,079 discretionary decisions.
Both arms recorded zero invalid actions and zero external truncations.

The primary bootstrap resampled the twelve training pairs and 128 matched
demo seeds independently, keeping both seats together. Workshop intervals
also account for new layouts and match seeds within layouts. A training
pair includes both an initialization and its arena bank, so the twelve
pairs govern uncertainty about variation across training runs.

Watch one paired fixture
------------------------

On the first registered demo seed, 3628400000, the first team's A2 held
position to start both games. The one-board team lost at decision 39 and
the four-board team won at decision 109. This seed and pair were fixed
before training; the differing outcomes illustrate why one live pair cannot
settle the arena recommendation.

The `protocol <protocol.rst>`_ was committed at d014ab4. The
`geometry checks <results/geometry.json>`_, `training records
<results/training.json>`_ and `freeze manifest <results/freeze.json>`_
identify the 24 final checkpoints and their exposures before evaluation.
The `fixture ledger <results/evaluation.json>`_ records every held-out result
in board, seed and seat order within each family. The `summary
<results/summary.json>`_ includes seat splits, pair and layout effects and
unrounded intervals. The `viewer checks <results/viewer.json>`_ identify
both replay recordings. See the `reproduction and playback commands
<reproduction.rst>`_.
