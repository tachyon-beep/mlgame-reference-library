"""Measure visible opponent ladder use on the registered fixed-board fixtures."""

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

from demo import Handler, Server
from engine import Game
from experiments.policy_scale_v5 import run as scale_study
from experiments.workshop_v2_tiers.validate_tiers import digest, score_char
from policy import choose
from scale_lineup import load_lineup
from spectator_policies import sampler


HERE = Path(__file__).resolve().parent
SCALES = ("0", "1")
SPECTATOR_IDS = {"0": "scale_0", "1": "scale_100"}
PROTOCOL_DIGEST = "a355e844b29aceb8798cb82ae9a72258c25d8a0ca79ba9391a2ed5b04a17e200"
BOOTSTRAP_SEED = 385074
BOOTSTRAP_DRAWS = 20_000


def check(condition, message):
    if not condition:
        raise ValueError(message)


def path_digest(moves):
    """Each path entry is [decision, fighter, origin, destination, edge kind]."""
    encoded = json.dumps(moves, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def edge_kinds(state):
    return {frozenset((edge["a"], edge["b"])): edge["kind"] for edge in state["edges"]}


def study_seeds():
    check(digest(HERE / "protocol.txt") == PROTOCOL_DIGEST, "The registered ladder protocol changed")
    seeds = [seed for arena, seed in scale_study.fixtures() if arena == "demo"]
    check(seeds == list(range(913760000, 913760512)), "Unexpected fixed-board seed schedule")
    return seeds


def original_outcomes():
    results = scale_study.HERE / "results"
    metadata = json.loads((results / "provenance.json").read_text())
    ledger = results / "matches.csv"
    check(digest(ledger) == metadata["matches_sha256"], "Original study ledger digest mismatch")
    with ledger.open(newline="") as file:
        return {
            (int(row["seed"]), row["scale"], int(row["reference_side"])): row["outcome"]
            for row in csv.DictReader(file) if row["arena"] == "demo" and row["scale"] in SCALES
        }


def play(seed, scale, reference_side, policies):
    seats = [policies[scale], policies[scale]]
    seats[reference_side] = policies["reference"]
    rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
    game = Game(arena="demo", seed=seed, rules_version=5)
    geometry = edge_kinds(game.snapshot())
    moves = []
    sequence = 0
    while not game.done:
        sequence += 1
        side = game.turn
        event = game.step(choose(game, seats[side], rngs[side]))
        fighter = event["fighter"]
        check(side == event["team"] == game.fighters[fighter]["team"], "Inconsistent acting side")
        if side != reference_side and event["kind"] in ("move", "crawl"):
            source = event["from"]
            target = event["to"]
            route = geometry[frozenset((source, target))]
            check(event["route"] == route and source != target, "Move disagrees with board geometry")
            moves.append([sequence, fighter, source, target, route])
    ladders = [move for move in moves if move[-1] == "ladder"]
    return {
        "seed": seed,
        "reference_side": reference_side,
        "scale": scale,
        "any_ladder": int(bool(ladders)),
        "ladder_traversals": len(ladders),
        "first_ladder_decision": ladders[0][0] if ladders else "",
        "opponent_move_count": len(moves),
        "opponent_path_sha256": path_digest(moves),
        "decisions": sequence,
        "outcome": score_char(game.winner, reference_side),
    }


def summarize(rows, seeds, ledger):
    outcomes = {
        (row["seed"], row["reference_side"], row["scale"]): row["any_ladder"] for row in rows
    }
    seat_counts = {
        scale: [sum(outcomes[seed, side, scale] for seed in seeds) for side in (0, 1)]
        for scale in SCALES
    }
    paired = Counter(
        (outcomes[seed, side, "0"], outcomes[seed, side, "1"]) for seed in seeds for side in (0, 1)
    )
    # Resample entire seeds: the same sampled block contains both policies and both seats.
    differences = [
        sum(outcomes[seed, side, "1"] - outcomes[seed, side, "0"] for side in (0, 1)) / 2
        for seed in seeds
    ]
    rng = random.Random(BOOTSTRAP_SEED)
    draws = sorted(
        sum(rng.choices(differences, k=len(seeds))) / len(seeds) for _ in range(BOOTSTRAP_DRAWS)
    )
    return {
        "n_seeds": len(seeds),
        "games_per_scale": 2 * len(seeds),
        "reference_seats": [0, 1],
        "seed_span": [seeds[0], seeds[-1]],
        "protocol_sha256": PROTOCOL_DIGEST,
        "any_ladder_by_ref_seat": seat_counts,
        "any_ladder": {scale: sum(seat_counts[scale]) for scale in SCALES},
        "paired_game_table": {f"x0_{a}_x1_{b}": paired[a, b] for a in (0, 1) for b in (0, 1)},
        "difference_pp": 100 * sum(differences) / len(seeds),
        "interval_pp": [100 * draws[math.ceil(BOOTSTRAP_DRAWS * q) - 1] for q in (0.025, 0.975)],
        "reconciled_outcomes": len(rows),
        "matches_csv_sha256": digest(ledger),
    }


def compute(output):
    seeds = study_seeds()
    outcomes = original_outcomes()
    policies = scale_study.models()
    installed, _ = load_lineup()
    for scale, key in SPECTATOR_IDS.items():
        check(installed[key] == policies[scale], f"Installed {key} differs from the measured model")
    check(installed["reference"] == policies["reference"], "Installed Reference differs")
    rows = []
    for seed in seeds:
        for scale in SCALES:
            for ref in (0, 1):
                row = play(seed, scale, ref, policies)
                check(outcomes[seed, scale, ref] == row["outcome"], f"Original result differs for {row}")
                rows.append(row)
    check(len(rows) == len(outcomes) == 2048, "Unexpected number of fixtures")
    output.mkdir(parents=True, exist_ok=True)
    ledger = output / "games.csv"
    with ledger.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = summarize(rows, seeds, ledger)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


class QuietHandler(Handler):
    def log_message(self, *args):
        pass


def request(base, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    operation = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(operation, timeout=30) as response:
        return json.load(response)


def spectator_replay(base, seed, ref, scale):
    start = request(base, "/api/matches", {
        "seed": seed, "reference_side": ref, "opponent": SPECTATOR_IDS[scale],
    })
    path = "/api/matches/" + start["id"]
    state = start["state"]
    sequence = 0
    while not state["done"]:
        frame = request(base, path + "/step", {"after": sequence})
        sequence = frame["sequence"]
        state = frame["state"]
    replay = request(base, path + "/replay")
    check(len(replay["decisions"]) == sequence, "Incomplete spectator replay")
    check((replay["seed"], replay["reference_side"], replay["opponent"]) ==
          (seed, ref, SPECTATOR_IDS[scale]), "Unexpected spectator fixture")
    return replay, state


def archived_moves(replay):
    """Infer moves independently from changing fighter positions, without reading event routes."""
    previous = replay["initial"]
    geometry = edge_kinds(previous)
    moves = []
    for sequence, decision in enumerate(replay["decisions"], 1):
        current = decision["state"]
        for old, new in zip(previous["fighters"], current["fighters"], strict=True):
            check((old["id"], old["team"]) == (new["id"], new["team"]), "Fighter identity changed")
            if new["team"] == replay["reference_side"] or old["node"] == new["node"]:
                continue
            check(new["team"] == decision["side"], "Movement outside the opponent's turn")
            route = geometry[frozenset((old["node"], new["node"]))]
            moves.append([sequence, new["id"], old["node"], new["node"], route])
        previous = current
    return moves


def reconcile(row, base):
    seed = int(row["seed"])
    ref = int(row["reference_side"])
    scale = row["scale"]
    replay, final = spectator_replay(base, seed, ref, scale)
    moves = archived_moves(replay)
    ladders = [move for move in moves if move[-1] == "ladder"]
    decisions = len(replay["decisions"])
    expected = (
        path_digest(moves), len(moves), len(ladders), str(ladders[0][0]) if ladders else "",
        int(bool(ladders)), decisions, score_char(final["winner"], ref),
    )
    recorded = (
        row["opponent_path_sha256"], int(row["opponent_move_count"]), int(row["ladder_traversals"]),
        row["first_ladder_decision"], int(row["any_ladder"]), int(row["decisions"]), row["outcome"],
    )
    check(expected == recorded, f"Spectator disagrees with the ledger for {(seed, ref, scale)}")
    return {"seed": seed, "reference_side": ref, "scale": scale, "decisions": decisions,
            "opponent_moves": moves}


def check_http(output):
    seeds = study_seeds()[:8]
    ledger = output / "games.csv"
    summary = json.loads((output / "summary.json").read_text())
    check(digest(ledger) == summary["matches_csv_sha256"], "Ladder ledger digest mismatch")
    with ledger.open(newline="") as file:
        rows = [row for row in csv.DictReader(file) if int(row["seed"]) in seeds]
    keys = [(int(row["seed"]), row["scale"], int(row["reference_side"])) for row in rows]
    check(keys == [(seed, scale, ref) for seed in seeds for scale in SCALES for ref in (0, 1)],
          "Incomplete or reordered replay check subset")
    with Server(("127.0.0.1", 0), rules_version=5, lineup="scales") as server:
        server.RequestHandlerClass = QuietHandler
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            checked = [reconcile(row, base) for row in rows]
        finally:
            server.shutdown()
            thread.join()
    serialized = json.dumps(checked, separators=(",", ":"))
    (output / "http-checked-paths.json").write_text(serialized + "\n")
    print(f"Verified {len(checked)} HTTP replays, {sum(r['decisions'] for r in checked)} decisions, "
          f"{sum(len(r['opponent_moves']) for r in checked)} opponent traversals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("compute", "http"))
    parser.add_argument("--output", required=True, type=Path, help="Directory for study outputs")
    args = parser.parse_args()
    if args.task == "compute":
        compute(args.output)
    else:
        check_http(args.output)
