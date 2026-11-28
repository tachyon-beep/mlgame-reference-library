One in four against which player?
=================================

The frozen ×0.35 opponent won **24.90% against Reference, 34.67% against Rookie and 11.82% against Veteran** on fresh matches. Its weights, crew and arena were identical in every game. Each player pairing used all 512 seeds in both deployments. The original `one-in-four calibration <../target_win_rate/recalibration/README.rst>`_ applies to the Reference pairing.

.. csv-table::
   :header: "Player policy","Target wins","Draws","Target losses","Target win rate","Player west","Player east"

   Reference,255,585,184,24.90%,24.80%,25.00%
   Rookie,355,622,47,34.67%,30.66%,38.67%
   Regular,218,591,215,21.29%,20.12%,22.46%
   Veteran,121,547,356,11.82%,9.18%,14.45%

The target's outright win rate rose **9.77 percentage points** against Rookie compared with Reference (simultaneous 95% interval +5.27 to +14.45). It fell **13.09 points** against Veteran (−16.99 to −9.28). Against Regular the estimated change was −3.61 points, with an interval spanning zero (−7.62 to +0.39). The target also lost 47 games to Rookie and 356 to Veteran. A developer interested in how often a player wins can read that column directly because these matches can draw.

Watch the same target face two players
--------------------------------------

From the repository root, attach Rookie in the viewer's Reference role and the calibrated target in its opponent slot::

    python3 demo.py --reference-checkpoint experiments/middle_v5/results/policies.json --reference-key rookie --add-opponent Target experiments/policy_scale_v5/target_win_rate/recalibration/results/veteran-0.35.json

Choose Target, use seed 867350000, and leave the Reference role west. A2 holds at decision one, and Target eventually wins at decision 48. Repeat the command with ``--reference-key veteran`` and the same setup. A2 walks to West quay on decision one. Target loses at decision 57. The first choice belongs to the changed player. The target stays fixed throughout both games.

Scope and reproduction
----------------------

The `registered protocol <protocol.rst>`_ was committed at ``66b96d1`` before any of the new seeds were evaluated. The estimation covers four released linear checkpoints on this board. Three paired contrasts used 20,000 whole-seed bootstrap samples, retaining both seats and all four player pairings. The intervals use a two-sided Bonferroni adjustment for those three contrasts. Seat-specific rates are descriptive and use 512 games per cell.

The `4,096-game ledger <results/games.csv>`_ includes all 386,937 decisions as per-game counts. The `summary <results/summary.json>`_ includes seat-specific outcome counts, full-precision contrasts, intervals and model hashes. The `packaged viewer audit <results/viewer-check.json>`_ used both deployments of the first seed for every player. The extracted release loaded the requested player via its public reference-checkpoint options, served the live games over HTTP and verified each exported replay with its own CLI. These eight games covered 622 decisions.

Run from the repository root with the standard Python interpreter::

    git show 1abd184:dist/stand-off-demo.zip > /tmp/necro-transfer-1abd184.zip
    python3 -m experiments.policy_scale_v5.player_transfer.run --output /tmp/necro-transfer --verify-bundle /tmp/necro-transfer-1abd184.zip
    diff -r experiments/policy_scale_v5/player_transfer/results /tmp/necro-transfer

The verified archive SHA-256 is ``1bbb5890fae0cbb32b330d6638b5f89447781936465f1e32964dcd5ba89146b3``.
