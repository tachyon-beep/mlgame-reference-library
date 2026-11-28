Reproduce the one-versus-four Gym experiment
=============================================

Use Python with NumPy 2.5.5 and Gymnasium 1.4.0. From the repository root,
export the registered simulator and trainer and choose a fresh results path::

    SOURCE=$(mktemp -d)
    OUTPUT=$(mktemp -d)
    STUDY=experiments/external_gym/training_layouts
    git archive 17b51ca243acdb47d50642ae9d2968980c801cbb | tar -x -C "$SOURCE"
    python3 "$STUDY/fit.py" --source "$SOURCE" --workers 2 --output "$OUTPUT"
    python3 "$STUDY/evaluate.py" --source "$SOURCE" --workers 2 --output "$OUTPUT"
    python3 "$STUDY/audit.py" "$OUTPUT"
    diff -rq "$STUDY/results" "$OUTPUT"

Fit writes the geometric preflight before the first rollout. It writes both
checkpoint packs, all 24 training records and their digests to disk before
evaluation can start. Evaluation checks file digests, per-opponent and per-seat
exposures, both full sets of trained parameters, and the geometry fingerprints.
All game seeds, worker limits, interpretation criteria and bootstrap procedures
are in the registered protocol. Actual training and test policies see only
Gymnasium's masked float32 action features. The CLI replay check uses the
normal spectator to run the first demo fixture in each arm.

To watch that pair, set SOURCE and STUDY as above and use absolute model paths
when running the released simulator from a different directory. The commands
below use the current checkout and its normal v5 viewer from the repository
root::

    python3 demo.py --lineup scales --reference-checkpoint "$STUDY/results/one.json" --reference-key 162810001:trained --play scale_75 --seed 3628400000 --reference-side 0 --output one-replay.json
    python3 demo.py --lineup scales --reference-checkpoint "$STUDY/results/four.json" --reference-key 162810001:trained --play scale_75 --seed 3628400000 --reference-side 0 --output four-replay.json
    python3 demo.py --verify one-replay.json
    python3 demo.py --verify four-replay.json

Start the demo server and open either replay to inspect it. The portable
files embed the trained actor and Veteran parameters.

A second evaluation from copies of the frozen checkpoint packs and training
manifest reproduced the complete fixture ledger, summary and two replay
checks byte for byte. The independent audit recounted every W/D/L result
and both seat splits, and reconstructed both 20,000-draw intervals using
integer half-points and seed multiplicities.
