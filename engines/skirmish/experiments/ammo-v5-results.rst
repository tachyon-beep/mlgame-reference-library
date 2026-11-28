Rules v5 policy pack
====================

The frozen pack passes its registered difficulty and reload checks. Rookie won 108 of 1,536 games on fresh workshop layouts (7.0%), and Veteran won 639 (41.6%). Veteran's advantage was 34.6 percentage points in win rate (paired 95% interval 30.7–38.5), and 29.7 points in score with draws worth half (26.6–32.7). Rookie drew 956 games and lost 472; Veteran drew 806 and lost 91. Both faced the same Reference, seeds and starting sides.

When offered a reload, Veteran chose it 3,495 times across 5,682 decisions. Each of those decisions also offered a different legal action. Of the 1,782 successful reloads, 343 left the same fighter an immediate shot; it fired on 332 of those opportunities. On the exact same states, masking the four ammunition weights lowered mean reload probability from 60.3% to 34.1%. This isolates the contribution to action probability and does not measure the masked model's win rate.

Rookie, Reference and Veteran are the three-replica average weights at updates 1, 8 and 64. An intermediate tier did not meet calibration requirements. On the fixed board Rookie won 7, drew 83 and lost 38; Veteran won 52, drew 64 and lost 12. Seed 241000002 shows Veteran fighter B1 successfully reloading at decision 37 and shooting at 38.

The complete frozen design is in experiments/ammo-v5-protocol.rst. To rebuild into an isolated directory run:

::

   python3 -m experiments.ammo_v5 run --workers 3 --output /tmp/underhive-ammo

A three-worker clean rebuild reproduced all four JSON files byte for byte. An independent audit using the spectator backend reproduced the winner or draw of each of the 3,072 reserved games and 256 fixed-board games. It confirmed reload attempts, successes, failures and immediate follow-up shots for both opponents. The named 107-decision replay verified end to end. V3 and v4 release artifacts retain their original hashes.
