"""Play the registered v5 confidence-scale fixtures and cross-check the live spectator."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from multiprocessing import get_context
import hashlib
import json
from pathlib import Path

from calibrated_lineup import STUDY, load_lineup
from demo import Match
from engine import Game, feature_names
from experiments.workshop_v2_tiers.validate_tiers import digest, score_char, state_digest, write_csv
from policy import choose
from policy_packs import policy_path
from spectator_policies import local_checkpoint, model_provenance, sampler
from train import save


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROTOCOL_SHA256 = "0ccd82892d9611bc115237676582627e4f8b8e0403aff2b0afc4ede15e76653d"
SCALES = ("0", "0.25", "0.5", "0.75", "1")
FIELDS = ("arena", "seed", "scale", "reference_side", "outcome")
FIRST_DEMO = 913760000
FIRST_WORKSHOP = 913761000
LIVE_SEEDS = {FIRST_DEMO, FIRST_DEMO + 511, FIRST_WORKSHOP, FIRST_WORKSHOP + 383}


@lru_cache(maxsize=1)
def models():
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256:
        raise ValueError("The protocol differs from the registered confidence-scale study")
    released, _ = load_lineup()
    return {"reference": released["reference"], **{
        scale: tuple(float(scale) * weight for weight in released["veteran"]) for scale in SCALES
    }}


def fixtures():
    for i in range(512):
        yield "demo", FIRST_DEMO + i
    for layout in range(24):
        for j in range(16):
            yield f"workshop-v2-{73421000 + layout}", FIRST_WORKSHOP + 16 * layout + j


def play_fixture(fixture):
    """Keep both seats and all five scales together; the RNG is seat- and match-specific."""
    arena, seed = fixture
    rows, checks = [], []
    policies = models()
    for scale in SCALES:
        for ref in (0, 1):
            seats = (policies["reference"], policies[scale])
            if ref == 1:
                seats = seats[::-1]
            rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
            game = Game(arena=arena, seed=seed, rules_version=5)
            live = None
            if seed in LIVE_SEEDS:
                live = Match(scale, seed, policies, arena=arena, reference_side=ref, rules_version=5)
                trace = hashlib.sha256()
                if live.initial != game.snapshot():
                    raise RuntimeError(f"Different initial states for {(arena, seed, scale, ref)}")
            while not game.done:
                side = game.turn
                if live is not None:
                    menu = game.legal_actions()
                action = choose(game, seats[side], rngs[side])
                event = game.step(action)
                if live is not None:
                    frame = live.advance(None)
                    if (frame["legal"] != menu or live.history[-1]["action"] != action
                            or frame["event"] != event or frame["state"] != game.snapshot()):
                        raise RuntimeError(f"Live mismatch for {(arena, seed, scale, ref)} at {frame['sequence']}")
                    trace.update(json.dumps([action, event], sort_keys=True, separators=(",", ":")).encode() + b"\n")
            outcome = score_char(game.winner, ref)
            row = dict(arena=arena, seed=seed, scale=scale, reference_side=ref, outcome=outcome)
            rows.append(row)
            if live is not None:
                if not live.game.done or live.advance(None)["event"] is not None:
                    raise RuntimeError(f"Different terminal status for {(arena, seed, scale, ref)}")
                checks.append({**row, "decisions": len(live.history), "action_event_sha256": trace.hexdigest(),
                               "terminal_state_sha256": state_digest(game)})
    return rows, checks


def export_policies(output, policies):
    """Use the same format-1 pack and per-entry identifiers accepted by demo --checkpoint."""
    path = output / "policies.json"
    save(path, {"format": 1, "rules_version": 5, "features": list(feature_names(5)),
                "policies": {s: {"weights": list(policies[s])} for s in SCALES}})
    hashes = {}
    for scale in SCALES:
        loaded, info = local_checkpoint(path, scale, 5)
        expected = model_provenance(policies[scale])["model_sha256"]
        if loaded != policies[scale] or info["checkpoint"]["model_sha256"] != expected:
            raise RuntimeError(f"Exported model differs from evaluated coefficients for scale {scale}")
        hashes[scale] = expected
    return hashes


def run(output, workers):
    policies = models()
    rows, checks = [], []
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
        for completed, (batch, verified) in enumerate(pool.map(play_fixture, fixtures(), chunksize=4), 1):
            rows.extend(batch)
            checks.extend(verified)
            if completed % 128 == 0:
                print(f"{len(rows):,} of 8,960 games complete", flush=True)
    if len(rows) != 8960 or len(checks) != 40:
        raise RuntimeError("The completed fixture or live-check count differs from the protocol")
    output.mkdir(parents=True, exist_ok=True)
    ledger = output / "matches.csv"
    temporary = ledger.with_suffix(".csv.tmp")
    write_csv(temporary, rows, FIELDS)
    temporary.replace(ledger)
    save(output / "reconciliation.json", checks)
    scaled_hashes = export_policies(output, policies)
    sources = [HERE / "protocol.rst", Path(__file__).resolve(), ROOT / "engine.py", ROOT / "workshop.py",
               ROOT / "policy.py", ROOT / "policy_packs.py", ROOT / "calibrated_lineup.py",
               ROOT / "spectator_policies.py", ROOT / "demo.py", ROOT / "train.py",
               ROOT / "experiments/workshop_v2_tiers/validate_tiers.py", policy_path(5),
               STUDY / "results/policies.json"]
    save(output / "provenance.json", {
        "protocol_commit": "41136fe", "rules_version": 5, "features": list(feature_names(5)),
        "source_file_sha256": {str(path.relative_to(ROOT)): digest(path) for path in sources},
        "reference_model_sha256": model_provenance(policies["reference"])["model_sha256"],
        "scaled_veteran_model_sha256": scaled_hashes, "policy_pack_sha256": digest(output / "policies.json"),
        "outcome_perspective": "scaled Veteran", "outcome_codes": {"W": "win", "D": "draw", "L": "loss"},
        "games": len(rows), "matched_map_seeds": len(rows) // (2 * len(SCALES)),
        "live_games_compared": len(checks), "live_decisions_compared": sum(c["decisions"] for c in checks),
        "matches_sha256": digest(ledger), "reconciliation_sha256": digest(output / "reconciliation.json"),
        "reproduce": "python3 -m experiments.policy_scale_v5.run --workers 2",
    })
    print(f"Verified all {len(checks)} live endpoint games. Ledger SHA-256 {digest(ledger)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", choices=(1, 2), type=int, default=2)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(args.output, args.workers)
