Ammo v5 pack protocol
=====================

The rules-v5 pack uses all 32 observation features, the common legal-action generator and the same linear softmax sampler across difficulties. Terminal win/draw/loss provides +1/0/−1. Reloading, injury survival and action sequences have no bonus reward.

Training
--------

Train three independent replicas from all-zero weights for 64 updates of 120 full games (23,040 training games). Each replica rotates evenly over its own three fresh workshop layouts, seeds 170100–170108 split into consecutive triples. Use independent layout/opponent schedule RNG seeds 862101, 862103 and 862107, with match-seed bands beginning at 211, 212 and 213 million. Play a balanced mixture of the frozen v3 Reference and Veteran (pad the four new weight coordinates with zeros) and prior v5 self-play checkpoints. Rotate sides. Use the Monte Carlo terminal policy gradient with opponent-and-side baseline and the first 64 steps of the existing Adam schedule. The frozen older opponents are training partners. Every delivered weight is learned by a v5 replica.

Average weights across all three replicas at each candidate epoch. Fix Reference at update 8. At updates 1, 3, 5, 12, 20, 32, 48 and 64 compare each possible opponent to that Reference on six separate calibration layouts 180100–180105 and 24 fresh side-swapped seed pairs per layout, from 221 million. Pick the weakest and strongest by their scores against Reference, counting a draw as half. An intermediate tier may be included when both adjacent differences in opponent win rate and opponent score reach ten percentage points. Maximize the smallest of these four margins, breaking ties by earlier epoch. Freeze the resulting pack before any reserved or demo games.

Release evidence
----------------

Reserve 24 mirrored workshop layouts 190100–190123 and 32 fresh match seed pairs per layout, from 231 million. Swap both starting sides for each pair. Use the same fixtures for all frozen tiers. Resample layout groups then matched seed pairs within those groups. Keep both sides and opponents paired throughout.

The Veteran-minus-Rookie win-rate difference must reach 15 percentage points, with a paired 95% lower bound of at least eight points. The opponent score gain must reach ten points, with lower bound above zero. If calibration selects an intermediate tier, every adjacent gap must also reach five points on both metrics, with positive lower bounds. Publish every outcome under the frozen tier labels even if a check fails.

Count actual ammo checks, failures, available reload decisions, selected reloads, successes and same-fighter follow-up shots. As a behavioural check the Veteran must choose at least 50 discretionary reloads and fire at least 15 immediate shots after successful reloads on the reserved fixtures. A discretionary reload competes with a legal non-reload action. On states with reload options, also measure how much reload probability changes if just the four learned ammunition weights are set to zero. This same-state comparison is diagnostic. The original model drives every reported game.

Audit 128 additional fixed-demo games per tier using the normal deployment and consecutive seeds from 241 million. Record each tier's first illustrated reload and same-activation follow-through. Use these only after the model freeze.
