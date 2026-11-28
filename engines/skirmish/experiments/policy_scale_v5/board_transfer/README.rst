Does the one-in-four setting survive a change of board?
======================================================

The frozen ×0.35 Veteran opponent achieved **24.87% outright wins against Reference** across 64 previously unused Workshop-v2 layouts. The 95% interval for the layout-family mean was **23.01–26.69%**, wholly inside the registered 21–29% target. The same models on the fixed presentation board won 25.23% on the matched seeds. The setting transferred on average without retraining or adjusting its weights.

.. csv-table::
   :header: "Terrain","Target wins","Draws","Target losses","Outright wins","95% interval","Reference west","Reference east"

   Workshop-v2,764,1857,451,24.87%,23.01–26.69%,25.13%,24.61%
   Fixed demo,775,1810,487,25.23%,23.70–26.79%,22.27%,28.19%

Each row covers 3,072 games with both deployments equally represented. The difference in outright opponent wins, Workshop minus fixed, was −0.36 percentage points (paired 95% interval −2.67 to +1.95). This comparison had one fixed player checkpoint.

What a single layout looked like
--------------------------------

Workshop layout point estimates ranged from 10.42% (5 wins out of 48) to 41.67% (20 of 48). Their median was 25.00%, with an interquartile range of 18.75–31.25%. Of the 64 observed rates, 24 were below the target band, 17 inside, and 23 above. Each rate includes variability from its 24 match seeds as well as the terrain. Individual layout difficulty remains uncertain. The complete per-layout win, draw and loss counts are in results/layouts.csv.

The protocol was frozen at 61f0d18. It sampled 64 distinct generator IDs uniformly from the preregistered unused ID range and assigned 24 separate match seeds to each one. Every game had a matched fixed-board counterpart with the same seed and deployments. Workshop uncertainty used 20,000 resamples of whole layouts. The paired board difference kept both boards in every resampled block. Fixed-board uncertainty used 20,000 resamples of the 1,536 match-seed pairs. Only the Workshop-family mean was a qualification endpoint.

Watch the first paired fixture
-----------------------------

In the extracted standard viewer distribution, create the frozen target and play seed 934800000 with Reference west::

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 0.35 --output veteran-0.35.json
    python3 demo.py --add-opponent Target veteran-0.35.json --play Target --arena workshop-v2-3685360911 --seed 934800000 --reference-side 0 --output workshop.json
    python3 demo.py --add-opponent Target veteran-0.35.json --play Target --arena demo --seed 934800000 --reference-side 0 --output fixed.json
    python3 demo.py --verify workshop.json
    python3 demo.py --verify fixed.json

On Workshop, B1 walked to East floor station and Target lost after 56 decisions in round 10. On the fixed board, B1 walked to East stairwell and Target won after 46 decisions in round eight. To watch either recording, start the viewer and use Open replay. The sealed verifier reproduced the model identities, winners, rounds, terminal reasons and decision counts for both games.

Reproduce
---------

From the repository root with NumPy installed::

    git show cfb44b4:dist/stand-off-demo.zip > /tmp/board-transfer-release.zip
    python3 -m experiments.policy_scale_v5.board_transfer.run --archive /tmp/board-transfer-release.zip --output /tmp/board-transfer-results

The scaler output matched the byte digest of the previously qualified ×0.35 checkpoint. All 6,144 terminal games appear in results/games.csv.gz. The directory also contains the 64 layout aggregates, full-precision intervals, model digests and both replay checks.
