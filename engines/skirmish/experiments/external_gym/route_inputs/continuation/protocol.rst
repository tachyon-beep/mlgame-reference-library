Two equal-input walking choices in one exhibition position
=========================================================

Compare the Gym player's terminal score after forcing A1 to walk from West
gate to West stairwell versus West quay at decision 22 of natural exhibition
game 1. These two immediate actions had identical complete candidate rows.
The player is replica 516101:trained west; its opponent is the published
linear Veteran ×0 east. Neither policy changes after the forced action.
This conditional comparison concerns one position and these two policies.

State and native checks
-----------------------

Use the published Gym archive at b8857cd39359c2d75faaf265d88739a8bb854484,
SHA-256 e89f30b3dfff525926033c3ed49ded7c3a1550f20f4f45d50289c197cf4a24a1.
Use the actual scales lineup with the above Gym checkpoint as Reference,
rules v5, arena demo, match seed 216249992380840. The retained native game
export SHA-256 is ea06078f043b49186279bb4723fb2277952f89a3670e48e5994f5e1a4e592c76.
Recreate the first 21 decisions normally, preserving hidden engine state
and native samplers. Require round 4, west to act; pre-action snapshot and
ordered legal menu sorted-compact-JSON digests are, respectively,
4967d294a3b2f4dcc63ef899d40c2c159d57e64536cade26b1ac4fc60c054367 and
9d9bb79e5580dc812b5f4d8979c4f4187a712a271169c2563440f2050a3060c9.
The two actions are fighter 0, kind move: slot 2 target ramp (stairwell)
and slot 1 target quay. Both are walks. Require byte-identical little-endian
32-float32 inputs; both recorded probabilities are 0.10350961862951304.

Consume the native decision-22 sampling draw (West stairwell). Copy the full
pre-move engine, sharing only immutable geometry, and preserve native RNG
states after that choice for an excluded smoke control: impose West stairwell
and compare every event, action, post-state, sampler and dice state through
termination to the ordinary unmodified Match. Verify its complete replay
against the recorded digest. No native-check result enters the estimates.

New paired futures
------------------

Use every continuation ID 3639100000..3639104095 inclusive. For each block
and each label dice, west, east, take the first 16 SHA-256 bytes of the ASCII
string "west-walk-v1/ID/LABEL" (decimal ID, lower-case label) as an unsigned
big-endian integer. Immediately before the forced move and after consuming
the genuine native choice draw, install independent fresh streams for each
arm: engine random.Random(dice key), native sampler(model, side key, side)
for each side. The Gym player uses its normal PCG64; the linear opponent
uses Python Random. Both arms share initial stream keys within a block.
Thereafter consume dice and team draws only as requested. No reseeding or
post-divergence alignment. These streams describe alternatives conditional
on the real prefix, not 4,096 new opening match seeds.

Record Gym-player W/D/L, reason, round and total decisions for each arm and
pair. Score wins 1, draws 0.5, losses 0. Primary contrast is mean score after
stairwell minus mean score after quay, in percentage points. Report both
W/D/L marginals and the paired 3-by-3 table. Use 20,000 resamples with
replacement of 4,096 whole pairs, NumPy PCG64(3639108192), two-sided linear
2.5/97.5 percentiles. No threshold for practical importance. The interval
quantifies Monte Carlo uncertainty for the two interventions at this one
state. No conclusions about generally better routes or what the player
intended. Do not fit a model or select on outcomes.

Log whether a next Gym-team decision actually exists in each continuation,
its sequence and eligible fighter IDs, and whether the forced fighter can
immediately choose the relevant connected elevation move at that first
subsequent Gym team menu (stairwell→West platform by stairs, or quay→West
gantry by ladder). Describe these procedural facts separately from score.
On the first two continuation IDs, independently exercise both arms through
the normal Match controller with a one-decision override. Compare all actions,
events, post-states and three RNG states to the continuation runner. Retain
a compact paired ledger and reproducible checks. At most two single-threaded
workers, 8,192 paths; do not analyze incomplete samples.
