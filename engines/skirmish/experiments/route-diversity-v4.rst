Live routes on the fixed demo board under v4
============================================

Run Reference west against Rookie east twice. At seed 258000122, B1 leaves the East gate for the East stairwell, then takes the stairs to the East platform. At seed 258000175, the same fighter leaves the same gate for the East quay, then takes the ladder to the East gantry. Both climbs occur on decision two of round one. Each match is generated live.

For an opponent swap, keep seed **258000162** and the normal deployment. Priority rolls 2 and 5, so the east gang acts first. Rookie sends B1 to the East quay. Veteran sends B1 to the East stairwell. Their first decisions start with the same fighter positions, legal actions, game RNG state and policy sampling RNG state. The two destination choices each resolve without a die roll. This identifies a policy-dependent difference on that seed. The two Rookie runs instead illustrate variation with the seed.

Route use across complete games
-------------------------------

The frozen protocol used all 256 consecutive seeds from 258000000 through 258000255 for each of two opponents and both seats, for 1,024 matches. Each row below describes one gang across **256 games**. West is side 0. The two gangs in any one pairing describe the same games. Counts show games with at least one occurrence. A gang can appear in several columns.

.. csv-table::
   :header: "Opponent", "Reference seat", "Counted model", "Stairs", "Ladder", "Flat move", "Any Hold", "Hold at activation start", "At least one fighter never moved", "Gang never moved"

   Rookie,West,Rookie,149,189,256,256,255,2,0
   Rookie,West,Reference,203,192,256,252,222,0,0
   Rookie,East,Rookie,156,190,256,255,255,1,0
   Rookie,East,Reference,173,201,256,255,236,0,0
   Veteran,West,Veteran,63,40,256,210,133,0,0
   Veteran,West,Reference,156,176,256,245,222,2,0
   Veteran,East,Veteran,134,29,256,195,108,0,0
   Veteran,East,Reference,156,173,256,252,232,1,0

A Hold can end the remainder of a fighter's activation. A Hold at activation start spends the whole activation in place. Every gang moved at least once in this sample. For a live demonstration, “sometimes stays put” accurately describes a fighter's decision on an activation. Flat movement counts both Move and Crawl when they traverse a walk edge. The stairs and ladder counts likewise record actual traversal in either direction.

Coarse route diversity
----------------------

Each gang falls into one of six mutually exclusive patterns across a complete match. The stationary category has zero observations in every row, leaving five observed patterns per row. Flat-only means that the gang never traversed a vertical edge. “Stairs only” and “ladder only” describe the vertical connections used and allow flat movement. The final column measures how often two distinct games drawn uniformly from the same row have different patterns.

.. csv-table::
   :header: "Opponent", "Reference seat", "Counted model", "Flat only", "Stairs only", "Ladder only", "Both, stairs first", "Both, ladder first", "Different patterns"

   Rookie,West,Rookie,26,41,81,48,60,77.7%
   Rookie,West,Reference,7,57,46,53,93,74.5%
   Rookie,East,Rookie,23,43,77,45,68,77.5%
   Rookie,East,Reference,15,40,68,41,92,75.0%
   Veteran,West,Veteran,167,49,26,3,11,52.8%
   Veteran,West,Reference,33,47,67,50,59,79.3%
   Veteran,East,Veteran,103,124,19,2,8,59.9%
   Veteran,East,Reference,24,59,76,42,55,78.0%

The Veteran's mix is sensitive to its seat. West-seat Veteran used stairs in 134 games, compared with 63 in the east seat. The audit covers one arena, the released weights, and this seed range. Route frequency alone does not establish that a route improved a gang's chance of winning.

Reproduction
------------

The audit uses the same live Match runner as the server and checks the model pack digest against its rules-version evaluation. Run from the repository root::

    python3 -m experiments.route_audit --rules-version 4 --first-seed 258000000 --seeds 256 --output-prefix experiments/route-diversity-v4
    python3 demo.py --rules-version 4 --play rookie --seed 258000122
    python3 demo.py --rules-version 4 --play rookie --seed 258000175
    python3 demo.py --rules-version 4 --play rookie --seed 258000162
    python3 demo.py --rules-version 4 --play veteran --seed 258000162

The protocol records the selection rules before sampling. The sibling JSON contains stratified counts, the model and per-game CSV digests, and decision evidence for the presenter examples. The CSV has one row per match with both gangs' traversals and action counts. The CLI also accepts rules 5, a separate seed range, output prefix and an explicit evaluation path for the corresponding frozen model pack.
