Does increasing the Veteran multiplier raise wins against the exhibition player?
===============================================================================

The 34-game live exhibition paired the original external Gym policy with
different multipliers of the linear Veteran. Prior studies scaled Veteran
against the linear Reference, scaled the Gym policy itself against Reference,
or played the Gym policy against separately trained tiers. Here the Gym
player is fixed and only Veteran's five published multipliers vary.

Freeze the v5 presentation board and native spectator lineup "scales". Attach
the original external actor as the player (Reference role), key 516101:trained.
Use the following released source-pack and installed model SHA-256 digests::

    actors.json       80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef
    516101:trained    4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3
    policies.json     77755cc94feea36dcdcdcb4f6fe326f87ca18cf93d4f49445aee9a255b9f9c9e
    scale_0           3cde888313ada27104fd8f84df2c43b5e20476dc4ca9e1402d93a4f75b13e6e4
    scale_25          b2e8b8cce29fefd6d56a8152fa8a5b0b56b805c04ece2add98f2d71936575e7c
    scale_50          6bffd01482230abb0a96407e062045e37e3ac464349f93a40b88d45f1087deb9
    scale_75          dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28
    scale_100         ee3d66efef3321cc4e7f5fc70c846d1222433612766a076e0c16ae86e8964683

Use every integer match seed from 3417164000 through 3417165023 inclusive.
For each of the 1,024 seeds play all five opponents with the player west and
east, preserving native game dice, player PCG64 and opponent Python random
samplers. This gives 2,048 games per setting, 10,240 total. Different decisions
can consume differing subsequent draws. No training, selection, exclusions,
stopping early or inclusion of earlier exhibition games. Limit execution to
two CPU workers and one BLAS thread per worker.

The primary measure is Veteran's outright win frequency, equally weighting
seeds and deployments. Calculate five higher-minus-lower contrasts in
percentage points, in this order: ×0.25 minus ×0, ×0.50 minus ×0.25, ×0.75
minus ×0.50, ×1 minus ×0.75, and ×1 minus ×0. For each of 20,000 paired
bootstrap resamples use NumPy Generator(PCG64(3417166000)) to draw 1,024
seed indices uniformly with replacement, with one common draw across all five
contrasts, both seats and all settings. Form simultaneous nominal 95% two-sided
Bonferroni intervals with linearly interpolated 0.005 and 0.995 quantiles.
Call all five settings increasing in outright opponent wins only when all
four adjacent lower limits are strictly positive. State exactly which
intervals include zero or fall below zero and report the endpoint even if
the adjacent test fails. No criterion for a practically important difference.
Report draws, player wins, and both deployment splits descriptively.

Keep a complete per-game ledger with outcome and decision count. Independently
verify the first seed for both player deployments and every scale through
spectator Match and replay verification; check the installed models. The
first seed, player west, ×0 and ×1 will be the viewer example regardless of
the outcome. The population of interest is the fixed board and these frozen
policies under the game and sampler seed schedule. This tests neither human
difficulty nor generalization to other players or maps.
