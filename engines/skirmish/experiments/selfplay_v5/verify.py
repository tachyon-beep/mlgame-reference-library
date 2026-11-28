"""Independently check all score cells and replay boundary cases through the live spectator."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

from demo import Match
from external_lineup import load_lineup as external
from policy_packs import load_policies

HERE = Path(__file__).resolve().parent


def validate_counts(letters, counts):
    freq = Counter(letters)
    if (
        (counts["wins"], counts["draws"], counts["losses"], counts["games"])
        != (freq["W"], freq["D"], freq["L"], len(letters))
        or not math.isclose(counts["win_rate"], freq["W"] / len(letters))
        or not math.isclose(counts["score"], (freq["W"] + 0.5 * freq["D"]) / len(letters))
    ):
        raise ValueError("Summary does not agree with the outcome ledger")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "results")
    args = p.parse_args()

    def read(name):
        return json.loads((args.output / f"{name}.json").read_text())

    training = read("training")["replicas"]
    held = read("heldout")["games"]
    validation = read("validation")["games"]
    report = read("summary")
    anchors = load_policies(rules_version=5)
    anchors["external-516101"] = external()[0]["trained"]
    anchors = {k: anchors[k] for k in ("reference", "veteran", "external-516101")}
    cells = games = events = 0
    for run, arms in training.items():
        for epoch, curve in report["validation_curve"].items():
            for arm in ("selfplay", "fixed"):
                label = f"{arm}_{epoch}" if epoch != "0" else "initial"
                letters = "".join(layout[run][label]["reference"] for layout in validation.values())
                validate_counts(letters, curve[arm]["per_replica"][run])
                cells += 1
        for anchor, foe in anchors.items():
            for stage in ("initial", "selfplay", "fixed"):
                condition = report["heldout"][anchor]["conditions"][stage]
                letters = "".join(layout[run][stage][anchor] for layout in held.values())
                validate_counts(letters, condition["per_replica"][run])
                cells += 1
                weights = arms["fixed" if stage == "fixed" else "selfplay"]["weights"][
                    "0" if stage == "initial" else "64"
                ]
                for layout_number, offset in ((1100100, 0), (1100123, 15)):
                    arena = f"workshop-v2-{layout_number}"
                    seed = 561_000_000 + 10000 * (layout_number - 1100100) + offset
                    for side in (0, 1):
                        # The bespoke learner takes the spectator's Reference seat.
                        match = Match(
                            "opponent",
                            seed,
                            {"reference": weights, "opponent": foe},
                            arena=arena,
                            reference_side=side,
                            rules_version=5,
                        )
                        while not match.game.done:
                            match.advance(None)
                        outcome = (
                            "D" if match.game.winner is None else "W" if match.game.winner == side else "L"
                        )
                        if outcome != held[arena][run][stage][anchor][2 * offset + side]:
                            raise ValueError(
                                f"Spectator reconciliation failed: {run} {anchor} {stage} {seed} {side}"
                            )
                        games += 1
                        events += len(match.history)
            for name, baseline in (("selfplay_minus_initial", "initial"), ("selfplay_minus_fixed", "fixed")):
                result = report["heldout"][anchor]
                for metric in ("score", "win_rate"):
                    a, b = (
                        result["conditions"][k]["per_replica"][run][metric] for k in ("selfplay", baseline)
                    )
                    if not math.isclose(
                        a - b, result["contrasts"][name][metric]["per_replica"][run], abs_tol=1e-12
                    ):
                        raise ValueError("Incorrect paired-replica contrast")
    print(
        f"Verified {cells} validation/final policy score cells, all per-replica contrasts and {games} spectator matches ({events} decisions)."
    )


if __name__ == "__main__":
    main()
