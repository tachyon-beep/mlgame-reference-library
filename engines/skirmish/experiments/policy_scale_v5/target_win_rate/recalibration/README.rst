One recalibration reached the one-in-four target
================================================

Against the released Reference on the fixed demo board, the ×0.35 Veteran won **1,019 of 4,096 games (24.88%)**. Its paired 95% interval was **23.56% to 26.17%**, wholly inside the registered 21% to 29% acceptance band. The rate counts outright wins. There were 2,406 draws and 671 losses.

The `first trial <../README.rst>`_ selected ×0.40 from the original scale study and missed its acceptance criterion. For this second trial, the developer used the first trial's 362 wins at ×0.25 and 579 at ×0.40 to interpolate to 512 wins per 2,048 games. The resulting scale of 0.35369 rounded to ×0.35. Commit ``b58aaf0`` fixed the one new candidate and the test before any new outcomes were examined. Both candidates then played on 2,048 fresh match seeds in both deployments.

.. csv-table::
   :header: "Veteran setting","Wins","Draws","Losses","Pooled win rate","Reference west","Reference east"

   0.35,1019,2406,671,24.88%,21.92%,27.83%
   0.40,1108,2362,626,27.05%,23.78%,30.32%

Each deployment column covers 2,048 games. A presenter who keeps Reference west is showing a pairing that won 449 of 2,048 games at ×0.35. With Reference east, the same Veteran won 570. The pooled target applies to the balanced-seat benchmark on this board. The comparator's new point estimate is descriptive; the first trial's recorded failure stands.

Watch the first registered seed
------------------------------

From the checkout root, launch the viewer with both scored checkpoints::

    python3 demo.py --add-opponent Target experiments/policy_scale_v5/target_win_rate/recalibration/results/veteran-0.35.json --add-opponent Previous experiments/policy_scale_v5/target_win_rate/recalibration/results/veteran-0.40.json

With Reference west on seed **856240000**, both settings make the same first eight decisions. At decision nine, B1 walks to Sump for Target and East stairwell for Previous. In Inspect decision, compare the other policy using the same sampling draw. Target wins at decision 69. Previous draws at decision 107. This fixture illustrates one choice. The held-out rate comes from every registered game.

Reproduce
---------

The `registered protocol <protocol.rst>`_, `full ledger <results/games.csv>`_, `outcome and model hashes <results/summary.json>`_ and `packaged viewer checks <results/viewer-check.json>`_ cover 8,192 games and 773,650 decisions. W, D and L are from the scaled Veteran's perspective. The interval resamples paired seed blocks 20,000 times. It applies only to the new candidate.

Use Python's standard library and the archived portable release. The standard ZIP from ``8fa1d6a`` has SHA-256 ``2aca164585f32c4ffcfd69460511120e80849a2e2339afb3911c9d4f5ba0c970``. The runner extracts it to a temporary directory, launches its viewer on a free loopback port, plays the eight registered endpoint fixtures and re-verifies the exported games with its own CLI. Those games comprised 743 decisions. Run from the repository root::

    git show 8fa1d6a:dist/stand-off-demo.zip > /tmp/necro-recalibration-8fa1d6a.zip
    python3 -m experiments.policy_scale_v5.target_win_rate.recalibration.run --output /tmp/necro-target-35 --verify-bundle /tmp/necro-recalibration-8fa1d6a.zip
    diff -r experiments/policy_scale_v5/target_win_rate/recalibration/results /tmp/necro-target-35
