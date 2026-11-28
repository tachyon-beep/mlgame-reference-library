Can two players receive the same one-in-four opponent?
======================================================

The one-pass selection **did not qualify either setting** for the target of 21–29% outright opponent wins. Against Rookie, reducing the Veteran opponent from ×0.35 to ×0.21 lowered its measured win rate from 32.89% to 20.68%. Against Veteran, increasing it from ×0.35 to ×1.00 raised the rate from 10.23% to 19.19%. Both estimates moved closer to 25%. Both selected settings' simultaneous intervals crossed the lower edge of the target band. The study ends with those selections.

.. csv-table::
   :header: "Fixed player","Opponent scale","Opponent wins","Draws","Opponent losses","Outright wins","Simultaneous interval"

   Rookie,×0.35 comparator,1347,2586,163,32.89%,—
   Rookie,×0.21 selected,847,2973,276,20.68%,17.41–23.95%
   Veteran,×0.35 comparator,419,2256,1421,10.23%,—
   Veteran,×1.00 selected,786,2524,786,19.19%,15.92–22.46%

Only the opposing Veteran checkpoint's weights changed between settings. Wins, losses and draws use the opponent's perspective. At ×1 against Veteran the two teams have identical weights. In the balanced fixture its 786 wins matched 786 losses, with 2,524 draws. Whether other scales could enter the target band remains open.

How the scales were chosen
--------------------------

The previous transfer study measured one fixed ×0.35 opponent against several players. This experiment allowed one separate selection per player. The protocol was committed at a98fec8 before sampling. Against Rookie the opponent won 35, 116 and 184 of 512 tuning games at ×0.00, ×0.18 and ×0.35. Interpolation to 128 wins followed by rounding selected ×0.21. Against Veteran it won 46, 81 and 94 at ×0.35, ×0.68 and ×1.00. All three missed 128 from below, so the registered nearest-count rule selected ×1.00.

Qualification used 2,048 separate seeds for both player deployments in every pairing. For the Rookie pairing the selected scale won 394 times with the player west and 453 with the player east. In the Veteran pairing it won 286 and 500. Each seat supplied 2,048 games. The adjusted Hoeffding intervals give at least 95% simultaneous coverage across the two selected settings when fresh seed blocks are treated as independent. The half-width was 3.27 percentage points. The two ×0.35 comparisons and the stock command's unadjusted intervals are descriptive here. These results concern the two fixed player policies on the presentation board.

Watch a measured game
---------------------

In an extracted standard distribution, build the full-strength opponent and load the fixed Veteran player in the Reference role::

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 1 --output veteran-1.00.json
    python3 demo.py --reference-checkpoint experiments/middle_v5/results/policies.json --reference-key veteran --add-opponent Target veteran-1.00.json

Choose Target, player west, seed 912580000, and select Start & step. A1 takes aim. The first qualification seed reaches the round limit and draws at decision 103. The sealed viewer's terminal mode exported this game and its replay verifier checked all 103 decisions. The embedded weights matched both measured model digests. The model-bound viewer link and terminal result are in results/example.json.

Reproduce
---------

From the repository root use Python 3.10 or newer::

    git show 19eafab:dist/stand-off-demo.zip > /tmp/player-targets-release.zip
    python3 experiments/policy_scale_v5/player_targets/run.py --archive /tmp/player-targets-release.zip --output /tmp/player-targets-study

The runner invokes the released scaler and calibration commands inside the verified archive. It retains all six tuning aggregates, both selected scales, all four qualification aggregates with seat counts, and the replay check. The schedule covers 3,072 tuning and 16,384 qualification games. The results directory contains tuning.json, selection.json, qualification.json and summary.json with the full counts and identities.
