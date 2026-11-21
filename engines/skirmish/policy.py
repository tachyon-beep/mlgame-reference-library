"""A gang policy scores every legal fighter/action pair using shared weights."""
from __future__ import annotations

import json
import math
from pathlib import Path

try:
    from math import sumprod
except ImportError:  # Python 3.10 and 3.11
    def sumprod(left, right):
        return sum(a * b for a, b in zip(left, right, strict=True))


ARTIFACTS = Path(__file__).resolve().parent / "artifacts"


def load_policies(path=None):
    from engine import FEATURE_NAMES, RULES_VERSION

    document = json.loads((Path(path) if path else ARTIFACTS / "policies.json").read_text())
    if document.get("rules_version") != RULES_VERSION:
        raise ValueError("Checkpoint rules version does not match this engine")
    if document["features"] != list(FEATURE_NAMES):
        raise ValueError("Checkpoint features do not match this engine")
    policies = {}
    for name, record in document["policies"].items():
        weights = tuple(record["weights"])
        if len(weights) != len(FEATURE_NAMES) or not all(math.isfinite(w) for w in weights):
            raise ValueError(f"Invalid weights for {name}")
        policies[name] = weights
    return policies


def _weights(game, model):
    actions = game.legal_actions()
    if not actions:
        raise ValueError("Policy called without a legal action")
    if len(actions) == 1:
        return actions, (1.0,), 1.0
    scores = [sumprod(model, game.features(action)) for action in actions]
    peak = max(scores)
    weights = [math.exp(score - peak) for score in scores]
    return actions, weights, sum(weights)


def _sample(game, model, rng):
    actions, weights, total = _weights(game, model)
    if len(actions) == 1:
        return actions[0], actions, weights, total
    threshold = rng.random() * total
    for action, weight in zip(actions, weights):
        threshold -= weight
        if threshold < 0:
            return action, actions, weights, total
    return actions[-1], actions, weights, total


def choose(game, model, rng):
    """Sample one legal action from a linear softmax, identical for all checkpoints."""
    return _sample(game, model, rng)[0]


def decision(game, model, rng):
    """Sample once and return the chosen action plus the distribution it came from."""
    chosen, actions, weights, total = _sample(game, model, rng)
    return chosen, _probabilities(actions, weights, total)


def _probabilities(actions, weights, total):
    return [{"action": action, "probability": weight / total}
            for action, weight in zip(actions, weights)]


def distribution(game, model):
    """Return each legal action's probability without sampling or advancing the game."""
    return _probabilities(*_weights(game, model))
