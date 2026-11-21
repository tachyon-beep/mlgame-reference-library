"""Measure one fixed opponent on the demo arena without retaining match histories."""
import math
from urllib.parse import urlencode

from engine import Game
from spectator_policies import sampler, select


def assess(rate, blocks, target):
    """Two-sided Hoeffding bound on mean opponent wins per game, paired by seed."""
    radius = math.sqrt(math.log(40) / (2 * blocks))
    low, high = max(0., rate - radius), min(1., rate + radius)
    interval = {"method": "Two-sided Hoeffding, both deployments in one independent seed block",
                "confidence": 0.95, "seed_blocks": blocks, "lower": low, "upper": high,
                "assumptions": "Fixed checkpoints, band and sample size chosen before examining "
                               "outcomes; fresh seeds treated as independent draws."}
    if target is None:
        return interval, None
    band_low, band_high = target
    if band_low <= low and high <= band_high:
        status = "inside"
    elif high < band_low or low > band_high:
        status = "outside"
    else:
        status = "inconclusive"
    return interval, {"lower": band_low, "upper": band_high, "status": status, "confirmed": status == "inside"}


def _play(models, opponent, seed, side, rules):
    keys = ("reference", opponent) if side == 0 else (opponent, "reference")
    rngs = [sampler(models[k], seed, seat) for seat, k in enumerate(keys)]
    game = Game("demo", seed, rules_version=rules)
    decisions = 0
    while not game.done:
        actor = game.turn
        action, _ = select(game, models[keys[actor]], rngs[actor])
        game.step(action)
        decisions += 1
    winner = None if game.winner is None else ("reference" if game.winner == side else "opponent")
    return {"winner": winner, "rounds": game.round, "reason": game.reason, "decisions": decisions}


def _counts(wins, draws, losses):
    games = wins + draws + losses
    return {"games": games, "wins": wins, "draws": draws, "losses": losses, "outright_win_rate": wins / games}


def evaluate(models, catalog, opponent, seeds, target=None):
    if opponent == "reference" or opponent not in models:
        raise ValueError("Choose an installed opponent from " + ", ".join(p["id"] for p in catalog["opponents"]))
    if target is not None and not 0 <= target[0] <= target[1] <= 1:
        raise ValueError("Target band requires two ordered probabilities between zero and one")
    wins, draws, losses = [0, 0], [0, 0], [0, 0]
    tallies = {"opponent": wins, None: draws, "reference": losses}
    for seed in seeds:
        for side in (0, 1):
            game = _play(models, opponent, seed, side, catalog["rules_version"])
            tallies[game["winner"]][side] += 1
            if seed == seeds.start and side == 0:
                query = {"opponent": opponent, "seed": seed, "reference_side": side,
                         "series_identity": catalog["series_identity"]}
                example = {**query, **game, "viewer_path": "/?" + urlencode(query)}
    pooled = _counts(sum(wins), sum(draws), sum(losses))
    interval, band = assess(pooled["outright_win_rate"], len(seeds), target)
    return {"format": "underhive-calibration-v1", "arena": "demo", "rules_version": catalog["rules_version"],
            "lineup": catalog["lineup"], "opponent": opponent,
            "policies": {k: catalog["policy_provenance"][k] for k in ("reference", opponent)},
            "first_seed": seeds.start, "last_seed": seeds.stop - 1, "seed_count": len(seeds),
            "by_reference_seat": {seat: _counts(wins[i], draws[i], losses[i]) for i, seat in enumerate(("west", "east"))},
            "pooled": pooled, "interval": interval, "target_band": band, "example": example}
