Same draw, different opening
============================

At decision one of **seed 1024**, B1 walks to East quay under the half-scaled linear Veteran
and holds under the half-scaled Gym actor. Reference starts west on the fixed demo board.
The two policies receive the same position and legal choices. They normally draw from
different random generators, so we also tested each opening with each draw held fixed.

====  =======================  ==================  ==================
Seed  Draw used by both        Linear action       Gym action
====  =======================  ==================  ==================
11    Python 0.203670          East quay           East quay
11    NumPy 0.372333           East stairwell      East stairwell
1024  Python 0.102049          East quay           Hold
1024  NumPy 0.120601           East quay           Hold
====  =======================  ==================  ==================

At seed 11, changing the draw changes the sampled route under either policy. At seed 1024,
changing the policy changes B1's action under either draw. B1 Hold is first in the legal menu.
The linear model assigns it 10.10% and the Gym actor assigns it 13.33%. Both draws at seed
1024 fall between those thresholds. B1's walk to East quay is the next menu entry.

Seed 1024 was the first opening that met the `fixed search rule <protocol.txt>`_. Among the
earlier seeds, Reference acted first in 501. Swapping draws changed at least one policy's
choice in 462, both policies chose the same action in 59, and two fell outside the specified
route comparison. This selected opening illustrates action sampling. It does not measure
match strength or the frequency of this opening.

Reproduce from the project root with Python and NumPy. The audit starts a temporary spectator
server on loopback. The recorded run used Python 3.14.4 and NumPy 2.5.5::

    output=$(mktemp -d)
    python3 -m experiments.policy_scale_v5.mixed_opening.audit --output "$output"
    diff -qr experiments/policy_scale_v5/mixed_opening/results "$output"

The `seed ledger <results/seeds.csv>`_ records every opening examined. The
`examples <results/examples.json>`_ include checkpoint fingerprints, both draws, all action
probabilities and relative presenter links for the named lineup. Four live matches and their
exported first-decision replays reproduced the native actions and probabilities. In each pair,
all seven legal actions, their 32 input features and the initial priority rolls matched.
The actions themselves required no dice rolls.
