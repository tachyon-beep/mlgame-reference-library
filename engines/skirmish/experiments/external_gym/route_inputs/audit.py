"""Find exact same-fighter move-input ties in the 34 recorded exhibition games."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import struct
import sys

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[var] = "1"

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from demo import Match, export_observation, lineup_for, verify_replay
from experiments.external_gym.actor import load_actor

LEDGER = ROOT / "experiments/projector_pacing/gym-retention.csv"
PACK = ROOT / "experiments/external_gym/results/actors.json"
PACK_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
PLAYER_SHA = "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3"
FIELDS = ("player_menus", "selected_moves", "multi_destination_menus", "equal_input_menus", "selected_equal_input_moves")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def location(node):
    return tuple(node[k] for k in ("x", "y", "z"))


def compare_menu(game, obs):
    moves = [(i, a) for i, a in enumerate(obs["actions"]) if a["kind"] == "move"]
    nodes = game.map.nodes
    pairs = [(i, j) for (i, a), (j, b) in combinations(moves, 2)
             if a["fighter"] == b["fighter"] and location(nodes[a["target"]]) != location(nodes[b["target"]])]
    rows = [struct.pack("<32f", *row) for row in obs["features"][:len(obs["actions"])]]
    assert len(rows) == sum(obs["action_mask"]) == len(obs["actions"])
    return pairs, [(i, j) for i, j in pairs if rows[i] == rows[j]], rows


def option(game, slot, action, p):
    source = game.fighters[action["fighter"]]
    node = game.map.nodes[action["target"]]
    return dict(slot=slot, fighter=source["name"], origin=source["node"], target=action["target"],
                label=node["label"], coordinates=location(node), route=game.map.routes[source["node"]][action["target"]],
                probability=p, onward_elevation_routes={game.map.nodes[k]["label"]: v for k, v in game.map.routes[action["target"]].items()
                                                        if v in ("stairs", "ladder")})


def archive_ids(folder):
    if folder is None:
        return {}
    done = [r for line in (folder / "evidence.jsonl").read_text().splitlines()
            if (r := json.loads(line))["type"] == "match_complete"]
    assert len(done) == 34
    return {r["seed"]: r for r in done}


def audit(folder):
    archived = archive_ids(folder)
    with LEDGER.open(newline="") as source:
        ledger = list(csv.DictReader(source))
    assert len(ledger) == len({r["seed"] for r in ledger}) == 34
    assert sha(PACK.read_bytes()) == PACK_SHA
    models, catalog = lineup_for(5, "scales", reference_checkpoint=PACK, reference_key="516101:trained")
    assert catalog["policy_provenance"]["reference"]["model_sha256"] == PLAYER_SHA
    actor = load_actor(PACK, 516101, "trained", expected_sha256=PACK_SHA)
    games = []
    first = None
    first_multi = None
    lastbit_example = None
    pairwise = Counter()
    max_gap = 0.0
    for n, row in enumerate(ledger, 1):
        seed, seat, name = int(row["seed"]), int(row["reference_side"]), row["opponent"]
        assert seat == 0 and int(row["n"]) == n
        match = Match(name, seed, models, reference_side=seat, rules_version=5)
        counts = Counter()
        while not match.game.done:
            game = match.game
            if game.turn != seat:
                match.advance(None)
                continue
            seq = len(match.history) + 1
            obs = export_observation(game, seq)
            pairs, ties, packed = compare_menu(game, obs)
            if pairs and first_multi is None:
                first_multi = dict(n=n, seed=seed, decision=seq)
            # No other policy evaluation changes the live sampler's RNG.
            pending = None
            if ties and first is None:
                i, j = ties[0]
                obs_p = actor.probabilities(obs)
                pending = dict(n=n, seed=seed, opponent=name, player_side=seat, decision=seq,
                               first_pair=[option(game, s, obs["actions"][s], float(obs_p[s])) for s in (i, j)],
                               row_sha256=sha(packed[i]), equal_row=obs["features"][i],
                               feature_names=obs["feature_names"], legal_actions=len(obs["actions"]))
            match.advance(None)
            live = match.history[-1]
            assert obs["actions"] == live["legal"]
            chosen = live["legal"].index(live["action"])
            counts["player_menus"] += 1
            counts["selected_moves"] += live["action"]["kind"] == "move"
            counts["multi_destination_menus"] += bool(pairs)
            counts["equal_input_menus"] += bool(ties)
            counts["selected_equal_input_moves"] += any(chosen == s for pair in ties for s in pair)
            for i, j in ties:
                p, q = (live["choices"][s]["probability"] for s in (i, j))
                gap = abs(p - q)
                pairwise["exact_input_pairs"] += 1
                pairwise["exactly_equal_recorded_probabilities"] += p == q
                max_gap = max(max_gap, gap)
                if p != q and chosen in (i, j):
                    pairwise["differing_probability_pairs_with_member_selected"] += 1
                if p != q and lastbit_example is None:
                    lastbit_example = dict(n=n, seed=seed, opponent=name, decision=seq, slots=[i, j],
                                           targets=[obs["actions"][s]["target"] for s in (i, j)],
                                           probabilities=[p, q], sampled_slot=chosen)
            if pending:
                for item in pending["first_pair"]:
                    assert item["probability"] == live["choices"][item["slot"]]["probability"]
                pending.update(sampled_action=live["action"], sampled_caption=live["event"]["text"],
                               sampled_probability=live["choices"][chosen]["probability"])
                first = pending
        replay = match.replay()
        raw = json.dumps(replay).encode()
        assert sha(raw) == row["replay_sha256"] and len(match.history) == int(row["decisions"])
        if archived:
            entry = archived[seed]
            original = gzip.decompress((folder / entry["verified_export"]).read_bytes())
            terminal = (folder / (entry["id"] + ".cli.json")).read_bytes()
            assert original == terminal == raw and verify_replay(json.loads(original)).done
        games.append(dict(n=n, seed=seed, opponent=name, **{k: counts[k] for k in FIELDS}))
    totals = {k: sum(r[k] for r in games) for k in FIELDS}
    return dict(ledger_sha256=sha(LEDGER.read_bytes()), player_model_sha256=PLAYER_SHA,
                replay_sha256_matches=len(games), all_decisions=sum(int(r["decisions"]) for r in ledger),
                counts=totals, games_with_equal_input=sum(r["equal_input_menus"] > 0 for r in games),
                games_with_selected_equal_input_move=sum(r["selected_equal_input_moves"] > 0 for r in games),
                first_multi_destination=first_multi, first_equal_input=first, identical_row_pair_counts=dict(pairwise),
                max_probability_difference_on_identical_rows=max_gap, first_lastbit_pair=lastbit_example, by_game=games)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="Original sustained evidence directory, with evidence.jsonl and exports")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.archives)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "by_game"}, indent=2))
