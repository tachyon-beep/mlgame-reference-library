"""Sample live policies and rebuild their portable replay descriptors."""
import hashlib
import json
import math
import random
from pathlib import Path

from engine import feature_names
from policy import decision, distribution


def local_checkpoint(path, key, rules, *, key_option="--policy-key"):
    """Read one model from a local trainer export without loading executable code from it."""
    if key is not None and not isinstance(key, str):
        raise ValueError(f"{key_option} must be an entry name")
    path = Path(path)
    limit = 2 * 1024 * 1024
    try:
        with path.open("rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("Local checkpoint packs must fit within 2 MiB")
        data = json.loads(raw)
    except (OSError, RecursionError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read checkpoint {path.name}: {error}") from error
    if not isinstance(data, dict) or type(data.get("format")) is not int or data["format"] != 1:
        raise ValueError("Expected a format-1 linear or Gym actor checkpoint")
    if type(data.get("rules_version")) is not int or data["rules_version"] != rules:
        raise ValueError(f"Checkpoint must declare the selected rules version ({rules})")
    source_sha = hashlib.sha256(raw).hexdigest()
    if "actors" in data and "policies" in data:
        raise ValueError("A checkpoint cannot mix linear policies with Gym actors")
    if "actors" in data:
        from external_lineup import checkpoint_actor
        key, model = checkpoint_actor(data, key, source_sha, key_option=key_option)
        label = "Local Gym actor"
    else:
        key, model = _linear_checkpoint(data, key, rules, key_option)
        label = "Local checkpoint"
    details = descriptor(model)
    digest = _descriptor_sha256(details)
    return model, {"id": "local-" + digest, "label": label,
                   "checkpoint": {"file": path.name, "key": key, "file_sha256": source_sha,
                                  "model_sha256": details.get("parameters_sha256", digest)}}


def _linear_checkpoint(data, key, rules, key_option):
    if data.get("features") != list(feature_names(rules)):
        raise ValueError("Checkpoint features must match the engine names and order")
    policies = data.get("policies")
    if not isinstance(policies, dict) or not policies:
        raise ValueError("Expected a nonempty policies object in the checkpoint")
    if key is None and len(policies) == 1:
        key = next(iter(policies))
    if key not in policies:
        raise ValueError(f"Select a checkpoint entry using {key_option}: " + ", ".join(policies))
    entry = policies[key]
    weights = entry.get("weights") if isinstance(entry, dict) else None
    if not isinstance(weights, list) or len(weights) != len(data["features"]):
        raise ValueError("The selected checkpoint needs one weight per feature")
    if any(type(w) not in (int, float) for w in weights):
        raise ValueError("Checkpoint weights must be finite numbers")
    try:
        model = tuple(float(w) for w in weights)
        # Each feature lies within [-1, 1]. Bound the resulting weighted sum.
        if not math.isfinite(math.fsum(abs(w) for w in model)):
            raise ValueError("Checkpoint weights must yield finite model scores")
    except OverflowError as error:
        raise ValueError("Checkpoint weights exceed the supported floating-point range") from error
    validate_model(model, rules)
    return key, model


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


def _descriptor_sha256(details):
    encoded = json.dumps(details, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def model_provenance(model):
    """Identify a validated replay policy without looking up an installed checkpoint.

    The Gym model's parameter digest is verified while reconstructing the model.
    Its source pack hash and training identifiers are embedded metadata.
    """
    if model is None:
        return {"type": "unavailable", "model_sha256": None, "checkpoint_sha256": None}
    details = descriptor(model)
    if details["type"] == "linear":
        # Format 2 permits integer weights; the checkpoint loader normalizes to float.
        normalized = {"type": "linear", "weights": [float(w) for w in details["weights"]]}
        return {"type": "linear", "model_sha256": _descriptor_sha256(normalized), "checkpoint_sha256": None}
    return {"type": details["type"], "model_sha256": details["parameters_sha256"],
            "checkpoint_sha256": details["checkpoint_sha256"], "replica_seed": details["replica_seed"],
            "stage": details["stage"]}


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
