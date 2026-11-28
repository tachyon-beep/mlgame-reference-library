"""Evaluate a registered scale for a target outright win rate on the presentation board."""

import argparse
from collections import Counter
import json
from pathlib import Path
import random
from threading import Thread
from urllib.request import Request, urlopen

from calibrated_lineup import STUDY, load_lineup
from demo import Handler, Server, verify_replay
from engine import Game
from experiments.workshop_v2_tiers.validate_tiers import digest, percentile, score_char, write_csv
from policy import choose
from policy_packs import policy_path
from scale_checkpoint import scale_checkpoint
from spectator_policies import local_checkpoint, model_provenance, sampler
from train import save


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = STUDY / "results/policies.json"
START = 845130000
BLOCKS = 1024
SCALES = ("0.25", "0.40", "0.50")
PROTOCOL_SHA256 = "686b096318d49437b0640bf3ef3ff41fe0c41110b78a2876167073b5b9097e9b"


def play(seed, ref, model, reference):
    seats = (reference, model) if ref == 0 else (model, reference)
    generators = [sampler(actor, seed, side) for side, actor in enumerate(seats)]
    game = Game("demo", seed, rules_version=5)
    decisions = 0
    while not game.done:
        side = game.turn
        game.step(choose(game, seats[side], generators[side]))
        decisions += 1
    return score_char(game.winner, ref), decisions


def outcome_totals(outcomes):
    counts = Counter(outcomes)
    games = counts.total()
    return {"games": games, "wins": counts["W"], "draws": counts["D"], "losses": counts["L"],
            "win_rate": counts["W"] / games}


def analyze(rows):
    pooled = {}
    for scale in SCALES:
        games = [row for row in rows if row["scale"] == scale]
        pooled[scale] = {"pooled": outcome_totals([r["outcome"] for r in games])}
        for ref, label in enumerate(("reference_west", "reference_east")):
            pooled[scale][label] = outcome_totals([r["outcome"] for r in games if r["reference_side"] == ref])
    # Only the central estimate needs an interval. Project each whole six-game block
    # onto its two central-setting wins before resampling those same block indices.
    wins = [0] * BLOCKS
    for row in rows:
        if row["scale"] == "0.40" and row["outcome"] == "W":
            wins[row["seed"] - START] += 1
    rng = random.Random(845132048)
    sample = sorted(sum(wins[rng.randrange(BLOCKS)] for _ in range(BLOCKS)) / (2 * BLOCKS)
                    for _ in range(20_000))
    lower, upper = percentile(sample, .025), percentile(sample, .975)
    return {"outcome_perspective": "scaled Veteran", "by_scale": pooled,
            "target": 0.25, "acceptance_band": [0.21, 0.29], "tested_scale": "0.40",
            "bootstrap_seed": 845132048, "bootstrap_replicates": 20_000,
            "paired_95_percent_interval": [lower, upper], "passed": .21 <= lower and upper <= .29}


def live_check(output, rows, reference):
    """Play the twelve registered endpoint games through the release's HTTP interface."""
    specs = [(scale, output / f"veteran-{scale}.json") for scale in SCALES]
    verified = []
    class QuietHandler(Handler):
        def log_request(self, code="-", size="-"):
            pass

    with Server(("127.0.0.1", 0), rules_version=5, add_opponents=specs) as server:
        server.RequestHandlerClass = QuietHandler
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            def request(path, data=None):
                payload = json.dumps(data).encode() if data is not None else None
                url = f"http://127.0.0.1:{server.server_port}/api/{path}"
                with urlopen(Request(url, payload, {"Content-Type": "application/json"}), timeout=15) as response:
                    return json.load(response)

            catalog = request("policies")["policy_provenance"]
            if catalog["reference"]["model_sha256"] != model_provenance(reference)["model_sha256"]:
                raise ValueError("Live Reference differs")
            for row in rows:
                seed, scale, ref = row["seed"], row["scale"], row["reference_side"]
                if seed not in (START, START + BLOCKS - 1):
                    continue
                match = request("matches", {"opponent": scale, "seed": seed, "reference_side": ref})
                path = "matches/" + match["id"]
                for cursor in range(row["decisions"]):
                    step = request(path + "/step", {"after": cursor})
                    if step["sequence"] != cursor + 1 or step["state"]["done"] != (cursor + 1 == row["decisions"]):
                        raise ValueError(f"Live endpoint length mismatch: {row}")
                replay = request(path + "/replay")
                verify_replay(replay)
                if (score_char(step["state"]["winner"], ref) != row["outcome"] or replay["seed"] != seed
                        or replay["reference_side"] != ref or len(replay["decisions"]) != row["decisions"]
                        or model_provenance(replay["weights"][1 - ref])["model_sha256"] != catalog[scale]["model_sha256"]):
                    raise ValueError(f"Live endpoint mismatch: {row}")
                verified.append(row)
        finally:
            server.shutdown()
            thread.join()
    if len(verified) != 12:
        raise ValueError("Expected twelve verified viewer games")
    save(output / "viewer-check.json", verified)


def run(output, check_live):
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256:
        raise ValueError("Registered target-win-rate protocol differs")
    output.mkdir(parents=True, exist_ok=True)
    reference = load_lineup()[0]["reference"]
    provenance, scaled = {}, {}
    for scale in SCALES:
        path = output / f"veteran-{scale}.json"
        provenance[scale] = scale_checkpoint(PACK, path, scale=float(scale), policy_key="veteran")
        scaled[scale] = local_checkpoint(path, None, 5)[0]
    rows = []
    for seed in range(START, START + BLOCKS):
        for scale in SCALES:
            for ref in (0, 1):
                outcome, decisions = play(seed, ref, scaled[scale], reference)
                rows.append(dict(seed=seed, scale=scale, reference_side=ref, outcome=outcome, decisions=decisions))
    ledger = output / "games.csv"
    write_csv(ledger, rows, ["seed", "scale", "reference_side", "outcome", "decisions"])
    summary = analyze(rows)
    sources = [Path(__file__).resolve(), HERE / "protocol.rst", HERE.parent / "results/summary.json", PACK,
               policy_path(5), *(ROOT / name for name in ("engine.py", "policy.py", "policy_packs.py", "workshop.py",
               "calibrated_lineup.py", "spectator_policies.py", "scale_checkpoint.py",
               "experiments/workshop_v2_tiers/validate_tiers.py"))]
    summary.update(protocol_commit="0f9003e", source_sha256={str(p.relative_to(ROOT)): digest(p) for p in sources},
                   checkpoint_derivations=provenance, reference_model_sha256=model_provenance(reference)["model_sha256"],
                   ledger_sha256=digest(ledger), total_games=len(rows), total_decisions=sum(r["decisions"] for r in rows))
    save(output / "summary.json", summary)
    if check_live:
        live_check(output, rows, reference)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-live", action="store_true", help="Verify registered endpoint games on temporary loopback")
    args = parser.parse_args()
    run(args.output, args.check_live)
