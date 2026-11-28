"""Optional live adapter for one externally trained Gymnasium replica and its initialization.

Embedded replay descriptors can be validated without the experiment files or Gymnasium.
Only the use of a network (including replaying it) requires NumPy.
"""

import hashlib
import json
import math
from pathlib import Path
import re

from experiments.external_gym import parameter_digest
from engine import feature_names
from policy_packs import load_policies, policy_path


TYPE = "numpy_tanh_v1"
REPLICA_SEED = 516101
CHECKPOINT_SHA256 = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
EVALUATION_SHA256 = "c1a0274de17157903222becc5e42d8f6e97aea5827be86a15c6304119f44e55d"
STAGES_SHA256 = "790845203046b7a62c6df61915c1020d14dd9b45948ab9f60753588be6aff962"
REFERENCE_PACK_SHA256 = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
PARAMETER_DIGESTS = {
    "initial": "b45f381a2393ef62e8c3c35b2bd6ab99fbe585c3ef9afbe4ce9ed1fbdef45453",
    "trained": "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3",
}
RESULTS = Path(__file__).resolve().parent / "experiments" / "external_gym" / "results"
DESCRIPTOR_FIELDS = {
    "type",
    "rules_version",
    "replica_seed",
    "stage",
    "checkpoint_sha256",
    "parameters_sha256",
    "parameters",
}
SLOTS = 48
# Format 1 from this registered environment declares the width but omits the column names.
GYM_V5_FEATURE_SHA256 = "4961c587a8e11138311d23e329ca4954dc8a4c7fa88fe8fd8b1ec8b66cf220ad"


def _runtime():
    try:
        import numpy as np
        from experiments.external_gym.actor import MaskedActor
    except ImportError as exc:
        raise ValueError(
            "The Gym lineup and its replays require NumPy. Install it in this Python environment with "
            "python -m pip install numpy (tested with 2.5.5)."
        ) from exc
    return np, MaskedActor


def _vector(data, length):
    if type(data) is not list or len(data) != length:
        raise ValueError("Invalid network parameter dimensions")
    result = []
    for x in data:
        if type(x) not in (int, float) or abs(x) > 1_000_000 or not math.isfinite(x):
            raise ValueError("Invalid network parameter value")
        result.append(float(x))
    return result


def _parameters(raw):
    if type(raw) is not list or len(raw) != 3 or type(raw[0]) is not list or len(raw[0]) != 32:
        raise ValueError("Invalid network parameter dimensions")
    return [[_vector(row, 16) for row in raw[0]], _vector(raw[1], 16), _vector(raw[2], 16)]


def checkpoint_actor(pack, key, source_sha, *, key_option="--policy-key"):
    """Load one seed:stage from the Gymnasium trainer's format-1 JSON pack."""
    names = list(feature_names(5))
    if (pack.get("rules_version") != 5 or pack.get("registered_environment") != "gymnasium_env:Underhive/StandOff-v0"
            or type(pack.get("input_features")) is not int or pack["input_features"] != 32
            or type(pack.get("hidden_units")) is not int or pack["hidden_units"] != 16):
        raise ValueError("Expected the v5 StandOff-v0 Gym actor with 32 inputs and 16 hidden units")
    if parameter_digest(names) != GYM_V5_FEATURE_SHA256 or pack.get("features", names) != names:
        raise ValueError("Gym checkpoint features differ from the registered v5 feature order")
    entries = pack["actors"]
    if not isinstance(entries, dict) or not entries:
        raise ValueError("Expected a nonempty actors object in the Gym checkpoint")
    available = {}
    for seed, stages in entries.items():
        if (not re.fullmatch(r"0|[1-9][0-9]{0,15}", seed) or int(seed) >= 2**53
                or not isinstance(stages, dict) or not stages or not stages.keys() <= {"initial", "trained"}):
            raise ValueError("Expected Gym actor entries indexed by replica seed and initial or trained stage")
        for stage, params in stages.items():
            available[f"{seed}:{stage}"] = (int(seed), stage, params)
    if key is None and len(available) == 1:
        key = next(iter(available))
    if key not in available:
        raise ValueError(f"Select a Gym checkpoint using {key_option}: " + ", ".join(available))
    seed, stage, raw = available[key]
    parameters = _parameters(raw)
    model = from_descriptor({"type": TYPE, "rules_version": 5, "replica_seed": seed, "stage": stage,
                             "checkpoint_sha256": source_sha, "parameters_sha256": parameter_digest(parameters),
                             "parameters": parameters})
    return key, model


def from_descriptor(document):
    """Construct a v5 model solely from a bounded JSON descriptor embedded in the replay."""
    if type(document) is not dict or document.keys() != DESCRIPTOR_FIELDS or document["type"] != TYPE:
        raise ValueError("Unsupported network descriptor")
    if type(document["rules_version"]) is not int or document["rules_version"] != 5:
        raise ValueError("Network descriptor requires rules v5")
    seed, stage = document["replica_seed"], document["stage"]
    if type(seed) is not int or not 0 <= seed < 2**53 or stage not in ("initial", "trained"):
        raise ValueError("Invalid network training stage or replica seed")
    for key in ("checkpoint_sha256", "parameters_sha256"):
        value = document[key]
        if type(value) is not str or len(value) != 64 or re.fullmatch("[0-9a-f]{64}", value) is None:
            raise ValueError("Invalid network provenance digest")
    parameters = _parameters(document["parameters"])
    checksum = parameter_digest(parameters)
    if checksum != document["parameters_sha256"]:
        raise ValueError("Network parameter digest differs")
    if (
        document["checkpoint_sha256"] == CHECKPOINT_SHA256
        and seed == REPLICA_SEED
        and checksum != PARAMETER_DIGESTS[stage]
    ):
        raise ValueError("Network stage does not match the identified frozen replica")
    np, actor_class = _runtime()
    actor = actor_class(parameters)
    for weights in actor.params:
        weights.setflags(write=False)
    return NetworkPolicy(np, actor, seed, stage, document["checkpoint_sha256"], checksum)


def _tanh_slope(a, b):
    """Mean sech² along a hidden-unit segment, stable near equality and saturation."""
    if a < 0 < b or b < 0 < a:
        return (math.tanh(b) - math.tanh(a)) / (b - a)
    lo, hi = sorted((abs(a), abs(b)))
    width = hi - lo
    near = math.exp(-2 * lo)
    if width == 0:
        return 4 * near / (1 + near)**2
    # tanh(t) = (1-exp(-2t))/(1+exp(-2t)) on the nonnegative half-line.
    return 2 * near * (-math.expm1(-2 * width) / width) / ((1 + near) * (1 + math.exp(-2 * hi)))


class NetworkPolicy:
    rules_version = 5

    def __init__(self, np, actor, replica_seed, stage, source_sha, parameters_sha):
        self._np = np
        self._actor = actor
        self._replica_seed = replica_seed
        self._stage = stage
        self._source_sha = source_sha
        self._parameters_sha = parameters_sha

    def rng(self, derived_seed):
        """The caller already included match seed and seating in this seed."""
        return self._np.random.default_rng(derived_seed)

    def descriptor(self):
        return {
            "type": TYPE,
            "rules_version": self.rules_version,
            "replica_seed": self._replica_seed,
            "stage": self._stage,
            "checkpoint_sha256": self._source_sha,
            "parameters_sha256": self._parameters_sha,
            "parameters": self._actor.export(),
        }

    def _evaluate(self, game):
        if game.rules_version != self.rules_version:
            raise ValueError("The Gym network lineup requires rules v5")
        actions = game.legal_actions()
        if not 1 <= len(actions) <= SLOTS:
            raise ValueError("Expected a live decision within Gymnasium's 48-slot limit")
        # Gymnasium converts the public matrix to float32 before this actor promotes it
        # to float64. This round-trip matters for replay and same-state probabilities.
        features = self._np.zeros((SLOTS, 32), dtype=self._np.float32)
        features[: len(actions)] = [game.features(action) for action in actions]
        mask = self._np.zeros(SLOTS, dtype=self._np.int8)
        mask[: len(actions)] = 1
        return actions, self._actor.forward({"features": features, "action_mask": mask})

    def _score(self, game):
        actions, (_, _, _, probabilities) = self._evaluate(game)
        choices = [{"action": action, "probability": float(p)} for action, p in zip(actions, probabilities)]
        return actions, probabilities, choices

    def score_contrast(self, game, chosen, alternative):
        """Integrated gradients of the row score from the alternative to the chosen row."""
        np = self._np
        actions, (_, rows, hidden, probabilities) = self._evaluate(game)
        i, j = (actions.index(entry["action"]) for entry in (chosen, alternative))
        p, q = float(probabilities[i]), float(probabilities[j])
        if p == 0 or q == 0 or p != chosen["probability"] or q != alternative["probability"]:
            return {"status": "numeric_limit"}
        matrix, bias, output = self._actor.params
        # Above this threshold actor.forward may switch to exact affine arithmetic.
        # A regular floating-point path cannot explain those fallback scores reliably.
        if any(np.max(np.abs(arr)) >= 2**23 for arr in (rows, matrix, bias, output)):
            return {"status": "numeric_limit"}
        x, y = rows[i], rows[j]
        delta = x - y
        z = rows @ matrix + bias
        slopes = np.array([_tanh_slope(float(a), float(b)) for a, b in zip(z[i], z[j])])
        coefficients = slopes * output
        contributions = delta * (matrix @ coefficients)
        gap = float((hidden[i] - hidden[j]) @ output)
        observed = math.log(p) - math.log(q)
        tolerance = 1e-12 * max(1., abs(gap))
        # Bound the scale of cancellation inside and across feature contributions.
        magnitude = float(abs(delta) @ (abs(matrix) @ abs(coefficients)))
        summed = math.fsum(contributions)
        # Endpoint rounding also affects the integrated slope. Since
        # |d(log sech²)/dz| <= 2, large affine cancellation can invalidate terms
        # even when their signed sum happens to agree with the score difference.
        affine_scale = float(np.max(np.maximum(abs(x), abs(y)) @ abs(matrix) + abs(bias)))
        if (math.ulp(1.) * 32 * (1 + 2 * affine_scale) * magnitude > tolerance or
                (summed > 0) != (p > q) or (summed < 0) != (p < q) or
                (gap > 0) != (p > q) or (gap < 0) != (p < q) or
                abs(gap - observed) > tolerance or abs(summed - gap) > tolerance):
            if np.array_equal(x, y):
                return {"status": "numeric_limit", "identical_inputs": True}
            return {"status": "numeric_limit"}
        terms = [dict(feature=name, chosen_value=float(x[k]), alternative_value=float(y[k]),
                      contribution=float(contributions[k]))
                 for k, name in enumerate(game.feature_names) if delta[k] != 0]
        return {"status": "ok", "method": "integrated_gradients", "gap": gap, "terms": terms}

    def distribution(self, game):
        return self._score(game)[2]

    def decision(self, game, rng):
        actions, probabilities, choices = self._score(game)
        if len(actions) == 1:
            return actions[0], choices
        slot = int(self._np.searchsorted(self._np.cumsum(probabilities), rng.random(), side="right"))
        return actions[min(slot, len(actions) - 1)], choices


def _read_checked(path, expected):
    try:
        source = path.read_bytes()
    except FileNotFoundError as error:
        raise ValueError("The Gym lineup requires its bundled checkpoints and evaluation. "
                         "Use the demo bundle with the optional Gym lineup.") from error
    if hashlib.sha256(source).hexdigest() != expected:
        raise ValueError(f"{path.name} differs from the frozen Gym lineup")
    return json.loads(source)


def apply_training_stage_benchmark(catalog):
    """Attach fixed-demo counts for the same pair of network parameter digests."""
    policies = catalog["policy_provenance"]
    reference = policies["reference"]
    if (catalog["lineup"] != "gym" or catalog["rules_version"] != 5 or reference["type"] != TYPE
            or reference["model_sha256"] != PARAMETER_DIGESTS["trained"]):
        return
    report = _read_checked(RESULTS.parent / "training_stages/results/evaluation/summary.json", STAGES_SHA256)
    if reference["model_sha256"] != report["model_sha256"]["final"]:
        raise ValueError("The stage benchmark requires the final checkpoint as Reference")
    stages = {digest: stage for stage, digest in report["model_sha256"].items()}
    training_games = {"initial": 0, "midpoint": 1536, "final": 3072}
    for row in catalog["opponents"]:
        model = policies[row["id"]]
        stage = stages.get(model["model_sha256"])
        if stage is None or model["type"] != TYPE:
            continue
        counts = report["stages"][stage]
        row.update(training_stage=stage, training_games=training_games[stage], games=counts["games"],
                   wins=counts["losses"], draws=counts["draws"], losses=counts["wins"])
    catalog["study"] = {
        "kind": "training_stages", "arena": "demo", "arena_family": "Fixed demo arena",
        "replica_seed": REPLICA_SEED, "training_games_per_replica": training_games["final"],
        "held_out_seeds": report["verified_mirror_pairs"], "counts_perspective": "reference",
    }


def load_lineup():
    """Return the v5 linear Reference, both Gym stages and reference-perspective catalog rows."""
    _runtime()
    actors = _read_checked(RESULTS / "actors.json", CHECKPOINT_SHA256)
    report = _read_checked(RESULTS / "evaluation.json", EVALUATION_SHA256)
    if actors["rules_version"] != 5 or report["checkpoint_sha256"] != CHECKPOINT_SHA256:
        raise ValueError("Gym evaluation does not describe the selected v5 checkpoint")
    if hashlib.sha256(policy_path(5).read_bytes()).hexdigest() != REFERENCE_PACK_SHA256:
        raise ValueError("The Gym lineup requires the v5 Reference used in its held-out evaluation")
    models = {"reference": load_policies(rules_version=5)["reference"]}
    catalog = {
        "lineup": "gym",
        "rules_version": 5,
        "replica_seed": REPLICA_SEED,
        "study": {
            "replica_seed": REPLICA_SEED,
            "training_games_per_replica": 3072,
            "held_out_layouts": len(report["layouts"]),
        },
        "reference": {"id": "reference", "label": "Reference"},
        "opponents": [],
    }
    index = report["replica_seeds"].index(REPLICA_SEED)
    for stage, label in (("initial", "Initial weights"), ("trained", "Trained weights")):
        params = actors["actors"][str(REPLICA_SEED)][stage]
        models[stage] = from_descriptor(
            {
                "type": TYPE,
                "rules_version": 5,
                "replica_seed": REPLICA_SEED,
                "stage": stage,
                "checkpoint_sha256": CHECKPOINT_SHA256,
                "parameters_sha256": PARAMETER_DIGESTS[stage],
                "parameters": params,
            }
        )
        result = report["metrics"]["reference"][stage]["per_replica"][index]
        catalog["opponents"].append(
            {
                "id": stage,
                "label": label,
                "games": result["games"],
                "wins": result["losses"],
                "draws": result["draws"],
                "losses": result["wins"],
            }
        )
    return models, catalog
