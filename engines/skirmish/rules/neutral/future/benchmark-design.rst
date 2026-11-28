Mechanics as reusable units
===========================

The corpus is for researchers who want to select, implement and compare individual game mechanics. A consumer should be able to implement one entry in an existing simulator without adopting the local battle game or its Python interface.

For example, two games can both schedule alternating activations. One can let a side select any eligible unit. Another can impose a fixed unit order. They share a scheduling mechanic, but the first exposes a decision to the policy that the second resolves automatically. That difference matters when comparing algorithms.

Three layers
------------

* A **term** gives a type or state a stable meaning. A **relationship** identifies its endpoints and direction. For example, a unit belongs to a side, and the side controlling a unit makes its choices. Ownership and control can be separate relationships.
* A **mechanic** describes one state transition or one decision. Give it a stable identity and revision, required state, participants, trigger, preconditions, eligible choices, chance inputs, effects, and exceptions where applicable. State who observes a result when the source establishes that. Link to prerequisite mechanics and the source page. Keep alternative resolutions distinguishable.
* A **benchmark profile** selects mechanic revisions and binds their parameters, order, observation and action encodings, chance protocol, initial-state distribution, termination, scoring and evaluation split. An environment or gym implements a profile. A standalone mechanic can have several consumers.

An implementation can test a mechanic by supplying a small state, an action when required, and an explicit sequence of chance outcomes. It then checks the next state, the next decision owner and how many outcomes were consumed. Explicit outcomes let independently written implementations agree even when their random number generators differ.

Example of an independently testable mechanic
---------------------------------------------

In the two-side form of round precedence, each side supplies one six-sided die. A higher result grants first choice in the round. If the results tie and there is a previous holder, the other side gains precedence. An opening tie consumes another pair of results. The source gives a separate tie procedure for games with more participants (source p. 19).

================  ===========================  ==================  ===========
Previous holder   Chance outcomes (A, B)        New holder          Pairs used
================  ===========================  ==================  ===========
Unset             (2, 5)                       B                   1
Unset             (4, 4), (6, 6), (5, 2)       A                   3
A                 (3, 3)                       B                   1
B                 (1, 1)                       A                   1
================  ===========================  ==================  ===========

None of these fixtures needs terrain, combat, model weights or a reward function. A profile using the mechanic must still specify what its first choice allows. A result from that profile should identify the profile revision, algorithm, observation access, training budget, opponent policy or distribution, evaluation fixtures and reported metric.

Evidence and versioning
-----------------------

Keep page attribution and editorial decisions traceable outside the neutral vocabulary. Mark source-derived behavior, inferred ordering, demo adaptations and genuinely underspecified cases distinctly. Keep fixed-sample benchmark results tied to immutable profiles and evaluation populations. Passing the examples above establishes agreement on those cases. An algorithm comparison requires a separately identified evaluation protocol.

Deferred idea
-------------

A future companion panel could suggest alternatives for a mechanic and describe how to test their effects. Keep those design suggestions outside the source-derived rule entry.
