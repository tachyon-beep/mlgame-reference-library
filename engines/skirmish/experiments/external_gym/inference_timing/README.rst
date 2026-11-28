One decision with the released 32×16 Gym player
=============================================

With a Gymnasium observation already in memory, the released 516101:trained actor scored its legal actions and sampled one in **15.8 microseconds of CPU time at the median and 19.0 microseconds at p95** on this Ryzen 9 7900X3D. Starting with the spectator's game state took **40.6 microseconds at the median** to build the inputs and return the action and its labelled alternatives. A complete interaction in the public Gym environment took **95.1 microseconds at the median**, including applying the action, letting the opponent respond and returning the next observation.

.. list-table:: Measured time per player decision in microseconds
   :header-rows: 1

   * - Operation
     - CPU p50 (run range)
     - CPU p95 (run range)
     - Wall p50 (run range)
     - Wall p95 (run range)
   * - Draw on existing Gym tensors
     - 15.8 (15.6–16.0)
     - 19.0 (17.8–22.4)
     - 16.6 (16.4–16.8)
     - 20.1 (18.6–23.4)
   * - Spectator decision from live game state
     - 40.6 (40.1–41.8)
     - 63.0 (60.9–73.3)
     - 41.6 (41.0–42.8)
     - 64.0 (61.9–74.3)
   * - Draw and public Gymnasium step
     - 95.1 (92.8–97.1)
     - 160.8 (158.0–166.2)
     - 96.1 (93.8–98.3)
     - 161.8 (159.1–167.3)

Each cell reports the median of seven within-pass quantiles. Parentheses give their observed minimum and maximum. A pass contains one timed call for each of the 231 player decisions. Each row timed its own complete operation. The clock read and call overhead was left in the measurements. An empty Python call in the same harness measured CPU p50/p95 0.56/0.59 microseconds and wall p50/p95 1.14/1.20 microseconds.

What ran during each call
-------------------------

* **Already have an observation.** The public MaskedActor.draw method takes the 48×32 float32 Gymnasium tensor and its int8 legal-slot mask. Input validation, conversion to float64, legal-row selection, the 16-unit tanh layer and masked softmax all run inside the timed call. A nonforced decision also samples from the actor's advancing seed-matched generator. Creating the input arrays happened beforehand.
* **Have a spectator game state.** NetworkPolicy.decision enumerates legal actions, builds features and the mask, scores the network, samples and returns each legal action with its probability. The benchmark advances the game with the recorded action outside this timer. HTTP, replay serialization, history storage, rendering and animation are outside this path.
* **Integrating a Gym agent loop.** Each timer wraps the actor draw and the ordinary registered env.step together. It includes action application, any intervening opponent turns, conversions for the next observation, Gymnasium wrappers and terminal handling. Reset, opponent moves during reset and initial observation building are outside this timer. The number of intervening opponent turns varies by decision.

Inputs and verification
-----------------------

The sustained exhibition's first five completed matches formed the first full Veteran scale cycle. The fixtures were selected chronologically before timing. The player started west in all five games on the fixed demo board under v5 rules. No seed was chosen for its speed. Each replay was recreated using the released scale lineup and recorded seed, then matched by SHA-256 over canonical JSON against the retained game. In an untimed pass, the actor on Gymnasium inputs reproduced every player's action and its complete legal probability vector. Illegal slots had zero probability. The Gym environment reproduced every recorded event and outcome. All timed selections were checked against the same choices.

=============  ===============  ==============  ================  ============
Veteran scale  Seed             Game decisions  Player decisions  Forced calls 
=============  ===============  ==============  ================  ============
×0             216249992380840  115             66                2
×0.25          28088854854744   110             60                0
×0.5           68985817261236    68             31                2
×0.75          64269450532251    84             41                2
×1             202494607406293   86             33                2
=============  ===============  ==============  ================  ============

A forced decision has exactly one legal action of any kind. Of 231 player decisions, 8 were forced and 223 had alternatives. The legal-count histogram (choices → decisions) was 1 → 8, 2 → 11, 3 → 24, 4 → 52, 5 → 55, 6 → 23, 7 → 13, 8 → 10, 9 → 14, 10 → 12, 11 → 5 and 13 → 4. The ready-tensor CPU p50 was 13.0 microseconds on forced decisions and 15.9 on unforced ones. The eight forced examples give limited information about that subgroup's tail.

Runtime and reproduction
------------------------

The shared host ran Linux x86-64 on an AMD Ryzen 9 7900X3D with 12 physical cores and 24 logical CPUs available to the benchmark. The runtime was CPython 3.14.4, NumPy 2.5.5, SciPy OpenBLAS 0.3.34.237.2 and Gymnasium 1.4.0. The runner uses one Python worker and requests one numerical-library thread before importing NumPy. The process reported one OS thread. The CPU clock measures active thread time. The monotonic wall clock also includes scheduling delays. The five warm fixtures and their legal menus describe this CPU, model, board and side. GPU inference, training speed and end-user display latency were outside the measurement.

One complete warm-up pass per path preceded seven measured passes. The runner rotates the starting path by one each pass and keeps the chronological fixture order within a pass. Process startup, imports, ZIP extraction, loading and hashing weights, reconstructing recordings, and the input audit finish before timing. Full per-pass CPU and elapsed quantiles, forced/unforced splits, fixture replay hashes and host details are in results.json. The earlier experiments/performance.rst measured linear policies and whole-game throughput.

From the repository root, use Python with Gymnasium and NumPy installed. The first command recovers the exact Gym ZIP used for measurement (SHA-256 ddf9784d56002162f2e85a00382bee66b4d35ee62d293455abe2aee54f448c6d). Use a new output filename for the measurement.

::

    git show 9c9bff4:dist/stand-off-demo-gym.zip > timing-release.zip
    python3 experiments/external_gym/inference_timing/run.py timing-release.zip --output timing-repeat.json
