"""Measure the released Veteran's natural choices from the same opening input."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from demo import Match, export_observation, lineup_for


FIRST_SEED = 834120000
SEEDS = 4096
OPENING = {"fighter": 2, "kind": "move", "target": "dock"}


def after_opening(seed, models):
    match = Match("scale_100", seed, models, rules_version=5, reference_side=0)
    match.advance(None)
    return match if match.history[0]["action"] == OPENING else None


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    models, _ = lineup_for(5, "scales")
    baseline = after_opening(11, models)
    obs = export_observation(baseline.game, 2)
    expected = baseline.advance(1)["choices"]
    counts = Counter()
    first_examples = {}
    with (output / "openings.csv").open("w", newline="") as stream:
        ledger = csv.writer(stream, lineterminator="\n")
        ledger.writerow(["match_seed", "decision_two_legal_slot"])
        for seed in range(FIRST_SEED, FIRST_SEED + SEEDS):
            match = after_opening(seed, models)
            if match is None:
                continue
            if export_observation(match.game, 2) != obs:
                raise ValueError(f"Qualifying seed {seed} has a different observation")
            frame = match.advance(1)
            if frame["choices"] != expected:
                raise ValueError(f"Qualifying seed {seed} has a different distribution")
            slot = obs["actions"].index(match.history[1]["action"])
            ledger.writerow([seed, slot])
            counts[slot] += 1
            first_examples.setdefault(slot, seed)
    summary = {
        "screened": SEEDS, "included": sum(counts.values()), "reference_side": 0,
        "policy": "scale_100", "arena": "demo", "rules": 5,
        "observation_sha256": hashlib.sha256(json.dumps(obs, sort_keys=True).encode()).hexdigest(),
        "actions": [{**choice, "count": counts[i], "first_example": first_examples.get(i)}
                    for i, choice in enumerate(expected)],
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
