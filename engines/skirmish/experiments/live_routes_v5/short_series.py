"""Count the outcomes a presenter could see in consecutive fixed-arena series."""

import csv
from collections import Counter
from pathlib import Path

from experiments.live_routes_v5.run import FIRST, N, TIERS


def summarize(path):
    wins = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["seed"]), int(row["reference_seat"]), row["tier"]
            if key in wins or row["opponent_result"] not in ("W", "D", "L"):
                raise ValueError(f"Invalid or duplicate result at {key}")
            wins[key] = int(row["opponent_result"] == "W")
    if len(wins) != N * 2 * len(TIERS):
        raise ValueError("The fixture ledger has an unexpected size")
    for weaker, stronger in (("rookie", "veteran"), ("rookie", "regular"), ("regular", "veteran")):
        total = [0]
        for seed in range(FIRST, FIRST + N):
            delta = sum(wins[seed, side, stronger] - wins[seed, side, weaker] for side in (0, 1))
            total.append(total[-1] + delta)
        for length in (1, 4, 8, 24):
            gaps = [end - start for end, start in zip(total[length:], total)]
            ahead = sum(gap > 0 for gap in gaps)
            tied = gaps.count(0)
            yield stronger, weaker, length, len(gaps), ahead, tied, len(gaps) - ahead - tied


def first_activation_routes():
    from demo import Match, lineup_for

    models, _ = lineup_for(5, "tiers")
    counts, first_example = Counter(), {}
    for seed in range(FIRST, FIRST + N):
        match = Match("veteran", seed, models, reference_side=0, rules_version=5)
        if match.game.turn != 1:
            continue
        first = match.advance(None)["event"]
        if first["fighter"] != 2:
            continue
        category = "other"
        if first["kind"] == "hold":
            category = "hold"
        elif first["kind"] == "move" and match.game.turn == 1:
            second = match.advance(None)["event"]
            if second["fighter"] == 2 and second["kind"] == "move":
                category = second["route"]
        counts[category] += 1
        first_example.setdefault(category, seed)
    return counts, first_example


if __name__ == "__main__":
    ledger = Path(__file__).with_name("results") / "fixtures.csv"
    print("opponents,seeds,series,more_wins,equal_wins,fewer_wins")
    for higher, lower, size, windows, ahead, tied, behind in summarize(ledger):
        print(f"{higher} vs {lower},{size},{windows},{ahead},{tied},{behind}")
    counts, examples = first_activation_routes()
    print("\nB1 opening,count,first_seed")
    for category in sorted(counts):
        print(f"{category},{counts[category]},{examples[category]}")
