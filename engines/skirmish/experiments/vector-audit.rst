Gymnasium vector training on the v5 environment
==============================================

Gymnasium 1.4.0 and NumPy 2.5.5 produced matching scalar and vector
trajectories through the registered ``gymnasium_env:Underhive/StandOff-v0``
environment. Tests used SyncVectorEnv and AsyncVectorEnv with three separate
spawned worker processes, both shared-memory and pipe-based observations.
All three backends agreed for NextStep, SameStep and Disabled autoreset.
The audit checked 200 vector ticks per combination (5,400 lane ticks total).

Each run gave one west-seat lane four learner decisions against Regular,
plus two naturally ending lanes against Veteran (east seat) and Rookie
(west seat). Each used a pool of Foundry, workshop-v1-183 and
workshop-v2-512056. An explicit initial layout seed and a per-lane NumPy
integer seed array were followed by ordinary unseeded resets. All three
maps were visited. Learners sampled only the legal slots of each lane's
mask using independent deterministic RNGs. At every tick the audit compared
both tensors, every masked lane info field (including legal actions, events
and winner when present), rewards, terminations, truncations and reset
behaviour against individually stepped environments.

===============  =============  =======  ======  ===========  ======================
Autoreset mode   Learner steps  Cutoffs  Draws   Elimination  Reset-only lane ticks
===============  =============  =======  ======  ===========  ======================
NextStep                   553       40       5         2                      47
SameStep                   600       50       5         2                       0
Disabled                   600       50       5         2                       0
===============  =============  =======  ======  ===========  ======================

Counts are per backend. Every cutoff offered a nonempty final mask and
every natural ending had an empty final mask. Draws at the 18-round limit
are terminated episodes with zero terminal reward. Elimination returns
the winner's sign from the learner's seat. A cutoff is a truncated episode
with a valid next value. The learner should store the final transition
before replacing its observation with the next episode's initial state.

* NextStep returns the final observation directly. The following vector tick
  ignores that lane's action, returns zero reward and supplies reset info
  with zero learner decisions. Exclude this tick from the learner rollout.
* SameStep returns the reset observation immediately. At an ending lane
  use ``infos["final_obs"][i]`` when ``infos["_final_obs"][i]`` is true for the
  bootstrap target. The previous episode's info (including its
  ``reason``) is in the separately masked ``infos["final_info"]`` dictionary.
* Disabled returns the final observation directly. Reset ended lanes with
  ``vector.reset(options={"reset_mask": terminated | truncated})`` before
  the next step. Call this only when some lane ended. The audit checked
  that ongoing lanes retained their observations and received no reset info.

Two practical edge cases
------------------------

The adapter accepts NumPy integer match and layout seeds and NumPy integer
action slots. Before the change, per-lane NumPy reset seeds failed upstream
validation and NumPy layout seeds failed native validation. Matching signed
and unsigned NumPy values now reproduce Python integer seeds exactly.
Boolean and floating-point values are still rejected. At the vector container
itself supply a Python integer scalar (use ``int(seed)``) or an array/list
of per-lane integers. Gymnasium checks a vector scalar before the adapter
can normalize it.

In Gymnasium 1.4.0, an explicit vector reset immediately after an episode
ends can cause a second reset on the following NextStep tick when using
AsyncVectorEnv with ``shared_memory=False``. A one-decision cutoff reproduced
this in the registered environment, and Gymnasium's own one-step CartPole
time limit exhibited the same ignored action. Default shared memory, letting
NextStep perform its own reset, or using Disabled with explicit masked resets
all work in the tested package. This version-specific worker behavior is
outside the game adapter.

Reproduce in an environment with Gymnasium 1.4.0 and NumPy
-----------------------------------------------------------

::

   python -E -s -m unittest test_gymnasium_env
   OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -E -s -m experiments.vector_audit

The complete counts, layout coverage and per-mode trajectory hashes are in
``vector-audit-v5.json``. The audit verifies stable episode data independently
for each backend; random process IDs are excluded from its hashes.
