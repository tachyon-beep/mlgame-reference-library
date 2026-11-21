After training, does the Gym team favor the recovery die that keeps a fighter?
=============================================================================

**On the same 140 two-die menus, the trained Gym team put 54.87% probability
on keeping the fighter, compared with 44.30% before training.** The paired
change was +10.57 percentage points (95% seed-bootstrap interval +10.48 to
+10.65). These percentages are probabilities assigned to legal choices. The
two Gym checkpoints did not play the games that supplied the menus.

Released linear Reference and Veteran ×0.75 played 2,048 complete games on
the fixed v5 arena, both deployments of 1,024 fresh seeds. Across 7,483
recovery-start decisions there were 318 two-die choices. In 153 menus exactly
one die would leave the patient on the board. We kept the first such decision
per game, yielding 140 cases from 130 distinct seeds. Both deployments stayed
together when resampling seeds. All 10,000 bootstrap samples contained eligible
games. One training run produced the two checkpoints; the interval describes
variation across sampled states for that pair.

Of the 140 surviving branches, 95 left the patient seriously injured and
45 left them pinned after a flesh wound. The surviving choice was first in
66 menus and second in 74. Both immediate branches were simulated to verify
the classification. The probabilities concern staying on the board at this
decision. We did not measure subsequent recovery, match wins, or team intent.

Recreate the first sampled menu
-------------------------------

Seed **3568180008**, Reference east, decision **74**. Veteran's A2 has
toughness 3. Die 6 removes A2, while die 3 keeps A2 seriously injured at
toughness 3. Veteran ×0.75 gave 61.44% probability to the surviving die and
sampled the other die. At this same menu, the Gym team's initial actor gave
survival 45.66% and its trained actor gave it 55.86%.

From the repository root or extracted Gym demo directory, with NumPy::

    ACTORS=experiments/external_gym/results/actors.json
    python3 demo.py --lineup scales --add-opponent BeforeTraining "$ACTORS" 516101:initial --add-opponent AfterTraining "$ACTORS" 516101:trained

Append the **viewer_path** from the `verified example <results/summary.json>`_
to the viewer's local address and select **Play to decision 74**. In the
decision inspector, compare *BeforeTraining* and *AfterTraining*. Veteran
made the recorded choice. The two comparison policies score the same menu.

Reproduce
---------

From the repository root, choose a new output directory::

    python3 -m experiments.team_support_v5.recovery_choice.run --output /tmp/recovery-choice
    python3 -m experiments.team_support_v5.recovery_choice.audit /tmp/recovery-choice
    diff -rq experiments/team_support_v5/recovery_choice/results /tmp/recovery-choice

The `protocol <protocol.rst>`_ was frozen at ab97ef5 before play. The
`game ledger <results/games.csv>`_ includes games with no eligible decision.
The `sampled cases <results/cases.csv>`_ include both rolls, toughness, chosen
slot and each actor's survival probability. The separate audit reconstructs all
140 first eligible states through spectator replays, scores both Gym actors on
each exported observation and independently recomputes the paired interval.
The example's digest covers ordered actions, action mask, feature names and
feature rows. Optional display annotations are outside those inference inputs.
The motivating exhibition seed 16597418144678 is separate from this sample.
