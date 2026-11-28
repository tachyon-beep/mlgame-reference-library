Does training the public Gym team on four boards improve its fixed-board score?
=============================================================================

Primary question: compare training the 32-input, 16-tanh-unit Gym learner on
one versus four distinct Workshop-v1 boards. Measure its final performance on
the fixed v5 demo board against the unchanged linear Veteran ×0.75, absent
from training. One learned policy controls the whole team in either seat.
The benchmark is about newly trained teams under this recipe, not a change
to the weights of the released exhibition actor. Do not optimize against the
demo or qualification boards, fit a scale, or select among replicas.

Geometry and training assignments
---------------------------------

Use the source at 17b51ca243acdb47d50642ae9d2968980c801cbb, specifically
the released experiments/external_gym/run.py learner and batch_gradient,
actor.py and the measured paired schedule pattern in opponent_variety/run.py.
Reserve 12 independently initialized pairs, indexed i=0..11. For training
bank i inspect Workshop-v1 IDs 27781000 + 100*i through 27781099 + 100*i in
ascending order. Accept the first four whose canonical geometry and v5 policy
tables each differ from demo and all previously accepted study layouts, and
whose typed movement graph differs from previously accepted layouts within
that training bank. Compare exact canonical keys via layout_identity.audit.
One arm receives only its bank's first board. Four receives its entire bank.

For secondary transfer take the first 16 IDs in 27881000..27881099 with both
geometry and policy tables distinct from demo and every accepted training
and test board. Typed-route graph repeats with training or other qualification
boards are allowed here and must be counted and reported. Preflight checks
only compiled terrain, never actions, rewards or actor scores. Save IDs and
canonical signatures, then freeze these banks before fitting. If any quota
cannot be filled, stop and report; do not extend a range.

For pair i, initialize both actors identically with 162810001 + 2*i.
For every one of 48 updates, enumerate the Cartesian product of board slot
0..3, learner seat 0/1, opponent 0/1 (released v5 Rookie/Reference), and
repetition 0..3 in that order. Shuffle it with NumPy PCG64(162810101+i),
continued across updates; both arms share the shuffle. In One, all slots
map to the same first board. Match seeds start at 3628100000 + 10000*i,
increasing once per scheduled episode, identically in both arms. Use ordinary
randomized deployments and identical native seat-specific policy samplers.
Episode lengths can differ. Count complete games, invalid actions, external
truncations, and actual forced/discretionary learner decisions by arm.

Use the public masked float32 Gym observations, terminal +1/0/-1 returns,
and original gradient, clipping, Adam and opponent-by-side return baseline.
Keep eight successive games per gradient chunk and 64 per update. After
3,072 games per actor (73,728 total), save all 24 final checkpoints and
source digests before any evaluation. Preserve init identities. No validation,
early stopping, selection, or retraining. At most two single-threaded workers.

Evaluation, uncertainty and decision
------------------------------------

Each frozen team faces the exact same stock Veteran ×0.75, model SHA-256
dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28.
The learner takes the viewer's Reference role, both deployments. Every arm
and replica shares the same match seeds, seats and opponent. On the primary
demo board use seeds 3628400000..3628400127 inclusive (6,144 games).
On secondary qualification board j=0..15 in acceptance order use eight seeds
starting at 3628500000 + 8*j, with both seats (6,144 more). No interim
evaluation or decisions against other opponents. Total budget 86,016 games.

Count learner W/D/L, score 1 for a win, 0.5 for a draw, 0 for a loss. Give
each pair, matched seed and seat equal weight (and each workshop board equal
weight). Primary contrast: mean four-minus-one learner score in percentage
points on the fixed demo. Report twelve paired score changes, seat splits,
raw outcomes and descriptive outright win differences. For the two-sided 95%
linear-percentile interval use 20,000 bootstrap draws, NumPy PCG64(162810201).
In each draw independently resample 12 training-pair indices and 128 seed
indices with replacement; cross their selections and retain both seats/arms.
This captures variation over these training starts/board banks together and
fixed-board game seeds. Twelve pairs support training-level uncertainty.

Secondary Workshop contrast uses a separate 20,000 draws with PCG64(162810202).
Resample 12 pairs and 16 layouts independently. For each sampled layout
occurrence draw eight paired within-layout seed indices, shared by every
sampled pair. Keep both seats and arms. Report the distinct interval and
per-map score differences separately. Do not use this secondary contrast
to change the fixed-board recommendation.

Use unrounded primary bounds, with a margin of three score points per 100
games. If the lower bound exceeds +3, recommend four boards for the demo
recipe. If the upper bound lies below -3, recommend one at this budget for
its score advantage. If the entire interval lies strictly inside (-3,+3),
recommend one as the simpler tested option with practical equivalence.
Otherwise retain the current recipe and call the choice unsettled. Neither
score nor outcome counts measure spectator enjoyment. No general best arena
count follows. Unconditionally retain the first pair, first demo seed, learner
west in both arms as the viewer example; verify both exported replays, model
identities and outcomes against the held-out ledger.
