Testing an opponent saved halfway through training
==================================================

The same Gym player (516101:trained) faced three versions of its own
opponent network on the fixed arena. The initial model had seen no games,
the halfway model 1,536, and the final model 3,072. The halfway weights
were captured during the original learning schedule. Repeating the fit
reproduced the released initial and final tensors and all 48 update
summaries. All three opponents use the same network architecture and gameplay rules.
One policy controlled each team.

Each of 2,048 seeds was played from both seats at all three stages. The paired bootstrap resampled whole seeds and retained
both deployments and all stages in every draw. The halfway opponent cleared the registered three-percentage-point margin on
both sides: its outright win rate was 7.40 points above initial (simultaneous
95% interval 6.30 to 8.54) and final was 5.66 points above halfway (4.22
to 7.10). The middle checkpoint is a usable third difficulty for this
player on this board.

===========  =============  =====  ===========  ============  ===============
Opponent     Opponent wins  Draws  Player wins  Opponent win  Half-draw score
===========  =============  =====  ===========  ============  ===============
Initial                 76  3,082          938         1.86%           39.48%
Halfway                379  2,937          780         9.25%           45.10%
Final                  611  2,874          611        14.92%           50.00%
===========  =============  =====  ===========  ============  ===============

In the final mirror matchup, swapping player and opponent labels preserved
the full physical action and event sequence for all 2,048 seeds. Every
decisive seed therefore contributed one player win and one opponent win.
This explains the exact 50% half-draw score. The results concern one
training run and do not establish an ordering for other teams.

Reproduce the checkpoints and evaluation
-----------------------------------------

From the repository root, use a fresh output directory and a Python
environment with the versions in the Gym guide. The study reads the exact
portable archive frozen before measurement::

    git show 8898b2a:dist/stand-off-demo-gym.zip > /tmp/training-stages-gym.zip
    STUDY=experiments/external_gym/training_stages
    python3 "$STUDY/fit.py" --archive /tmp/training-stages-gym.zip --output /tmp/training-stages-fit
    python3 "$STUDY/evaluate.py" --archive /tmp/training-stages-gym.zip --fit-dir /tmp/training-stages-fit --output /tmp/training-stages-eval --workers 2

For live play from the repository checkout or the current extracted Gym ZIP::

    python3 demo.py --lineup training-stages

Choose Initial weights, Halfway or Trained weights. The trained player
stays in the Reference slot. The halfway file's stage key selects its stored
tensor; its fit manifest records the capture at update 24.

In Match setup open **Compare training stages** and choose a checkpoint. The
viewer runs to decision 21 on seed 3678500000 with the player west. Make a
prediction from the ten legal choices, then press **Step**.

The first 21 decisions match
across all three stages. At decision 22, B2 walks to East loading bay under
Initial and climbs the ladder to East gantry under Halfway and Trained.
The ladder had 11.64%, 7.26% and 4.57% probability respectively across
the full legal menu. A sampled climb on this seed therefore gives a different
answer from asking which stage assigned the climb the highest probability.
At decision 29 Halfway walks B2 to East stairwell while Trained takes aim.
All three fights drew at round 18, after 121, 103 and 122 decisions. The
downloaded browser replays matched the evaluation action by action. A full
one-worker repeat reproduced the two-worker ledger and both result files
byte for byte across 1,265,003 decisions.

Playing Halfway through the public Gym
--------------------------------------

The rollout command accepts the opposing pack and key. The standard learner
checkpoint remains the player. With Reference west, this example ends with
a player return of −1 after 54 learner decisions. The
``opponent_checkpoint.model_sha256`` field identifies the opposing weights::

    python3 -m experiments.external_gym.rollout --seed 3678500002 --side 0 --opponent-checkpoint experiments/external_gym/training_stages/results/midpoint.json --opponent-key 516101:trained

What can a presenter see in four seeds?
--------------------------------------

The default Match series plays four consecutive seeds, eight games per
opponent. Across 512 disjoint four-seed series, Halfway won more games
than Initial in 253, or 49.4%. The pair tied in 219 and Initial won more
in 40. At the same series length, Final beat Initial on outright win
count in 356 of 512 series (69.5%).

==================  ============  ===========  ====  ============
Later vs earlier    Seeds/series  Later ahead  Tied  Later behind
==================  ============  ===========  ====  ============
Halfway vs Initial  4             253          219   40
Final vs Halfway    4             249          164   99
Final vs Initial    4             356          141   15
Halfway vs Initial  16            111          13    4
Final vs Halfway    16            93           13    22
Final vs Initial    16            123          2     3
==================  ============  ===========  ====  ============

These descriptive counts reuse the 2,048 registered seeds. Each row partitions
the same range in order from seed 3678500000, keeping both deployments.
There are 512 four-seed series or 128 sixteen-seed series per comparison.
A tie counts equal outright wins even when draw counts differ. For a
short presentation, Initial versus Final exposed the difference more
often in these fixtures. The larger paired study above measures difficulty.

Try the first four seeds with Initial and Halfway. The live viewer reproduced
all 16 recorded games. Initial drew eight. Halfway won one, drew six and lost
one. Both scored four points if each draw earns half a point.

Recalculate all six rows with Python's standard library::

    python3 experiments/external_gym/training_stages/short_series.py

How soon can you see the policies choose differently?
-----------------------------------------------------

For each stage pair, Match series played 64 fresh consecutive seeds starting
at 3965290000, with the fixed player in both deployments. On all 128
matched openings in each row the opponents eventually chose different
actions. Decision numbers count both teams. The counts below describe this
sample of games and measure the first change in sampled action.

==================  ===============  =============  ==================
Pair                Median decision  By decision 5  Before decision 22
==================  ===============  =============  ==================
Initial vs Halfway               11             37                 103
Halfway vs Final                 20             15                  68
Initial vs Final                  9             40                 111
==================  ===============  =============  ==================

For a quick presentation, open Match series with Initial and Trained at
seed 3965290000. Expand **First different decisions**. With Reference west,
Initial held with B1 at decision 9; Trained walked B1 to East stairwell.
With Reference east, the first difference came at decision 18: A1 walked
to West gate under Initial and to West barricade under Trained. To show
the action live, follow **Inspect decision** under the appropriate stage.
For a blind audience prediction on this or another seed, leave **First
different decisions** closed. Choose **Predict the first different
decision** and select a policy and deployment. The arena pauses with the
choice still unplayed. The series standings remain visible in the original tab.

Reproduce using NumPy from the checkout root::

    python3 -m experiments.external_gym.training_stages.opening_decisions
