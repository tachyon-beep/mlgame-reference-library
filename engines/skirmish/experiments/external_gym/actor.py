"""Inference on a public Gymnasium observation. This module only requires NumPy."""

import hashlib
import json
from pathlib import Path

import numpy as np


FEATURE_COUNT = 32
HIDDEN_UNITS = 16


class MaskedActor:
    def __init__(self, parameters):
        self.params = tuple(np.array(a, dtype=np.float64, copy=True) for a in parameters)
        shapes = tuple(a.shape for a in self.params)
        if shapes != ((FEATURE_COUNT, HIDDEN_UNITS), (HIDDEN_UNITS,), (HIDDEN_UNITS,)):
            raise ValueError("Expected the version-5 32-feature, 16-hidden-unit actor")
        if any(not np.isfinite(a).all() for a in self.params):
            raise ValueError("Non-finite network parameter")

    @classmethod
    def initialize(cls, seed):
        rng = np.random.default_rng(seed)
        return cls(
            (
                rng.normal(0, np.sqrt(2 / (FEATURE_COUNT + HIDDEN_UNITS)), (FEATURE_COUNT, HIDDEN_UNITS)),
                np.zeros(HIDDEN_UNITS),
                rng.normal(0, 1 / np.sqrt(HIDDEN_UNITS), HIDDEN_UNITS),
            )
        )

    def forward(self, observation):
        features = np.asarray(observation["features"], dtype=np.float64)
        mask = np.asarray(observation["action_mask"])
        if features.ndim != 2 or features.shape[1] != FEATURE_COUNT or mask.shape != features.shape[:1]:
            raise ValueError("Supply one action-feature row per mask entry")
        if not np.isfinite(features).all() or not np.all((mask == 0) | (mask == 1)):
            raise ValueError("Invalid observation")
        legal = np.flatnonzero(mask)
        if not legal.size:
            raise ValueError("No legal actions; check termination or reset")
        rows = features[legal]
        matrix, bias, output = self.params
        hidden = np.tanh(rows @ matrix + bias)
        scores = hidden @ output
        exp = np.exp(scores - scores.max())
        return legal, rows, hidden, exp / exp.sum()

    def probabilities(self, observation):
        legal, _, _, p = self.forward(observation)
        result = np.zeros(len(observation["action_mask"]), dtype=np.float64)
        result[legal] = p
        return result

    def draw(self, observation, rng, gradient=None):
        legal, rows, hidden, p = self.forward(observation)
        if legal.size == 1:
            return int(legal[0])
        slot = min(int(np.searchsorted(np.cumsum(p), rng.random(), side="right")), len(p) - 1)
        if gradient is not None:
            # grad log pi(a | s) through softmax and the shared per-row network.
            error = -p.copy()
            error[slot] += 1
            preactivation = (error[:, None] * self.params[2]) * (1 - hidden**2)
            gradient[0] += rows.T @ preactivation
            gradient[1] += preactivation.sum(axis=0)
            gradient[2] += hidden.T @ error
        return int(legal[slot])

    def export(self):
        return [a.tolist() for a in self.params]


def load_actor(checkpoint, replica_seed, stage="trained", *, expected_sha256=None):
    """Load one immutable actor. probabilities() and draw() accept tensors or raw JSON lists."""
    source = Path(checkpoint).read_bytes()
    if expected_sha256 is not None and hashlib.sha256(source).hexdigest() != expected_sha256:
        raise ValueError("Checkpoint SHA-256 differs")
    doc = json.loads(source)
    if doc.get("format") != 1 or doc.get("rules_version") != 5 or stage not in ("initial", "trained"):
        raise ValueError("Unrecognized actor format, game version or stage")
    actor = MaskedActor(doc["actors"][str(replica_seed)][stage])
    for weights in actor.params:
        weights.setflags(write=False)
    return actor
