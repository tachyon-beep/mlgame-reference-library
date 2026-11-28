"""Compare live spectator decisions with independent neutral tabletop procedures."""
import argparse
from collections import Counter
from math import dist

from demo import Match, lineup_for
from rules.neutral.executable.activation import action_budget, alternate, ready_board
from rules.neutral.executable.n008x import climb, crawl, ordinary_move
from rules.neutral.executable.rounds import priority
from rules.neutral.executable.scenarios import presence_end, presence_result
from rules.neutral.executable.supply import shot_supply, supply_check, supply_reload
from rules.neutral.executable.impact import (
    INCAPACITATED, SUPPRESSED, UPRIGHT_FREE, impact_damage, impact_wound,
    recovery_roll, shot_pin, shot_roll,
)


def posture(unit):
    if not unit["alive"]:
        return None
    if unit["seriously_injured"]:
        return INCAPACITATED
    return SUPPRESSED if unit["pinned"] else UPRIGHT_FREE


SIDES = ("A", "B")
ACTION_RULES = {
    "move": "m.ordinary_move", "crawl": "m.prone_crawl", "aim": "m.shot_aim",
    "shoot": "m.shot_declare", "blind_fire": "m.suppressed_fire",
    "stand_up": "m.suppressed_stand", "reload": "m.supply_reload",
}


def ready_by_side(state):
    return {side: [unit["name"] for unit in state["fighters"] if unit["team"] == seat and unit["ready"]]
            for seat, side in enumerate(SIDES)}


def board_routes(state):
    """The demo charges one action per edge and measures a crawl in board coordinates."""
    points = {n["id"]: tuple(n[k] for k in "xyz") for n in state["nodes"]}
    routes = {node: {} for node in points}
    for edge in state["edges"]:
        for start, end in ((edge["a"], edge["b"]), (edge["b"], edge["a"])):
            assert end not in routes[start]
            length = dist(points[start], points[end])
            kind = edge["kind"]
            assert ordinary_move(movement=4, segments=[(length, 1)], facing=0)["reached_destination"]
            if kind in ("stairs", "ladder"):
                height = points[end][2] - points[start][2]
                assert height and climb(vertical=abs(height), upward=height > 0, route=kind,
                                        overhang=0, landing_fits_base=True, current_allowance=4)["reaches_landing"]
            else:
                assert kind == "walk" and points[end][2] == points[start][2]
            routes[start][end] = (kind, length)
    return routes


def compare_movement_menu(frame, unit, available, routes, occupied):
    origin = unit["node"]
    expected = set()
    for end, (_, length) in routes[origin].items():
        if end in occupied:
            continue
        if "m.ordinary_move" in available:
            expected.add(("move", end))
        if "m.prone_crawl" in available:
            spent = crawl(movement=4, declared_path_cost=length, posture=posture(unit))
            if spent["movement_spent"] == length:
                expected.add(("crawl", end))
    offers = [(a["kind"], a["target"]) for a in frame["legal"]
              if a["fighter"] == unit["id"] and a["kind"] in ("move", "crawl")]
    assert len(offers) == len(set(offers)) and set(offers) == expected


def compare_activation_menu(before, frame, eligible, remaining, spent_once, routes):
    moves = frame["legal"]
    actual = frame["event"]
    assert any(all(action[k] == actual[k] for k in ("fighter", "kind", "target")) for action in moves)
    offered_by_actor = {}
    for action in moves:
        unit = before["fighters"][action["fighter"]]
        offered_by_actor.setdefault(unit["name"], set()).add(action["kind"])
    assert set(offered_by_actor) == eligible
    occupied = {unit["node"] for unit in before["fighters"] if unit["alive"]}
    for unit in before["fighters"]:
        if unit["name"] not in eligible:
            continue
        allowed = action_budget(posture=posture(unit), remaining=remaining, spent_once=spent_once)
        compare_movement_menu(frame, unit, allowed["eligible"], routes, occupied)
        offered = offered_by_actor[unit["name"]]
        assert allowed["may_stop"] == ("hold" in offered)
        assert all(ACTION_RULES[k] in allowed["eligible"] for k in offered - {"hold"})
        # These supported options have no geometry or target-selection prerequisites.
        for kind in ("aim", "stand_up", "reload"):
            expected = ACTION_RULES[kind] in allowed["eligible"]
            if kind == "reload":
                expected = expected and unit["out_of_ammo"]
            assert (kind in offered) == expected


def compare_activation(before, frame, spent_once, counts, routes):
    """Carry the once-per-activation history from the preceding observed decision."""
    event, after = frame["event"], frame["state"]
    kind = event["kind"]
    actor = before["fighters"][event["fighter"]]
    team = actor["team"]
    side = SIDES[team]
    assert team == event["team"] == before["turn"] and actor["alive"]
    assert event["round"] == before["round"]
    ready = ready_by_side(before)
    assert all(unit["alive"] or not unit["ready"] for unit in before["fighters"])
    if before["phase"] == "End":
        # Recovery choices belong to the patient, without starting a new activation.
        assert kind in ("recover", "choose_injury") and before["recovery"]["fighter"] == actor["id"]
        assert all(action["kind"] in ("recover", "choose_injury") for action in frame["legal"])
        assert not any(ready.values()) and not spent_once
        assert before["active"] is None and before["actions_left"] == 0
        remaining = 0
        counts["end-phase choices outside activations"] += 1
    else:
        assert before["phase"] == "Action"
        if before["active"] is None:
            assert not spent_once and before["actions_left"] == 0
            selection = alternate(ready_by_side=ready, side_order=list(SIDES), turn=side, selected=actor["name"])
            assert side == selection["side"]
            ready = selection["ready_by_side"]
            eligible = set(selection["eligible"])
            remaining = 2
            counts["activations selected"] += 1
            if actor["seriously_injured"]:
                counts["incapacitated fighters activated"] += 1
        else:
            assert before["active"] == actor["id"] and not actor["ready"]
            eligible = {actor["name"]}
            remaining = before["actions_left"]
            assert remaining == 1
        compare_activation_menu(before, frame, eligible, remaining, spent_once, routes)
        counts["ordinary decisions budget-checked"] += 1
        if kind == "hold":
            assert after["fighters"][actor["id"]]["node"] == actor["node"] == event["from"] == event["to"]
            counts["holds without acting" if remaining == 2 else "holds after one action"] += 1
            remaining = 0
        else:
            paid = action_budget(posture=posture(actor), remaining=remaining,
                                 spent_once=spent_once, proposed=ACTION_RULES[kind])
            assert paid["accepted"]
            remaining, spent_once = paid["remaining"], paid["spent_once"]
            if before["active"] is None and remaining == 0:
                counts["double actions paid"] += 1

    # An incapacitation alone does not consume the struck unit's ready marker.
    # Only a removal eliminates its possible later activation.
    removed = {r["fighter"] for r in event["injuries"] if r["removed"]}
    assert {f["id"] for f in after["fighters"] if f["alive"]} == {
        f["id"] for f in before["fighters"] if f["alive"]} - removed
    for i in removed:
        unit = before["fighters"][i]
        if unit["name"] in ready[SIDES[unit["team"]]]:
            ready[SIDES[unit["team"]]].remove(unit["name"])
            counts["ready fighters removed before selection"] += 1
    for unit in before["fighters"]:
        destination = unit["node"]
        if kind in ("move", "crawl") and unit["id"] == actor["id"]:
            destination = event["target"]
            route, _ = routes[unit["node"]][destination]
            assert event["from"] == unit["node"] and event["to"] == destination and event["route"] == route
            counts[f"{kind} via {route}"] += 1
        assert after["fighters"][unit["id"]]["node"] == destination
    new_round = before["round"] != after["round"]
    if not new_round:
        assert ready_by_side(after) == ready
    assert after["actions_left"] == remaining
    if remaining:
        assert after["active"] == actor["id"] and after["turn"] == team
        assert not new_round and after["phase"] == "Action" and not after["done"]
        assert after["aimed"] == ("m.shot_aim" in spent_once)
        assert after["shot_used"] == ("m.shot_declare" in spent_once)
        return spent_once

    assert after["active"] is None and not after["aimed"] and not after["shot_used"]
    next_owner = alternate(ready_by_side=ready, side_order=list(SIDES), turn=SIDES[1 - team])["side"]
    if next_owner is None and before["phase"] == "Action":
        patients = [u for u in after["fighters"] if u["alive"] and u["seriously_injured"]]
        if patients:
            assert not new_round and not after["done"] and after["phase"] == "End"
            counts["action phases ending with patients"] += 1
    if next_owner is not None:
        assert before["phase"] == after["phase"] == "Action" and not after["done"] and not new_round
        assert SIDES[after["turn"]] == next_owner
        counts["same-side continuations" if next_owner == side else "alternating handoffs"] += 1
    elif new_round:
        # The separately checked priority roll determines the next side.
        assert after["phase"] == "Action" and not after["done"] and after["recovery"] is None
    else:
        assert after["phase"] == "End"
        if not after["done"]:
            patient = after["fighters"][after["recovery"]["fighter"]]
            assert patient["alive"] and patient["seriously_injured"] and patient["team"] == after["turn"]
    return []


def compare_round_start(state, previous, counts):
    pairs = state["priority_rolls"]
    expected = priority(None if previous is None else SIDES[previous], pairs)
    assert expected["pairs_used"] == len(pairs)
    assert expected["holder"] == SIDES[state["priority"]] == SIDES[state["turn"]]
    deployed = [f["name"] for f in state["fighters"] if f["alive"]]
    assert ready_board(on_board=deployed)["ready"] == [f["name"] for f in state["fighters"] if f["ready"]]
    counts["round starts"] += 1
    if pairs[0][0] == pairs[0][1]:
        counts["opening tie rerolls" if previous is None else "later tie transfers"] += 1


def compare(before, frame, counts):
    event = frame["event"]
    after = frame["state"]["fighters"]
    if event["kind"] in ("shoot", "blind_fire", "reload"):
        actor = before["fighters"][event["fighter"]]
        ammo = event["ammo"]
        profiles = {"rifle": "depleted" if actor["out_of_ammo"] else "ready"}
        assert ammo["target"] == 4
        if event["kind"] == "reload":
            result = supply_reload(profiles, "rifle", posture(actor), 4, [ammo["check"]])
            assert result["eligible"] and ammo["firepower"] is None
            counts["reloads"] += 1
        elif shot_supply(True, ammo["firepower"])["alert"]:
            result = supply_check(profiles, "rifle", 4, [ammo["check"]])
            assert result["attack_continues"]
            counts["supply alerts"] += 1
            counts["depleting shots"] += int(not result["passed"])
        else:
            assert profiles["rifle"] == "ready" and ammo["check"] is None
            result = {"profiles": profiles, "passed": None}
        depleted = result["profiles"]["rifle"] == "depleted"
        assert ammo["passed"] == result["passed"]
        assert depleted == ammo["out_of_ammo"] == after[actor["id"]]["out_of_ammo"]
    if event["kind"] in ("shoot", "blind_fire"):
        unit = before["fighters"][event["target"]]
        faces = event["rolls"]
        nodes = {node["id"]: node for node in before["nodes"]}
        origin = nodes[before["fighters"][event["fighter"]]["node"]]
        target = nodes[unit["node"]]
        long_band = sum((origin[c] - target[c]) ** 2 for c in "xyz") > 2.5 ** 2
        adjustment = int(before["aimed"]) - 2 * int(event["kind"] == "blind_fire")
        confirmation = faces[1] if event["improbable"] and faces[0] == 6 else None
        shot = shot_roll(4, posture(unit), "partial" if target["cover"] else "open",
                        long_band, int(not long_band), adjustment, faces[0], confirmation)
        assert (shot["hit"], shot["required"], shot["exceptional"]) == (
            event["hit"], event["hit_target"], event["improbable"])
        counts["shots"] += 1
        if shot["exceptional"]:
            counts["exceptional shots"] += 1
        if shot["hit"]:
            counts["hits"] += 1
            pinned = shot_pin(posture(unit))
            assert pinned["newly_suppressed"] == (event["pinned"] == unit["id"])
            wound = impact_wound(3, unit["toughness"], faces[-1])
            assert wound["required"] == event["wound_target"]
            shot_injuries = [r for r in event["injuries"] if r["source"] == "shot"]
            assert bool(shot_injuries) == wound["wounded"]
            if wound["wounded"]:
                counts["wounds"] += 1
                expected = impact_damage(unit["hp"], 1, pinned["posture"], unit["toughness"], shot_injuries[0]["rolls"])
                actual = after[unit["id"]]
                assert (actual["hp"], actual["toughness"], posture(actual)) == (
                    expected["reserve"], expected["resistance"], expected["posture"])
            else:
                assert posture(after[unit["id"]]) == pinned["posture"]
    for record in event.get("injuries", []):
        if record["source"] != "recovery" or record["chosen"] is None:
            continue
        patient = record["fighter"]
        assisted = record["helper"] is not None
        expected = recovery_roll(before["fighters"][patient]["toughness"], record["rolls"], record["chosen"], assisted)
        assert (after[patient]["toughness"], posture(after[patient])) == (expected["resistance"], expected["posture"])
        counts["assisted recoveries" if assisted else "unassisted recoveries"] += 1


def audit_arena(models, arena, seeds):
    counts = Counter()
    for seed in seeds:
        for tier in ("rookie", "regular", "veteran"):
            for seat in (0, 1):
                match = Match(tier, seed, models, arena=arena, reference_side=seat, rules_version=5)
                state = match.initial
                routes = board_routes(state)
                spent_once = []
                compare_round_start(state, None, counts)
                while not match.game.done:
                    frame = match.advance(None)
                    try:
                        compare(state, frame, counts)
                        spent_once = compare_activation(state, frame, spent_once, counts, routes)
                        if frame["state"]["round"] != state["round"]:
                            assert frame["state"]["round"] == state["round"] + 1
                            compare_round_start(frame["state"], state["priority"], counts)
                    except (AssertionError, ValueError) as exc:
                        raise RuntimeError(f"arena={arena}, seed={seed}, tier={tier}, reference={seat}, decision={frame['sequence']}") from exc
                    state = frame["state"]
                    counts["decisions"] += 1
                    counts["movement options"] += sum(a["kind"] in ("move", "crawl") for a in frame["legal"])
                assert not match.game.legal_actions()
                board = [sum(f["alive"] for f in state["fighters"] if f["team"] == side) for side in (0, 1)]
                verdict = presence_result(on_board=board)
                if presence_end(round_end=True, on_board=board)["ended"]:
                    assert state["reason"] == "elimination" and state["winner"] == verdict["winner"]
                    counts["source endings"] += 1
                else:
                    assert verdict["status"] == "ongoing" and state["round"] == 18
                    assert state["reason"] == "round_limit" and state["winner"] is None
                    counts["demo cap endings"] += 1
                counts["battles"] += 1
    return counts


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workshop", action="store_true",
                        help="audit three held-out Workshop v2 layouts, eight paired seeds each")
    args = parser.parse_args()
    models, _ = lineup_for(5, "tiers")
    if args.workshop:
        print("Workshop v2 difficulty-validation fixtures, rules v5. Reference in both seats against Rookie, Regular and Veteran.")
        print("One adjacent station per action. Straight 3D edge lengths in demo board units, Move 4, Crawl 2.")
        counts = Counter()
        for layout in (29471000, 29471031, 29471063):
            # The validation protocol reserves 24 paired seeds per consecutive layout.
            first = 791410000 + 24 * (layout - 29471000)
            arena = f"workshop-v2-{layout}"
            results = audit_arena(models, arena, range(first, first + 8))
            print(f"{arena}, seeds {first}–{first + 7}: {results['battles']} battles, "
                  f"{results['decisions']} decisions, {results['movement options']} movement options")
            counts.update(results)
    else:
        counts = audit_arena(models, "demo", range(651000000, 651000032))
        del counts["movement options"]  # Keep the original fixed-arena report format.
    for metric, number in sorted(counts.items()):
        print(f"{metric}: {number}")


if __name__ == "__main__":
    main()
