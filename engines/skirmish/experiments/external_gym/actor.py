"""Inference on a public Gymnasium observation. This module only requires NumPy."""

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np


FEATURE_COUNT = 32
HIDDEN_UNITS = 16
# Above this magnitude float64 spacing is at least one, so rounding a dot
# product before subtracting the competing score can erase a meaningful logit.
UNIT_SPACING = 2**52


def _exact_dot(row, weights, bias=0):
    return sum((Fraction(float(x)) * weight for x, weight in zip(row, weights) if x and weight), bias)


def _extreme_hidden(rows, matrix, bias):
    columns = [[Fraction(float(w)) for w in column] for column in matrix.T]
    offsets = [Fraction(float(b)) for b in bias]
    affine = np.empty((len(rows), len(offsets)))
    # At ±20 float64 tanh has rounded to ±1. Clamp only after cancellation.
    for i, row in enumerate(rows):
        for j, (column, offset) in enumerate(zip(columns, offsets)):
            value = _exact_dot(row, column, offset)
            affine[i, j] = float(max(-20, min(20, value)))
    return np.tanh(affine)


def _extreme_centered_scores(hidden, output):
    weights = [Fraction(float(w)) for w in output]
    scores = [_exact_dot(row, weights) for row in hidden]
    best = max(scores)
    # exp(-750) rounds to zero. Center before narrowing to preserve small gaps
    # even when two exact scores exceed the largest representable float64.
    return np.array([float(max(-750, score - best)) for score in scores])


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
        matrix, bias, output = self.params
        # Validate finite inputs and screen both affine layers in one reduction.
        # Read the current weights since the training loop updates them in place.
        magnitudes = np.concatenate((features.ravel(), matrix.ravel(), bias, output))
        np.abs(magnitudes, out=magnitudes)
        largest = float(magnitudes.max())
        legal = mask.nonzero()[0]
        if not math.isfinite(largest) or np.count_nonzero(mask == 1) != legal.size:
            raise ValueError("Invalid observation or actor parameters")
        if not legal.size:
            raise ValueError("No legal actions; check termination or reset")
        rows = features[legal]
        exact_hidden = exact_output = False
        # With all magnitudes below 2**23, even 32 products plus bias stay below 2**52.
        if largest >= 2**23:
            hidden_bound = (float(np.abs(rows).max()) * float(np.abs(matrix).max()) * FEATURE_COUNT
                            + float(np.abs(bias).max()))
            exact_hidden = hidden_bound >= UNIT_SPACING
            exact_output = float(np.abs(output).max()) * HIDDEN_UNITS >= UNIT_SPACING
        if exact_hidden:
            hidden = _extreme_hidden(rows, matrix, bias)
        else:
            hidden = np.tanh(rows @ matrix + bias)
        if exact_output:
            centered = _extreme_centered_scores(hidden, output)
        else:
            scores = hidden @ output
            centered = scores - scores.max()
        with np.errstate(under="ignore"):
            exp = np.exp(centered)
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
    source_sha = hashlib.sha256(source).hexdigest()
    if expected_sha256 is not None and source_sha != expected_sha256:
        raise ValueError("Checkpoint SHA-256 differs")
    doc = json.loads(source)
    if doc.get("format") != 1 or doc.get("rules_version") != 5 or stage not in ("initial", "trained"):
        raise ValueError("Unrecognized actor format, game version or stage")
    actor = MaskedActor(doc["actors"][str(replica_seed)][stage])
    actor.checkpoint_sha256 = source_sha
    for weights in actor.params:
        weights.setflags(write=False)
    return actor
