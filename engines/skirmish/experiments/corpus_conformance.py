"""Compare fixed-arena spectator outcomes with independent neutral rule procedures."""
from collections import Counter

from demo import Match, lineup_for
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


def compare(before, frame, counts):
    event = frame["event"]
    after = frame["state"]["fighters"]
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
                while not match.game.done:
                    frame = match.advance(None)
                    try:
                        compare(state, frame, counts)
                    except (AssertionError, ValueError) as exc:
                        raise RuntimeError(f"seed={seed}, tier={tier}, reference={seat}, decision={frame['sequence']}") from exc
                    state = frame["state"]
                    counts["decisions"] += 1
                counts["battles"] += 1
    for metric, number in sorted(counts.items()):
        print(f"{metric}: {number}")


if __name__ == "__main__":
    main()
