"""Evaluate the two frozen linear policies, their joint outcome intervals, and a viewer fixture."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from math import floor
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from demo import Match, lineup_for, play_series, verify_replay
from engine import Game
from policy import choose
from spectator_policies import sampler

SCALED = "Scaled"
OPPONENTS = ("regular", SCALED)
OUTCOMES = ("opponent_win", "draw", "reference_win")
SEEDS = range(3409217000, 3409218024)
BOOTSTRAP_SEED = 3409216999
PACK = HERE.parent / "target_win_rate/recalibration/results/veteran-0.35.json"
INPUTS = {
    HERE / "protocol.rst": "3c5aa0b7c4653ad99a58b1a92a46e39902c4cc268535aba37547f36b837ab674",
    ROOT / "artifacts/v5/policies.json": "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af",
    ROOT / "experiments/middle_v5/results/policies.json": "5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c",
    PACK: "0d4f5e86a750afc7929efb4a2370bdc48761a6e72f285983b1c903e360918f07",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def outcome(game, reference_side):
    if game.winner is None:
        return "draw"
    return "reference_win" if game.winner == reference_side else "opponent_win"


def play(models, seed, reference_side, opponent):
    game = Game("demo", seed, rules_version=5)
    players = [models["reference" if seat == reference_side else opponent] for seat in (0, 1)]
    rngs = [sampler(model, seed, seat) for seat, model in enumerate(players)]
    decisions = 0
    while not game.done:
        seat = game.turn
        game.step(choose(game, players[seat], rngs[seat]))
        decisions += 1
    return dict(seed=seed, reference_side=reference_side, opponent=opponent,
                outcome=outcome(game, reference_side), decisions=decisions, rounds=game.round, reason=game.reason)


def reconcile(rows, models):
    """Replay all decision/probability/event histories in the first eight seed blocks."""
    checked = []
    for row in rows:
        seat, seed, opponent = row["reference_side"], row["seed"], row["opponent"]
        if seed >= SEEDS.start + 8:
            break
        match = Match(opponent, seed, models, reference_side=seat, rules_version=5)
        while not match.game.done:
            match.advance(None)
        record = match.replay()
        verified = verify_replay(record)
        if (not verified.done or len(record["decisions"]) != row["decisions"]
                or verified.round != row["rounds"] or verified.reason != row["reason"]
                or outcome(verified, seat) != row["outcome"]):
            raise ValueError(f"Replay and ledger disagree for {row}")
        replay_hash = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode())
        checked.append(dict(seed=seed, reference_side=seat, opponent=opponent, replay_sha256=replay_hash.hexdigest()))
    return checked


def frequencies(rows):
    counts = Counter(row["outcome"] for row in rows)
    return {key: {"count": counts[key], "percent": 100 * counts[key] / len(rows)} for key in OUTCOMES}


def quantile(ordered, probability):
    position = probability * (len(ordered) - 1)
    index = floor(position)
    fraction = position - index
    return ordered[index] + fraction * (ordered[index + 1] - ordered[index])


def analyze(rows):
    rates = {}
    for opponent in OPPONENTS:
        group = [row for row in rows if row["opponent"] == opponent]
        rates[opponent] = {
            "overall": frequencies(group),
            "by_reference_side": {seat: frequencies([r for r in group if r["reference_side"] == i])
                                  for i, seat in enumerate(("west", "east"))},
        }
    blocks = []
    for i, seed in enumerate(SEEDS):
        block = rows[i * 4:i * 4 + 4]
        if [(r["seed"], r["reference_side"], r["opponent"]) for r in block] != [
            (seed, side, opponent) for side in (0, 1) for opponent in OPPONENTS
        ]:
            raise ValueError("Incomplete or incorrectly paired seed schedule")
        blocks.append(tuple(sum((1 if r["opponent"] == SCALED else -1) for r in block
                                if r["outcome"] == key) for key in OUTCOMES))

    rng = random.Random(BOOTSTRAP_SEED)
    bootstrap = {key: [] for key in OUTCOMES}
    denominator = 2 * len(SEEDS)
    for _ in range(20000):
        wins = draws = 0
        for _ in SEEDS:
            w, d, _loss = blocks[rng.randrange(len(SEEDS))]
            wins += w
            draws += d
        for key, count in zip(OUTCOMES, (wins, draws, -wins - draws)):
            bootstrap[key].append(100 * count / denominator)
    contrasts = {}
    for i, key in enumerate(OUTCOMES):
        values = sorted(bootstrap[key])
        low, high = [quantile(values, p) for p in (0.05 / 6, 1 - 0.05 / 6)]
        status = "inside" if -5 < low and high < 5 else "outside" if high < -5 or low > 5 else "overlap"
        contrasts[key] = dict(delta_pp=100 * sum(b[i] for b in blocks) / denominator,
                              simultaneous_interval_pp=[low, high], status=status)
    statuses = {component["status"] for component in contrasts.values()}
    decision = "equivalent" if statuses == {"inside"} else "material_difference" if "outside" in statuses else "inconclusive"
    return {"rates": rates, "scaled_minus_regular": contrasts, "decision": decision}


def selected_choices(models, seed, seat, sequence):
    matches = [Match(name, seed, models, reference_side=seat, rules_version=5) for name in OPPONENTS]
    for _ in range(sequence):
        for match in matches:
            match.advance(None)
    first, second = (match.history for match in matches)
    if (matches[0].initial != matches[1].initial
            or [(r["action"], r["state"]) for r in first[:-1]] != [(r["action"], r["state"]) for r in second[:-1]]
            or first[-1]["legal"] != second[-1]["legal"] or first[-1]["action"] == second[-1]["action"]):
        raise ValueError("The reported example must diverge at this shared state and menu")
    choices = {}
    for name, match in zip(OPPONENTS, matches):
        row = match.history[-1]
        verify_replay(match.replay())
        probability = next(c["probability"] for c in row["choices"] if c["action"] == row["action"])
        choices[name] = dict(action=row["action"], caption=row["event"]["text"], probability=probability)
    return dict(reference_side=seat, seed=seed, decision=sequence, choices=choices)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="An empty output directory")
    out = parser.parse_args().output
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()):
        parser.error("Choose an empty output directory")
    for path, expected in INPUTS.items():
        if sha(path) != expected:
            raise ValueError(f"Registered input digest differs: {path.name}")
    models, catalog = lineup_for(5, "tiers", add_opponents=[[SCALED, str(PACK)]])
    def reference_entry(path):
        return json.loads(path.read_bytes())["policies"]["reference"]

    original = reference_entry(ROOT / "artifacts/v5/policies.json")
    installed = reference_entry(ROOT / "experiments/middle_v5/results/policies.json")
    if original != installed or list(models["reference"]) != original["weights"]:
        raise ValueError("The installed Reference must be the exact registered v5 model")
    rows = []
    for seed in SEEDS:
        for seat in (0, 1):
            for opponent in OPPONENTS:
                rows.append(play(models, seed, seat, opponent))
        if (seed - SEEDS.start + 1) % 256 == 0:
            print(f"Completed {len(rows)} games", flush=True)
    ledger = out / "matches.csv"
    with ledger.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    checked = reconcile(rows, models)
    save(out / "reconciliation.json", checked)
    example = None
    for seed in SEEDS:
        fixture = play_series(models, catalog, list(OPPONENTS), seed)
        differences = fixture["fixtures"][0]["first_differences"]
        seats = [seat for seat, difference in enumerate(differences) if difference is not None]
        if seats:
            example = selected_choices(models, seed, seats[0], differences[seats[0]]["decision"])
            save(out / "viewer.json", fixture)
            break
    summary = analyze(rows)
    summary.update(rules_version=5, arena="demo", games=len(rows), seed_blocks=len(SEEDS),
                   games_per_opponent=2 * len(SEEDS), ledger_sha256=sha(ledger),
                   inputs={str(path.relative_to(ROOT)): expected for path, expected in INPUTS.items()},
                   policies={k: catalog["policy_provenance"][k] for k in ("reference", *OPPONENTS)},
                   replay_verified_games=len(checked), example=example)
    save(out / "summary.json", summary)
    print(summary["decision"], summary["scaled_minus_regular"])


if __name__ == "__main__":
    main()
