"""Independently check every table cell and replay 216 boundary fixtures through the spectator."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from demo import Match
from external_lineup import CHECKPOINT_SHA256, TYPE, from_descriptor
from policy_packs import load_policies

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    ledger = read(args.output / "games.json")["outcomes"]
    summary = read(args.output / "summary.json")
    tiers = load_policies(HERE.parent / "middle_v5/results/policies.json", rules_version=5)
    actors = read(HERE.parent / "external_gym/results/actors.json")["actors"]
    played = events = cells = 0
    for stage in ("trained", "initial"):
        for training_seed in (516101, 516103, 516107):
            anchor = f"{stage}-{training_seed}"
            raw = actors[str(training_seed)][stage]
            encoded = json.dumps(raw, separators=(",", ":"), allow_nan=False).encode()
            network = from_descriptor(
                {
                    "type": TYPE,
                    "rules_version": 5,
                    "replica_seed": training_seed,
                    "stage": stage,
                    "checkpoint_sha256": CHECKPOINT_SHA256,
                    "parameters_sha256": hashlib.sha256(encoded).hexdigest(),
                    "parameters": raw,
                }
            )
            for family, cases in ledger.items():
                stats = summary[family]["anchors"][anchor]
                n = 640 if family == "workshop" else 384
                for tier in ("rookie", "regular", "veteran"):
                    counts = Counter("".join(by_anchor[anchor][tier] for by_anchor in cases.values()))
                    row = stats["tiers"][tier]
                    if (row["wins"], row["draws"], row["losses"], row["games"]) != (
                        counts["W"],
                        counts["D"],
                        counts["L"],
                        n,
                    ):
                        raise ValueError("Absolute outcome summary disagrees with seed ledger")
                    if (
                        row["win_rate"] != counts["W"] / n
                        or row["half_draw_score"] != (counts["W"] + 0.5 * counts["D"]) / n
                    ):
                        raise ValueError("Mean score or win rate disagrees with seed ledger")
                    cells += 1
                for key, (low, high) in zip(
                    ("regular_minus_rookie", "veteran_minus_regular"),
                    (("rookie", "regular"), ("regular", "veteran")),
                ):
                    for measure in ("win_rate", "half_draw_score"):
                        gap = stats["adjacent_gaps"][key][measure]
                        delta = stats["tiers"][high][measure] - stats["tiers"][low][measure]
                        if (
                            abs(gap["estimate"] - delta) > 1e-12
                            or not gap["interval95"][0] <= delta + 1e-12 <= gap["interval95"][1] + 1e-12
                        ):
                            raise ValueError("Paired contrast disagrees with score difference")
            for layout, map_idx in (("workshop-v1-980100", 0), ("workshop-v1-980119", 19), ("demo", 0)):
                fixed = layout == "demo"
                family = "demo" if fixed else "workshop"
                start = 431_000_000 if fixed else 421_000_000 + 10000 * map_idx
                for offset in (0, 191 if fixed else 15):
                    for side in (0, 1):
                        for tier in ("rookie", "regular", "veteran"):
                            match = Match(
                                tier,
                                start + offset,
                                {**tiers, "reference": network},
                                arena=layout,
                                reference_side=side,
                                rules_version=5,
                            )
                            while not match.game.done:
                                match.advance(None)
                            mark = (
                                "D"
                                if match.game.winner is None
                                else "L"
                                if match.game.winner == side
                                else "W"
                            )
                            if mark != ledger[family][layout][anchor][tier][2 * offset + side]:
                                raise ValueError(
                                    f"Spectator mismatch {layout} {offset} {anchor} {tier} {side}"
                                )
                            played += 1
                            events += len(match.history)
    print(
        f"Verified {cells} W/D/L cells plus adjacent contrasts and {played} spectator fixtures ({events} decisions)."
    )


if __name__ == "__main__":
    main()
