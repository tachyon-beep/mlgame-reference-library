"""Measure the frozen ×0.35 opponent across the registered four player checkpoints."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

from experiments.policy_scale_v5.target_win_rate.run import PACK, ROOT, outcome_totals, play
from experiments.workshop_v2_tiers.validate_tiers import digest, percentile, score_char, write_csv
from spectator_policies import local_checkpoint, model_provenance
from train import save


HERE = Path(__file__).resolve().parent
RECALIBRATION = HERE.parent / "target_win_rate/recalibration/results"
TARGET = RECALIBRATION / "veteran-0.35.json"
PLAYERS = ("reference", "rookie", "regular", "veteran")
FIRST = 867350000
SEEDS = 512
PROTOCOL_SHA256 = "9ac7e1200ea79686ac0f0d778674636aac2034433dfc177fc0ed2f499b50e655"


def analyze(rows):
    totals, block_wins = {}, {}
    for player in PLAYERS:
        games = [r for r in rows if r["player"] == player]
        totals[player] = {"pooled": outcome_totals([r["outcome"] for r in games])}
        for side, label in enumerate(("player_west", "player_east")):
            totals[player][label] = outcome_totals([r["outcome"] for r in games if r["player_side"] == side])
        block_wins[player] = [0] * SEEDS
        for row in games:
            block_wins[player][row["seed"] - FIRST] += int(row["outcome"] == "W")
    # Each difference consists of two paired target-win indicators on identical
    # seeds and seats, with the contemporaneous Reference as the control.
    contrasts = {p: [a - b for a, b in zip(block_wins[p], block_wins["reference"])] for p in PLAYERS[1:]}
    rng = Random(867351024)
    samples = {p: [] for p in contrasts}
    games = 2 * SEEDS
    for _ in range(20_000):
        indices = [rng.randrange(SEEDS) for _ in range(SEEDS)]
        for p, changes in contrasts.items():
            samples[p].append(sum(changes[i] for i in indices) / games)
    intervals = {}
    for p, values in samples.items():
        values.sort()
        intervals[p] = {"rate_difference": sum(contrasts[p]) / games,
                        "simultaneous_95_percent_interval": [percentile(values, .05 / 6),
                                                             percentile(values, 1 - .05 / 6)]}
    return {"by_player": totals, "differences_vs_reference": intervals, "outcome_perspective": "fixed target",
            "bootstrap_seed": 867351024, "replicates": 20_000, "paired_seed_blocks": SEEDS,
            "quantiles": [.05 / 6, 1 - .05 / 6]}


@contextmanager
def packaged_viewer(cwd, player):
    cmd = [sys.executable, "-EsB", "demo.py", "--port", "0", "--reference-checkpoint", str(PACK),
           "--reference-key", player, "--add-opponent", "Target", str(TARGET)]
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        line = proc.stdout.readline().strip()
        if not line.startswith("Open http://127.0.0.1:"):
            raise ValueError(f"Packaged viewer could not start for {player}: {line}")
        yield line.removeprefix("Open ") + "/api/"
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        proc.stdout.close()


def request(api, path, data=None):
    payload = None if data is None else json.dumps(data).encode()
    with urlopen(Request(api + path, payload, {"Content-Type": "application/json"}), timeout=15) as response:
        return json.load(response)


def check_bundle(bundle, rows, players, target):
    checked = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with ZipFile(bundle) as archive:
            archive.extractall(root)
        cwd = root / "stand-off-demo"
        for player in PLAYERS:
            with packaged_viewer(cwd, player) as api:
                models = request(api, "policies")["policy_provenance"]
                if (models["reference"]["model_sha256"] != model_provenance(players[player])["model_sha256"]
                        or models["Target"]["model_sha256"] != model_provenance(target)["model_sha256"]):
                    raise ValueError(f"Live weights differ for player {player}")
                for row in (r for r in rows if r["player"] == player and r["seed"] == FIRST):
                    side = row["player_side"]
                    path = "matches/" + request(api, "matches", {"seed": FIRST, "reference_side": side,
                                                                 "opponent": "Target"})["id"]
                    for i in range(row["decisions"]):
                        d = request(api, path + "/step", {"after": i})
                        if d["sequence"] != i + 1 or d["state"]["done"] != (i + 1 == row["decisions"]):
                            raise ValueError(f"Live cursor mismatch: {row}")
                    replay = request(api, path + "/replay")
                    if (score_char(d["state"]["winner"], side) != row["outcome"] or replay["seed"] != FIRST
                            or replay["reference_side"] != side or len(replay["decisions"]) != row["decisions"]):
                        raise ValueError(f"Live outcome or length differs: {row}")
                    data = json.dumps(replay, sort_keys=True, separators=(",", ":")).encode()
                    path = root / "game.json"
                    path.write_bytes(data)
                    subprocess.run([sys.executable, "-EsB", "demo.py", "--verify", str(path)], cwd=cwd,
                                   check=True, capture_output=True)
                    checked.append({**row, "replay_sha256": hashlib.sha256(data).hexdigest()})
    if len(checked) != 8:
        raise ValueError("Expected eight complete distributed viewer fixtures")
    return {"archive_sha256": digest(bundle), "verified": checked}


def run(output, bundle):
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256:
        raise ValueError("Registered transfer protocol differs")
    prior = json.loads((RECALIBRATION / "summary.json").read_text())
    if digest(TARGET) != prior["checkpoint_derivations"]["0.35"]["output_file_sha256"]:
        raise ValueError("Target differs from the recalibration study")
    players = {p: local_checkpoint(PACK, p, 5)[0] for p in PLAYERS}
    target = local_checkpoint(TARGET, None, 5)[0]
    rows = []
    for seed in range(FIRST, FIRST + SEEDS):
        for player in PLAYERS:
            for side in (0, 1):
                outcome, decisions = play(seed, side, target, players[player])
                rows.append(dict(seed=seed, player=player, player_side=side, outcome=outcome, decisions=decisions))
    output.mkdir(parents=True, exist_ok=True)
    ledger = output / "games.csv"
    write_csv(ledger, rows, ["seed", "player", "player_side", "outcome", "decisions"])
    summary = analyze(rows)
    paths = [HERE / "protocol.rst", HERE / "run.py", HERE.parent / "target_win_rate/run.py",
             RECALIBRATION / "summary.json", PACK, TARGET, *(ROOT / n for n in (
                 "engine.py", "policy.py", "spectator_policies.py", "experiments/workshop_v2_tiers/validate_tiers.py"))]
    summary.update(games=len(rows), decisions=sum(r["decisions"] for r in rows), ledger_sha256=digest(ledger),
                   source_sha256={str(p.relative_to(ROOT)): digest(p) for p in paths},
                   target_model=model_provenance(target)["model_sha256"],
                   player_models={p: model_provenance(model)["model_sha256"] for p, model in players.items()})
    save(output / "summary.json", summary)
    if bundle is not None:
        save(output / "viewer-check.json", check_bundle(bundle, rows, players, target))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify-bundle", type=Path, help="Verify through eight games on an extracted standard release")
    args = parser.parse_args()
    run(args.output, args.verify_bundle)
