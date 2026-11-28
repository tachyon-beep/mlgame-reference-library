Can scaled Veteran replace Regular on the presentation board?
============================================================

Freeze this protocol before playing any study games. Ask whether substituting
Veteran ×0.35 for the earlier Regular checkpoint changes the frequencies of
the three possible match outcomes by less than five percentage points each.
This margin allows a change smaller than one game in twenty in each outcome.
The target is the fixed v5 demo arena and the released Reference policy.

Inputs and schedule
-------------------

* Use the v5 Reference from artifacts/v5/policies.json
  (SHA-256 637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af).
* Use the released update-11 Regular from experiments/middle_v5/results/policies.json
  (SHA-256 5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c).
* Use the existing veteran entry in the recalibration results file veteran-0.35.json
  (SHA-256 0d4f5e86a750afc7929efb4a2370bdc48761a6e72f285983b1c903e360918f07).
  Freeze all weights, the scale, the rules and the arena.
* Take every integer seed from 3409217000 through 3409218023 inclusive.
  Play each opponent separately against Reference, with Reference west and east
  in turn. This makes 1,024 seed blocks, 2,048 games per opponent and 4,096
  games total. Use the native game seed and native linear samplers assigned
  to physical seats. Arm pairs start with the same random streams. Actions
  can change which subsequent draws are consumed.
* Retain all outcomes including draws. No checkpoint selection, scale fitting,
  early stopping, exclusion or replacement of seeds.

Analysis and decision
---------------------

For each opponent report its win, draw and loss counts and percentages.
Report the paired differences in percentage points, scaled minus Regular,
for opponent wins, draws and Reference wins. Weight all games equally.
For each of 20,000 resamples draw 1,024 seed blocks with replacement in
ascending input order using Python random.Random(3409216999).randrange(1024).
Each selected block carries both seats and both policies. Reuse each resample
for all three outcomes. Use linearly interpolated percentiles at 0.05/6 and
1 - 0.05/6 for each contrast (Bonferroni simultaneous nominal 95% intervals).

Call the policies equivalent for these outcome frequencies only if all three
unrounded intervals lie strictly inside (-5, +5) percentage points. Call a
difference material if its entire interval lies strictly below -5 or strictly
above +5. A material difference rules out equivalence. Otherwise, if the
equivalence condition fails, report inconclusive. Seat splits are descriptive.
These results concern only this board, this Reference and these three rates.
They cannot establish similar tactics or performance against other opponents.

Reconciliation and spectator example
------------------------------------

Keep one machine-readable row per seed, deployment and opponent. Independently
reconcile the first eight seeds, both seats, both opponents through native
spectator Match and replay verification. Select a viewer example by the first
differing sampled action, considering seeds in ascending order, Reference
west before east. Never filter on the game winner. When the first pair has a
difference, later pairs are irrelevant to example selection. Show which
action each opponent sampled at that point and how to reproduce the fixture.
