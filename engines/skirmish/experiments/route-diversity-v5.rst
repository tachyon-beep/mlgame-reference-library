Presenting route choice and ammunition with rules v5
===================================================

One v5 server and its certified model pack support all three demonstrations. Start it with the version specified explicitly. The links below assume the example local port 8000. They fill in the opponent, seed and Reference seat. Press Fight to begin the live game.

::

    python3 demo.py --rules-version 5 --port 8000

**One model, two routes.** Use Veteran twice with Reference west. In both runs B1 starts at the East gate and climbs on decision two of round one. At seed 269000061 it goes through the East stairwell to the East platform. At seed 269000068 it goes through the East quay and takes the ladder to the East gantry. `Stairs <http://127.0.0.1:8000/?opponent=veteran&seed=269000061&reference_side=0>`_ · `Ladder <http://127.0.0.1:8000/?opponent=veteran&seed=269000068&reference_side=0>`_

**One seed, two models.** Both opponents send B2 to the East quay on decision one of seed 269000028. On decision two, Rookie takes the ladder to the East gantry. Veteran walks to the East barricade. The initial priority roll was 3 versus 4. Before the choice both games had the same state, legal actions, dice RNG and opponent sampling RNG. Neither move rolls dice. The two chosen actions had probabilities 20.8% and 81.4% under their respective models. `Rookie <http://127.0.0.1:8000/?opponent=rookie&seed=269000028&reference_side=0>`_ · `Veteran <http://127.0.0.1:8000/?opponent=veteran&seed=269000028&reference_side=0>`_

**Reload and shoot.** In round six of Veteran seed 241000002, B1 rolls a 5 against its 4+ Ammo characteristic to reload on decision 37. On decision 38 it shoots A1, causing a serious injury. This seed came from the independent ammunition audit's first Veteran shot immediately following a successful reload. All five complete presenter matches reproduced through the replay verifier. `Reload example <http://127.0.0.1:8000/?opponent=veteran&seed=241000002&reference_side=0>`_

Route incidence
---------------

The preregistered sample covers 1,024 live games on the same arena and deployments. It uses all 256 seeds from 269000000 through 269000255 against both opponent tiers with each side as Reference. Each row counts **256 games**. An event counts once per game for that gang even when several fighters do it repeatedly. A Hold at activation start leaves the fighter in position for its entire activation. An unmoved fighter made zero station changes during the battle.

.. csv-table::
   :header: "Opponent", "Reference seat", "Counted gang", "Stairs", "Ladder", "Flat traversal", "Any Hold", "Hold at activation start", "At least one unmoved fighter", "Entire gang unmoved"

   Rookie,West,Rookie,167,188,256,256,255,1,0
   Rookie,West,Reference,201,182,256,255,249,0,0
   Rookie,East,Rookie,176,182,256,256,256,2,0
   Rookie,East,Reference,177,198,256,256,253,0,0
   Veteran,West,Veteran,126,156,256,254,235,0,0
   Veteran,West,Reference,161,179,256,256,250,0,0
   Veteran,East,Veteran,156,117,256,252,221,0,0
   Veteran,East,Reference,123,174,256,255,249,2,0

Whole-activation holds were common and every gang moved at some point. The strongest defensible audience claim is that the same trained model sometimes takes a different route or spends a fighter's activation in place on this fixed arena.

Route patterns
--------------

These categories partition all 256 games in each row. “Stairs only” and “ladder only” name the vertical connections traversed. Flat movement may occur in both. The stationary category had zero games in every row. The last column is the observed chance that two distinct games sampled uniformly from that row have different patterns.

.. csv-table::
   :header: "Opponent", "Reference seat", "Counted gang", "Flat only", "Stairs only", "Ladder only", "Both, stairs first", "Both, ladder first", "Different patterns"

   Rookie,West,Rookie,22,46,67,42,79,77.3%
   Rookie,West,Reference,13,61,42,62,78,76.5%
   Rookie,East,Rookie,27,47,53,49,80,78.1%
   Rookie,East,Reference,23,35,56,47,95,75.7%
   Veteran,West,Veteran,32,68,98,16,42,73.9%
   Veteran,West,Reference,26,51,69,53,57,78.8%
   Veteran,East,Veteran,19,120,81,8,28,66.4%
   Veteran,East,Reference,40,42,93,28,53,76.5%

The pattern metric omits exact positions, timing after the first vertical traversal, and the outcome of the battle. Its scope is the certified v5 weights and this fixed-arena seed sample.

Reproduction
------------

The route protocol, JSON summary and per-game CSV share this report's filename prefix. The JSON records the model and CSV SHA256 digests. Run from the repository root::

    python3 -m experiments.route_audit --rules-version 5 --first-seed 269000000 --seeds 256 --output-prefix experiments/route-diversity-v5
    python3 demo.py --rules-version 5 --play veteran --seed 269000061
    python3 demo.py --rules-version 5 --play veteran --seed 269000068
    python3 demo.py --rules-version 5 --play rookie --seed 269000028
    python3 demo.py --rules-version 5 --play veteran --seed 269000028
    python3 demo.py --rules-version 5 --play veteran --seed 241000002
