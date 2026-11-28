Same board, same dice, different routes
=====================================

On seed **641000021**, Rookie B1 takes aim from the east stairwell. With Regular in its seat, the same B1 climbs the stairs to the east platform. On **641000020**, Regular B2 aims at the east quay while Veteran B2 takes the ladder to the east gantry. Both comparisons diverge on decision two of round one. The first action, game state, legal choices, combat RNG state and both policy RNG states match up to that decision.

Open the links as separate live games on a v5 spectator using the calibrated tiers. Press **Fight** in each, pause at decision two, and use **Inspect decision** to compare the probabilities at that point. These links assume port 8000.

* Seed 641000021, B1 at the east stairwell. `Rookie <http://127.0.0.1:8000/?opponent=rookie&seed=641000021>`_ · `Regular <http://127.0.0.1:8000/?opponent=regular&seed=641000021>`_.
* Seed 641000020, B2 at the east quay. `Regular <http://127.0.0.1:8000/?opponent=regular&seed=641000020>`_ · `Veteran <http://127.0.0.1:8000/?opponent=veteran&seed=641000020>`_.

On the ladder example the inspector gives Regular a 15.1% chance of aiming and an 18.8% chance of taking that ladder. Veteran assigns 3.7% and 9.0% respectively. Other legal destinations take the remaining probability. The same uniform draw falls into a different action’s interval after the weights change. A climb in one run therefore gives no basis for saying Veteran is more likely to climb at this position.

To get links for a different running spectator, the presenter command verifies all four trajectories and the decision-inspector probabilities before printing its links::

    python3 -m experiments.live_routes_v5.run --present --viewer-url http://127.0.0.1:8775/

What changes the route?
-----------------------

We played 384 fresh seeds against all three frozen tiers in both seats, giving 2,304 ordinary matches on one fixed arena with fixed starting positions. The first vertical traversal by the opponent gang was recorded as stairs, ladder or neither. We then replayed each match three times, replacing just one random-number stream each time while keeping both policy weights and the other two streams fixed.

* Changing only the opposing gang’s action sampler changed its first vertical traversal in **56.7%** of matched games.
* Changing only the Reference action sampler changed it in **32.7%**.
* Changing only the game dice, including initial priority, changed it in **24.5%**.

These intervention percentages can overlap. Once the first action or roll changes, fighters may reach different positions and consume their unchanged random streams in a different order. The measure covers that entire chain of play. Interpret the percentages separately for each intervention. All three tiers took both stairs and ladders from either seat.

To isolate an individual decision, we used Regular's first opportunity in each ordinary game to traverse a vertical edge when a nonvertical action was also legal. We rescored exactly that state with all three policies. There were **767 eligible states among 768 games**. With a common random draw, swapping Rookie for Regular changed the immediate action category in **122/767** states (15.9%). Swapping Regular for Veteran changed it in **299/767** (39.0%). Categories were stairs, ladder, flat motion, Hold and other action. This test includes transfers between any two categories.

The probability of choosing a vertical edge also depended on the seat. On the 383 eligible east-side opponent states it averaged 19.5% for Rookie, 17.4% for Regular and 8.7% for Veteran. On the 384 eligible west-side states it averaged 19.7%, 20.9% and 23.0%. These are the first opportunities encountered by Regular on this fixed board. They measure choice at the same state but the effect of a route on winning would require a separate comparison.

Do the difficulties hold in both seats?
--------------------------------------

Yes on this independently seeded fixed-board sample. All eight adjacent differences in outright wins and score had positive simultaneous 95% lower bounds. Opponent W/D/L is shown below. Each row contains 384 games. A draw scores half.

.. csv-table::
   :header: "Reference seat", "Opponent", "Wins", "Draws", "Losses", "Win %", "Score %"

   West,Rookie,24,244,116,6.25,38.02
   West,Regular,80,236,68,20.83,51.56
   West,Veteran,160,190,34,41.67,66.41
   East,Rookie,28,260,96,7.29,41.15
   East,Regular,109,225,50,28.39,57.68
   East,Veteran,173,184,27,45.05,69.01

The smallest lower bound on an adjacent win-rate gap was 7.81 percentage points. The corresponding minimum for draw-adjusted score was 5.59 points. Swapping the Reference seat exchanges the policy controlling each deployment. The arena geometry stays fixed. Intervals resample shared match seeds and condition on the board and checkpoints.

One fighter, three openings
---------------------------

Across the 384 fixed-board study seeds, Veteran had priority and selected B1 first in 120 games with Reference west. B1 held immediately in 16 of those games. In six it moved and climbed the stairs as its second action, and in four it moved and climbed the ladder as its second action. Those counts describe this particular opening filter.

The earliest examples of each were seed 641000031 (stairs), 641000035 (hold) and 641000084 (ladder). Two further stairs and ladder examples, respectively, are 269000061 and 269000068. In the three study examples B1 starts at the East gate. The public viewer reproduced each partial replay. The initial snapshots differed only in the recorded priority dice, which awarded the same side priority. The first legal actions, feature rows and probabilities matched exactly. The sampled action can change when the match seed changes even with the same policy and visible opening.

How many games to show
----------------------

For a short live demonstration, start with Rookie and Veteran and use the default four seeds. Each seed plays both opponents against Reference from each seat, giving 16 games. Across all 381 consecutive four-seed windows in the recorded 384-seed sample, Veteran won more games than Rookie in 357 windows (93.7%), tied in 17 and won fewer in seven. Looking at one seed alone, the two opponents tied in 131 of 384 windows.

Adjacent tiers are harder to distinguish in a short series. Across those same four-seed windows, Regular beat Rookie on outright win count in 267 (70.1%), and Veteran beat Regular in 263 (69.0%). Showing both seats lets the audience see decisions diverge even when the win counts tie. These figures describe the observed fixed-board windows. Consecutive windows overlap and a fresh live series can give a different ordering.

Run ``python3 -m experiments.live_routes_v5.short_series`` to recalculate the counts for 1, 4, 8 and 24 consecutive seeds from the fixture ledger.

Reproduce
---------

The registered design is in protocol.rst. The study uses the Python standard library, three workers at most, and 9,216 full games. The independently sampled stream substitutions are research diagnostics. The presenter links and normal baseline games use the standard live runner.

::

    python3 -m experiments.live_routes_v5.run --workers 3 --output /tmp/necro-route-reproduction
    diff -rq experiments/live_routes_v5/results /tmp/necro-route-reproduction
    python3 -m experiments.live_routes_v5.verify --ledger /tmp/necro-route-reproduction/fixtures.csv
    python3 -m experiments.live_routes_v5.run --inspect 641000021

The fixture ledger stores the normal outcome and the first traversal under each stream substitution. The JSON summary contains paired uncertainty intervals, route incidence, category-probability comparisons and verified presenter decisions. The spectator independently reproduced the outcomes and first vertical traversals for all 2,304 ordinary games over 217,252 decisions.
