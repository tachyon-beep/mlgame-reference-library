"""Five v5 difficulty policies with matched results from the reserved midpoint study."""

import json
from pathlib import Path

import calibrated_lineup
from policy_packs import load_policies


STUDY = Path(__file__).resolve().parent / "experiments" / "midpoint_v5"
PROTOCOL_SHA256 = "bc59883352db233d40bea9cda79a8c4e6b5a115cae1c05b5374cdf870e882f60"
MIDPOINTS_SHA256 = "1fd85243390f93a3e3c9df2880076a2ff1a804d0f5c2b53e2b152a6b132ded1c"
EVALUATION_SHA256 = "985ca8bd85d32a5987d3aa9eb4dc8671a398b23f0b470540548329b1abf0870f"
PARENTS = {"lower_midpoint": ("rookie", "regular"), "upper_midpoint": ("regular", "veteran")}


def load_lineup():
    models, catalog = calibrated_lineup.load_lineup()
    calibrated_lineup._checked(STUDY / "protocol.rst", PROTOCOL_SHA256)
    path = STUDY / "results" / "midpoints.json"
    calibrated_lineup._checked(path, MIDPOINTS_SHA256)
    report = json.loads(calibrated_lineup._checked(STUDY / "results" / "summary.json", EVALUATION_SHA256))
    workshop = report["workshop"]
    if (report["protocol_sha256"] != PROTOCOL_SHA256 or report["midpoints_sha256"] != MIDPOINTS_SHA256
            or report["source_pack_sha256"] != calibrated_lineup.POLICIES_SHA256
            or report["perspective"] != "opponent" or workshop["order_supported"] is not True
            or report["demo"]["order_supported"] is not True):
        raise ValueError("The v5 midpoint models and reserved evaluation must match")
    additions = load_policies(path, rules_version=5)
    if additions.keys() != PARENTS.keys():
        raise ValueError("Expected both evaluated midpoint checkpoints")
    rows = {p["id"]: p for p in catalog["opponents"]}
    for key, (lower, upper) in PARENTS.items():
        expected = tuple((a + b) / 2 for a, b in zip(models[lower], models[upper]))
        if additions[key] != expected:
            raise ValueError(f"The {key} model differs from its evaluated parent average")
        rows[key] = {"id": key, "label": key.replace("_", " ").capitalize(),
                     "weight_parents": [lower, upper], "source_pack_sha256": MIDPOINTS_SHA256}
    models.update(additions)
    opponents = []
    for key in report["order"]:
        row = workshop["pooled"][key]
        # The study counts opponent outcomes; the spectator API stores Reference outcomes.
        opponents.append({**rows[key], "wins": row["losses"], "draws": row["draws"],
                          "losses": row["wins"], "games": row["games"]})
    return models, {**catalog, "lineup": "midpoints", "opponents": opponents,
                    "study": {"held_out_layouts": workshop["cluster_count"], "arena_family": "Workshop v2",
                              "seed_pairs_per_layout": 16, "counts_perspective": "reference"}}
