CPU cost of training and running the v5 demo
===========================================

On one 12-core desktop CPU, two workers rebuilt the original learned Rookie,
Reference and Veteran in **27.6 seconds**, including difficulty calibration.
Another **4.1 seconds** evaluated the frozen weights. Those 31.7 seconds used
62.2 CPU-seconds across the processes. All four output files, including the
learned weights and release evaluation, matched the shipped bytes. The input
opponents included two existing frozen v3 policies; reproducing their earlier
development and engineering the simulator are outside these timings.

How many games fit in a second?
-------------------------------

Each row plays the same 256 complete battles. Reference took 12,162 learner
steps across 24,344 total decisions. On Gym interfaces an opponent can act
during reset or between learner steps. The simulator and spectator rows count
every decision, including recovery. Rates are medians of five runs and the
range gives the slowest and fastest observed games per second.

==========================  =======  =========  ============  ===============  ==============
Interface                   Workers  Games/sec  Range         Decisions/sec    Learner/sec
==========================  =======  =========  ============  ===============  ==============
Native headless                   1        626  609–629                59,521
Native headless                   2      1,201  1,155–1,211           114,175
Native headless                   3      1,721  1,682–1,756           163,624
Spectator decision history        1        433  408–440                41,200
GangEnv, standard library         1        514  510–517                48,896          24,428
Gymnasium, NumPy tensors          1        294  292–297                27,924          13,950
==========================  =======  =========  ============  ===============  ==============

The native loop samples and applies an action. The spectator also retains
legal choices, model probabilities, event and fighter snapshots for replay.
These are server-side times before HTTP, JSON export, rendering or animation.
The public learner paths include the 48-by-32 observation and its mask, a
learner decision using those rows, the opponent's intervening turns and
terminal handling. Gymnasium adds conversion to NumPy tensors and uses a
float64 matrix product for the linear learner. This compares usable paths
with their respective controllers; it does not isolate framework overhead.

All four paths produced the same ordered event streams on all 256 fixtures.
Reference recorded 46 wins, 141 draws and 69 losses. The schedule balances two
opponents (Rookie, Veteran), both seats and four boards (fixed demo, Foundry
and two generated layouts). A separate untimed pass hashes each event; timed
runs recheck each battle's outcome and both decision counts. Five repetitions
follow a 32-game warmup. Single-worker modes rotate order. Each parallel pool
is started separately, warmed before timing, and distributes batches of eight
games. Process startup, checkpoint loading and the hash audit are outside the
steady-state rollout figures. Full training-stage timings include startup.

Release reproduction
--------------------

The original fit played 23,040 learning games and 2,304 calibration games.
Its evaluation played 3,072 held-out games and 256 fixed-board games. Learning
used three independent replicas, each with 64 updates of 120 games, on two
CPU workers. The published weights average the replicas at selected updates.
The real rebuild exercised the existing training entry point and used terminal
outcomes as its reward. Throughput estimates above measure frozen policies;
they are separate from the measured fitting time.

The subsequent release promoted Regular by selecting an intermediate snapshot.
A fresh two-worker run took **34.6 seconds** to replay the original 23,040
training games and play 10,752 calibration games, then **11.2 seconds** for
9,216 held-out and 2,304 fixed-board games. All three follow-up files also
matched the shipped bytes. Adding both measured workflows gives **77.5
seconds wall time and 152.6 CPU-seconds** for the original pack and the current
three-tier evidence. The 23,040 reconstructed games repeat the original
training trajectories. Regular uses their update 11.

Both release workflows ran once, from separate empty output directories,
with the normal frozen input artifacts. The Regular workflow consumed the
shipped original v5 files whose bytes the first workflow had just reproduced.
Wall time includes process creation, file writes and statistical evaluation.
CPU-seconds include the child Python program and its workers. These figures
measure a four-fighter graph simulation and a 32-weight linear policy on
this machine. They provide a local compute budget; no GPU, game renderer
or commercial game engine participated.

Reproduce
---------

The host ran Linux x86-64, CPython 3.14.4 and a Ryzen 9 7900X3D (12 cores,
24 logical CPUs available to the process). No cgroup CPU quota applied.
The comparison used at most three rollout workers and two training workers.
CPU affinity was unrestricted within those 24 CPUs. The shared machine had
other workloads. The runs used Gymnasium 1.4.0 and NumPy 2.5.5 for the
optional tensor path, with one numerical-library thread requested.

From the project root, run the following commands sequentially. For the
first command use the environment containing Gymnasium and NumPy, or omit
``--gymnasium`` to measure the standard-library paths only.

::

   OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m experiments.performance --gymnasium --output rollouts.json
   python3 -m experiments.performance_training --workers 2 --output training-cost.json
   python3 -m experiments.performance_training --regular --workers 2 --output regular-cost.json

Full timing samples, the event-stream checksum, fixture totals, software
versions and worker limits are in ``performance-rollouts.json``. Separate
stage timings, game counts and all seven release hashes are in
``performance-training.json`` and ``performance-regular.json``.
