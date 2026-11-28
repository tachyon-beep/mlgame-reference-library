Did training and evaluation use the same board?
================================================

Across 288 distinct arena IDs in the release and study banks below, **all 288 had distinct physical geometry and distinct v5 board-dependent play**. This includes the fixed presentation board. The six one-layout learners intentionally share their training board with their paired four-layout learner. Regular also comes from the very same three training trajectories as the other release checkpoints.

**Route networks repeat.** Those 288 boards contain 172 different movement graphs, even when stairs and ladders have to match. On 188 pairs of distinct boards the graphs are interchangeable under station relabelling. Cover, crawl range or shooting lanes can still distinguish two boards with identical movement routes. A concrete example is the first original tier-training map (Workshop v1 seed 170100) and a Regular confirmation map (890037). Their named routes agree exactly. The first has three covered stations, 154 directed shooting pairs and 24 crawl steps. The second has five, 158 and 28. A fighter on the ramp can shoot the east floor station only on the second board.

===========================  ======  ===========================  =======================
Bank                         Boards  Different movement graphs    Match to fit graph
===========================  ======  ===========================  =======================
Original tier confirmation       24                           23  0 of 24
Regular confirmation             48                           45  2 of 48
External actor confirmation      16                           15  1 of 16
External actors vs tiers         20                           19  2 of 20
One-vs-four holdout              40                           39  4 of 40
Three-tier v2 survey             64                           54  3 of 64
===========================  ======  ===========================  =======================

The last column compares holdouts with the nine boards used to fit the released tier weights, the external actors’ own nine fit boards for their confirmation, both fit banks for crossplay, and the pooled 24 training boards for one-vs-four. In crossplay the two repeats came from tier training. Each complete board and policy-table comparison in these rows had zero matches. Across the six four-layout learners separately, the number of test maps matching a movement graph in their own bank was 0, 0, 2, 1, 1 and 1, respectively. Only one of the six one-layout learners saw a repeated test-map graph (one map). The demo has a different graph from every other board in this audit. Using it repeatedly for separate fixed-board evaluations still measures one presentation layout.

What counts as the same board
-----------------------------

* **Physical layout.** Compare all horizontal pairwise squared distances among stations and pillar centres in exact hundredth-unit coordinates, plus station elevation, cover, typed routes and pillar radius. This admits translations, rotations, reflections, arbitrary station renamings and pillar reorderings. All game pillars have the same height.
* **Policy-visible tables.** Compare movement adjacency, hop distances, directional hit thresholds and long-range flags, legal crawl and assistance links, elevation and cover under a common station mapping. These determine board-dependent action features and legal transitions under v5. Edge names are displayed to the spectator but do not change the move action or its features. We ignore deployment tags, seat identity, station ordering and arena IDs. A difference therefore survives those distinctions. The result concerns whole boards. Two boards can still give identical observations for particular states.
* **Movement graph.** Compare traversable connections alone, and repeat with the walk, stair and ladder labels. Both produced the same classes for these banks. The graph comparison deliberately omits cover, visibility and firing ranges.

Each comparison uses exact canonical labelling of the complete vertex and relation tables. Refinement separates distinguishable stations, and tied groups are exhaustively tested for relabellings. The audit checks a turned, reflected and reordered board, two compiler versions that agree at the same seed, and the known tangent at seed 512056 where the physical board agrees but the compiled shooting table changes. Match seeds, charts, match outcomes and saved policy weights do not enter the comparisons.

The recorded banks cover the v5 release and Regular calibration and confirmation, the external actors’ fit and confirmation, crossplay, the one-vs-four study, the 64-map survey and the fixed demo. Three authored earlier teacher-training boards are also compared under the v5 compiler; the teacher weights originally trained under v3. The generator revisions share terrain generation and differ in the handling of borderline sight obstructions. These results establish disjointness for the listed banks. They do not certify every project experiment or possible generator seed.

Reproduce from the repository root using standard Python::

    python3 -m experiments.layout_identity.audit --output /tmp/layout-identity.json
    cmp /tmp/layout-identity.json experiments/layout_identity/results.json

The script reads published fit and fixture records where they include map IDs. The Regular calibration and external fit seed schedules come from their checked-in runners. The result includes counts for every bank, nonzero between-bank overlap, the six paired fits and the comparison controls.
