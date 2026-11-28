"""Read the archived outcome ledger and replay each fixture through the spectator Match entry point."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path

from demo import Match, verify_replay
from experiments.middle_v5.run import HERE, TIERS
from policy_packs import load_policies


def check_group(job):
    arena, seed_start, seats, opponent, expected, models, examples = job
    events = 0
    replay_count = 0
    for index, mark in enumerate(expected):
        seed = seed_start + index // len(seats)
        side = seats[index % len(seats)]
        match = Match(opponent, seed, models, arena=arena, reference_side=side, rules_version=5)
        while not match.game.done:
            match.advance(None)
        actual = "D" if match.game.winner is None else "L" if match.game.winner == side else "W"
        if actual != mark:
            raise ValueError(
                f"Fixture outcome differs at {arena}, seed {seed}, reference seat {side}, {opponent}"
            )
        events += len(match.history)
        if seed in examples:
            replay = verify_replay(match.replay())
            if not replay.done or replay.winner != match.game.winner:
                raise ValueError("Portable replay did not reproduce the terminal state")
            replay_count += 1
    return len(expected), events, replay_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = parser.parse_args()
    models = load_policies(args.output / "policies.json", rules_version=5)
    report = json.loads((args.output / "evaluation.json").read_text())
    jobs = []
    for index in range(48):
        arena = f"workshop-v1-{890000 + index}"
        for name in TIERS:
            expected = report["workshop"]["opponent_outcomes"][arena][name]
            if len(expected) != 64:
                raise ValueError("Incomplete reserved outcome ledger")
            jobs.append((arena, 351_000_000 + 10000 * index, (0, 1), name, expected, models, ()))
    for name in TIERS:
        expected = report["demo"]["opponent_outcomes"]["demo"][name]
        if len(expected) != 768:
            raise ValueError("Incomplete demo outcome ledger")
        examples = tuple(report["demo"]["first_examples"][name].values())
        for offset in range(0, 768, 32):
            jobs.append(
                ("demo", 361_000_000 + offset, (0,), name, expected[offset : offset + 32], models, examples)
            )
    with ProcessPoolExecutor(
        max_workers=args.workers, mp_context=multiprocessing.get_context("fork")
    ) as pool:
        totals = [sum(column) for column in zip(*pool.map(check_group, jobs))]
    print(f"Confirmed {totals[0]} live games, {totals[1]} decisions, {totals[2]} portable example replays.")


if __name__ == "__main__":
    main()
