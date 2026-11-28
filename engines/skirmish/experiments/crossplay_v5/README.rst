Do learned difficulties keep their order when the player changes?
==================================================================

Yes for the six frozen player policies tested. Rookie, Regular and Veteran ranked in that order against each of the three trained external actors and each actor's untouched initialization. Both outright wins and score with draws worth half a point agreed, on the fixed demo board and across 20 fresh workshop maps. The preregistered simultaneous intervals cleared zero for every adjacent gap in both arena families.

On the demo board this was visible across quite different matchups. Against trained player 516103, Regular won 68, drew 280 and lost 36 games, scoring 54.2%. Against trained player 516107 it won 106, drew 155 and lost 123, scoring 47.8%. Regular won more often against the latter player while that player also beat Regular much more often. Draw-adjusted score and outright wins answer different spectator questions.

The 20 evaluation boards are physically and functionally distinct from all tier and external-player training boards. They contain 19 distinct movement graphs; two boards reuse a graph from tier training. See the `layout identity audit <../layout_identity/README.rst>`_.

How much harder?
----------------

Each entry gives the difficulty tier's outright win percentage followed by its draw-adjusted score percentage against the specified external player. Workshop cells contain 640 games apiece. Demo cells contain 384. Every case was played from both seats. The three initial actors are paired controls for the trained actors.

========  ============  =======  ===========  ===========  ===========
Arena     Player stage  Replica  Rookie       Regular      Veteran
========  ============  =======  ===========  ===========  ===========
Workshop  Trained       516101   5.0 / 39.5   24.7 / 55.3  38.6 / 66.2
Workshop  Trained       516103   3.3 / 40.2   16.6 / 51.2  33.0 / 63.9
Workshop  Trained       516107   5.3 / 23.5   23.0 / 44.8  36.7 / 63.0
Workshop  Initial       516101   10.3 / 52.7  37.3 / 67.5  58.1 / 78.3
Workshop  Initial       516103   8.4 / 50.9   33.9 / 65.6  55.0 / 76.6
Workshop  Initial       516107   9.7 / 50.3   36.1 / 65.9  58.1 / 78.0
Demo      Trained       516101   5.7 / 40.5   20.1 / 53.0  40.6 / 66.5
Demo      Trained       516103   2.6 / 43.8   17.7 / 54.2  35.9 / 65.6
Demo      Trained       516107   6.5 / 22.9   27.6 / 47.8  44.3 / 64.8
Demo      Initial       516101   8.1 / 52.3   35.4 / 66.3  60.9 / 80.1
Demo      Initial       516103   6.0 / 51.6   30.5 / 63.9  54.9 / 76.3
Demo      Initial       516107   10.2 / 51.3  35.7 / 64.7  55.7 / 76.6
========  ============  =======  ===========  ===========  ===========

Against the trained players, adjacent win-rate gaps ranged from 13.28 to 19.69 percentage points across workshop layouts and from 14.32 to 21.09 points on the demo board. The smallest simultaneous 95% lower bounds for these gaps were 3.56 and 7.22 points respectively. Adjacent score gains ranged from 10.94 to 21.33 points on workshop and from 10.42 to 24.87 points on the demo board. Their smallest simultaneous lower bounds were 4.15 and 5.50 points. Every adjacent point estimate exceeded five points on both metrics for trained and initial actors alike.

At the individual-map level, the aggregate order was less consistent. Across 60 trained-player–map combinations, strict win ordering held in 50, seven showed an adjacent tie, and three showed a reversal. Score ordering held in 57, with two ties and one reversal. Each of those individual cells has just 32 games per tier. For the initialization controls, 59 of 60 player–map combinations showed strict order for each metric, with one reversal. Using only normal demo seating, with the external player on the west side, all six point-estimate orders stayed intact on both metrics.

What this establishes
---------------------

The original difficulty release compared each tier to one fixed linear Reference. These three trained players came from separate optimization runs in an external learner using the public Gymnasium interface. They share the same small neural network architecture, observations, learning recipe and training opponents. All three previously trained against Rookie and Reference. Regular was a new matchup for them. Their initializations control for training within the same network family. The six checkpoints therefore form a finite panel, with three independent training runs.

The study held actors, stages and tiers fixed. The workshop intervals resample layouts and matched seed pairs within each layout. The demo intervals resample matched seeds on the single board. Both retain every stage, tier and seat of each selected fixture and simultaneously cover all 24 adjacent contrasts per terrain family. They quantify sampling variation for these checkpoints under this simulator. Other player architectures, training distributions, scenarios and human players require separate evidence.

Reproduce
---------

Use Python 3.14, NumPy 2.5.5 and Gymnasium 1.4.0 to match the recorded run. From the project root, in an environment with the two dependencies installed, use::

    python -m experiments.crossplay_v5.run --workers 3 --output /tmp/necro-crossplay-reproduction
    diff -rq experiments/crossplay_v5/results /tmp/necro-crossplay-reproduction
    OPENBLAS_NUM_THREADS=1 python -m experiments.crossplay_v5.verify

The run plays 11,520 workshop and 6,912 demo games using three processes and one BLAS thread per process. The verification recomputed all 36 win/draw/loss cells and their adjacent gaps from the saved ledger. It independently replayed 216 boundary fixtures spanning all six actors, all three tiers, both seats and both terrain families through the spectator interface. All outcomes matched over 20,133 decisions.

The locked protocol is in protocol.rst. The file results/games.json holds the full opponent-perspective W/D/L ledger, with consecutive seed pairs and the external player on sides zero and one respectively. The file results/summary.json gives every matchup, simultaneous interval, per-player rank-violation count and fixed-board normal-seat breakdown.
