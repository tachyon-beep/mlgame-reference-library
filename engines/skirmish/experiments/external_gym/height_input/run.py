"""Run the paired height intervention against the byte-pinned spectator release."""

import argparse
import copy
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
RELEASE = "ddf9784d56002162f2e85a00382bee66b4d35ee62d293455abe2aee54f448c6d"
DIGEST = {
    "original": "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3",
    "ablated": "db90eb36005d344adad3aa48c590c5091d90d1b36ea642f97bebfa609be0e64c",
}
FIRST = 974830000
N = 128
KEY = "516101:trained"


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def lineups(root, results):
    from demo import lineup_for
    from engine import feature_names
    from spectator_policies import model_provenance

    original = root / "experiments/external_gym/results/actors.json"
    doc = json.loads(original.read_text())
    params = doc["actors"]["516101"]["trained"]
    assert feature_names(5)[6] == "height"
    assert len(params[0][6]) == 16 and all(params[0][6])
    params[0][6] = [0.0] * 16
    doc = {k: doc[k] for k in ("format", "rules_version", "registered_environment",
                               "input_features", "hidden_units")}
    doc["actors"] = {"516101": {"trained": params}}
    doc["derivation"] = {"operation": "zero_input_row", "feature": "height", "index": 6,
                         "source_key": KEY, "source_file_sha256": hashlib.sha256(original.read_bytes()).hexdigest(),
                         "source_model_sha256": DIGEST["original"]}
    ablated = results / "ablated.json"
    ablated.write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    models = {}
    roster = {}
    for arm, path in (("original", original), ("ablated", ablated)):
        models[arm], _ = lineup_for(5, "scales", reference_checkpoint=path, reference_key=KEY)
        roster[arm] = model_provenance(models[arm]["reference"])
        assert roster[arm]["model_sha256"] == DIGEST[arm]
    opponent = model_provenance(models["original"]["scale_0"])
    assert models["original"]["scale_0"] == models["ablated"]["scale_0"]
    assert all(w == 0 for w in models["original"]["scale_0"])
    return models, {**roster, "scale_0": opponent}


def eligible(legal, z):
    moves = [a for a in legal if a["kind"] == "move"]
    for fighter in sorted({a["fighter"] for a in moves}):
        options = {z[a["target"]] for a in moves if a["fighter"] == fighter}
        if 0 in options and max(options) > 0:
            return fighter
    return None


def diagnostic(match, i, fighter, alternative, z):
    from demo import export_observation
    from spectator_policies import probabilities

    record = match.history[i]
    game = match.before_decision(i + 1)
    result = match.compare(i + 1, "ablated", {"ablated": alternative})
    original = record["choices"]
    other = result["choices"]
    assert [e["action"] for e in original] == [e["action"] for e in other] == record["legal"]
    obs = export_observation(game, i + 1)
    x = np.array(obs["features"])
    x[:, obs["feature_names"].index("height")] = 0
    # Compare every legal row to zeroing only the input column.
    raw = match.models[game.turn].descriptor()["parameters"]
    w, b, v = map(np.array, raw)
    logits = np.tanh(x[np.asarray(obs["action_mask"], dtype=bool)] @ w + b) @ v
    e = np.exp(logits - logits.max())
    np.testing.assert_allclose(e / e.sum(), [row["probability"] for row in other], rtol=1e-12)
    native = probabilities(game, match.models[game.turn])
    np.testing.assert_allclose([r["probability"] for r in native],
                               [r["probability"] for r in original], rtol=1e-12)

    def category(action):
        if action["kind"] != "move":
            return "other"
        return "high" if z[action["target"]] > 0 else "low"

    def mass(choices):
        return sum(c["probability"] for c in choices
                   if c["action"]["fighter"] == fighter and category(c["action"]) == "high")

    draw = result["same_draw"]
    actions = [draw[k] for k in ("original_action", "alternative_action")]
    return {"decision": i + 1, "fighter": fighter, "uniform": draw["uniform"],
            "original_mass": mass(original), "ablated_mass": mass(other),
            "original_action": actions[0], "ablated_action": actions[1],
            "original_category": category(actions[0]), "ablated_category": category(actions[1])}


def measure(match, arm, alternative):
    from demo import verify_replay

    z = {n["id"]: n["z"] for n in match.initial["nodes"]}
    info = None
    while not match.game.done:
        match.advance(len(match.history))
    replay = match.replay()
    verified = verify_replay(replay)
    assert verified.done and verified.snapshot() == match.game.snapshot()
    side = match.reference_side
    before = match.initial
    moves = ascents = elevated = decisions = 0
    for i, record in enumerate(match.history):
        act = record["action"]
        assert act in record["legal"]
        if record["side"] == side:
            decisions += 1
            if act["kind"] == "move":
                origin = before["fighters"][act["fighter"]]["node"]
                moves += 1
                elevated += z[act["target"]] > 0
                ascents += z[act["target"]] > z[origin]
            if info is None and arm == "original":
                fighter = eligible(record["legal"], z)
                if fighter is not None:
                    info = diagnostic(match, i, fighter, alternative, z)
        before = record["state"]
    # Independently recount from emitted movement events using physical source/destination.
    events = [d["event"] for d in replay["decisions"] if d["event"]["team"] == side]
    travelled = [e for e in events if e["kind"] == "move"]
    assert (decisions, moves, elevated, ascents) == (
        len(events), len(travelled), sum(z[e["to"]] > 0 for e in travelled),
        sum(z[e["to"]] > z[e["from"]] for e in travelled))
    result = {None: "D", side: "W", 1-side: "L"}[match.game.winner]
    return {"seed": match.seed, "side": side, "arm": arm, "elevated": elevated,
            "ascents": ascents, "moves": moves, "player_decisions": decisions,
            "length": len(match.history), "result": result, "menu": info}


def summarize(rows):
    cells = {}
    for arm in DIGEST:
        for side in (0, 1):
            games = [r for r in rows if r["arm"] == arm and r["side"] == side]
            assert [r["seed"] for r in games] == list(range(FIRST, FIRST + N))
            cells[f"{arm}_{side}"] = {
                "games": len(games), "with_elevated": sum(r["elevated"] > 0 for r in games),
                "wdl": dict(Counter(r["result"] for r in games)),
                **{k: np.mean([r[k] for r in games]) for k in
                   ("elevated", "ascents", "moves", "player_decisions", "length")}}
    values = {(r["seed"], r["side"], r["arm"]): r["elevated"] for r in rows}
    paired = np.array([[values[s, side, "original"] - values[s, side, "ablated"] for side in (0, 1)]
                       for s in range(FIRST, FIRST + N)])
    contrasts = paired.mean(axis=1)
    rng = np.random.default_rng(974830)
    bootstrap = rng.choice(contrasts, size=(10000, N)).mean(axis=1)
    ci = np.percentile(bootstrap, [2.5, 97.5])
    # Independent calculation resamples complete seed IDs and counts multiplicities.
    rng = np.random.default_rng(974830)
    totals = paired.sum(axis=1)
    audit = [int(np.bincount(rng.integers(N, size=N), minlength=N) @ totals)/(2*N)
             for _ in range(10000)]
    np.testing.assert_array_equal(bootstrap, audit)
    np.testing.assert_allclose(ci, np.quantile(audit, [.025, .975]))
    menus = [r["menu"] for r in rows if r["menu"] is not None]
    changed = [m for m in menus if m["original_action"] != m["ablated_action"]]
    return {"cells": cells, "primary": {"original_minus_ablated": contrasts.mean(),
            "west": paired[:, 0].mean(), "east": paired[:, 1].mean(), "ci95": ci.tolist()},
            "menus": {"eligible_by_side": [sum(r["menu"] is not None and r["side"] == side
                                               for r in rows) for side in (0, 1)],
                      "original_mass": np.mean([m["original_mass"] for m in menus]),
                      "ablated_mass": np.mean([m["ablated_mass"] for m in menus]),
                      "mean_difference": np.mean([m["original_mass"] - m["ablated_mass"] for m in menus]),
                      "changed_actions": len(changed),
                      "changed_categories": dict(Counter(m["original_category"] + "->" + m["ablated_category"]
                                                         for m in changed))}}


def run(archive, results):
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == RELEASE
    if results.exists() and any(results.iterdir()):
        raise ValueError("Choose a new or empty results directory")
    results.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        with ZipFile(archive) as bundle:
            bundle.extractall(temp)
        root = Path(temp) / "stand-off-demo"
        sys.path.insert(0, str(root))
        import demo
        assert Path(demo.__file__).parent == root
        models, roster = lineups(root, results)
        rows = []
        for seed in range(FIRST, FIRST + N):
            for side in (0, 1):
                pair = [demo.Match("scale_0", seed, models[arm], reference_side=side, rules_version=5) for arm in DIGEST]
                assert pair[0].initial == pair[1].initial
                for match in pair:
                    assert match.game.rules_version == 5 and match.initial["arena"] == "demo"
                    for seat, rng in enumerate(match.rngs):
                        derived = 8 * seed + 1 + seat
                        expected = np.random.default_rng(derived) if seat == side else random.Random(derived)
                        assert copy.deepcopy(rng).random() == expected.random()
                for arm, match in zip(DIGEST, pair):
                    rows.append(measure(match, arm, models["ablated"]["reference"]))
        assert len(rows) == 512
        summary = summarize(rows)
    (results / "fixtures.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    save(results / "summary.json", {"archive_sha256": RELEASE, "roster": roster, **summary})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(args.archive, args.output)
