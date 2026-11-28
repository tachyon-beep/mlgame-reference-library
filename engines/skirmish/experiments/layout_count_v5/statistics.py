"""Analyze matched opponents, seats, match seeds, layouts and training pairs."""

import numpy as np


def decode(raw, layouts, seeds):
    """Return outcomes indexed by train pair, arm, board, match seed and learner seat."""
    arms = ("one", "four")
    rows = [[[
        np.frombuffer(raw[str(pair)][arm][board].encode("ascii"), dtype="S1").reshape(seeds, 2)
        for board in layouts] for arm in arms] for pair in range(6)]
    values = np.asarray(rows)
    if not np.all(np.isin(values, [b"W", b"D", b"L"])):
        raise ValueError("Unexpected outcome")
    return values


def by_arm(outcomes):
    rows = {}
    for arm, label in enumerate(("one", "four")):
        values = outcomes[:, arm]
        wins = int((values == b"W").sum())
        draws = int((values == b"D").sum())
        losses = int((values == b"L").sum())
        rows[label] = dict(wins=wins, draws=draws, losses=losses, games=values.size,
                           score=(wins + .5 * draws) / values.size, win_rate=wins / values.size)
    return rows


def paired_metrics(outcomes):
    wins = (outcomes == b"W").astype(float)
    scores = wins + .5 * (outcomes == b"D")
    # Axis order after averaging the two seats: training pair, board, seed, metric.
    return np.stack([m[:, 1].mean(axis=-1) - m[:, 0].mean(axis=-1) for m in (scores, wins)], axis=-1)


def grouped_intervals(contrasts):
    rng = np.random.default_rng(14770301)
    pairs, boards, seeds, _ = contrasts.shape
    batches = []
    for _ in range(100):
        batch = 80
        pair_draws = rng.integers(pairs, size=(batch, pairs))
        board_draws = rng.integers(boards, size=(batch, boards))
        seed_draws = rng.integers(seeds, size=(batch, boards, seeds))
        means = contrasts[pair_draws].mean(axis=1)
        sample = means[np.arange(batch)[:, None, None], board_draws[:, :, None], seed_draws]
        batches.append(sample.mean(axis=(1, 2)))
    return np.quantile(np.concatenate(batches), [.025, .975], axis=0).T.tolist()


def signs(values):
    return dict(positive=int((values > 0).sum()), tied=int((values == 0).sum()), negative=int((values < 0).sum()))


def summarize(raw, boards):
    holdout = decode(raw, boards, 12)
    demo = decode(raw, ["demo"], 64)
    contrasts = paired_metrics(holdout)
    by_pair = contrasts.mean(axis=(1, 2))
    by_map = contrasts.mean(axis=(0, 2))
    delta, win_delta = contrasts.mean(axis=(0, 1, 2)).tolist()
    interval, win_interval = grouped_intervals(contrasts)
    direction = signs(by_pair[:, 0])
    if delta >= .03 and interval[0] > 0 and direction["positive"] >= 4:
        verdict = "four-layout advantage"
    elif delta <= -.03 and interval[1] < 0 and direction["negative"] >= 4:
        verdict = "one-layout advantage"
    elif interval[0] >= -.03 and interval[1] <= .03:
        verdict = "practically equivalent"
    else:
        verdict = "inconclusive"
    return {
        "holdout_by_arm": by_arm(holdout), "fixed_board_by_arm": by_arm(demo),
        "primary_four_minus_one": delta, "primary_ci95": interval, "verdict": verdict,
        "secondary_win_rate_four_minus_one": win_delta, "secondary_win_rate_ci95": win_interval,
        "holdout_by_pair": [{"pair": i, "by_arm": by_arm(holdout[i:i + 1]),
                             "score_difference": float(by_pair[i, 0])} for i in range(len(by_pair))],
        "holdout_map_score_differences": dict(zip(boards, by_map[:, 0].tolist(), strict=True)),
        "holdout_map_signs": signs(by_map[:, 0]), "holdout_training_pair_signs": direction,
        "fixed_board_score_difference": paired_metrics(demo).mean(axis=(0, 1, 2)).tolist()[0],
    }
