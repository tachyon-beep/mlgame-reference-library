When do different destinations look identical to the exhibition team?
=====================================================================

In **427 of 1,086 menus (39.32%)** where one fighter could move to
physically different destinations, at least two of its moves had exactly
the same 32 float32 inputs. These menus occurred in all 34 completed games
of the recorded exhibition. The trained Gym player sat west in every game
against a rotating set of five linear Veteran multipliers on the fixed board.

* The Gym team received 1,537 of 3,039 total decisions. The 427 menus with
  identical move rows accounted for 27.78% of all Gym decisions.
* The Gym team selected 507 moves. In **103** of them (20.32%), a different
  physical destination for that fighter had the exact same input as the move
  selected. This happened in 33 games. A qualifying menu counts once, even
  if the team chose another fighter or a different kind of action.
* The 427 menus contained 440 qualifying unordered pairs. Each matched
  all 128 bytes of the ordered 32-feature input. For 420 pairs the stored
  selection probabilities were equal in float64. For 20 pairs their absolute
  differences reached at most 5.55 × 10⁻¹⁷. Reporting both as the same
  percentage on screen would be insufficient evidence of equal inputs.

The first exhibition decision
-----------------------------

Seed **216249992380840**, Veteran ×0, decision **1**. A1 could walk from
West gate to West quay (slot 1, coordinates 1.6, 3.9, 0) or to West
stairwell (slot 2, coordinates 2.1, 2.55, 0). West quay connects to
West gantry by ladder. West stairwell connects to West platform by stairs.
The two immediate walking choices produced byte-identical candidate rows;
the Gym model assigned each probability **0.15060923367642565**. The player
selected A2 taking aim from the seven legal actions.

The first pair with differing last bits was also a sampled move. In game 3,
seed **68985817261236**, Veteran ×0.50, decision **8**, A1 chose West
stairwell (slot 2, p=0.3541274339042372) over West quay (slot 1,
p=0.3541274339042371). Both choices have the same complete input row.
The probability gap is at floating-point roundoff scale.

Scope and reproduction
----------------------

Only ordinary move actions were compared within a single pre-decision menu
for the same fighter. Distinct destinations had different (x, y, z)
coordinates. Every legal move row was converted to the public Gym float32
representation and compared byte for byte. The counts apply to these games
and this seating; they establish neither a difficulty effect nor consequences
for match results.

Run from the repository root with NumPy installed::

    python3 experiments/external_gym/route_inputs/audit.py --output /tmp/route-inputs.json
    cmp /tmp/route-inputs.json experiments/external_gym/route_inputs/results.json

The reconstructed replays matched all 34 SHA-256 digests in the retained
exhibition ledger. Supplying **--archives DIR** additionally verifies the
original compressed exports and CLI-exported JSON byte for byte and runs
the replay verifier. Both modes reproduced the same report. The
`results <results.json>`_ include the per-game counts, exact opening inputs
and both numerical examples.
