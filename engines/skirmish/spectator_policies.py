"""Sample live policies and rebuild their portable replay descriptors."""
import math
import random

from engine import feature_names
from policy import decision, distribution


def validate_model(model, rules):
    if isinstance(model, (tuple, list)):
        if len(model) != len(feature_names(rules)) or any(
                type(w) not in (int, float) or not math.isfinite(w) for w in model):
            raise ValueError(f"Invalid linear weights for rules v{rules}")
    elif model.rules_version != rules:
        raise ValueError(f"Network requires rules v{model.rules_version}")


def sampler(model, seed, side):
    derived = seed * 8 + 1 + side
    return model.rng(derived) if hasattr(model, "rng") else random.Random(derived)


def select(game, model, rng):
    return model.decision(game, rng) if hasattr(model, "decision") else decision(game, model, rng)


def probabilities(game, model):
    return model.distribution(game) if hasattr(model, "distribution") else distribution(game, model)


def descriptor(model):
    return model.descriptor() if hasattr(model, "descriptor") else {"type": "linear", "weights": list(model)}


def rebuild(data, rules):
    if not isinstance(data, dict):
        raise ValueError("Expected a policy descriptor")
    if data.get("type") == "linear":
        model = data.get("weights")
        if not isinstance(model, list):
            raise ValueError("Expected linear weights")
    elif data.get("type") == "numpy_tanh_v1":
        try:
            from external_lineup import from_descriptor
        except ModuleNotFoundError as error:
            if error.name == "numpy":
                raise ValueError("Install NumPy to verify an external Gymnasium learner") from error
            raise
        model = from_descriptor(data)
    else:
        raise ValueError("Unknown replay policy type")
    validate_model(model, rules)
    return model
