"""Resolve policy weights by rules version while preserving original scientific checkpoints."""

import json
import math
from pathlib import Path

from engine import feature_names
from policy import ARTIFACTS, load_policies as load_legacy


def policy_path(rules_version):
    if type(rules_version) is not int or rules_version not in (3, 4, 5):
        raise ValueError("No model pack for those rules")
    return ARTIFACTS / "v5" / "policies.json" if rules_version == 5 else ARTIFACTS / "policies.json"


def load_policies(path=None, *, rules_version=3):
    default_path = policy_path(rules_version)
    source = Path(path) if path is not None else default_path
    if rules_version in (3, 4):
        return load_legacy(source)
    data = json.loads(source.read_text())
    features = list(feature_names(rules_version))
    if (
        data.get("format") != 1
        or data.get("rules_version") != rules_version
        or data.get("features") != features
    ):
        raise ValueError("Checkpoint format, rules or feature schema differs")
    models = {}
    for name, row in data["policies"].items():
        weights = tuple(row["weights"])
        if len(weights) != len(features) or not all(
            type(w) in (int, float) and math.isfinite(w) for w in weights
        ):
            raise ValueError(f"Invalid weights for {name}")
        models[name] = weights
    return models
