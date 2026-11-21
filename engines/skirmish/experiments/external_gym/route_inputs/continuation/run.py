"""Compare two walks from the authentic decision-22 position under 4,096 matched futures."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
import gzip
import hashlib
import io
import json
import multiprocessing
import os
from pathlib import Path
import random
import struct
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = "e89f30b3dfff525926033c3ed49ded7c3a1550f20f4f45d50289c197cf4a24a1"
PROTOCOL = "4511882d01b2964cf16f1dc0ce91a3f3663c39dab3da9170b500a15d50feac7f"
NATIVE = "ea06078f043b49186279bb4723fb2277952f89a3670e48e5994f5e1a4e592c76"
STATE = "4967d294a3b2f4dcc63ef899d40c2c159d57e64536cade26b1ac4fc60c054367"
MENU = "9d9bb79e5580dc812b5f4d8979c4f4187a712a271169c2563440f2050a3060c9"
IDS = range(3639100000, 3639104096)
SEED = 216249992380840
WALKS = {"stairwell": dict(fighter=0, kind="move", target="ramp"), "quay": dict(fighter=0, kind="move", target="quay")}
ONWARD = {"stairwell": ("loft", "stairs"), "quay": ("north", "ladder")}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(data):
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def rng_states(game, rngs):
    return [fingerprint(r.getstate() if hasattr(r, "getstate") else r.bit_generator.state) for r in (game.rng, *rngs)]


def prefix(app):
    from demo import Match, lineup_for
    models, _ = lineup_for(5, "scales", reference_checkpoint=app / "experiments/external_gym/results/actors.json",
                           reference_key="516101:trained")
    match = Match("scale_0", SEED, models, reference_side=0, rules_version=5)
    for _ in range(21):
        match.advance(None)
    assert match.game.round == 4 and match.game.turn == 0
    assert fingerprint(match.game.snapshot()) == STATE and fingerprint(match.game.legal_actions()) == MENU
    return match


def native_draw(match):
    from spectator_policies import select
    rngs = deepcopy(match.rngs)
    chosen, choices = select(match.game, match.models[0], rngs[0])
    assert chosen == WALKS["stairwell"]
    assert (choices[1]["action"], choices[2]["action"]) == (WALKS["quay"], WALKS["stairwell"])
    assert all(choices[i]["probability"] == 0.10350961862951304 for i in (1, 2))
    return rngs


def streams(models, block):
    from spectator_policies import sampler
    keys = [int.from_bytes(hashlib.sha256(f"west-walk-v1/{block}/{label}".encode("ascii")).digest()[:16], "big")
            for label in ("dice", "west", "east")]
    return random.Random(keys[0]), [sampler(model, keys[1+side], side) for side, model in enumerate(models)]


def next_menu(game, arm, seq):
    legal = game.legal_actions()
    destination, route = ONWARD[arm]
    assert game.map.routes[WALKS[arm]["target"]][destination] == route
    move = dict(fighter=0, kind="move", target=destination)
    return dict(next_west=seq, eligible_fighters=",".join(str(i) for i in sorted({a["fighter"] for a in legal})),
                elevation_move_legal=int(move in legal))


def simulate(match, arm, block, trace=False):
    from spectator_policies import select
    game = deepcopy(match.game, {id(match.game.map): match.game.map})
    rngs = native_draw(match)
    if block is not None:
        game.rng, rngs = streams(match.models, block)
    sequence = 21
    events = []
    observed = None
    while not game.done:
        if sequence == 21:
            action = WALKS[arm]
        else:
            if game.turn == 0 and observed is None:
                observed = next_menu(game, arm, sequence + 1)
            side = game.turn
            action, _ = select(game, match.models[side], rngs[side])
        event = game.step(action)
        sequence += 1
        if trace:
            events.append((action, event, game.snapshot(), rng_states(game, rngs)))
    if observed is None:
        observed = dict(next_west=None, eligible_fighters="", elevation_move_legal=None)
    return dict(outcome={0: "W", 1: "L", None: "D"}[game.winner], rounds=game.round, reason=game.reason,
                decisions=sequence, **observed), events


def batch(job):
    app, indices = job
    match = prefix(app)
    rows = []
    for block in indices:
        row = dict(block=block)
        for arm in WALKS:
            outcome, _ = simulate(match, arm, block)
            row.update({arm + "_" + k: v for k, v in outcome.items()})
        rows.append(row)
    return rows


def check_trace(app, arm, block):
    from demo import verify_replay
    from spectator_policies import select
    controller = prefix(app)
    outcome, expected = simulate(controller, arm, block, trace=True)

    def force(game, model, rng):
        action, choices = select(game, model, rng)
        assert action == WALKS["stairwell"]
        game.rng, controller.rngs = streams(controller.models, block)
        return WALKS[arm], choices

    for i, (action, event, state, streams_after) in enumerate(expected):
        if i == 0 and block is not None:
            with patch("demo.select", new=force):
                controller.advance(None)
        else:
            controller.advance(None)
        decision = controller.history[-1]
        assert (decision["action"], decision["event"], controller.game.snapshot()) == (action, event, state)
        assert rng_states(controller.game, controller.rngs) == streams_after
    assert controller.game.done and len(controller.history) == outcome["decisions"]
    checked = dict(**outcome, trace_sha256=fingerprint(expected))
    if block is None:
        replay = controller.replay()
        assert verify_replay(replay).snapshot() == controller.game.snapshot()
        checked["native_replay_sha256"] = sha(json.dumps(replay).encode())
        assert checked["native_replay_sha256"] == NATIVE
    return checked


def analyze(rows):
    value = {"W": 1, "D": 0.5, "L": 0}
    table = {v: Counter() for v in value}
    deltas = []
    for row in rows:
        a, b = (row[arm+"_outcome"] for arm in WALKS)
        table[a][b] += 1
        deltas.append(100 * (value[a] - value[b]))
    diffs = np.array(deltas)
    rng = np.random.default_rng(3639108192)
    reps = []
    for _ in range(100):
        indices = rng.integers(len(rows), size=(200, len(rows)))
        reps.extend(diffs[indices].mean(axis=1))
    outcomes, menus = {}, {}
    for arm in WALKS:
        counts = Counter(row[arm+"_outcome"] for row in rows)
        outcomes[arm] = dict(wins=counts["W"], draws=counts["D"], losses=counts["L"],
                             score_percent=100*(counts["W"] + 0.5*counts["D"])/len(rows))
        patterns = Counter((row[arm+"_next_west"], row[arm+"_eligible_fighters"], row[arm+"_elevation_move_legal"])
                           for row in rows)
        menus[arm] = [dict(next_decision=seq, eligible_fighters=ids, elevation_move_legal=legal, count=count)
                      for (seq, ids, legal), count in patterns.items()]
    return dict(blocks=len(rows), outcomes=outcomes, stairwell_minus_quay_pp=float(diffs.mean()),
                paired_interval_pp=np.quantile(reps, [0.025, 0.975], method="linear").tolist(),
                stairwell_rows_quay_columns={a: {b: table[a][b] for b in value} for a in value}, next_west_menu=menus)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--workers", type=int, choices=(1, 2), default=2)
    args = p.parse_args()
    if sha(args.archive.read_bytes()) != ARCHIVE or sha((HERE / "protocol.rst").read_bytes()) != PROTOCOL:
        p.error("Supply the registered Gym archive and protocol")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        p.error("Choose an empty output directory")
    with TemporaryDirectory() as directory:
        with ZipFile(args.archive) as archive:
            archive.extractall(directory)
        app = Path(directory) / "stand-off-demo"
        sys.path.insert(0, str(app))
        from demo import export_observation
        from spectator_policies import model_provenance
        match = prefix(app)
        obs = export_observation(match.game, 22)
        move_features = [struct.pack("<32f", *obs["features"][s]) for s in (1, 2)]
        assert move_features[0] == move_features[1]
        checks = dict(state_sha256=STATE, legal_sha256=MENU, move_feature_sha256=sha(move_features[0]),
                      models=[model_provenance(m) for m in match.models], native=check_trace(app, "stairwell", None),
                      alternative_traces={str(i): {arm: check_trace(app, arm, i) for arm in WALKS} for i in IDS[:2]})
        jobs = [(app, IDS[i:i+128]) for i in range(0, len(IDS), 128)]
        with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            rows = [row for result in pool.map(batch, jobs) for row in result]
    assert [row["block"] for row in rows] == list(IDS)
    for row in rows[:2]:
        for arm in WALKS:
            for k, v in checks["alternative_traces"][str(row["block"])][arm].items():
                if k != "trace_sha256":
                    assert row[arm+"_"+k] == v
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    with (args.output / "pairs.csv.gz").open("wb") as stream:
        with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as compressed:
            compressed.write(buffer.getvalue().encode())
    save(args.output / "checks.json", checks)
    summary = analyze(rows)
    summary.update(protocol_sha256=PROTOCOL, archive_sha256=ARCHIVE, ledger_sha256=sha(buffer.getvalue().encode()))
    save(args.output / "summary.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
