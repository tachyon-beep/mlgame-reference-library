"""Play the preregistered Gym confidence-scale matches using the exported checkpoints."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache, partial
import hashlib
import json
from multiprocessing import get_context
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

import numpy as np

from demo import Match
from engine import Game, feature_names
from experiments.external_gym.actor import load_actor
from experiments.policy_scale_v5.run import FIELDS, SCALES
from experiments.workshop_v2_tiers.validate_tiers import digest, score_char, state_digest, write_csv
from external_lineup import CHECKPOINT_SHA256, RESULTS, load_lineup
from gym_env import action_observation
from policy import choose, distribution
from policy_packs import policy_path
from scale_checkpoint import scale_checkpoint
from spectator_policies import local_checkpoint, model_provenance, sampler
from train import save


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROTOCOL_SHA256 = "482eb0baf360758668e2810c2e176e7d727b8e339ea4b7647ae6c962e7162818"
SOURCE = RESULTS / "actors.json"
REPLICA = 516101
KEY = f"{REPLICA}:trained"
DEMO_START = 914370000
WORKSHOP_START = 914371000
LIVE_SEEDS = {DEMO_START, DEMO_START + 511, WORKSHOP_START, WORKSHOP_START + 383}


def schedule():
    for i in range(512):
        yield "demo", DEMO_START + i
    for layout in range(24):
        for j in range(16):
            yield f"workshop-v2-{73421000 + layout}", WORKSHOP_START + 16 * layout + j


def pack_name(scale):
    return f"gym-scale-{scale}.json"


def prepare(output):
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256 or digest(SOURCE) != CHECKPOINT_SHA256:
        raise ValueError("The source checkpoint or the registered protocol changed")
    installed, _ = load_lineup()
    source = installed["trained"].descriptor()
    matrix, bias, coefficients = source["parameters"]
    pack_dir = output / "checkpoints"
    pack_dir.mkdir(parents=True, exist_ok=True)
    entries = {}
    with TemporaryDirectory(dir=pack_dir) as fresh:
        for scale in SCALES:
            path = Path(fresh) / pack_name(scale)
            info = scale_checkpoint(SOURCE, path, scale=float(scale), policy_key=KEY)
            model, entry = local_checkpoint(path, None, 5)
            actual = model.descriptor()
            expected = [matrix, bias, [float(scale) * w for w in coefficients]]
            if (actual["parameters"] != expected or actual["parameters_sha256"] != info["output_model_sha256"]
                    or info["source_model_sha256"] != source["parameters_sha256"] or entry["checkpoint"]["key"] != KEY
                    or info["output_file_sha256"] != digest(path)):
                raise ValueError(f"Scaling or checkpoint round trip failed at {scale}")
            if scale == "1" and actual["parameters_sha256"] != source["parameters_sha256"]:
                raise ValueError("The unit-scale parameters must exactly reproduce the installed trained actor")
            entries[scale] = {**info, "local_id": entry["id"], "path": f"checkpoints/{path.name}"}
            path.replace(pack_dir / path.name)
    return entries


@lru_cache(maxsize=1)
def models(pack_dir):
    """Workers only load the actual format-1 exports; no coefficient scaling occurs during play."""
    installed, _ = load_lineup()
    local_models = {}
    independent = {}
    for key in SCALES:
        path = pack_dir / pack_name(key)
        model, entry = local_checkpoint(path, None, 5)
        local_models[key] = model, entry["id"]
        independent[key] = load_actor(path, REPLICA, "trained", expected_sha256=entry["checkpoint"]["file_sha256"])
    return installed["reference"], local_models, independent


def play_fixture(fixture, *, pack_dir):
    arena, seed = fixture
    reference, actors, raw = models(pack_dir)
    rows, checks = [], []
    for scale in SCALES:
        actor, local_id = actors[scale]
        for ref in (0, 1):
            seats = (reference, actor) if ref == 0 else (actor, reference)
            rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
            game = Game(arena, seed, rules_version=5)
            live = None
            uniform_decisions = 0
            if seed in LIVE_SEEDS:
                live = Match(local_id, seed, {"reference": reference, local_id: actor},
                             arena=arena, reference_side=ref, rules_version=5)
                if game.snapshot() != live.initial:
                    raise RuntimeError("Different starting states in the spectator")
                actor_rng = np.random.default_rng(8 * seed + 1 + (1 - ref))
                trace = hashlib.sha256()
            while not game.done:
                side = game.turn
                if side == ref:
                    action = choose(game, reference, rngs[side])
                    if live:
                        choices = distribution(game, reference)
                else:
                    action, choices = actor.decision(game, rngs[side])
                    if scale == "0":
                        if any(c["probability"] != 1 / len(choices) for c in choices):
                            raise RuntimeError("A legal action had a nonuniform zero-scale probability")
                        uniform_decisions += 1
                    if live:
                        # Check independently through the original Gym actor with the masked float32 observation.
                        obs = action_observation(game)
                        obs["features"] = np.asarray(obs["features"], dtype=np.float32)
                        index = raw[scale].draw(obs, actor_rng)
                        if action != game.legal_actions()[index]:
                            raise RuntimeError("The checkpoint actor and spectator sampled different actions")
                event = game.step(action)
                if live:
                    frame = live.advance(None)
                    if (frame["choices"] != choices or live.history[-1]["action"] != action
                            or frame["event"] != event or frame["state"] != game.snapshot()):
                        raise RuntimeError(f"Live mismatch in {(arena, seed, scale, ref)} at {frame['sequence']}")
                    trace.update(json.dumps([action, event], sort_keys=True, separators=(",", ":")).encode() + b"\n")
            row = dict(arena=arena, seed=seed, scale=scale, reference_side=ref, outcome=score_char(game.winner, ref))
            rows.append((row, uniform_decisions))
            if live:
                if not live.game.done or live.advance(None)["event"] is not None:
                    raise RuntimeError("Spectator did not finish with the primary simulation")
                checks.append({**row, "local_id": local_id, "decisions": len(live.history),
                               "gym_decisions": sum(r["side"] != ref for r in live.history),
                               "action_event_sha256": trace.hexdigest(), "terminal_state_sha256": state_digest(game)})
    return rows, checks


def run(output, workers):
    entries = prepare(output)
    jobs = partial(play_fixture, pack_dir=(output / "checkpoints").resolve())
    rows, checks = [], []
    uniform = 0
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
        for i, (results, live) in enumerate(pool.map(jobs, schedule(), chunksize=2), 1):
            for row, count in results:
                rows.append(row)
                uniform += count
            checks.extend(live)
            if i % 128 == 0:
                print(f"{len(rows):,} of 8,960 games complete", flush=True)
    if len(rows) != 8960 or len(checks) != 40 or uniform == 0:
        raise RuntimeError("The number of scheduled fixtures or endpoint verifications differs from registration")
    ledger = output / "matches.csv"
    tmp = ledger.with_suffix(".csv.tmp")
    write_csv(tmp, rows, FIELDS)
    tmp.replace(ledger)
    save(output / "reconciliation.json", checks)
    files = [
        HERE / "protocol.rst", Path(__file__).resolve(), SOURCE, RESULTS / "evaluation.json", policy_path(5),
        *[ROOT / name for name in ("scale_checkpoint.py", "demo.py", "engine.py", "workshop.py", "policy.py",
                                   "policy_packs.py", "spectator_policies.py", "external_lineup.py", "gym_env.py",
                                   "train.py", "experiments/external_gym/actor.py", "experiments/policy_scale_v5/run.py",
                                   "experiments/workshop_v2_tiers/validate_tiers.py")],
    ]
    reference = load_lineup()[0]["reference"]
    save(output / "provenance.json", {
        "protocol_commit": "fed80d9", "rules_version": 5, "source_key": KEY, "features": list(feature_names(5)),
        "python": platform.python_version(), "numpy": np.__version__,
        "source_file_sha256": {str(path.relative_to(ROOT)): digest(path) for path in files},
        "reference_model_sha256": model_provenance(reference)["model_sha256"], "checkpoints": entries,
        "outcome_perspective": "scaled Gym actor", "outcome_codes": {"W": "win", "D": "draw", "L": "loss"},
        "games": len(rows), "matched_map_seeds": len(rows) // (len(SCALES) * 2),
        "uniform_actor_decisions_checked": uniform,
        "live_games_compared": len(checks), "live_decisions_compared": sum(c["decisions"] for c in checks),
        "independent_gym_decisions_compared": sum(c["gym_decisions"] for c in checks),
        "matches_sha256": digest(ledger), "reconciliation_sha256": digest(output / "reconciliation.json"),
        "reproduce": "OPENBLAS_NUM_THREADS=1 python -m experiments.gym_scale_v5.run --workers 2",
    })
    print(f"Verified {len(checks)} live games. Ledger SHA-256 {digest(ledger)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--workers", choices=(1, 2), type=int, default=2)
    args = parser.parse_args()
    run(args.output, args.workers)
