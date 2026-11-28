Did taking the stairs help the east team?
=========================================

From East stairwell at decision four of seed 974830023, forcing B1 onto East platform gave the trained east team a **60.02% score**, versus **59.34%** after forcing B1 to East barricade. The paired difference was **+0.68 score points** (95% interval **−0.29 to +1.66**). These 4,096 matched futures leave the direction unresolved. The result applies to this position, these two moves, and these frozen policies.

.. csv-table::
   :header: "B1 move","East wins","Draws","East losses","Half-draw score"

   Stairs to East platform,1006,2905,185,60.02%
   Walk to East barricade,920,3021,155,59.34%

Taking the stairs produced 86 more wins, 116 fewer draws and 30 more losses. A win earned one point and a draw earned half, leaving a net gain of 28 points across 4,096 pairs. The full pairing shows how often the same initial future streams led to different outcomes.

.. csv-table::
   :header: "Stairs outcome","Barricade win","Barricade draw","Barricade loss"

   East wins,369,598,39
   Draw,505,2314,86
   East loses,46,109,30

What the playable seed shows
----------------------------

In the Gym release at bca8213, launch the height walkthrough from its extracted directory::

    python3 demo.py --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained --add-opponent NoHeight experiments/external_gym/height_input/results/ablated.json 516101:trained

Choose Veteran ×0, Reference east, seed 974830023. A2 aims and holds, then B1 walks to East stairwell. At decision four, B1 has one action left. The trained east team assigned 23.97% probability to the stairs and 28.30% to the barricade; it sampled the stairs. The ordinary match drew in round 18 after 89 decisions. Replaying the position and applying this same move with the original native streams reproduced every subsequent action, event, snapshot and generator state through termination. The sealed replay verifier also accepted the ordinary game.

The illustrative NoHeight policy is available in that viewer's comparison panel. In every continuation here the original trained east policy and west Veteran ×0 resumed immediately after the forced move.

How the futures were sampled
----------------------------

The protocol was frozen at df027d1. Each arm cloned the complete simulator position and began with independent copies of the same three newly initialized streams: game dice, the west policy sampler and the east policy sampler. After the move, each stream advanced on demand. A later decision in one arm could therefore consume a draw at a different time from the other arm. A continuation ID identifies a sampled future in this study; only the opening seed recreates the ordinary viewer fixture. The sampled continuations have no portable live-match seed.

Uncertainty comes from 20,000 bootstrap resamples of whole continuation pairs. An independent audit reconstructed both scores and the interval from integer half-points. For the first two continuation IDs, the simulator and normal Match controller also agreed on both arms' complete action/event/state traces and RNG states. The original native match was excluded from the estimate.

Reproduce
---------

From the repository root with NumPy available::

    git show bca8213:dist/stand-off-demo-gym.zip > /tmp/route-gym.zip
    python3 experiments/external_gym/height_input/route_continuation/run.py --archive /tmp/route-gym.zip --workers 2 --output /tmp/route-results
    python3 experiments/external_gym/height_input/route_continuation/audit.py /tmp/route-results

The results directory contains all 4,096 paired outcomes and terminal metadata in paired.csv.gz, full-precision estimates and the outcome table in summary.json, and checkpoint, prefix, legal-menu, sampler and trace fingerprints in checks.json.
