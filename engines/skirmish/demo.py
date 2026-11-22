"""Run the local live spectator server or verify an exported match."""
import argparse
import errno
import hashlib
import json
import math
import re
import secrets
from array import array
from collections import OrderedDict
from dataclasses import dataclass
from fractions import Fraction
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit

from engine import AMMO_RULES_VERSION, CYLINDER_LOS_RULES_VERSION, Game, feature_names
from gym_env import action_observation
from policy_packs import load_policies, policy_path
from spectator_policies import (descriptor, local_checkpoint, model_provenance, rebuild, sampler,
                                select, validate_model)


ROOT = Path(__file__).resolve().parent
LIVE_RULES_VERSION = AMMO_RULES_VERSION
LINEUPS = ("tiers", "legacy", "gym", "midpoints", "scales")
EVALUATIONS = {3: "evaluation.json", 4: "evaluation-v4.json", 5: "v5/evaluation.json"}
MAX_REPLAY_BYTES = 8 * 1024 * 1024
MAX_REPLAY_DECISIONS = 512
MAX_SERIES_BYTES = 1024 * 1024
MAX_SERIES_SEEDS = 24
LABELS = {"reference": "Reference", "rookie": "Rookie", "veteran": "Veteran"}
# A replay can be inspected on a different lineup. These names must still identify
# the same published role, model, or displayed label when its pack is absent.
RESERVED_OPPONENT_NAMES = {
    "reference", "opponent", "local", "local checkpoint", "local gym actor", "rookie", "regular", "veteran",
    "lower_midpoint", "upper_midpoint", "lower midpoint", "upper midpoint", "initial", "trained",
    "initial weights", "trained weights", "scale_0", "scale_25", "scale_50", "scale_75", "scale_100",
    "constructor", "prototype",
}
STATIC_TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript",
                ".svg": "image/svg+xml", ".woff2": "font/woff2", ".ico": "image/x-icon"}


def match_seed(value):
    # Integers in this range round-trip through JavaScript JSON.
    if type(value) is not int or not 0 <= value < 2**53:
        raise ValueError("Seed must be a nonnegative safe integer")
    return value


def checked_side(value):
    if type(value) is not int or value not in (0, 1):
        raise ValueError("Reference side must be 0 (west) or 1 (east)")
    return value


# Programmatic callers with the original 28-column pack retain sight-line rules.
# The HTTP server and CLI explicitly supply their selected release.
def policy_catalog(models, rules_version=CYLINDER_LOS_RULES_VERSION):
    report = json.loads((ROOT / "artifacts" / EVALUATIONS[rules_version]).read_text())
    digest = hashlib.sha256(policy_path(rules_version).read_bytes()).hexdigest()
    if digest != report["policy_file_sha256"]:
        raise ValueError(f"Checkpoint digest differs from the v{rules_version} evaluation. Restore the release "
                         "checkpoint and its matching evaluation.")
    if models != load_policies(rules_version=rules_version):
        raise ValueError("The supplied models differ from the checkpoints used by this evaluation")
    if report.get("rules_version") != rules_version:
        raise ValueError(f"Re-evaluate the installed checkpoints with rules version {rules_version}")
    opponents = []
    for key, stats in report["opponents"].items():
        if key not in models or key == "reference":
            raise ValueError(f"Missing opponent model for {key}")
        opponents.append({"id": key, "label": LABELS.get(key, key.title()),
                          "wins": stats["reference_wins"], "losses": stats["reference_losses"],
                          "draws": stats["draws"], "games": stats["games"]})
    opponents.sort(key=lambda p: p["losses"] / p["games"])
    return {"rules_version": rules_version, "reference": {"id": "reference", "label": LABELS["reference"]},
            "opponents": opponents}


def dynamic_state(snapshot):
    # Terrain is fixed throughout a match and stored once in the initial state.
    return {k: v for k, v in snapshot.items() if k not in ("nodes", "edges")}


def _add_named_opponents(models, catalog, specs):
    # Match names are also displayed as labels and used as replay and browser keys.
    used = RESERVED_OPPONENT_NAMES.copy()
    for row in [catalog["reference"], *catalog["opponents"]]:
        used.update((row["id"].casefold(), row["label"].casefold()))
    for spec in specs:
        if not isinstance(spec, (tuple, list)) or len(spec) not in (2, 3):
            raise ValueError("--add-opponent requires NAME PATH and an optional checkpoint KEY")
        name, path = spec[:2]
        key = spec[2] if len(spec) == 3 else None
        if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9._ -]{0,78}[A-Za-z0-9])?", name)
                or "  " in name):
            raise ValueError("Opponent NAME must be 1–80 characters, start and end with a letter or digit, "
                             "and contain only letters, digits, single spaces, periods, hyphens or underscores")
        normalized = name.casefold()
        if normalized in used or re.fullmatch(r"local-[a-f0-9]{64}", normalized):
            raise ValueError(f"Opponent name {name!r} is reserved or already in use")
        model, entry = local_checkpoint(path, key, catalog["rules_version"],
                                        key_option="the optional KEY in --add-opponent NAME PATH [KEY]")
        used.add(normalized)
        models[name] = model
        catalog["opponents"].append({**entry, "id": name, "label": name})
        catalog.setdefault("named_opponents", []).append(name)


def lineup_for(rules_version, lineup, checkpoint=None, policy_key=None, *, reference_checkpoint=None,
               reference_key=None, add_opponents=()):
    if policy_key is not None and checkpoint is None:
        raise ValueError("--policy-key requires --checkpoint")
    if reference_key is not None and reference_checkpoint is None:
        raise ValueError("--reference-key requires --reference-checkpoint")
    models, catalog = _installed_lineup(rules_version, lineup)
    if reference_checkpoint is not None:
        model, entry = local_checkpoint(reference_checkpoint, reference_key, rules_version,
                                        key_option="--reference-key")
        models["reference"] = model
        catalog["reference"] = {"id": "reference", "label": LABELS["reference"], "checkpoint": entry["checkpoint"]}
        # The installed lineup's results were measured against its own Reference.
        catalog.pop("study", None)
        for opponent in catalog["opponents"]:
            for field in ("games", "wins", "draws", "losses"):
                opponent.pop(field, None)
    if checkpoint is not None:
        model, entry = local_checkpoint(checkpoint, policy_key, rules_version)
        models[entry["id"]] = model
        catalog["opponents"].append(entry)
        catalog["local_opponent"] = entry["id"]
    if add_opponents:
        _add_named_opponents(models, catalog, add_opponents)
    _identify_series(models, catalog, lineup)
    if reference_checkpoint is not None and lineup == "scales":
        from scale_lineup import apply_exhibition_benchmark
        apply_exhibition_benchmark(catalog)
    elif reference_checkpoint is not None and lineup == "gym":
        from external_lineup import apply_training_stage_benchmark
        apply_training_stage_benchmark(catalog)
    return models, catalog


def _identify_series(models, catalog, lineup):
    rules = catalog["rules_version"]
    # Keep the existing browser series identity across compatible releases.
    descriptors = {key: descriptor(model) for key, model in models.items()}
    identity = json.dumps([rules, descriptors], sort_keys=True, separators=(",", ":"), allow_nan=False)
    catalog["series_identity"] = hashlib.sha256(identity.encode()).hexdigest()
    catalog["lineup"] = lineup
    if lineup in ("tiers", "midpoints", "scales") and rules == 5:
        from calibrated_lineup import POLICIES_SHA256
        pack_sha = POLICIES_SHA256
    else:
        pack_sha = hashlib.sha256(policy_path(rules).read_bytes()).hexdigest()
    policies = {}
    for row in (catalog["reference"], *catalog["opponents"]):
        key = row["id"]
        entry = {"id": key, "label": row["label"], **model_provenance(models[key])}
        if "checkpoint" in row:
            source = row["checkpoint"]
            entry.update(file=source["file"], key=source["key"], checkpoint_sha256=source["file_sha256"])
        elif entry["type"] == "linear":
            entry["checkpoint_sha256"] = row.get("source_pack_sha256", pack_sha)
        policies[key] = entry
    catalog["policy_provenance"] = policies


def _installed_lineup(rules_version, lineup):
    if lineup == "scales":
        if rules_version != 5:
            raise ValueError("The scaled Veteran lineup requires rules v5")
        from scale_lineup import load_lineup
        return load_lineup()
    if lineup == "midpoints":
        if rules_version != 5:
            raise ValueError("The midpoint lineup requires rules v5")
        from midpoint_lineup import load_lineup
        return load_lineup()
    if lineup == "tiers" and rules_version == 5:
        from calibrated_lineup import load_lineup
        return load_lineup()
    if lineup == "gym":
        if rules_version != 5:
            raise ValueError("The external learner was trained for rules v5")
        try:
            from external_lineup import load_lineup
            return load_lineup()
        except ModuleNotFoundError as error:
            if error.name == "numpy":
                raise ValueError("Install NumPy to play the external Gymnasium learner") from error
            raise
    if lineup not in ("tiers", "legacy"):
        raise ValueError("Choose a known lineup")
    models = load_policies(rules_version=rules_version)
    return models, policy_catalog(models, rules_version)


class Match:
    def __init__(self, opponent, seed, models, arena="demo", reference_side=0, rules_version=CYLINDER_LOS_RULES_VERSION):
        self.id = secrets.token_hex(12)
        self.seed = seed
        self.opponent = opponent
        self.reference_side = checked_side(reference_side)
        seating = ("reference", opponent) if self.reference_side == 0 else (opponent, "reference")
        self.models = tuple(models[name] for name in seating)
        for model in self.models:
            validate_model(model, rules_version)
        self.game = Game(arena=arena, seed=seed, rules_version=rules_version)
        self.initial = self.game.snapshot()
        self.history = []
        self.rngs = [sampler(model, seed, side) for side, model in enumerate(self.models)]
        self.lock = Lock()

    def _menu_at(self, sequence):
        """Post-decision menu for a cursor, with the match lock held."""
        state = self.history[sequence - 1]["state"] if sequence else self.initial
        if sequence < len(self.history):
            legal = [action.copy() for action in self.history[sequence]["legal"]]
        else:
            legal = self.game.legal_actions()
        return {"next_legal": legal, "next_shots": shot_previews(self.game, state, legal)}

    def start(self):
        with self.lock:
            return {"id": self.id, "seed": self.seed, "opponent": self.opponent, "reference_side": self.reference_side,
                    "state": self.initial, "history": [], **self._menu_at(0)}

    def advance(self, after):
        with self.lock:
            if after is None:
                after = len(self.history)
            if type(after) is not int or after < 0 or after > len(self.history):
                raise ValueError("Invalid event cursor")
            if after == len(self.history):
                if self.game.done:
                    return {"state": self.game.snapshot(), "event": None, "sequence": after,
                            "next_legal": [], "next_shots": []}
                side = self.game.turn
                action, choices = select(self.game, self.models[side], self.rngs[side])
                legal = [entry["action"] for entry in choices]
                event = self.game.step(action)
                self.history.append({"side": side, "legal": legal, "choices": choices, "action": action, "event": event,
                                     "state": dynamic_state(self.game.snapshot())})
            record = self.history[after]
            before = self.history[after - 1]["state"] if after else self.initial
            return {"state": {**self.initial, **record["state"]}, "event": record["event"], "legal": record["legal"],
                    "shots": shot_previews(self.game, before, record["legal"]),
                    "choices": record["choices"], "sequence": after + 1, **self._menu_at(after + 1)}

    def replay(self):
        with self.lock:
            if any(hasattr(model, "descriptor") for model in self.models):
                pack = {"format": 3, "models": [descriptor(model) for model in self.models]}
            else:
                pack = {"format": 2, "weights": [list(model) for model in self.models]}
            return {**pack, "rules_version": self.game.rules_version,
                    "arena": self.initial["arena"], "seed": self.seed, "opponent": self.opponent,
                    "reference_side": self.reference_side,
                    "features": list(feature_names(self.game.rules_version)),
                    "initial": self.initial, "decisions": list(self.history)}

    def resume(self):
        with self.lock:
            return {"id": self.id, "seed": self.seed, "opponent": self.opponent,
                    "reference_side": self.reference_side, "rules_version": self.game.rules_version,
                    "complete": self.game.done, "initial": self.initial,
                    "decisions": viewer_decisions(self.game, self.initial, self.history), **self._menu_at(len(self.history))}

    def before_decision(self, sequence):
        with self.lock:
            if type(sequence) is not int or not 1 <= sequence <= len(self.history):
                raise ValueError("Select a decision already played")
            # Copy the immutable prefix under the lock. Scoring another model uses
            # its own environment and never consumes either live policy's RNG.
            prefix = [entry["action"] for entry in self.history[:sequence - 1]]
        game = Game(self.initial["arena"], self.seed, rules_version=self.game.rules_version)
        for action in prefix:
            game.step(action)
        return game

    def compare(self, sequence, policy_id, models):
        if policy_id not in models:
            raise ValueError("Select a listed policy")
        game = self.before_decision(sequence)
        with self.lock:
            past = self.history[:sequence - 1]
            action = self.history[sequence - 1]["action"]
        comparison = compare_same_draw(game, self.models[game.turn], models[policy_id], self.seed, past, action)
        return {"sequence": sequence, "policy": policy_id, **comparison}

    def breakdown(self, sequence, alternative_slot=None):
        game = self.before_decision(sequence)
        with self.lock:
            record = self.history[sequence - 1]
        return score_breakdown(game, self.models[game.turn], record["action"], record["choices"],
                               sequence, self.reference_side, self.opponent, alternative_slot)


class _FixedUniform:
    """Supply the original uniform to an unchanged policy selector, at most once."""

    def __init__(self, value):
        self.value = value

    def random(self):
        if self.value is None:
            raise ValueError("The policy requested an unexpected sampling draw")
        value, self.value = self.value, None
        return value


def compare_same_draw(game, original, alternative, seed, past, action):
    uniform = None
    if len(game.legal_actions()) > 1:
        # Only the acting seat's nonforced decisions advance its policy RNG.
        # A Gym actor owns a NumPy generator; a linear policy uses Python Random.
        rng = sampler(original, seed, game.turn)
        for record in past:
            if record["side"] == game.turn and len(record["legal"]) > 1:
                rng.random()
        uniform = float(rng.random())

    # Run the native selectors rather than sampling their displayed probabilities.
    # The linear selector subtracts unnormalized weights; the network uses a CDF.
    recorded_draw, other_draw = _FixedUniform(uniform), _FixedUniform(uniform)
    reproduced, _ = select(game, original, recorded_draw)
    if reproduced != action or recorded_draw.value is not None:
        raise ValueError("The reconstructed sampling draw differs from the recorded decision")
    alternate_action, choices = select(game, alternative, other_draw)
    if other_draw.value is not None:
        raise ValueError("The alternative policy did not use the sampling draw")
    return {"choices": choices, "same_draw": {
        "status": "forced" if uniform is None else "sampled", "uniform": uniform,
        "original_action": reproduced, "alternative_action": alternate_action}}


def score_breakdown(game, model, action, choices, sequence, reference_side, opponent, alternative_slot=None):
    """Contrast the recorded action with a requested legal slot or the most probable unpicked action."""
    policy = "reference" if game.turn == reference_side else opponent
    result = dict(sequence=sequence, side=game.turn, policy=policy, model=model_provenance(model),
                  chosen={"action": action.copy(), "probability": None}, alternative=None,
                  status="unknown_model", gap=None, terms=[])
    if alternative_slot is not None:
        legal = game.legal_actions()
        if type(alternative_slot) is not int or not 0 <= alternative_slot < len(legal):
            raise ValueError("Alternative slot is outside the recorded legal menu")
        requested = legal[alternative_slot]
        if requested == action:
            raise ValueError("Alternative slot must differ from the played action")
        result["alternative"] = {"action": requested.copy(), "probability": None}
    if model is None or choices is None:
        return result
    result["chosen"]["probability"] = next(c["probability"] for c in choices if c["action"] == action)
    if alternative_slot is None:
        alternative = max((c for c in choices if c["action"] != action), key=lambda c: c["probability"], default=None)
    else:
        if alternative_slot >= len(choices) or choices[alternative_slot]["action"] != requested:
            raise ValueError("Recorded choice is unavailable at that alternative slot")
        alternative = choices[alternative_slot]
    if alternative is None:
        return {**result, "status": "only_action"}
    result["alternative"] = {**alternative, "action": alternative["action"].copy()}
    if result["model"]["type"] == "numpy_tanh_v1":
        return {**result, **model.score_contrast(game, result["chosen"], result["alternative"])}
    if result["model"]["type"] != "linear":
        return {**result, "status": "nonlinear"}

    chosen_row, other_row = game.features(action), game.features(alternative["action"])
    terms = []
    total = Fraction(0)
    try:
        for feature, chosen, other, weight in zip(game.feature_names, chosen_row, other_row, model, strict=True):
            if chosen == other:
                continue
            # Work from the raw engine inputs. A common offset can overflow the
            # individual scores, and opposing terms can cancel across features.
            term = Fraction(weight) * (Fraction(chosen) - Fraction(other))
            total += term
            terms.append(dict(feature=feature, chosen_value=chosen, alternative_value=other,
                              weight=weight, contribution=float(term)))
        gap = float(total)
        display_sum = math.fsum(t["contribution"] for t in terms)
        chosen_p, other_p = result["chosen"]["probability"], alternative["probability"]
        # Check the actual sampler output as well. Straight dot products can
        # round small distinctions away before softmax, even when both are finite.
        observed_gap = math.log(chosen_p) - math.log(other_p)
        same_order = (total > 0) == (chosen_p > other_p) and (total < 0) == (chosen_p < other_p)
        if (same_order
                and math.isclose(gap, observed_gap, rel_tol=1e-12, abs_tol=1e-12)
                and math.isclose(gap, display_sum, rel_tol=1e-12, abs_tol=1e-12)):
            return {**result, "status": "ok", "gap": gap, "terms": terms}
    except (OverflowError, ValueError):
        # An unrepresentable contribution, or a probability rounded to zero.
        pass
    return {**result, "status": "numeric_limit"}


def export_observation(game, sequence):
    observation = action_observation(game)
    # Match the float32 feature matrix exposed by Gymnasium before JSON encoding.
    rows = [array("f", row).tolist() for row in observation["features"]]
    actions = game.legal_actions()
    node_labels = {a["target"]: game.map.nodes[a["target"]]["label"] for a in actions
                   if a["kind"] in ("move", "crawl")}
    exported = {"format": "underhive-observation-v1", "rules_version": game.rules_version,
                "decision": sequence, "side": game.turn, "feature_names": list(game.feature_names),
                "actions": actions, "node_labels": node_labels, "features": rows, "action_mask": observation["action_mask"]}
    if game.recovery and game.recovery["rolls"]:
        # The helper has already rolled. Describe both options before either is kept.
        dice = []
        survives = game.feature_names.index("recovery_survives")
        for action, row in zip(actions, rows):
            roll = game.recovery["rolls"][action["target"]]
            face = game._injury_face(roll)
            if face == "flesh_wound":
                status = "pinned" if row[survives] else "out of action after losing last Toughness"
            else:
                status = "seriously injured" if face == "serious_injury" else "out of action"
            dice.append({"roll": roll, "status": status})
        exported["recovery_dice"] = dice
    return exported


def shot_previews(game, state, legal):
    """Score only legal shots at this cursor, using the verified position and its rules-versioned map."""
    fighters = state["fighters"]
    previews = []
    for action in legal:
        if action["kind"] in ("shoot", "blind_fire"):
            actor, target = fighters[action["fighter"]], fighters[action["target"]]
            threshold = game.shot_hit_target(actor, target, action["kind"], state.get("aimed", False))
            previews.append({**action, "hit_target": threshold, "hit_probability": game.hit_chance(threshold)})
    return previews


def viewer_decisions(game, initial, history):
    state = initial
    result = []
    for record in history:
        frame = {k: record[k] for k in ("state", "event", "legal", "choices") if k in record}
        frame["shots"] = shot_previews(game, state, record["legal"])
        result.append(frame)
        state = record["state"]
    return result


def same_json(known, stored):
    """Compare JSON values while distinguishing booleans from numeric IDs and counts."""
    if isinstance(known, dict):
        return isinstance(stored, dict) and known.keys() == stored.keys() and all(
            same_json(value, stored[key]) for key, value in known.items())
    if isinstance(known, list):
        return isinstance(stored, list) and len(known) == len(stored) and all(
            same_json(a, b) for a, b in zip(known, stored))
    return isinstance(known, bool) == isinstance(stored, bool) and known == stored


@dataclass
class _VerifiedPrefix:
    game: Game
    initial: dict
    rngs: list | None
    models: list
    history: list
    decision_result: dict | None

    def viewer_payload(self, replay):
        reference_side = replay.get("reference_side", 0)
        policies = {"reference" if seat == reference_side else "opponent": {"seat": seat, **model_provenance(model)}
                    for seat, model in enumerate(self.models)}
        legal = self.game.legal_actions()
        state = self.history[-1]["state"] if self.history else self.initial
        return {"initial": self.initial, "decisions": viewer_decisions(self.game, self.initial, self.history),
                "seed": replay["seed"], "opponent": replay["opponent"],
                "reference_side": reference_side, "policy_provenance": policies,
                "rules_version": self.game.rules_version, "complete": self.game.done, "next_legal": legal,
                "next_shots": shot_previews(self.game, state, legal)}


def _verified_prefix(replay, *, keep_history, decision_at=None, capture=None):
    if not isinstance(replay, dict):
        raise ValueError("Expected a replay object")
    decisions = replay.get("decisions")
    if not isinstance(decisions, list) or len(decisions) > MAX_REPLAY_DECISIONS:
        raise ValueError(f"Expected a Stand-Off replay with at most {MAX_REPLAY_DECISIONS} decisions")
    if not isinstance(replay.get("opponent"), str) or not 1 <= len(replay["opponent"]) <= 80:
        raise ValueError("Missing or invalid opponent name")
    seed = match_seed(replay.get("seed"))
    version = replay.get("format")
    checked_side(replay.get("reference_side", 0))
    if type(version) is not int or version not in (1, 2, 3):
        raise ValueError("Unsupported replay format")
    rules = 1 if version == 1 else replay.get("rules_version")
    rngs = None
    models = [None, None]
    if version >= 2:
        schema = feature_names(rules)
        if rules < 2 or replay.get("features") != list(schema):
            raise ValueError("Rules or observation schema differs")
        packed = replay["models"] if version == 3 else replay["weights"]
        if not isinstance(packed, list) or len(packed) != 2:
            raise ValueError("Expected two replay policies")
        models = [rebuild(m, rules) if version == 3 else m for m in packed]
        if version == 2:
            for model in models:
                if not isinstance(model, list):
                    raise ValueError("Expected linear replay weights")
                validate_model(model, rules)
        rngs = [sampler(model, seed, side) for side, model in enumerate(models)]
    game = Game(arena=replay["arena"], seed=seed, rules_version=rules)
    initial = game.snapshot()
    if not same_json(initial, replay["initial"]):
        raise ValueError("Initial state differs")
    history = []
    decision_result = None
    for i, record in enumerate(decisions, 1):
        if game.done:
            raise ValueError(f"Decision {i}: match already ended")
        side = game.turn
        legal = game.legal_actions()
        if checked_side(record["side"]) != side or not same_json(legal, record["legal"]):
            raise ValueError(f"Decision {i}: different acting side or legal choices")
        choices = None
        if version >= 2:
            action, choices = select(game, models[side], rngs[side])
            stored = record["choices"]
            if (not same_json(action, record["action"]) or not isinstance(stored, list) or len(choices) != len(stored)
                    or any(not same_json(a["action"], b["action"]) or type(b["probability"]) not in (int, float)
                           or not math.isclose(a["probability"], b["probability"], rel_tol=1e-12)
                           for a, b in zip(choices, stored))):
                raise ValueError(f"Decision {i}: different policy prediction")
        else:
            action = next((a for a in legal if same_json(a, record["action"])), None)
            if action is None:
                raise ValueError(f"Decision {i}: illegal action")
        if i == decision_at:
            decision_result = capture(game, models[side], choices, action)
        event = game.step(action)
        if not same_json(event, record["event"]):
            raise ValueError(f"Decision {i}: different outcome")
        state = dynamic_state(game.snapshot())
        if not same_json(state, record["state"]):
            raise ValueError(f"Decision {i}: different state")
        if keep_history:
            verified = {"side": side, "action": action, "event": event, "state": state, "legal": legal}
            if choices is not None:
                verified["choices"] = choices
            history.append(verified)
    return _VerifiedPrefix(game, initial, rngs, models, history, decision_result)


def _read_replay(replay, *, keep_history=False, decision_at=None, capture=None):
    try:
        return _verified_prefix(replay, keep_history=keep_history, decision_at=decision_at, capture=capture)
    except (KeyError, TypeError, AttributeError, IndexError, OverflowError) as error:
        raise ValueError("Malformed replay record") from error


def verify_replay(replay, timeline=None):
    prefix = _read_replay(replay, keep_history=timeline is not None)
    if timeline is not None:
        timeline.extend(viewer_decisions(prefix.game, prefix.initial, prefix.history))
    return prefix.game


def _verified_decision(replay, sequence, capture):
    """Capture a pre-action value and return it only after the entire recording verifies."""
    if type(sequence) is not int or sequence < 1:
        raise ValueError("Choose a decision recorded in the replay")
    result = _read_replay(replay, decision_at=sequence, capture=capture).decision_result
    if result is None:
        raise ValueError("Choose a decision recorded in the replay")
    return result


def replay_observation(replay, sequence):
    return _verified_decision(replay, sequence, lambda game, model, choices, action: export_observation(game, sequence))


def replay_breakdown(replay, sequence, alternative_slot=None):
    def capture(game, model, choices, action):
        return score_breakdown(game, model, action, choices, sequence, replay.get("reference_side", 0),
                               replay["opponent"], alternative_slot)

    return _verified_decision(replay, sequence, capture)


def inspect_replay(replay):
    """Re-simulate a local export before handing its timeline to the browser."""
    return _read_replay(replay, keep_history=True).viewer_payload(replay)


def _series_action(action, event, game):
    """Retain the chosen arguments independently of any subsequent dice outcome."""
    target, kind = action["target"], action["kind"]
    result = {**action, "actor_name": game.fighters[action["fighter"]]["name"]}
    if kind in ("move", "crawl"):
        result.update(target_name=game.map.nodes[target]["label"], route=event["route"])
    elif kind in ("shoot", "blind_fire", "recover") and target is not None:
        result["target_name"] = game.fighters[target]["name"]
    elif kind == "choose_injury":
        result["roll"] = event["injuries"][0]["rolls"][target]
    return result


def _fixture_opponents(opponents, models):
    if (not isinstance(opponents, list) or len(opponents) != 2
            or any(not isinstance(p, str) or p == "reference" or p not in models for p in opponents)
            or opponents[0] == opponents[1]):
        raise ValueError("Choose two different installed opponent policies")
    return opponents


def play_fixture(models, opponents, seed, rules_version=CYLINDER_LOS_RULES_VERSION):
    """Four live games sharing an opening seed, two opponents and both seats."""
    match_seed(seed)
    _fixture_opponents(opponents, models)
    games = []
    opening_traces = {}
    differences = []
    for opponent in opponents:
        for side in (0, 1):
            match = Match(opponent, seed, models, reference_side=side, rules_version=rules_version)
            while not match.game.done:
                match.advance(None)
            trace = [(entry["action"], entry["event"]) for entry in match.history]
            if side in opening_traces:
                difference = None
                for decision, (first, second) in enumerate(zip(opening_traces[side], trace), 1):
                    if first[0] != second[0]:
                        pair = (first, second)
                        difference = {"decision": decision, "round": first[1]["round"],
                                      "actions": [_series_action(action, event, match.game) for action, event in pair],
                                      "events": [event["text"] for _, event in pair]}
                        break
                differences.append(difference)
            else:
                opening_traces[side] = trace
            winner = match.game.winner
            games.append({"opponent": opponent, "reference_side": side, "rounds": match.game.round,
                          "winner": None if winner is None else ("reference" if winner == side else "opponent"),
                          "reason": match.game.reason, "decisions": len(match.history)})
    return {"seed": seed, "rules_version": rules_version, "games": games,
            "first_differences": differences}


def _series_equal(left, right):
    # JSON number and boolean types matter for reported integer counts and seats.
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def _series_seed_plan(first, planned):
    match_seed(first)
    if type(planned) is not int or not 1 <= planned <= MAX_SERIES_SEEDS:
        raise ValueError(f"Expected 1 to {MAX_SERIES_SEEDS} planned seeds")
    match_seed(first + planned - 1)
    return range(first, first + planned)


def _series_standings(opponents, fixtures):
    standings = {key: {"wins": 0, "draws": 0, "losses": 0} for key in opponents}
    counts = {"opponent": "wins", None: "draws", "reference": "losses"}
    for fixture in fixtures:
        for game in fixture["games"]:
            standings[game["opponent"]][counts[game["winner"]]] += 1
    return standings


def play_series(models, catalog, opponents, first, planned=1):
    """Play the viewer's fixed-board, both-seat fixtures and return its portable results document."""
    _fixture_opponents(opponents, models)
    seeds = _series_seed_plan(first, planned)
    identity = catalog["series_identity"]
    fixtures = [dict(play_fixture(models, opponents, seed, catalog["rules_version"]), series_identity=identity)
                for seed in seeds]
    return {"format": "underhive-series-v1", "arena": "demo", "rules_version": catalog["rules_version"],
            "lineup": catalog["lineup"], "series_identity": identity, "first_seed": first,
            "planned_seeds": planned, "completed_seeds": len(fixtures),
            "completed_games": sum(len(f["games"]) for f in fixtures), "opponents": opponents,
            "policies": {k: catalog["policy_provenance"][k] for k in ["reference", *opponents]},
            "standings": _series_standings(opponents, fixtures), "fixtures": fixtures}


def _series_policies(recorded, opponents, catalog):
    ids = ["reference", *opponents]
    if not isinstance(recorded, dict) or set(recorded) != set(ids):
        raise ValueError("Expected identities for the Reference and each selected opponent")
    unrecorded = []
    for key in ids:
        observed = recorded[key]
        expected = catalog["policy_provenance"][key].copy()
        if not isinstance(observed, dict):
            raise ValueError(f"Invalid policy metadata for {key}")
        # File names describe the exporting laptop. Copies can be renamed.
        original = observed.copy()
        filename = original.pop("file", None)
        expected.pop("file", None)
        if filename is not None and (not isinstance(filename, str) or not filename or "key" not in original):
            raise ValueError(f"Invalid checkpoint filename or entry for {key}")
        if "key" not in original:
            expected.pop("key", None)
        if original.get("checkpoint_sha256") is None and expected["type"] == "linear":
            # Sessions saved before provenance capture can establish linear model identity
            # through the series signature, but original source packs were not retained.
            if "key" in original or filename is not None:
                raise ValueError(f"Missing recorded checkpoint digest for local file {key}")
            expected["checkpoint_sha256"] = None
            unrecorded.append(key)
        if not _series_equal(original, expected):
            raise ValueError(f"Model or checkpoint provenance differs for {key}")
    return unrecorded


def _series_release(document, rules_version, lineup):
    if not isinstance(document, dict) or document.get("format") != "underhive-series-v1":
        raise ValueError("Expected an underhive-series-v1 results export")
    rules, name = document.get("rules_version"), document.get("lineup")
    if document.get("arena") != "demo" or type(rules) is not int or rules not in EVALUATIONS:
        raise ValueError("Expected the fixed demo arena and a supported rules version")
    if name not in LINEUPS:
        raise ValueError("Unknown series lineup")
    if (lineup is not None and lineup != name) or (rules_version is not None and rules_version != rules):
        raise ValueError("Selected lineup or rules version differs from the series")
    return rules, name


def verify_series(document, rules_version=None, lineup=None, *, participants_only=False, **lineup_options):
    """Replay a portable series using the requested checkpoint files."""
    rules, name = _series_release(document, rules_version, lineup)
    models, catalog = lineup_for(rules, name, **lineup_options)
    return _verify_series_fixtures(document, models, catalog, participants_only=participants_only)


def _verify_series_fixtures(document, models, catalog, *, participants_only=False):
    rules = catalog["rules_version"]
    first, planned = document.get("first_seed"), document.get("planned_seeds")
    seeds = _series_seed_plan(first, planned)
    fixtures = document.get("fixtures")
    if not isinstance(fixtures, list) or not 1 <= len(fixtures) <= planned:
        raise ValueError("Expected at least one completed fixture within the seed plan")
    finished = len(fixtures)
    if not _series_equal([document.get("completed_seeds"), document.get("completed_games")],
                         [finished, 4 * finished]):
        raise ValueError("Completed seed or game count differs from the fixtures")

    recorded_identity = document.get("series_identity")
    if not isinstance(recorded_identity, str) or not re.fullmatch(r"[0-9a-f]{64}", recorded_identity):
        raise ValueError("Expected a lowercase SHA-256 digest for the recorded series identity")
    if not participants_only and recorded_identity != catalog["series_identity"]:
        raise ValueError("Installed checkpoints differ from the recorded series; select matching checkpoint flags")
    opponents = _fixture_opponents(document.get("opponents"), models)
    unrecorded = _series_policies(document.get("policies"), opponents, catalog)
    if participants_only and unrecorded:
        raise ValueError("Participant-only verification requires recorded source pack digests for " +
                         ", ".join(unrecorded))
    for seed, fixture in zip(seeds, fixtures):
        if (not isinstance(fixture, dict) or not _series_equal(fixture.get("seed"), seed)
                or not _series_equal(fixture.get("rules_version"), rules)
                or fixture.get("series_identity") != recorded_identity):
            raise ValueError(f"Expected a fixture from this lineup for seed {seed}, rules v{rules}")
        games = fixture.get("games")
        if not isinstance(games, list) or len(games) != 4:
            raise ValueError(f"Expected four completed games for seed {seed}")
        actual = play_fixture(models, opponents, seed, rules)
        for observed, expected in zip(games, actual["games"]):
            key, side = expected["opponent"], expected["reference_side"]
            if not _series_equal(observed, expected):
                raise ValueError(f"Game differs at seed {seed}, opponent {key}, Reference seat {side}")
        if "first_differences" in fixture:
            recorded = fixture["first_differences"]
            if not isinstance(recorded, list) or len(recorded) != 2:
                raise ValueError(f"Expected two paired decision comparisons for seed {seed}")
            for side, (observed, expected) in enumerate(zip(recorded, actual["first_differences"])):
                # Saved fixtures predating action descriptions have only the event strings.
                if isinstance(observed, dict) and "actions" not in observed and expected is not None:
                    expected = {k: v for k, v in expected.items() if k != "actions"}
                if not _series_equal(observed, expected):
                    raise ValueError(f"First different decision disagrees at seed {seed}, Reference seat {side}")
    if not _series_equal(document.get("standings"), _series_standings(opponents, fixtures)):
        raise ValueError("Opponent win/draw/loss counts differ from the replayed games")
    result = {"completed_games": 4 * finished, "completed_seeds": finished, "planned_seeds": planned,
              "unrecorded_source_packs": unrecorded}
    if participants_only:
        result["verification_scope"] = "participants_only"
    return result


class ApiError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


class UnrecordedPolicyDraw(ValueError):
    def __init__(self, same_draw):
        super().__init__("This replay has no recorded policy identity or probabilities")
        self.same_draw = same_draw


class Server(ThreadingHTTPServer):
    def __init__(self, address, rules_version=LIVE_RULES_VERSION, lineup="tiers", checkpoint=None, policy_key=None,
                 *, reference_checkpoint=None, reference_key=None, add_opponents=()):
        self.rules_version = rules_version
        self.models, self.catalog = lineup_for(rules_version, lineup, checkpoint, policy_key,
                                              reference_checkpoint=reference_checkpoint, reference_key=reference_key,
                                              add_opponents=add_opponents)
        # Keep each running viewer paired with the engine loaded by that server.
        # Later iterations can start on another port without changing an open demo.
        self.assets = load_viewer(ROOT / "web")
        self.matches = OrderedDict()
        self.lock = Lock()
        super().__init__(address, Handler)

    def check_series_identity(self, data):
        if "series_identity" in data and data["series_identity"] != self.catalog["series_identity"]:
            raise ApiError(HTTPStatus.CONFLICT,
                           "This series belongs to a different lineup. Start a new series with the current lineup.")

    def check_selected_policies(self, data, opponents):
        if "policies" in data:
            try:
                _series_policies(data["policies"], opponents, self.catalog)
            except ValueError as error:
                raise ApiError(HTTPStatus.CONFLICT, str(error)) from error

    def series_fixture(self, data):
        self.check_series_identity(data)
        opponents = _fixture_opponents(data.get("opponents"), self.models)
        self.check_selected_policies(data, opponents)
        fixture = play_fixture(self.models, opponents, data.get("seed"), self.rules_version)
        return {**fixture, "series_identity": self.catalog["series_identity"]}

    def add_match(self, data):
        self.check_series_identity(data)
        opponent = data.get("opponent")
        if opponent not in [p["id"] for p in self.catalog["opponents"]]:
            raise ValueError("Select a listed opponent")
        self.check_selected_policies(data, [opponent])
        seed = match_seed(data["seed"]) if "seed" in data else secrets.randbits(48)
        match = Match(opponent, seed, self.models, reference_side=data.get("reference_side", 0),
                      rules_version=self.rules_version)
        return self.retain(match)

    def retain(self, match):
        with self.lock:
            self.matches[match.id] = match
            if len(self.matches) > 32:
                self.matches.popitem(last=False)
        return match

    def replay_comparison(self, replay, sequence, policy, expected_sha):
        installed = self.catalog["policy_provenance"].get(policy)
        if installed is None:
            raise ValueError("Select a listed installed policy")
        if expected_sha != installed["model_sha256"]:
            raise ApiError(409, "The selected installed model changed. Refresh the arena and reopen the replay.")

        def compare(game, actor, recorded_choices, action):
            if actor is None or not recorded_choices:
                # Return this limitation only after the remaining archive verifies.
                return {"same_draw": {"status": "unknown", "uniform": None,
                                      "original_action": action, "alternative_action": None}}
            if game.rules_version != self.rules_version:
                raise ValueError("The recording and installed policies require the same rules version")
            recorded = model_provenance(actor)
            if (recorded["type"], recorded["model_sha256"]) == (installed["type"], expected_sha):
                raise ValueError("Select weights different from the recorded acting policy")
            comparison = compare_same_draw(game, actor, self.models[policy], replay["seed"],
                                           replay["decisions"][:sequence - 1], action)
            return {"sequence": sequence, "policy": policy, "side": game.turn,
                    "recorded": recorded, "installed": installed, **comparison}

        result = _verified_decision(replay, sequence, compare)
        if result["same_draw"]["status"] == "unknown":
            raise UnrecordedPolicyDraw(result["same_draw"])
        return result

    def replay_request(self, replay, *, continue_live=False):
        prefix = _read_replay(replay, keep_history=True)
        match = None
        if (not prefix.game.done and replay["format"] >= 2 and prefix.game.rules_version == self.rules_version
                and any(p["id"] == replay["opponent"] for p in self.catalog["opponents"])):
            candidate = Match(replay["opponent"], replay["seed"], self.models, arena=replay["arena"],
                              reference_side=replay.get("reference_side", 0), rules_version=self.rules_version)
            expected = candidate.replay()
            pack_key = "models" if expected["format"] == 3 else "weights"
            if expected["format"] == replay["format"] and expected[pack_key] == replay.get(pack_key):
                match = candidate
        if not continue_live:
            return {**prefix.viewer_payload(replay), "can_continue": match is not None}
        if match is None:
            raise ValueError("Continue a partial replay with the same rules and installed checkpoints")
        # Reuse only independently reconstructed history and RNG streams. The
        # newly allocated live match still owns the installed model objects.
        match.game = prefix.game
        match.initial = prefix.initial
        match.rngs = prefix.rngs
        match.history = prefix.history
        return self.retain(match).resume()

    def match(self, key):
        with self.lock:
            if key not in self.matches:
                raise ApiError(404, "Match expired. Start another battle.")
            self.matches.move_to_end(key)
            return self.matches[key]


def load_viewer(root):
    return {p.relative_to(root).as_posix(): (p.read_bytes(), STATIC_TYPES[p.suffix])
            for p in root.rglob("*") if p.is_file() and p.suffix in STATIC_TYPES}


def _alternative_slot(query):
    slots = parse_qs(query, keep_blank_values=True).get("alternative_slot")
    if slots is None:
        return None
    if len(slots) != 1 or not re.fullmatch(r"0|[1-9][0-9]*", slots[0]):
        raise ValueError("Specify one zero-based integer alternative_slot")
    # Compare the length before parsing arbitrary-size integers from HTTP.
    if len(slots[0]) > 16:
        raise ValueError("Alternative slot is outside the recorded legal menu")
    return int(slots[0])


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, status, body, content_type, filename=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)

    def respond(self, data, status=200, filename=None):
        self.send_bytes(status, json.dumps(data, allow_nan=False).encode(), "application/json", filename)

    def request_body(self, limit=2048):
        size = int(self.headers.get("Content-Length", 0))
        if not 0 <= size <= limit:
            raise ApiError(413, "Invalid request size")
        try:
            data = json.loads(self.rfile.read(size) or b"{}")
        except RecursionError as error:
            raise ValueError("JSON nesting is too deep") from error
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        return data

    def serve_request(self):
        url = urlsplit(self.path)
        parts = url.path.strip("/").split("/")
        if self.command == "GET":
            if parts == ["api", "policies"]:
                return self.respond(self.server.catalog)
            if parts == ["api", "arena"]:
                return self.respond(Game(arena="demo", seed=0, rules_version=self.server.rules_version).snapshot())
            if len(parts) == 3 and parts[:2] == ["api", "matches"]:
                return self.respond(self.server.match(parts[2]).resume())
            if len(parts) == 4 and parts[:2] == ["api", "matches"] and parts[3] == "replay":
                match = self.server.match(parts[2])
                return self.respond(match.replay(), filename=f"stand-off-{match.seed}.json")
            if (len(parts) == 6 and parts[:2] == ["api", "matches"]
                    and parts[3] == "decisions" and parts[5] in ("compare", "observation", "breakdown")):
                match = self.server.match(parts[2])
                sequence = int(parts[4])
                if parts[5] == "breakdown":
                    return self.respond(match.breakdown(sequence, _alternative_slot(url.query)))
                if parts[5] == "observation":
                    return self.respond(export_observation(match.before_decision(sequence), sequence),
                                        filename=f"decision-{match.seed}-{sequence}.json")
                policy = parse_qs(url.query).get("policy", [""])[0]
                return self.respond(match.compare(sequence, policy, self.server.models))
            if parts == [""]:
                parts = ["index.html"]
            asset = self.server.assets.get("/".join(parts))
            if asset is not None:
                return self.send_bytes(200, *asset)
        if self.command == "POST":
            if parts == ["api", "series", "verify"]:
                document = self.request_body(limit=MAX_SERIES_BYTES)
                catalog = self.server.catalog
                _series_release(document, catalog["rules_version"], catalog["lineup"])
                return self.respond(_verify_series_fixtures(document, self.server.models, catalog))
            if parts == ["api", "series", "fixture"]:
                return self.respond(self.server.series_fixture(self.request_body(limit=MAX_SERIES_BYTES)))
            if (len(parts) == 5 and parts[:3] == ["api", "replays", "decisions"]
                    and parts[4] in ("compare", "observation", "breakdown")):
                sequence = int(parts[3])
                replay = self.request_body(limit=MAX_REPLAY_BYTES)
                if parts[4] == "breakdown":
                    return self.respond(replay_breakdown(replay, sequence, _alternative_slot(url.query)))
                if parts[4] == "compare":
                    query = parse_qs(url.query)
                    policy = query.get("policy", [""])[0]
                    expected_sha = query.get("model_sha256", [""])[0]
                    return self.respond(self.server.replay_comparison(replay, sequence, policy, expected_sha))
                observation = replay_observation(replay, sequence)
                return self.respond(observation, filename=f"decision-{replay['seed']}-{sequence}.json")
            if len(parts) == 3 and parts[:2] == ["api", "replays"] and parts[2] in ("inspect", "continue"):
                continuation = parts[2] == "continue"
                return self.respond(self.server.replay_request(self.request_body(limit=MAX_REPLAY_BYTES),
                                                               continue_live=continuation),
                                    201 if continuation else 200)
            if parts == ["api", "matches"]:
                return self.respond(self.server.add_match(self.request_body()).start(), 201)
            if len(parts) == 4 and parts[:2] == ["api", "matches"] and parts[3] == "step":
                match = self.server.match(parts[2])
                return self.respond(match.advance(self.request_body().get("after")))
        raise ApiError(HTTPStatus.NOT_FOUND, "Unknown endpoint")

    def handle_request(self):
        try:
            self.serve_request()
        except ApiError as error:
            self.respond({"error": error.message}, error.status)
        except UnrecordedPolicyDraw as error:
            self.respond({"error": str(error), "same_draw": error.same_draw}, 400)
        except (ValueError, UnicodeError) as error:
            self.respond({"error": str(error)}, 400)
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_GET = do_POST = handle_request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, help="Listen on this loopback port (0 chooses a free port; default: try 8000)")
    parser.add_argument("--lineup", choices=(*LINEUPS, "exhibition", "training-stages"),
                        help="tiers (default): three difficulties; scales: five settings of one Veteran policy; "
                             "exhibition: the released Gym player against those five settings (Gym ZIP, NumPy); "
                             "training-stages: initial, halfway and final Gym opponents (Gym ZIP, NumPy); "
                             "midpoints: five study policies; gym: external learner; legacy: original pack")
    parser.add_argument("--checkpoint", type=Path, metavar="PACK.json",
                        help="add a local linear or Gym actor checkpoint (use --play local for a terminal game)")
    parser.add_argument("--policy-key", help="linear policy name or Gym replica:stage; required for multiple entries")
    parser.add_argument("--add-opponent", dest="add_opponents", action="append", nargs="+", default=[], metavar="ARG",
                        help="NAME PATH [KEY] adds a named local checkpoint for play, comparison or series; repeat for more")
    parser.add_argument("--reference-checkpoint", type=Path, metavar="PACK.json",
                        help="use a local linear or Gym checkpoint as the Reference for every opponent")
    parser.add_argument("--reference-key", help="select the policy name or Gym replica:stage in the Reference pack")
    parser.add_argument("--rules-version", type=int, choices=tuple(EVALUATIONS),
                        help="rules for the live server or headless game")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", type=Path, metavar="REPLAY.json")
    mode.add_argument("--verify-series", type=Path, metavar="SERIES.json",
                      help="rerun completed series fixtures with the recorded lineup and selected local checkpoints")
    parser.add_argument("--participants-only", action="store_true",
                        help="with --verify-series, verify the three participants and fixtures without requiring "
                             "unused installed checkpoints")
    parser.add_argument("--observation", type=int, metavar="N",
                        help="with --verify, export the public Gymnasium observation before decision N")
    mode.add_argument("--play", metavar="OPPONENT", help="play a complete live match in the terminal")
    mode.add_argument("--series", nargs=2, metavar=("OPPONENT_A", "OPPONENT_B"),
                      help="play both opponents against Reference from both seats and export the series as JSON")
    mode.add_argument("--calibrate", metavar="OPPONENT", help="measure opponent outright wins on the fixed arena "
                      "from both deployments; requires --seed and --seeds")
    parser.add_argument("--target-band", nargs=2, type=float, metavar=("LOW", "HIGH"),
                        help="with --calibrate, compare a 95%% seed-block Hoeffding interval to this probability band")
    parser.add_argument("--seed", type=int, help="match seed for --play or first seed for --series or --calibrate")
    parser.add_argument("--seeds", type=int, metavar="COUNT", help="number of consecutive seeds for --calibrate or --series (series default 1)")
    parser.add_argument("--arena", help="layout for --play, e.g. demo or workshop-v1-27")
    parser.add_argument("--reference-side", type=int, choices=(0, 1), help="start Reference on west (0) or east (1)")
    parser.add_argument("--output", type=Path, metavar="FILE.json", help="write a new replay, observation, series or calibration file")
    args = parser.parse_args()
    if args.lineup in ("exhibition", "training-stages"):
        preset = args.lineup
        base = "gym" if preset == "training-stages" else "scales"
        from external_lineup import CHECKPOINT_SHA256, REPLICA_SEED, RESULTS
        if args.rules_version not in (None, 5):
            parser.error(f"The {preset} lineup requires rules v5")
        if args.reference_checkpoint is not None or args.reference_key is not None:
            parser.error(f"The {preset} lineup has a fixed player. Use --lineup {base} to supply your own Reference.")
        pack = RESULTS / "actors.json"
        if not pack.is_file():
            parser.error("The exhibition player is included in stand-off-demo-gym.zip. "
                         "Extract that archive or use --lineup scales with the standard Reference.")
        try:
            if hashlib.sha256(pack.read_bytes()).hexdigest() != CHECKPOINT_SHA256:
                parser.error("The exhibition player pack differs from the release. Restore it from stand-off-demo-gym.zip.")
        except OSError as error:
            parser.error(f"Could not read the exhibition player: {error}")
        if preset == "training-stages":
            midpoint = RESULTS.parent / "training_stages/results/midpoint.json"
            try:
                midpoint_hash = hashlib.sha256(midpoint.read_bytes()).hexdigest()
            except OSError as error:
                parser.error(f"Restore the halfway checkpoint from stand-off-demo-gym.zip: {error}")
            if midpoint_hash != "c73ad260f8bdb7f235961fd40247ffc48d01746624ac0b480463818c84c94e3e":
                parser.error("The halfway checkpoint differs from the release. Restore it from stand-off-demo-gym.zip.")
            args.add_opponents.insert(0, ["Halfway", str(midpoint), f"{REPLICA_SEED}:trained"])
        args.lineup, args.rules_version = base, 5
        args.reference_checkpoint, args.reference_key = pack, f"{REPLICA_SEED}:trained"
    if args.policy_key is not None and args.checkpoint is None:
        parser.error("--policy-key requires --checkpoint")
    if args.reference_key is not None and args.reference_checkpoint is None:
        parser.error("--reference-key requires --reference-checkpoint")
    if args.participants_only and not args.verify_series:
        parser.error("--participants-only requires --verify-series")
    if args.verify and (args.checkpoint or args.reference_checkpoint or args.add_opponents):
        parser.error("--verify uses the weights embedded in the replay")
    if args.observation is not None and not args.verify:
        parser.error("--observation requires --verify REPLAY.json")
    if args.output and not (args.play or args.series or args.calibrate) and args.observation is None:
        parser.error("--output requires --play, --series, --calibrate or --verify with --observation")
    if args.calibrate == "":
        parser.error("--calibrate requires an opponent name")
    if args.target_band is not None and not args.calibrate:
        parser.error("--target-band requires --calibrate")
    if args.calibrate and (args.seed is None or args.seeds is None):
        parser.error("--calibrate requires both --seed and --seeds")
    if args.seeds is not None and not (args.series or args.calibrate):
        parser.error("--seeds requires --series or --calibrate")
    if args.seed is not None and not (args.play or args.series or args.calibrate):
        parser.error("--seed requires --play, --series or --calibrate")
    if not args.play and (args.arena is not None or args.reference_side is not None):
        parser.error("--arena and --reference-side require --play; series and calibration use the fixed demo arena and both seats")
    if (args.series or args.calibrate) and args.port is not None:
        parser.error("--port is for the viewer server and cannot be used with --series or --calibrate")
    if args.verify:
        try:
            with args.verify.open("rb") as source:
                raw = source.read(MAX_REPLAY_BYTES + 1)
            if len(raw) > MAX_REPLAY_BYTES:
                raise ValueError(f"Replay exceeds the {MAX_REPLAY_BYTES} byte limit")
            replay = json.loads(raw)
            if args.observation is not None:
                observation = replay_observation(replay, args.observation)
                if args.output:
                    with args.output.open("x") as out:
                        json.dump(observation, out, allow_nan=False)
                        out.write("\n")
                    print(f"Saved the observation before decision {args.observation} to {args.output}")
                else:
                    print(json.dumps(observation, allow_nan=False))
                return
            verify_replay(replay)
        except (OSError, ValueError, RecursionError) as error:
            parser.exit(1, f"Could not verify replay: {error}\n")
        print(f"Verified {len(replay['decisions'])} decisions from seed {replay['seed']}.")
        return
    lineup_options = dict(checkpoint=args.checkpoint, policy_key=args.policy_key,
                          reference_checkpoint=args.reference_checkpoint, reference_key=args.reference_key,
                          add_opponents=args.add_opponents)
    if args.verify_series:
        try:
            with args.verify_series.open("rb") as source:
                raw = source.read(MAX_SERIES_BYTES + 1)
            if len(raw) > MAX_SERIES_BYTES:
                raise ValueError(f"Series exceeds the {MAX_SERIES_BYTES} byte limit")
            summary = verify_series(json.loads(raw), args.rules_version, args.lineup,
                                    participants_only=args.participants_only, **lineup_options)
        except (OSError, ValueError, RecursionError) as error:
            parser.exit(1, f"Could not verify series: {error}\n")
        print(f"Verified {summary['completed_games']} games in {summary['completed_seeds']} of "
              f"{summary['planned_seeds']} planned seeds.")
        if args.participants_only:
            print("Verified all three participant models and source pack digests. The full lineup was not verified.")
        if summary["unrecorded_source_packs"]:
            print("Source pack digests were unrecorded for " + ", ".join(summary["unrecorded_source_packs"]) +
                  ". Model fingerprints matched.")
        return
    args.rules_version = args.rules_version or LIVE_RULES_VERSION
    args.lineup = args.lineup or "tiers"
    if args.play or args.series or args.calibrate:
        try:
            models, catalog = lineup_for(args.rules_version, args.lineup, **lineup_options)
        except ValueError as error:
            parser.error(str(error))
    if args.calibrate:
        from calibration import evaluate
        try:
            if args.output and args.output.exists():
                raise FileExistsError(f"Output already exists: {args.output}")
            if args.seeds < 1:
                raise ValueError("Choose at least one seed")
            first, last = match_seed(args.seed), match_seed(args.seed + args.seeds - 1)
            opponent = catalog.get("local_opponent", "local") if args.calibrate == "local" else args.calibrate
            report = evaluate(models, catalog, opponent, range(first, last + 1), args.target_band)
            result = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if args.output:
                with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(result)
                print(f"Saved calibration for {report['pooled']['games']} games to {args.output}")
            else:
                print(result, end="")
        except (OSError, ValueError) as error:
            parser.exit(1, f"Could not calibrate opponent: {error}\n")
        return
    if args.series:
        try:
            if args.output and args.output.exists():
                raise FileExistsError(f"Output already exists: {args.output}")
            first = secrets.randbits(48) if args.seed is None else args.seed
            planned = 1 if args.seeds is None else args.seeds
            if "local" in args.series and "local_opponent" not in catalog:
                raise ValueError("The local opponent requires --checkpoint")
            opponents = [catalog["local_opponent"] if key == "local" else key for key in args.series]
            report = play_series(models, catalog, opponents, first, planned)
            result = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if len(result.encode("utf-8")) > MAX_SERIES_BYTES:
                raise ValueError(f"Series exceeds the {MAX_SERIES_BYTES} byte verifier limit")
            if args.output:
                with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(result)
                print(f"Saved {report['completed_games']} games to {args.output}")
            else:
                print(result, end="")
        except (OSError, ValueError) as error:
            parser.exit(1, f"Could not run series: {error}\n")
        return
    if args.play:
        if args.play == "local" and args.checkpoint:
            args.play = catalog["local_opponent"]
        names = [p["id"] for p in catalog["opponents"]]
        if args.play not in names:
            parser.error("Choose an opponent from " + ", ".join(names))
        try:
            seed = secrets.randbits(48) if args.seed is None else match_seed(args.seed)
            try:
                match = Match(args.play, seed, models, arena=args.arena or "demo", reference_side=args.reference_side or 0,
                              rules_version=args.rules_version)
            except KeyError as error:
                raise ValueError(f"Unknown arena {args.arena!r}") from error
            label = next(row["label"] for row in catalog["opponents"] if row["id"] == args.play)
            print(f"Reference vs {label} | {match.initial['arena']} | seed {seed}")
            while not match.game.done:
                frame = match.advance(None)
                event = frame["event"]
                print(f"{frame['sequence']:3}. R{event['round']:02}  {event['text']}")
            result = ("Draw" if match.game.winner is None else
                      ("Reference wins" if match.game.winner == match.reference_side else label + " wins"))
            print(f"{result} ({match.game.reason})")
            if args.output:
                with args.output.open("x") as stream:
                    json.dump(match.replay(), stream, allow_nan=False)
                    stream.write("\n")
        except (OSError, ValueError) as error:
            parser.exit(1, f"Could not finish match or save replay: {error}\n")
        return
    port = 8000 if args.port is None else args.port
    if not 0 <= port <= 65535:
        parser.error("Choose a port between 0 and 65535")
    try:
        try:
            server = Server(("127.0.0.1", port), args.rules_version, args.lineup, **lineup_options)
        except OSError as error:
            if error.errno != errno.EADDRINUSE:
                raise
            if args.port is not None:
                parser.error(f"Port {port} is already in use. Use --port 0 to choose a free port.")
            server = Server(("127.0.0.1", 0), args.rules_version, args.lineup, **lineup_options)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    with server:
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
