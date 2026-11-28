Why v5 battles reach the round limit
====================================

Most sampled draws were still firefights. On the presentation board, **201 of 218 draws (92%)** had shots in rounds 16–18. On twelve fresh Workshop layouts, **196 of 215 (91%)** did. Both gangs still had a fighter on the board at the cap. The v5 demo scores that result as a draw. The tabletop Stand-Off scenario itself tests battlefield presence at round end. The 18-round cap is a demo adaptation.

A presenter can make these draws easier to read by showing fighters remaining, recent shots and actual removals alongside the result. On the presentation board, 723 late shots hit 244 times and produced 128 shot injuries in drawn games. Nineteen of those immediate injury resolutions removed a fighter. Recovery removed another 19. On Workshop the corresponding counts were 703 shots, 221 hits, 132 shot injuries, 16 immediate removals and 19 recovery removals. A successful hit, even one that seriously injures its target, can leave both gangs represented when the round ends. The study conditions on observed draws and does not estimate how many would have resolved after round 18.

Two live examples
-----------------

* **Active draw.** Choose Veteran seed 287000001, Reference west. From decision 104 onward the gangs take five shots, score three shot injuries and make six moves. Decisions 106, 108 and 112 seriously injure A1. A1 remains on the board after recovery at decision 122. `Open the active draw <http://127.0.0.1:8775/?opponent=veteran&seed=287000001&reference_side=0>`_
* **Quiet firefight, moving fighters.** Choose Veteran seed 287000003, Reference west. From decision 63 onward there are seven station changes, two Aims and zero shots or recoveries. One of the 11 action decisions offered a legal shot. A firing lane existed for one decision; all opposing pairs were out of range for six decisions, and terrain blocked the in-range pairs for four. Every sampled draw included a move or shot during the final three rounds, so this is the predeclared fallback quiet example. `Open the quieter draw <http://127.0.0.1:8775/?opponent=veteran&seed=287000003&reference_side=0>`_

For another v5 server, use the same query strings on its host and port. Both examples can also be rerun with ``python3 demo.py --rules-version 5 --play veteran --seed SEED``.

Draw incidence by tier and seat
-------------------------------

Each cell in the next table counts draws out of 96 complete matches. Each arena family contributes 384 matches. Within each family, every seed and layout fixture was shared by both tiers and both seat assignments. Simulations use the evaluation-certified pack and a fresh seed band.

.. csv-table::
   :header: "Family", "Opponent", "Reference west", "Reference east", "Both seats"

   Presentation,Rookie,56/96,67/96,123/192 (64%)
   Presentation,Veteran,49/96,46/96,95/192 (49%)
   Workshop,Rookie,63/96,59/96,122/192 (64%)
   Workshop,Veteran,49/96,44/96,93/192 (48%)

The 12 Workshop layouts each supply 16 games per tier. Layout-specific draw counts ranged from 8 to 12 of 16 with Rookie and from 5 to 10 of 16 with Veteran. These small per-layout samples describe the observed spread. The fixed board and Workshop panels used different match seeds.

What was still happening in rounds 16–18
---------------------------------------

Each draw belongs to one row of the activity classification below. A shot injury is a selected result of a shot's Injury die. Recovery results are counted separately. “Movement without shots” includes other actions such as Aim and Reload. The zero in the last column means no observed completely immobile, shot-free tail.

.. csv-table::
   :header: "Arena / opponent", "Draws", "Shot injury", "Shots without shot injury", "Movement without shots", "No moves or shots"

   Presentation / Rookie,123,51,61,11,0
   Presentation / Veteran,95,41,48,6,0
   Workshop / Rookie,122,61,46,15,0
   Workshop / Veteran,93,39,50,4,0

Only 4 of 218 presentation draws and 1 of 215 Workshop draws went the entire match without a shot injury. Recovery occurred during the tail in 77 and 78 draws respectively. A fighter was removed by shooting or recovery during the tail in 37 presentation draws and 35 Workshop draws. At the final whistle 125 presentation draws and 129 Workshop draws had a two-fighter gang facing a one-fighter gang. A numerical advantage earns no extra terminal reward under this ruleset.

Terrain, opportunity and repetition
------------------------------------

At the end of 185/218 presentation draws and 183/215 Workshop draws, at least one opposing pair was mutually within the board's range and unobstructed in at least one direction, prior to fighter-specific restrictions. In the other presentation positions, 25 were entirely out of range and 8 had only obstructed in-range pairs. Those counts were 16 and 16 on Workshop. Every terminal position in both families had a graph-reachable firing station against a current opponent when temporary occupancy, status and ammo were ignored. This check concerns map connectivity and stationary targets, and does not imply that a useful shot was immediately available.

Of the 17 presentation draw tails with no shots, 13 had a geometric firing lane at some action decision and 9 offered an actual legal shot. On Workshop, the counts were 13 and 9 out of 19. Across *all* draw tails the presentation gangs chose 723 shots in 1,348 decisions offering at least one. Workshop gangs chose 703 in 1,265. These rates combine both gangs; underlying counts by model, seat and tier are in the JSON.

Tactical states recurred in 31/218 presentation draw tails and 35/215 Workshop draw tails. None contained two consecutive identical state/action cycles returning to the same tactical state under the stated test. The comparison preserves the fighter and activation state, recovery choices and ordered legal action list; it omits round number and RNG state. It only tests the final three rounds, so longer cycles and approximate positional repetition remain possible.

An actionable policy diagnostic
------------------------------

In its own draw tails, Veteran chose 87 Aims on the presentation board and 83 on Workshop. **None opened an immediate legal shot by that fighter.** A follow-up count made after the initial audit shows 48 and 32 respectively occurred as the final action of the activation. The remaining 39 and 51 used a first action without a legal subsequent shot. Veteran nevertheless selected 227 shots out of 245 shooting opportunities on the presentation board and 257 of 272 on Workshop. A focused follow-up is to examine which option the policy preferred over moving into a firing lane when it chose Aim with no follow-up. These observations identify a testable policy behaviour. They do not establish that changing it would convert draws to wins. The audit changed no rules, points or weights.

Reproduction and evidence
-------------------------

``draw-diagnosis-v5-protocol.rst`` fixes the sample and categories before play. ``draw-diagnosis-v5.json`` contains all tier/seat and layout summaries, the model digest, and the exact events used for the two examples. Reproduce from the repository root::

    python3 -m experiments.draw_diagnosis --output experiments/draw-diagnosis-v5.json
