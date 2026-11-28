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


def finite_weight(value):
    """A JSON number that can be represented as a finite Python float."""
    if type(value) not in (float, int):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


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
        if len(weights) != len(FEATURE_NAMES) or not all(map(finite_weight, weights)):
            raise ValueError(f"Invalid weights for {name}: expected finite floating-point values")
        policies[name] = weights
    return policies


def _overflow_weights(model, feature_rows):
    """Subtract the exact peak before conversion when absolute logits overflow."""
    from fractions import Fraction

    coefficients = [Fraction(w) for w in model]
    scores = [sum(w * x for w, x in zip(coefficients, map(Fraction, row), strict=True))
              for row in feature_rows]
    peak = max(scores)
    # exp(-750) is already below the smallest representable nonzero float.
    return [math.exp(float(gap)) if gap >= -750 else 0.0 for gap in (s - peak for s in scores)]


def _weights(game, model):
    actions = game.legal_actions()
    if not actions:
        raise ValueError("Policy called without a legal action")
    if len(actions) == 1:
        return actions, (1.0,), 1.0
    rows = [game.features(action) for action in actions]
    try:
        scores = [sumprod(model, row) for row in rows]
        if all(map(math.isfinite, scores)):
            peak = max(scores)
            weights = [math.exp(score - peak) for score in scores]
            return actions, weights, sum(weights)
    except OverflowError:
        pass  # Some Python versions raise instead of returning an infinite logit.
    weights = _overflow_weights(model, rows)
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
