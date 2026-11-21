"""Measure first opposing shot in a twenty-decision live opening."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random

from engine import Game
from policy import choose
from scale_lineup import load_lineup
from spectator_policies import model_provenance, sampler


HERE = Path(__file__).resolve().parent
SEEDS = range(417082000, 417082256)
MODELS = ("scale_0", "scale_100")
PROTOCOL_SHA = "71f5e1cf662ccdf726a1f61f26e53b511310d4d25f8bd68a12b33f661f2e46d6"


def opening(seed, reference_side, opponent, models):
    game = Game(arena="demo", seed=seed, rules_version=5)
    seats = [models[opponent], models[opponent]]
    seats[reference_side] = models["reference"]
    rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
    for number in range(1, 21):
        side = game.turn
        event = game.step(choose(game, seats[side], rngs[side]))
        if side != reference_side and event["kind"] in {"blind_fire", "shoot"}:
            return number, event["kind"]
        if game.done:
            break
    return None, None


def compute(outdir):
    if hashlib.sha256((HERE / "protocol.txt").read_bytes()).hexdigest() != PROTOCOL_SHA:
        raise ValueError("Study protocol changed")
    models, _ = load_lineup()
    outdir.mkdir(parents=True, exist_ok=True)
    by_seat = {model: [0, 0] for model in MODELS}
    differences = []
    discordant = [0, 0]
    with (outdir / "openings.csv").open("w", newline="") as ledger:
        writer = csv.writer(ledger, lineterminator="\n")
        writer.writerow(("seed", "reference_side", "model", "first_opponent_shot", "kind"))
        for seed in SEEDS:
            block = 0
            for side in (0, 1):
                present = []
                for model in MODELS:
                    number, kind = opening(seed, side, model, models)
                    writer.writerow((seed, side, model, number, kind))
                    present.append(int(number is not None))
                    by_seat[model][side] += present[-1]
                block += present[1] - present[0]
                if present[0] != present[1]:
                    discordant[present[1]] += 1
            differences.append(block / 2)
    rng = random.Random(4182)
    n = len(SEEDS)
    samples = sorted(100 * sum(rng.choices(differences, k=n)) / n for _ in range(20000))
    summary = {"games_per_seat_per_model": n, "first_20_by_seat": by_seat,
               "only_scale_0": discordant[0], "only_scale_100": discordant[1],
               "full_minus_zero_pp": 100 * sum(differences) / n,
               "interval_pp": [samples[math.ceil(len(samples) * q) - 1] for q in (.025, .975)],
               "protocol_sha256": PROTOCOL_SHA,
               "models_sha256": {key: model_provenance(models[key])["model_sha256"]
                                  for key in ("reference", *MODELS)}}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    compute(parser.parse_args().output)
