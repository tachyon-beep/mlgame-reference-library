How often does Veteran beat the exhibition's Gym player?
========================================================

On the fixed v5 board, **Veteran won 3.56% of games at ×0 and 38.67% at ×1**
against the released 516101:trained Gym player. The paired increase was
35.11 percentage points (simultaneous 95% interval +32.18 to +38.13).
The first three quarter-step increases were distinguishable. The last step
from ×0.75 to ×1 remains uncertain. The registered test therefore does not
establish five distinct levels of outright wins.

========  =================  ==============  ===============  =========================
Veteran   Veteran wins       Draws           Gym player wins  Win change from prior, pp
========  =================  ==============  ===============  =========================
×0         73 (3.56%)        1,477           498
×0.25     302 (14.75%)       1,387           359              +11.18 [+8.94, +13.48]
×0.50     567 (27.69%)       1,245           236              +12.94 [+9.77, +16.06]
×0.75     755 (36.87%)       1,111           182              +9.18 [+5.76, +12.70]
×1        792 (38.67%)       1,089           167              +1.81 [−1.76, +5.37]
========  =================  ==============  ===============  =========================

Each row contains 2,048 games. The matched test played all five settings on
1,024 fresh seeds with the Gym player west and east, giving 10,240 games.
It kept all ten games per seed together in 20,000 bootstrap resamples. The
nominal 95% family of two-sided intervals covers the four adjacent differences
and the endpoint difference. Draws and player wins are descriptive, as are
the deployment splits in the summary. Earlier exhibition games were excluded.
The finding applies to these frozen models and this board.

Watch the first registered seed
-------------------------------

Use a Python environment with NumPy from the repository or the extracted Gym
demo folder. These commands generate and verify a portable series before
starting the viewer::

    ACTORS=experiments/external_gym/results/actors.json
    python3 demo.py --lineup scales --reference-checkpoint "$ACTORS" --reference-key 516101:trained --series scale_0 scale_100 --seed 3417164000 --seeds 1 --output exhibition-pair.json
    python3 demo.py --lineup scales --reference-checkpoint "$ACTORS" --reference-key 516101:trained --verify-series exhibition-pair.json
    python3 demo.py --lineup scales --reference-checkpoint "$ACTORS" --reference-key 516101:trained

Open **Match series → Open results**, load the JSON, and pick **Inspect
decision 2** with the Gym player west. On the same menu, ×0 B1 takes aim
while ×1 B1 climbs the ladder to the East gantry. Both games draw at the
round limit, after 116 and 95 decisions respectively. The first seed and
both endpoints were chosen before playing.

Reproduce and audit
-------------------

The original runner played a clean export of the freeze commit c78a7f7 with
only run.py added. From the repository root, reproduce to a new directory::

    python3 -m experiments.external_gym.exhibition_difficulty.run --workers 2 --output /tmp/exhibition-difficulty
    python3 -m experiments.external_gym.exhibition_difficulty.audit /tmp/exhibition-difficulty
    diff -rq experiments/external_gym/exhibition_difficulty/results /tmp/exhibition-difficulty

The `protocol <protocol.rst>`_ fixes every model, seed and endpoint. The
`full ledger <results/matches.csv>`_ records outcomes and lengths totalling 982,296 decisions. The
`benchmark <results/benchmark.json>`_ gives the three outcome counts for each opponent model, and the `summary <results/summary.json>`_ gives seat splits, unrounded
intervals and file hashes. The `replay audit <results/reconciliation.json>`_
covers every first-seed opponent and deployment, and the `viewer fixture
<results/viewer.json>`_ contains the four endpoint games. The separate audit
recounts all outcomes and independently reconstructs the bootstrap contrasts.
