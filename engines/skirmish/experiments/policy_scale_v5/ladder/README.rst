How often does the opponent take a ladder?
=========================================

Count a game once if **either opponent fighter** travels up or down a ladder at any point.
This measures a route a spectator can see over a whole game. It cannot tell you what B1 will
choose in a particular opening.

On the fixed presentation board, an opponent used a ladder in **775 of 1,024 games (75.7%) at ×0**
and **512 of 1,024 games (50.0%) at ×1**. Both settings use the same Veteran model. At ×0 its
legal actions are equally likely. At ×1 it uses its trained action probabilities. Each game
uses the same fixed Reference, rules and action menu for both settings whenever they reach the
same state. Reference's movements are excluded.

The difference, ×1 minus ×0, was **−25.7 percentage points** (95% interval −29.6 to −21.8).
The bootstrap resampled all 512 seed blocks 20,000 times, keeping both seats and both settings
together. The uncertainty describes variation across starting seeds on this board. The study
does not estimate a difference across boards or explain a fighter's motive.

===================  ===========  ===========
Reference seat       ×0           ×1
===================  ===========  ===========
West                 380 / 512    283 / 512
East                 395 / 512    229 / 512
===================  ===========  ===========

Among the 1,024 paired seed/seat combinations, both settings used a ladder in 395, only ×0
did in 380, only ×1 did in 117, and neither did in 132. Thus the ordering reverses in some
individual games even with the same starting seed.

Watch two openings
------------------

Start the scales lineup with Reference west. On seeds 913760245 and 913760267,
B2 walks to East quay at decision one under either setting.

* On 913760245, ×0 climbs the ladder and ×1 walks to East barricade at decision two.
* On 913760267, ×0 takes aim and ×1 climbs the ladder at decision two.

In both openings B2 has the same five actions. The ladder has a 20.0% chance
at ×0 and a 9.0% chance at ×1. Those are the model’s sampling probabilities
for this decision. The whole-game percentages above count actual traversals.

These are the first registered seeds with Reference west where the specified
setting takes a ladder at decision two and the other setting never takes a
ladder that game. They illustrate both directions of the comparison. The
frequency estimate uses all 512 registered seeds.

Reproduction
------------

Run from the project root with Python 3.10 or later. The second command starts a temporary
spectator server on loopback. Both commands write only to the supplied output directory::

    output=$(mktemp -d)
    python3 -m experiments.policy_scale_v5.ladder.audit compute --output "$output"
    python3 -m experiments.policy_scale_v5.ladder.audit http --output "$output"
    diff -qr experiments/policy_scale_v5/ladder/results "$output"

The protocol in this folder was fixed before the results were calculated (commit 161627a).
The per-game ledger in results/games.csv includes counts, the first ladder decision and a digest
of every opponent move in order. Every outcome matched the original scaling study's ledger.
The seat counts, paired table, bootstrap interval and ledger digest are in results/summary.json.

The replay check used the first eight registered seeds, both seats and both scales.
It recovered all 542 opponent traversals from changing fighter positions and board edges,
matching the simulation across all 3,044 spectator decisions. Each move in
results/http-checked-paths.json records the decision, fighter ID, origin, destination and edge kind.
