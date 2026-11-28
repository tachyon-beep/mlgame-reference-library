"""Find a first decision where the policy difference survives either native random draw."""

import argparse
import csv
import hashlib
import json
import random
from bisect import bisect_right
from itertools import accumulate, count
from pathlib import Path
from threading import Thread
from unittest.mock import Mock
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np

from demo import Handler, Server, export_observation, inspect_replay, lineup_for
from engine import Game
from spectator_policies import probabilities, select


ROOT = Path(__file__).resolve().parents[3]
LINEAR, GYM = "linear-half", "gym-half"
NAMES = (LINEAR, GYM)
PACKS = [
    [LINEAR, ROOT / "experiments/policy_scale_v5/results/policies.json", "0.5"],
    [GYM, ROOT / "experiments/gym_scale_v5/results/checkpoints/gym-scale-0.5.json"],
]


def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def classify(selected):
    a, b = selected[LINEAR][LINEAR], selected[GYM][GYM]
    if selected[LINEAR][GYM] != a or selected[GYM][LINEAR] != b:
        return "a model changes action when the draw swaps"
    if a == b:
        return "both models select the same action"
    if a["fighter"] != b["fighter"]:
        return "models select different fighters"
    if {a["kind"], b["kind"]} == {"hold", "move"}:
        return "qualifies"
    if a["kind"] == b["kind"] == "move" and a["target"] != b["target"]:
        return "qualifies"
    return "action contrast outside the registered route condition"


def evaluate(seed, models):
    game = Game("demo", seed=seed, rules_version=5)
    if game.turn != 1:
        return {"seed": seed, "status": "reference acts first"}

    # Opponent is east at seat 1. Derive its first uniform independently for each native sampler.
    rng_seed = 8 * seed + 2
    draws = {LINEAR: random.Random(rng_seed).random(), GYM: float(np.random.default_rng(rng_seed).random())}
    actions = game.legal_actions()
    selected = {}
    chances = {}
    for name in NAMES:
        choices = probabilities(game, models[name])
        assert [choice["action"] for choice in choices] == actions
        chances[name] = [choice["probability"] for choice in choices]
        cumulative = list(accumulate(chances[name]))
        selected[name] = {}
        for stream, draw in draws.items():
            rng = Mock()
            rng.random.return_value = draw
            action, sampled_choices = select(game, models[name], rng)
            rng.random.assert_called_once_with()
            assert choices == sampled_choices and action == actions[bisect_right(cumulative, draw)]
            selected[name][stream] = action

    return {"seed": seed, "status": classify(selected), "rng_seed": rng_seed, "draws": draws,
            "selected": selected, "actions": actions, "probabilities": chances}


def presenter_link(example, name, identity):
    action = example["selected"][name][name]
    choice = json.dumps([action["fighter"], action["kind"], action["target"]], separators=(",", ":"))
    return "/?" + urlencode({"opponent": name, "seed": example["seed"], "reference_side": 0,
                             "series_identity": identity, "decision": 1, "choice": choice})


class QuietHandler(Handler):
    def log_message(self, *args):
        pass


def request(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def verify_live(base, example):
    seed = example["seed"]
    game = Game("demo", seed=seed, rules_version=5)
    state = game.snapshot()
    observation = export_observation(game, 1)
    # The native linear and float32 Gym features happen to agree exactly in these positions.
    assert observation["features"][:len(example["actions"])] == [
        list(game.features(action)) for action in game.legal_actions()
    ]
    captions = {}
    for name in NAMES:
        started = request(base, "/api/matches", {"opponent": name, "seed": seed, "reference_side": 0})
        assert started["state"] == state
        path = "/api/matches/" + started["id"]
        frame = request(base, path + "/step", {"after": 0})
        saved = request(base, path + "/replay")
        assert request(base, path + "/decisions/1/observation") == observation
        record = saved["decisions"][0]
        assert record["side"] == 1 and record["action"] == example["selected"][name][name]
        assert record["legal"] == frame["legal"] == observation["actions"] == example["actions"]
        assert inspect_replay(saved)["decisions"][0]["choices"] == record["choices"] == frame["choices"]
        assert [c["probability"] for c in frame["choices"]] == example["probabilities"][name]
        assert frame["event"]["rolls"] == []
        captions[name] = frame["event"]["text"]
    return {"native_events": captions, "initial_sha256": digest(state), "observation_sha256": digest(observation),
            "priority_rolls": state["priority_rolls"], "action_rolls": [],
            "legal_rows": len(example["actions"]), "feature_count": len(observation["feature_names"])}


def run(output):
    models, catalog = lineup_for(5, "tiers", add_opponents=PACKS)
    ledger = []
    for seed in count():
        opening = evaluate(seed, models)
        ledger.append((seed, opening["status"]))
        if opening["status"] == "qualifies":
            break

    examples = [evaluate(11, models), opening]
    sources = {name: catalog["policy_provenance"][name] for name in NAMES}
    with Server(("127.0.0.1", 0), rules_version=5, add_opponents=PACKS) as server:
        server.RequestHandlerClass = QuietHandler
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            installed = request(base, "/api/policies")["policy_provenance"]
            assert sources == {name: installed[name] for name in NAMES}
            for example in examples:
                example["http"] = verify_live(base, example)
        finally:
            server.shutdown()
            thread.join()

    evidence = {"examples": examples, "policy_provenance": sources,
                "presenter_links": {n: presenter_link(opening, n, catalog["series_identity"]) for n in NAMES}}
    output.mkdir(parents=True, exist_ok=True)
    with (output / "seeds.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("seed", "result"))
        writer.writerows(ledger)
    (output / "examples.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"First qualifying seed {seed}. Verified both native openings at seeds 11 and {seed} via HTTP.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
