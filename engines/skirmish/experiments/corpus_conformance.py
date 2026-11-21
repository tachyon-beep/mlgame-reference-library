"""Compare fixed-arena spectator outcomes with independent neutral rule procedures."""
from collections import Counter

from demo import Match, lineup_for
from rules.neutral.executable.activation import ready_board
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


def compare_round_start(state, previous, counts):
    sides = ("A", "B")
    pairs = state["priority_rolls"]
    expected = priority(None if previous is None else sides[previous], pairs)
    assert expected["pairs_used"] == len(pairs)
    assert expected["holder"] == sides[state["priority"]] == sides[state["turn"]]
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


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    models, _ = lineup_for(5, "tiers")
    counts = Counter()
    for seed in range(651000000, 651000032):
        for tier in ("rookie", "regular", "veteran"):
            for seat in (0, 1):
                match = Match(tier, seed, models, reference_side=seat, rules_version=5)
                state = match.initial
                compare_round_start(state, None, counts)
                while not match.game.done:
                    frame = match.advance(None)
                    try:
                        compare(state, frame, counts)
                        if frame["state"]["round"] != state["round"]:
                            assert frame["state"]["round"] == state["round"] + 1
                            compare_round_start(frame["state"], state["priority"], counts)
                    except (AssertionError, ValueError) as exc:
                        raise RuntimeError(f"seed={seed}, tier={tier}, reference={seat}, decision={frame['sequence']}") from exc
                    state = frame["state"]
                    counts["decisions"] += 1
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
    for metric, number in sorted(counts.items()):
        print(f"{metric}: {number}")


if __name__ == "__main__":
    main()
