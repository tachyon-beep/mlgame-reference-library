Gang-swap fairness on generated v5 boards
=========================================

Reference, Rookie, Regular and Veteran assigned equal probabilities to
corresponding actions on 128 full mirrored Workshop games. A wider map audit
found one Workshop v1 layout where a tangent sight line made a shot legal for
only one gang. Opt in to **workshop-v2-N** for newly generated training or test
maps. The same numeric seed supplies the same stations, blockers, cover, paths
and deployment draws. The new identifier uses a more precise sight calculation
at a cylinder boundary. V2 maps run with global rules v4 or v5; global rules
v1–v3 reject the combination. All released evaluations, named boards and
existing replays retain their original geometry.

What matched
------------

For global rules v5 the action audit uses layouts 511000–511031 and four new
match seeds per layout (511000000 + 1000 × index + offset). Each free-playing
left-hand game faces the same logical opponent after reflecting the board
across its centre, exchanging gangs, and relabelling fighters by roster index.
The priority, current fighter, turn, recovery queue, helper and dice choices
are mapped too. Actions are matched by fighter, action type and target; a
recovery die index retains its position. The test inspects four checkpoints at
every decision, then applies one chosen action and its explicit mirror with
the same combat dice. Round-priority dice exchange gang slots.

* 11,957 paired states offered 67,771 paired legal actions. All 32 features
  matched exactly for every action. All 271,084 corresponding probabilities
  matched exactly on this runtime; acceptance tolerance was 1e−12 absolute.
* The test checked all successor states and structured mechanics events,
  including 11,983 D6 draws. It reached 7,394 states with a pinned fighter,
  2,230 with a serious injury, 3,757 with depleted ammunition, 40 with an
  optional recovery helper and 15 with an injury die choice. All 325 reloads
  and 463 recovery actions produced the mapped result.
* The legal actions appeared in a different order at 1,326 states. Reusing
  the same uniform draw independently selected different mapped actions at
  325 states. Sampling in cumulative list order can do this even with equal
  probabilities. The transition check used the mapped action explicitly.
* Both terrain revisions gave the same results on these 32 layouts. Only
  26/128 original random deployments happened to mirror both same-index
  fighters. The audit conditions on corresponding starts; two ordinary
  games from the same seed and opposite seats need not have mirrored states.

What differed
-------------

The map audit checked all 4,096 Workshop seeds 511000–515095, including
722,604 directed station pairs within rifle range. V1 disagreed under
reflection on one layout. On seed **512056**, Ramp and Stair both trace an
exact tangent to a .31-radius cylinder when looking at Pit. Subtracting
radius squared from the nearest squared distance produced +4.16e−17 on
one side and −1.25e−16 on the other. The board's closed-cylinder rule blocks
both rays. V1 permits Ramp→Pit and Pit→Ramp. Their two eastern mirrors are
blocked.

In a controlled opening with A1 on Ramp, A2 in the west bay, B1 at Pit and
B2 in the east bay, Veteran chose the shot with 94.48% probability in the
western state. The eastern mirror could never take it. Regular assigned
54.94%, Reference 39.23% and Rookie 14.46% in the permitted state. This
measures the action distribution at that position, without estimating how
often a match visits it or the effect on win rates.

The v2 compiler keeps its fast floating-point path. Within 1e−12 squared
board units of a cylinder boundary it recomputes the clipped sight distance
using exact fractions from the generator's decimal coordinates. On the
4,096-map scan the exhaustive oracle examined 1,943,920 ray/cylinder pairs;
only four comparisons fell in this band. All v2 compiled hit thresholds,
visibility and long-range flags agreed with the independent integer oracle.
An epsilon-only approximation agreed in that sample too, but would block a
true sub-epsilon near miss. A focused test checks that the fallback admits
such a ray. On the controlled v2 position the shot has zero probability on
both sides, and all shared features match.

Release evidence and the fixed demo
-----------------------------------

Every directed sight table agreed with exact decimal geometry on all 156
Workshop maps used by the v5 original pack, Regular calibration and holdout,
external Gym learner and external cross-play studies, plus 38 Workshop maps
from the draw, Aim and throughput diagnostics. The fixed show board also
agreed with the oracle. Its western Loft has cover and eastern Perch does
not, so the demo has 24 differing mapped directed hit thresholds and fixed
deployments. Report demo outcomes with their seat definition.

One historical named layout, Cistern, permits Pit↔Bridge at another exact
tangent. It was used in an earlier sight-line evaluation; its named geometry
and historical outcomes are preserved. The v2 prefix applies only to
generated Workshop layouts. The full v1-vs-v2 oracle reports retain Cistern
as a named-board control.

A pre-change archive and this runtime produced the same hit tables, ordered
legal features, events and state trace digest over 60 historical matches
(5,904 decisions, global rules v1–v5). The affected v1 seed also has a
permanent 98-decision golden test. CLI replay verification and browser import
passed for full and partial v2 exports. Both GangEnv and Gymnasium completed
ten v5 games drawn from a pool containing corrected layout 512056 and layout
17.

Reproduce from the project root
-------------------------------

::

   python3 -m experiments.symmetry_audit --output symmetry-old.json
   python3 -m experiments.symmetry_audit --workshop-version 2 --output symmetry-new.json
   python3 -m experiments.symmetry_geometry --output geometry-old.json
   python3 -m experiments.symmetry_geometry --workshop-version 2 --output geometry-new.json
   python3 -m unittest test_workshop
   python3 demo.py --play regular --arena workshop-v2-512056 --seed 611512056 --output game.json
   python3 demo.py --verify game.json

Open the exported file in the viewer to watch its generated terrain. Complete
action counts and map comparisons are in the four adjacent symmetry JSON files.
