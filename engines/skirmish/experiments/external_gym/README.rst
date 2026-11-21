External Gymnasium learner
==========================

A NumPy actor learned to control one gang using the registered Gymnasium environment. It reads the public action-feature matrix and legality mask, chooses a legal slot, and learns from the episode reward. The environment owns the opposing policy and the dice. Neither training nor inference imports the game engine or its policy implementation.

Results
-------

Three independently initialized actors trained for 3,072 complete games each. Every final checkpoint was tested against its own untouched initialization. Across 16 unseen workshop layouts and both starting sides, trained score against Reference rose from 37.07% to 52.91%. The gain was 15.84 percentage points (paired 95% interval +10.03 to +21.79), meeting the registered ten-point threshold. Each of the three replicas improved and all 16 layouts had a positive mean effect.

======================  ====  =====  ======  ======
Learner and opponent    Wins  Draws  Losses  Score
======================  ====  =====  ======  ======
Initial vs Reference      47    760     345  37.07%
Trained vs Reference     260    699     193  52.91%
Initial vs Veteran        23    495     634  23.48%
Trained vs Veteran        79    639     434  34.59%
======================  ====  =====  ======  ======

Each row comprises 1,152 games. Draws earn half a point. Veteran was withheld as a training opponent. Trained score against Veteran improved by 11.11 points (+6.81 to +15.49), and Veteran retained the higher score. The confidence intervals resample paired replicas, layouts, and side-swapped fixture seeds. With three training replicas they are approximate. Training made 466,931 decisions, including 448,433 with multiple legal slots. Every training decision had at least one masked-out slot. Training and evaluation recorded zero invalid actions or external truncations.

Install and play
----------------

Run the examples from the repository root with the supplied rules-v5 pack in artifacts/v5. The tested environment used Python 3.14, Gymnasium 1.4.0 and NumPy 2.5.5. These are optional dependencies for this client.

::

   python3.14 -m venv /tmp/underhive-client
   /tmp/underhive-client/bin/python -m pip install gymnasium==1.4.0 numpy==2.5.5
   /tmp/underhive-client/bin/python -m experiments.external_gym.rollout --seed 4321 --opponent veteran --export-opening /tmp/opening.json
   /tmp/underhive-client/bin/python -m experiments.external_gym.rollout --seed 4321 --observation /tmp/opening.json

For a team recovery example, use the five Veteran scales with the original Reference east, seed 3568180008 and Veteran ×0.75. Save the observation at decision 74. Compare ``--stage initial`` and ``--stage trained`` with ``--observation decision.json --show-actions``. Both score the same two dice. The trained checkpoint assigns 55.86% to keeping A2 on the board with a serious injury, and the initial checkpoint assigns 45.66%. The `recovery choice study <../team_support_v5/recovery_choice/README.rst>`_ measures this preference across 140 decisions.

The first rollout starts a live game and writes its opening observation. The second command accepts that ordinary JSON file, samples a slot, and prints all 48 probabilities. The shipped checkpoint contains the trained and initial weights for replicas 516101, 516103 and 516107. To repeat a rollout with the control model use --stage initial. To verify the frozen file add --expected-sha256 80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef.

Inference API
-------------

For inference on an already available observation, NumPy is the only dependency. Each mask entry corresponds to the row at the same index. Masked slots receive zero probability.

::

   import json
   import numpy as np
   from experiments.external_gym.actor import load_actor

   model = load_actor(
       "experiments/external_gym/results/actors.json",
       replica_seed=516101,
       expected_sha256="80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef",
   )
   with open("/tmp/opening.json") as source:
       observation = json.load(source)
   probabilities = model.probabilities(observation)
   action_slot = model.draw(observation, np.random.default_rng(4321))

Check the learner's perspective
-------------------------------

The policy receives candidate rows for the gang whose decision is due. The
``closing`` feature uses graph distance to the nearest living enemy, including
enemies behind sight blockers and prone enemies hidden in cover. The
``enemy_in_range`` feature counts enemies in a sight line from the candidate
position and excludes prone enemies in cover. These rules give the gang access
to some positional information beyond what an individual fighter can see.

The `perspective audit <perspective_audit.py>`_ runs the trained actor from
replica 516101 against the frozen Reference. A second game replays the chosen
actions and Reference's random stream. The audit independently reconstructs all
32 columns from fighter state and board tables, then checks the public Gymnasium
rows, masks, events and rewards. The two games share the rules engine and arena
geometry. This checks what reaches the learner on each turn.

The fixed fixtures use match seeds 0–63 on both ``demo`` and ``workshop-v2-101``,
with the learner in each seat. All 68,736 legal rows matched. The 12,694 learner
decisions included 6,179 following a Reference turn, 425 recovery menus and 17
assisted injury choices. To see an assisted choice on the demo board, run the
trained actor against Reference with seed 15 in seat 0 or seed 19 in seat 1.

============  ====  =====  ======
Learner seat  Wins  Draws  Losses
============  ====  =====  ======
0               18     87      23
1               15     97      16
============  ====  =====  ======

All 256 natural endings returned empty masks, zero-filled rows and the correct
learner reward. Eight additional fixtures stopped after three learner decisions
and returned legal next actions for that learner. The
`raw results <results/perspective.json>`_ include every seat-paired outcome,
counts by seat and the first examples of each recovery role. To repeat the
audit from the repository root and compare with the saved file, run::

   /tmp/underhive-client/bin/python -m experiments.external_gym.perspective_audit --output /tmp/gym-perspective.json
   cmp /tmp/gym-perspective.json experiments/external_gym/results/perspective.json

Reproduce the experiment
------------------------

The prospective design is in protocol.rst. The results directory contains the fit provenance, immutable checkpoints, complete coded outcomes, and uncertainty estimates. A two-worker clean rebuild reproduced all three result files byte for byte in the tested environment.

::

   /tmp/underhive-client/bin/python -m unittest experiments.external_gym.test_actor -v
   /tmp/underhive-client/bin/python -m experiments.external_gym.run fit --workers 2 --output /tmp/gym-learner-results
   /tmp/underhive-client/bin/python -m experiments.external_gym.run evaluate --workers 2 --output /tmp/gym-learner-results

Watch one replica before and after training
------------------------------------------

The optional live Gym lineup uses replica 516101, the lowest training seed, and the same rules-v5 Reference that it faced during evaluation. Each stage covers 384 games on 16 held-out layouts with 12 paired match seeds and both starting sides. Before training this replica won 11, drew 252 and lost 121. After 3,072 training games it won 69, drew 243 and lost 72. Its win rate rose from 2.86% to 17.97% and its half-draw score from 35.68% to 49.61%.

Run the live spectator with NumPy installed. The before/after lineup uses the stage names initial and trained. A normal difficulty match continues to use the standard tier pack.

::

   /tmp/underhive-client/bin/python demo.py --lineup gym --rules-version 5
   /tmp/underhive-client/bin/python demo.py --lineup gym --rules-version 5 --play trained --seed 4321 --output /tmp/gym-match.json
   /tmp/underhive-client/bin/python demo.py --verify /tmp/gym-match.json

The first live decision on seed 269000061 changes after training. With Reference
west, both checkpoints receive identical observations and seven legal choices.
The initial network assigns B2 holding 15.6% and moving to East quay 12.3%.
The trained network assigns those choices 12.4% and 15.1%. The same sampler
draw, 0.701762, falls in Hold's interval before training and the East quay
move's interval afterward. The held-out battles above measure playing strength.

The live adapter matches Gymnasium's float32 observation conversion, legal-slot mask and PCG64 sampling, with the original Reference's independent sampler on the other side. All 768 published Reference fixtures for this replica reproduced their complete trajectories through the adapter, including 35,263 network decisions and 74,147 resolved events. A format-3 replay carries bounded copies of both policies' parameters and verifies without reading experiment weights from disk. The network requires NumPy. The public Gymnasium environment is needed for training and client rollouts.

Train a team with a new initialization
--------------------------------------

Choose a replica seed and a new output directory. The following run trains one team for 3,072 games and evaluates its initial and trained checkpoints in 1,536 games on 16 held-out Workshop layouts. With Python, NumPy and Gymnasium installed, run::

   python3 -m experiments.external_gym.run run --replica-seed 730101 --workers 2 --output my-team
   python3 demo.py --lineup scales --reference-checkpoint my-team/actors.json --reference-key 730101:trained

To try a different optimizer or learning rate, edit ``Learner.update()`` in ``experiments/external_gym/run.py``. The function ``batch_gradient()`` in the same file weights each episode's gradient by its reward above baseline. Run the fit in a fresh directory. Keeping ``MaskedActor`` and its export lets the viewer run the resulting weights with the command above.

Gymnasium accepts any controller that selects a legal slot from ``action_mask``. Direct viewer import supports the project’s linear checkpoint format and its Gym actor. The Gym actor maps each legal action’s 32 features through 16 tanh units to one score and samples from the masked softmax. A different architecture or sampler needs its own viewer adapter for faithful live play.

Choose any Veteran scale in Match setup. The custom team occupies the Reference slot. To compare with its initialization, substitute 730101:initial in the viewer command.

Each run accepts one integer seed from 0 through 9007199254740991. For separate training and evaluation, use fit with the seed, then evaluate with the same output directory. Evaluation reads the trained replica ID from fit.json. Its interval measures uncertainty across held-out layouts and match seeds for that particular team pair. Omitting the seed during training runs the registered three-replica experiment.

Repeating the same command in the same software environment reproduces its files. Choose another output directory when changing seeds or producing different results.


Choosing a training board or a bank
-----------------------------------

Use one ``--training-layout`` per Workshop-v1 board. For example, train one team on boards 27 and 19, then evaluate that exact checkpoint::

    python3 -m experiments.external_gym.run fit --replica-seed 687319 --training-layout 27 --training-layout 19 --workers 1 --output my-bank-team
    python3 -m experiments.external_gym.run evaluate --workers 1 --output my-bank-team
    python3 demo.py --lineup scales --reference-checkpoint my-bank-team/actors.json --reference-key 687319:trained

A single layout ID keeps the same board for every training episode. A bank cycles through its IDs, with assignments shuffled within each update. Training still uses both deployments and 3,072 games per team. The evaluation reserves layout IDs 720000 through 720015. Different IDs can share geometry. The live viewer uses the fixed demo arena.

In the `matched Gym layout-count study <training_layouts/README.rst>`_, one and four boards produced similar average fixed-demo scores. The paired interval was too wide to resolve the three-point practical margin, so the study leaves the registered default schedule in place.

How long until a newly trained team plays?
-----------------------------------------

With the Gym ZIP from ``fef1aa9`` already extracted and its dependencies installed, the two-board example above took a median **18.43 seconds to fit 3,072 games**. The optional 1,536-game evaluation added 7.62 seconds. Starting the server, opening a new Chromium process and automatically stepping to the first displayed action added 0.52 seconds. That gives about **19 seconds from fit to first move**, or 26.6 seconds including evaluation, when the commands run back to back. This measurement excludes environment setup, human interaction time, and the earlier work to build the simulator and trainer.

===================  =======  =======  =======
Phase (seconds)        Run 1    Run 2    Run 3
===================  =======  =======  =======
Fit                    19.04    18.43    18.43
Evaluate                7.66     7.62     7.61
Launch to action        0.53     0.52     0.50
===================  =======  =======  =======

All runs used a fresh output directory and the same initialization, layouts and training schedule. Linux pinned the trainer, evaluator and viewer server to logical CPU 0 of an AMD Ryzen 9 7900X3D; Chromium used its normal CPU affinity. Python was 3.14.4, NumPy 2.5.5 and Gymnasium 1.4.0. On Linux the fit and evaluation measurements can be repeated by prefixing the commands above with ``/usr/bin/time -f '%e %U %S %M' taskset -c 0``. The largest recorded peak resident memory for either Python training or evaluation was 42.7 MiB.

Each fit made 158,565 learner decisions and produced the identical actor pack, SHA-256 ``6e6bb4beff576b187d9c4a33e6562388526dfa97aa41ba0c5fbfbd192adc513c``. Each evaluation also reproduced the same bytes. With that team west against Veteran ×0.75 on seed 3568181008, each browser displayed A1 taking aim at decision one.

What did that training change?
------------------------------

The timed team's saved evaluation compares its starting and trained weights on the same 16 held-out layout IDs and both deployments. Against Reference, it went from 18 wins, 251 draws and 115 losses to 90 wins, 238 draws and 56 losses. With a draw worth half a win, the score rose from 37.37% to 54.43%, a gain of 17.06 points (paired 95% interval +11.07 to +23.31). Against Veteran it rose from 22.79% to 34.24% (+11.46 points, interval +5.99 to +17.19). Each checkpoint played 384 games per opponent. These intervals describe the one trained team across evaluation fixtures. The three timing repeats reproduced the same weights.

To inspect the first changed action in the example fight, use the checkpoint from the two-board fit above::

    python3 demo.py --lineup scales --reference-checkpoint my-bank-team/actors.json --reference-key 687319:trained --add-opponent BeforeFit my-bank-team/actors.json 687319:initial

Choose Veteran ×0.75, Reference west and seed 3568181008. Step to decision 11 and choose **Inspect decision → Compare policies here → BeforeFit**. Both versions gave West quay and West stairwell about 21.8% apiece. Training reduced Hold from 34.3% to 22.1% and raised Aim from 22.2% to 34.2%. Hold comes before the two moves in the legal menu. In **How the draw picked a move**, the same draw of 0.476312 falls in West quay's interval before training and West stairwell's interval afterward. Neither model ranked one of those two routes above the other in this position.

Using the same two training layouts, replica and single-worker command above, halving the learning-rate schedule in ``Learner.update()`` from 0.008–0.003 to 0.004–0.0015 produced the same 544 initial coefficients and changed all 544 trained coefficients. The resulting model SHA-256 began ``f38bf1d6e6ab``. In the viewer it aimed with A1 at decision one on seed 3568181008, west against Veteran ×0.75. The saved decision verified against the new weights. This run tested compatibility; playing strength was not evaluated.
