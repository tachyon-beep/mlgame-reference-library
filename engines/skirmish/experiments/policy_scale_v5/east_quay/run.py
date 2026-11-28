"""Reproduce the registered East quay comparison; run as a module from the project root."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev
from unittest.mock import patch

from demo import Match, dynamic_state, verify_replay
from engine import Game
from policy import choose
from scale_lineup import load_lineup
from spectator_policies import model_provenance, probabilities, sampler, select


HERE = Path(__file__).resolve().parent
PROTOCOL = "873999f65eca98fb34a5a5e3577833681be6d6e34af4354ba835ea63ffe89fc4"
FUTURES = range(931240000, 931242048)
CHECKED = FUTURES[:8]
OPEN = {"fighter": 2, "kind": "move", "target": "dock"}
ARMS = {"hold": {"fighter": 2, "kind": "hold", "target": None},
        "barricade": {"fighter": 2, "kind": "move", "target": "east"}}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def examine_opening(models):
    menus = []
    snapshots = []
    for key in ("scale_0", "scale_100"):
        match = Match(key, 11, models, rules_version=5)
        match.advance(0)
        require(match.history[0]["action"] == OPEN, "Preset opening changed")
        game = match.game
        require((game.turn, game.active, game.actions_left) == (1, 2, 1), "Unexpected actor or budget")
        snapshots.append(game.snapshot())
        menus.append(game.legal_actions())
    require(snapshots[0] == snapshots[1] and menus[0] == menus[1], "Preset state or menu differs")
    choices = probabilities(game, models["scale_100"])
    for action in ARMS.values():
        require(any(c["action"] == action and c["probability"] > 0 for c in choices), "Unreachable choice")
    return {"snapshot_sha256": fingerprint(snapshots[0]), "veteran_choices": choices}


def outcome(game):
    return "D" if game.winner is None else "W" if game.winner == 1 else "L"


def simulate(models, arm, future, keep_trace=False):
    seats = (models["reference"], models["scale_100"])
    game = Game("demo", 11, rules_version=5)
    rngs = [sampler(model, 11, side) for side, model in enumerate(seats)]
    number = 0
    shot = 0
    trace = []
    while not game.done:
        number += 1
        side = game.turn
        action = choose(game, seats[side], rngs[side])
        if number == 1:
            require(action == OPEN, "Seed-11 opening changed")
        if number == 2:
            require(action == ARMS["barricade"], "Natural Veteran draw changed")
            action = ARMS[arm]
            if future is not None:
                game.rng.seed(8 * future)
                rngs = [sampler(model, future, s) for s, model in enumerate(seats)]
        event = game.step(action)
        if 3 <= number <= 10 and event["fighter"] == 2 and event["kind"] in ("shoot", "blind_fire") and not shot:
            shot = number
        if keep_trace:
            trace.append((action, event, dynamic_state(game.snapshot())))
    return {"shot_decision": shot, "outcome": outcome(game), "decisions": number}, trace


def verify_controller(models, arm, future, trace, natural=False):
    """Keep Match's normal scoring, state transitions and sampling; substitute just decision two."""
    live = Match("scale_100", 11, models, rules_version=5)
    live.advance(0)
    if natural:
        live.advance(1)
    else:
        def intervene(game, model, rng):
            chosen, choices = select(game, model, rng)
            require(chosen == ARMS["barricade"], "Controller natural draw disagrees")
            if future is not None:
                game.rng.seed(8 * future)
                for side in (0, 1):
                    live.rngs[side].seed(8 * future + 1 + side)
            return ARMS[arm], choices

        with patch("demo.select", new=intervene):
            live.advance(1)
    while not live.game.done:
        live.advance(len(live.history))
    controller = [(h["action"], h["event"], h["state"]) for h in live.history]
    require(trace == controller, "Game and Match disagree on a sampled action, event or state")
    if natural:
        game = verify_replay(live.replay())
        require(game.snapshot() == live.game.snapshot(), "Natural replay failed separate verification")
    return fingerprint(controller)


def paired_contrast(hold, barricade):
    diff = [int(b) - int(h) for h, b in zip(hold, barricade)]
    estimate = mean(diff)
    half = 1.96 * stdev(diff) / math.sqrt(len(diff))
    return {"barricade_minus_hold_pp": round(100 * estimate, 4),
            "paired_mc95_pp": [round(100 * (estimate-half), 4), round(100 * (estimate+half), 4)]}


def summarize(rows):
    held = [r["hold_shot_decision"] != 0 for r in rows]
    advanced = [r["barricade_shot_decision"] != 0 for r in rows]
    hold_won = [r["hold_outcome"] == "W" for r in rows]
    barricade_won = [r["barricade_outcome"] == "W" for r in rows]
    joint = Counter((r["hold_outcome"], r["barricade_outcome"]) for r in rows)
    return {"pairs": len(rows), "b1_shot_decisions_3_to_10": {
                "hold": sum(held), "barricade": sum(advanced),
                "hold_only": sum(h and not b for h, b in zip(held, advanced)),
                "barricade_only": sum(b and not h for h, b in zip(held, advanced)),
                **paired_contrast(held, advanced)},
            "veteran_terminal": {
                arm: {status: sum(r[arm + "_outcome"] == status for r in rows) for status in "WDL"}
                for arm in ARMS},
            "terminal_joint_hold_rows_barricade_columns": {
                h: {b: joint[h, b] for b in "WDL"} for h in "WDL"},
            "veteran_win_contrast": paired_contrast(hold_won, barricade_won)}


def run(output):
    require(hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest() == PROTOCOL, "Protocol changed")
    models, _ = load_lineup()
    result = {"protocol_sha256": PROTOCOL, "opening_seed": 11, "reference_side": 0, "rules_version": 5,
              "policies_sha256": {k: model_provenance(models[k])["model_sha256"] for k in ("reference", "scale_100")},
              "opening": examine_opening(models), "native_seed_11": {}, "checked_continuations": {}}
    for arm in ARMS:
        measured, trace = simulate(models, arm, None, keep_trace=True)
        trace_hash = verify_controller(models, arm, None, trace)
        if arm == "barricade":
            require(verify_controller(models, arm, None, trace, natural=True) == trace_hash,
                    "Imposing the natural action altered the native trajectory")
        result["native_seed_11"][arm] = {**measured, "trace_sha256": trace_hash,
                                        "through_10": [event["text"] for _, event, _ in trace[:10]]}
    rows = []
    for future in FUTURES:
        row = {"continuation_id": future}
        for arm in ARMS:
            measured, trace = simulate(models, arm, future, keep_trace=future in CHECKED)
            row.update({arm + "_" + key: val for key, val in measured.items()})
            if future in CHECKED:
                result["checked_continuations"].setdefault(future, {})[arm] = verify_controller(models, arm, future, trace)
        rows.append(row)
    output.mkdir(parents=True, exist_ok=True)
    ledger = output / "pairs.csv"
    with ledger.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    result.update(summarize(rows))
    result["ledger_sha256"] = hashlib.sha256(ledger.read_bytes()).hexdigest()
    (output / "summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summarize(rows), indent=2))


def check_live(output):
    from threading import Thread
    from demo import Server
    from experiments.policy_scale_v5.ladder.audit import QuietHandler, spectator_replay

    expected = json.loads((output / "summary.json").read_text())["native_seed_11"]["barricade"]
    with Server(("127.0.0.1", 0), rules_version=5, lineup="scales") as server:
        server.RequestHandlerClass = QuietHandler
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            replay, final = spectator_replay(f"http://127.0.0.1:{server.server_port}", 11, 0, "1")
        finally:
            server.shutdown()
            thread.join()
    traced = [(h["action"], h["event"], h["state"]) for h in replay["decisions"]]
    verified = verify_replay(replay)
    require(fingerprint(traced) == expected["trace_sha256"] and verified.snapshot() == final,
            "HTTP replay disagrees with the unmodified native control")
    print(f"Verified {len(traced)} native decisions through the live HTTP controller and replay verifier.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-live", action="store_true", help="check native seed 11 against existing results over HTTP")
    args = parser.parse_args()
    if args.check_live:
        check_live(args.output)
    else:
        run(args.output)
