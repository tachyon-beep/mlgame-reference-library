"""Load the v5 Rookie, Regular and Veteran release with its reserved difficulty evidence."""

import hashlib
import json
from pathlib import Path

from policy_packs import load_policies, policy_path


STUDY = Path(__file__).resolve().parent / "experiments" / "middle_v5"
ADDITIONAL_CHECKPOINTS = ("regular",)
PROTOCOL_SHA256 = "5705ebf973cc8d0e56f67071ac8d5af3672a250d31ae725b0cddeeba75383c40"
SOURCE_SHA256 = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
POLICIES_SHA256 = "5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c"
EVALUATION_SHA256 = "b78d56e4e0990c7e84f900ba35d27452f81437e5766f06ba29ddc0c2018908be"
CALIBRATION_SHA256 = "961235811030a2bf858156c8bf1b3ca467cbdefeb3ea297a1941d640f342d045"


def _checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Restore the calibrated v5 release file {path.name}: its checksum differs")
    return data


def load_lineup():
    """Return the four v5 models and matched workshop counts from Reference's perspective."""
    _checked(STUDY / "protocol.rst", PROTOCOL_SHA256)
    _checked(policy_path(5), SOURCE_SHA256)
    path = STUDY / "results" / "policies.json"
    pack = json.loads(_checked(path, POLICIES_SHA256))
    report = json.loads(_checked(STUDY / "results" / "evaluation.json", EVALUATION_SHA256))
    if (
        pack["source_policy_sha256"] != SOURCE_SHA256
        or pack["calibration_sha256"] != CALIBRATION_SHA256
        or pack["protocol_sha256"] != PROTOCOL_SHA256
        or report["protocol_sha256"] != PROTOCOL_SHA256
        or report["policy_file_sha256"] != POLICIES_SHA256
        or report["rules_version"] != 5
        or report["selected_update"] != pack["policies"]["regular"]["generation"]
    ):
        raise ValueError(
            "The calibration, policy pack and reserved evaluation must describe the same v5 release"
        )
    if (
        not all(report[family]["passed"] is True for family in ("workshop", "demo"))
        or report["passed"] is not True
    ):
        raise ValueError("The calibrated v5 lineup requires both reserved difficulty checks to pass")
    original = load_policies(rules_version=5)
    models = load_policies(path, rules_version=5)
    if set(models) != {*original, "regular"} or any(models[k] != old for k, old in original.items()):
        raise ValueError("The calibrated v5 lineup requires the unchanged original three models")
    opponents = []
    for key in ("rookie", "regular", "veteran"):
        row = report["workshop"]["opponents"][key]
        opponents.append(
            {
                "id": key,
                "label": key.title(),
                "training_update": pack["policies"][key]["generation"],
                "games": row["games"],
                "wins": row["losses"],
                "draws": row["draws"],
                "losses": row["wins"],
            }
        )
    return models, {
        "lineup": "tiers",
        "rules_version": 5,
        "reference": {"id": "reference", "label": "Reference",
                      "training_update": pack["policies"]["reference"]["generation"]},
        "opponents": opponents,
        "study": {
            "held_out_layouts": len(report["workshop"]["per_layout"]),
            "seed_pairs_per_layout": 32,
            "counts_perspective": "reference",
            "regular_update": report["selected_update"],
        },
    }


def regular_policy():
    """Return the calibrated v5 Regular weight tuple in engine.feature_names(5) order."""
    return load_lineup()[0]["regular"]
