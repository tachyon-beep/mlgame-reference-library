Height input and elevated routes on the fixed board
===================================================

The released Gym player made 5.52 moves onto elevated terrain per game against Veteran ×0. Removing the 16 weights on its height input reduced that mean to 4.68. The paired difference was **+0.85 moves per game** with a 95% seed-bootstrap interval of **+0.43 to +1.27**. All 512 games completed, including games in which the player made zero elevated moves. A move along an elevated walkway and a climb to reach it each count once.

We used the schedule in protocol.rst, frozen at 9ed6cff before this panel was played. Each of the 128 seeds (974830000 through 974830127) supplied an original and ablated game with the player west and another pair with the player east. Preserving height added 0.42 elevated moves per game in the west seat and 1.27 in the east. The primary interval resampled whole seeds with both seats retained in each arm.

.. list-table:: Per-game means over all 128 games in each row
   :header-rows: 1

   * - Player
     - Seat
     - Elevated moves
     - Ascents
     - All moves
     - Player decisions
     - Game decisions
     - Games with ≥1 elevated move
     - W / D / L
   * - Original
     - West
     - 5.31
     - 2.18
     - 19.40
     - 53.03
     - 101.65
     - 122/128
     - 39 / 85 / 4
   * - No height
     - West
     - 4.89
     - 2.16
     - 20.84
     - 54.67
     - 103.25
     - 120/128
     - 29 / 96 / 3
   * - Original
     - East
     - 5.73
     - 2.34
     - 21.13
     - 54.95
     - 104.83
     - 126/128
     - 24 / 97 / 7
   * - No height
     - East
     - 4.46
     - 2.16
     - 21.02
     - 55.20
     - 108.20
     - 120/128
     - 21 / 104 / 3

Decisions at a shared position
------------------------------

All 256 original games offered at least one fighter a choice between a high and a ground-level destination. At the first such menu in each game, the original actor gave that fighter's elevated moves 20.69% of the probability across all legal choices, on average. The ablated actor gave them 16.67%, a difference of 4.02 percentage points. Reusing each original sample changed 16 of the 256 actions. Seven changed from a high move to a low move, two from a high move to another action and three from a low move to another action. Three switched between low moves and one between two non-move actions. The specific actions, draws, probability masses and fighter IDs are in results/fixtures.jsonl.

For a fresh example, play seed 974830023 with the player east. The first three decisions agree. At decision four, B1 takes the stairs to East platform with the original actor and walks to East barricade with the ablated actor. Both use draw 0.594284. B1's elevated moves had 23.97% probability with height and 19.38% without it. This was the first high-to-low sample switch in study seed order.

The same-menu measurement isolates the direct height input while holding the other 31 columns and legal mask fixed. The complete-game counts include downstream encounters, opportunity counts and game duration after the trajectories split. Other inputs such as cover and shot opportunity can still carry information about elevation. W/D/L describes these game outcomes. The study tested elevated-route counts for this actor, opponent and board.

Reproduce the pilot
-------------------

The exploratory exhibition used seed 216249992380840, the player west and Veteran ×0. Extract the Gym ZIP from release 9c9bff4, change to its stand-off-demo directory and use a Python environment with NumPy. Set ABLATED to the absolute path of results/ablated.json from this study. Use new filenames for exports.

::

    ORIGINAL=experiments/external_gym/results/actors.json
    python3 demo.py --lineup scales --reference-checkpoint "$ORIGINAL" --reference-key 516101:trained --play scale_0 --seed 216249992380840 --reference-side 0 --output pilot.json
    python3 demo.py --verify pilot.json --observation 33 --output decision-33.json
    python3 demo.py --lineup scales --reference-checkpoint "$ORIGINAL" --reference-key 516101:trained --add-opponent NoHeight "$ABLATED" 516101:trained

Open pilot.json with Open replay, move to decision 33 and choose NoHeight in Compare policies here. In round five A1 starts on West platform. The gantry and stairwell action rows differ only in the height column. Their probability difference disappears when that input is removed.

========================  ===========  ===========
Legal choice              Original     No height
========================  ===========  ===========
Hold                      14.309%      12.919%
Move to West gantry        7.423%       6.947%
Move to Skybridge          9.957%       9.663%
Move to West stairwell     5.673%       6.947%
Shoot B2                  62.638%      63.524%
========================  ===========  ===========

The recorded draw 0.203983557 sent A1 to West gantry. The same draw under ablation sent A1 to Skybridge. Both destinations are elevated. The original whole game was a west win in 115 decisions. Substituting "$ABLATED" for "$ORIGINAL" in the play command and choosing a new filename gives a draw in 89 decisions, with the first 32 actions identical.

Checkpoints, schedule and verification
--------------------------------------

From the repository root, with NumPy installed, run the following command using a new or empty results directory. The runner checks the Gym release ZIP SHA-256 before extracting its engine, sampler and verifier to a temporary directory. It recreates the compact one-entry pack from the released checkpoint and checks both models against the frozen parameter digests.

::

    python3 experiments/external_gym/height_input/run.py dist/stand-off-demo-gym.zip --output /tmp/height-reproduction

The original parameter digest begins 4e4a88577234 and the ablated digest db90eb36005d. The original pack SHA-256 begins 80be75cf56ae. The compact derived pack records the source pack and model digests and the sole transformation. Full hashes are in results/summary.json.

All 512 games used rules v5 and the fixed demo terrain. The runner checked equal initial positions and starting RNG draws in each arm, verified every replay with the release verifier, and recounted moves, ascents and elevated moves from the emitted movement events. It independently recomputed each of the 10,000 bootstrap means by weighting the paired seed totals by their resampling multiplicities. The pilot and fresh example were also generated and verified with the sealed command-line viewer in both arms. No training was performed.
