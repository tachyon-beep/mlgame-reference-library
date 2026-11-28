"""Measure delayed elimination results and the surviving teams at the round limit."""

from collections import Counter

from engine import Game
from experiments.policy_scale_v5.ladder.audit import original_outcomes
from experiments.workshop_v2_tiers.validate_tiers import score_char
from policy import choose
from scale_lineup import load_lineup
from spectator_policies import sampler


def run():
    models, _ = load_lineup()
    counts = Counter()
    for (seed, scale, reference_side), expected in original_outcomes().items():
        opponent = "scale_0" if scale == "0" else "scale_100"
        seats = [models[opponent], models[opponent]]
        seats[reference_side] = models["reference"]
        rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
        game = Game(seed=seed, arena="demo", rules_version=5)
        latest_removal = {}
        decision = 0
        while not game.done:
            decision += 1
            side = game.turn
            event = game.step(choose(game, seats[side], rngs[side]))
            removed = event.get("removed")
            if removed is not None:
                latest_removal[game.fighters[removed]["team"]] = decision
        if score_char(game.winner, reference_side) != expected:
            raise ValueError(f"Outcome changed for seed {seed}, scale {scale}, seat {reference_side}")
        if game.reason == "elimination" and game.winner is not None:
            delay = decision - latest_removal[1 - game.winner]
            counts[f"elimination +{delay}"] += 1
        elif game.reason == "round_limit":
            survivors = sorted(sum(f["alive"] and f["team"] == team for f in game.fighters)
                               for team in (0, 1))
            counts[f"round limit, {survivors[0]} vs {survivors[1]} on board"] += 1
        else:
            counts[game.reason] += 1
    for category, games in sorted(counts.items()):
        print(f"{category}: {games}")


if __name__ == "__main__":
    run()
