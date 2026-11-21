"""Evaluate the one registered Veteran recalibration against Reference."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

from calibrated_lineup import load_lineup
from experiments.policy_scale_v5.target_win_rate.run import PACK, ROOT, outcome_totals, play
from experiments.workshop_v2_tiers.validate_tiers import digest, percentile, score_char, write_csv
from scale_checkpoint import scale_checkpoint
from spectator_policies import local_checkpoint, model_provenance
from train import save


HERE = Path(__file__).resolve().parent
FIRST = 856240000
BLOCKS = 2048
SCALES = ("0.35", "0.40")
PROTOCOL_SHA256 = "aebf976fb3e37eeebf69a5a30b4937626507124084beb4f67f92c5e016ff4f54"


def analyze(rows):
    grouped = {}
    for scale in SCALES:
        subset = [r for r in rows if r["scale"] == scale]
        grouped[scale] = {"pooled": outcome_totals([r["outcome"] for r in subset])}
        for ref, key in enumerate(("reference_west", "reference_east")):
            grouped[scale][key] = outcome_totals([r["outcome"] for r in subset if r["reference_side"] == ref])
    # Only the new candidate contributes to the prespecified interval. Keep each
    # seed's two outcomes together when bootstrapping the balanced-seat win rate.
    block_wins = [0] * BLOCKS
    for row in rows:
        if row["scale"] == "0.35" and row["outcome"] == "W":
            block_wins[row["seed"] - FIRST] += 1
    rng = Random(856244096)
    sampled = sorted(sum(block_wins[rng.randrange(BLOCKS)] for _ in range(BLOCKS)) / (BLOCKS * 2)
                     for _ in range(20_000))
    low, high = percentile(sampled, .025), percentile(sampled, .975)
    return {"outcome_perspective": "scaled Veteran", "by_scale": grouped, "target": .25,
            "acceptance_band": [.21, .29], "tested_scale": "0.35", "bootstrap_seed": 856244096,
            "bootstrap_replicates": 20_000, "paired_95_percent_interval": [low, high],
            "passed": low >= .21 and high <= .29}


def verify_package(bundle, output, rows, reference_sha):
    checked = []
    with TemporaryDirectory() as directory:
        root = Path(directory)
        with ZipFile(bundle) as release:
            release.extractall(root)
        cwd = root / "stand-off-demo"
        command = [sys.executable, "-EsB", "demo.py"]
        attach = [arg for scale in SCALES for arg in ("--add-opponent", scale, str(output / f"veteran-{scale}.json"))]
        server = subprocess.Popen([*command, "--port", "0", *attach], cwd=cwd, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True)
        try:
            first_line = server.stdout.readline().strip()
            if not first_line.startswith("Open http://127.0.0.1:"):
                raise ValueError(f"Packaged viewer could not start: {first_line}")
            api = first_line.removeprefix("Open ") + "/api/"

            def request(path, data=None):
                payload = json.dumps(data).encode() if data is not None else None
                with urlopen(Request(api + path, payload, {"Content-Type": "application/json"}), timeout=15) as response:
                    return json.load(response)

            catalog = request("policies")["policy_provenance"]
            if catalog["reference"]["model_sha256"] != reference_sha:
                raise ValueError("Packaged Reference differs from the measured model")
            for row in rows:
                seed, scale, ref = row["seed"], row["scale"], row["reference_side"]
                if seed not in (FIRST, FIRST + BLOCKS - 1):
                    continue
                path = "matches/" + request("matches", {"opponent": scale, "seed": seed, "reference_side": ref})["id"]
                for cursor in range(row["decisions"]):
                    step = request(path + "/step", {"after": cursor})
                    if step["sequence"] != cursor + 1 or step["state"]["done"] != (cursor + 1 == row["decisions"]):
                        raise ValueError(f"Different viewer decision count: {row}")
                replay = request(path + "/replay")
                if (replay["seed"] != seed or replay["reference_side"] != ref or replay["opponent"] != scale
                        or len(replay["decisions"]) != row["decisions"]
                        or score_char(step["state"]["winner"], ref) != row["outcome"]
                        or catalog[scale]["checkpoint_sha256"] != digest(output / f"veteran-{scale}.json")):
                    raise ValueError(f"Packaged viewer did not reproduce the fixture: {row}")
                # The CLI independently regenerates the whole exported game from its weights.
                data = json.dumps(replay, sort_keys=True, separators=(",", ":")).encode()
                replay_path = root / "replay.json"
                replay_path.write_bytes(data)
                subprocess.run([*command, "--verify", str(replay_path)], cwd=cwd, check=True, capture_output=True)
                checked.append({**row, "replay_sha256": hashlib.sha256(data).hexdigest()})
        finally:
            server.terminate()
            server.wait(timeout=10)
            server.stdout.close()
    if len(checked) != 8:
        raise ValueError("Eight released-viewer fixtures required")
    save(output / "viewer-check.json", {"archive_sha256": digest(bundle), "verified": checked})


def run(output, bundle):
    output = output.resolve()
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256:
        raise ValueError("Recalibration protocol differs")
    output.mkdir(parents=True, exist_ok=True)
    reference = load_lineup()[0]["reference"]
    reference_sha = model_provenance(reference)["model_sha256"]
    scaled, derivations = {}, {}
    for scale in SCALES:
        path = output / f"veteran-{scale}.json"
        derivations[scale] = scale_checkpoint(PACK, path, scale=float(scale), policy_key="veteran")
        scaled[scale] = local_checkpoint(path, None, 5)[0]
    rows = []
    for seed in range(FIRST, FIRST + BLOCKS):
        for scale in SCALES:
            for ref in (0, 1):
                outcome, decisions = play(seed, ref, scaled[scale], reference)
                rows.append(dict(seed=seed, scale=scale, reference_side=ref, outcome=outcome, decisions=decisions))
    ledger = output / "games.csv"
    write_csv(ledger, rows, ["seed", "scale", "reference_side", "outcome", "decisions"])
    summary = analyze(rows)
    parent_summary = HERE.parent / "results/summary.json"
    paths = {ROOT / name for name in json.loads(parent_summary.read_text())["source_sha256"]}
    paths.update((HERE / "protocol.rst", HERE / "run.py", parent_summary))
    summary.update(protocol_sha256=PROTOCOL_SHA256, total_games=len(rows),
                   total_decisions=sum(r["decisions"] for r in rows), ledger_sha256=digest(ledger),
                   checkpoint_derivations=derivations, reference_model_sha256=reference_sha,
                   source_sha256={str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)})
    save(output / "summary.json", summary)
    if bundle is not None:
        verify_package(bundle, output, rows, reference_sha)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify-bundle", type=Path, help="Extract this standard demo ZIP and verify eight games")
    args = parser.parse_args()
    run(args.output, args.verify_bundle)
