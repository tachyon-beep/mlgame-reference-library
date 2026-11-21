Veteran Aim counterfactual, v5 preregistration
============================================

Freeze before running evaluation. Use released v5 Veteran against released v5
Reference. No training, alternative checkpoints, rule changes or scoring changes.
Run both seats and both sampler arms on each map/seed. Fixed demo uses 256
match seeds 311000000..311000255. Workshop uses 24 previously unused generated
layouts workshop-v1-314100..314123, each with 32 independent match seeds
312000000 + 1000 * zero-based layout index + j, j=0..31. This gives 512 paired
seat-games on demo and 1536 on workshop, 4096 total played games, no early stop.

On Veteran decisions only, retain the game's original ordered legal list. Remove
the probability of each Aim for which that same fighter would have no legal Shoot
immediately after aiming. On v5 this means Aim is the last action, or the fresh
actor has no Shoot of its own in the current legal list. A first Aim uses one AP
without moving anyone, changing readiness/ammo, or rolling dice. Renormalize
the original weights over surviving actions. Thus useful first-action Aims
remain available even if Veteran would have decided against following them.
The intervention reduces policy support. Aim can have value as a delay or
a way to spend AP despite offering no aimed shot.

Both arms use released game seeding, separate per-seat policy RNGs, and the
same initial seed across arms. A decision consumes zero policy draws for a
singleton original list and one uniform otherwise, including when just one
alternative survives. In the intervention arm use that uniform for both the
original softmax shadow sample and the filtered inverse CDF in original order.
After actions diverge game state and dice opportunities can diverge. Keep all
Reference choices, game legal actions, and round-limit draw scoring unchanged.

Record original Veteran decision counts (including recovery), eligible states
with dropped positive mass, sums of removed mass, how often the shadow chose a
removed Aim, actual replacement kinds and actor changes, and changes from one
permitted action to another under the shared uniform. Count conditioned
games with at least one direct replacement plus ordinary baseline Aim choices.
Report W/D/L and absolute paired score and draw-rate differences by family
and seat. Score is 1 for a Veteran win, 0.5 for a draw, 0 for a loss.

Gate further testing of this mechanism only if the lower endpoint of a two-sided
95% paired interval for mean workshop score gain exceeds +0.05 (five percentage
points) and the demo lower endpoint exceeds -0.02. Report draw-rate changes
descriptively. Calculate 5000 percentile bootstrap replicates, seed 51487 for
demo and 51488 for workshop, retaining both arms and both seats in each fixture.
Resample independent match seeds on demo. On workshop, resample layouts and
resample independent seeds within each sampled layout. Keep the family means
separate. The endpoint controls this research decision and does not authorize
production changes. Tests may use non-evaluation fixtures to check RNG and
action equivalence.
