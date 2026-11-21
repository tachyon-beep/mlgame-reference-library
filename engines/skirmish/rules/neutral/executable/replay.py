"""Replay the supplied two-round worked example with its recorded dice.

Round priority, checks, range, supply, hits, injuries, recovery, side morale,
departure points and the victory decision call registered rules. This fixture
supplies the chosen units and the open lane. Alternation, movement allowance
and the two action costs are resolved by their registered procedures. Both
crews have ordinary line members, so nobody grants an automatic flight pass.
No cards are played. This replay reads the example as a sequence of checkpoints.
"""

from dataclasses import dataclass
import json
from math import dist
from pathlib import Path

from .impact import INCAPACITATED, SUPPRESSED, UPRIGHT_FREE


@dataclass
class _Unit:
    side: str
    x: float
    y: float
    reserve: int
    resistance: int
    posture: str | None = UPRIGHT_FREE
    departure: str | None = None
    ready: bool = False

    def gap(self, other, diameter):
        return dist((self.x, self.y), (other.x, other.y)) - diameter


def _expect(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")


def replay():
    """Return the resolved encounter, raising AssertionError at the first mismatch."""
    from .__main__ import registry

    rules = registry()
    directory = Path(__file__).resolve().parents[1]
    example = json.loads((directory / "battle-slice.json").read_text())
    mechanics = json.loads((directory / "mechanics.json").read_text())["mechanics"]
    params = {entry["id"]: entry["parameters"] for entry in mechanics if "parameters" in entry}
    setup = example["setup"]
    steps = example["worked_play"]
    _expect("worked checkpoint count", len(steps), 7)
    sides = setup["sides"]
    _expect("two-side example", sides, ["A", "B"])
    board = setup["board"]
    diameter = board["base_diameter_in"]
    profile = setup["unit_profile"]
    weapon_id, armour_id = setup["loadout"]
    weapon, armour = params[weapon_id], params[armour_id]
    units = {
        f"{side}{number}": _Unit(side, board["base_center_x_in"][side], y,
                                profile["t.reserve_points"], profile["t.resistance"])
        for side in sides
        for number, y in zip(setup["unit_numbers"], board["base_center_y_in_for_unit_numbers"], strict=True)
    }
    crew_size = len(setup["unit_numbers"])
    points = dict.fromkeys(sides, 0)
    priority = None
    turn = None
    checkpoints = []

    def board_counts():
        return [sum(u.side == side and u.departure is None for u in units.values()) for side in sides]

    def ready_count():
        return sum(u.ready for u in units.values())

    def new_round(dice):
        nonlocal priority, turn
        result = rules["m.priority_duel"](previous_holder=priority, pairs=[[dice[side] for side in sides]])
        priority = result["holder"]
        turn = priority
        deployed = [key for key, unit in units.items() if unit.departure is None]
        ready = set(rules["m.ready_board"](on_board=deployed)["ready"])
        for key, unit in units.items():
            unit.ready = key in ready
        return priority

    def activate(unit_id):
        nonlocal turn
        unit = units[unit_id]
        ready = {side: [key for key, member in units.items()
                        if member.side == side and member.ready and member.departure is None]
                 for side in sides}
        selection = rules["m.alternate"](ready_by_side=ready, side_order=sides, turn=turn, selected=unit_id)
        turn = selection["next_side"]
        unit.ready = False

    def remove(unit, reason):
        _expect("single departure per unit", unit.departure, None)
        unit.departure = reason
        unit.ready = False
        unit.posture = None
        beneficiary = next(side for side in sides if side != unit.side)
        score = rules["m.presence_points"](current_score=points[beneficiary],
                                           opposing_rank="other", departure=reason)
        points[beneficiary] = score["score"]

    def morale(side, previously_failed, die=None):
        return rules["m.side_morale_test"](
            starting_size=crew_size,
            incapacitated=sum(u.side == side and u.posture == INCAPACITATED for u in units.values()),
            casualties=sum(u.side == side and u.departure == "casualty" for u in units.values()),
            previously_failed=previously_failed, die=die)

    deployment_faces = steps[0]["dice"]
    first_side = rules["m.rolloff"](sides=sides, rounds=[deployment_faces])["winner"]
    _expect("first deployment", first_side, "A")
    _expect("crew size per side", board_counts(), [10, 10])
    crew_values = [count * setup["unit_value"] for count in board_counts()]
    _expect("crew values", crew_values, [setup["crew_value_per_side"]] * len(sides))
    scenario = rules["m.presence_setup"](crew_values=crew_values)
    deck = rules["m.card_deck"](board="open", eligible_roster_decks=[])["cards"]
    catalogue = json.loads((directory / "tactical-cards.json").read_text())["cards"]
    effects = {card["id"]: card["rule"] for card in catalogue}
    for index, side in enumerate(sides):
        members = [key for key, unit in units.items() if unit.side == side]
        crew = rules["m.crew_choose"](cards_by_member={key: [key] for key in members},
                                     unavailable=[], selected=members, count=scenario["chosen_units_per_side"])
        _expect("each deployed member has a crew card", crew["cards"], members)
        hand = rules["m.card_hand"](deck=deck, selection_method="choose", count=scenario["chosen"][index],
                                    chosen=setup["chosen_card_copies"], chosen_pool=scenario["chosen_pool"])["hand"]
        _expect("chosen scenario effects", [effects[copy] for copy in hand], setup["cards_per_side"])
        _expect("no extra draws", (scenario["mandatory_random"][index], scenario["optional_random_max"][index]),
                (0, 0))
    clearance = min(abs(unit.x - board["divider_x_in"]) - diameter / 2 for unit in units.values())
    _expect("deployment clearance", clearance >= 12, True)
    opening_gap = units["A1"].gap(units["B1"], diameter)
    _expect("opening gap", opening_gap, 28)
    checkpoints.append({"when": steps[0]["when"], "first_side": first_side,
                        "minimum_divider_clearance_in": clearance, "opposing_gap_in": opening_gap})

    _expect("opening priority", new_round(steps[1]["dice"]), "A")
    _expect("opening readiness", ready_count(), 20)
    checkpoints.append({"when": steps[1]["when"], "priority": priority, "ready_units": ready_count()})

    shot_inputs = steps[2]["dice"]
    common = shot_inputs["per_shot"]
    shots = []
    injury_by_target = shot_inputs["injury_by_target"]
    _expect("declared shot recipients", set(injury_by_target), {f"B{i}" for i in range(1, 6)})
    for slot in range(1, 6):
        attacker_id, target_id = f"A{slot}", f"B{slot}"
        injury_face = injury_by_target[target_id]
        attacker, target = units[attacker_id], units[target_id]
        activate(attacker_id)
        move = rules["m.action_budget"](posture=attacker.posture, proposed="m.ordinary_move")
        _expect("movement action accepted", move["accepted"], True)
        path = rules["m.ordinary_move"](movement=profile["t.movement_allowance"],
                                       segments=[[5, 1]], facing=0)
        _expect("declared move complete", path["reached_destination"], True)
        attacker.x += path["distance"]
        gap = attacker.gap(target, diameter)
        opposing = [other for other in units.values() if other.side != attacker.side and other.departure is None]
        _expect("same visible firing lane", attacker.y, target.y)
        sight = rules["m.shot_sight"](substantive_part_visible=True, in_forward_arc=target.x > attacker.x,
                                     observer_posture=attacker.posture)
        declaration = rules["m.shot_declare"](
            posture=attacker.posture, slots=move["remaining"], used_shoot=False, item=weapon_id,
            profile=weapon_id, target=target_id, carried_usable_profiles={weapon_id: [weapon_id]},
            eligible_targets=[target_id] if sight["in_shooting_arc_and_sight"] else [])
        _expect("eligible declared shot consumes last slot",
                (declaration["allowed"], declaration["slots_remaining"]), (True, 0))
        _expect("closest enemy footprint", gap, min(attacker.gap(other, diameter) for other in opposing))
        _expect("post-movement gap", gap, 23)
        band = rules["m.shot_range"](distance_in=gap, short_max_in=weapon["short_max_in"],
                                     long_max_in=weapon["long_max_in"], short_accuracy=weapon["short_accuracy"],
                                     long_accuracy=weapon["long_accuracy"])
        _expect("long range", (band["band"], band["automatic_miss"]), ("long", False))
        supply_face = common["supply"]
        supply = rules["m.shot_supply"](has_supply_rating=weapon["supply_target"] is not None, face=supply_face)
        _expect("no supply check required", supply["alert"], False)
        hit = rules["m.shot_roll"](accuracy=profile["t.ranged_accuracy"], target_posture=target.posture,
                                   cover="open", long_band=band["band"] == "long", band_modifier=band["accuracy"],
                                   other_modifier=0, hit_die=common["hit"])
        _expect("direct shot hits", hit["hit"], True)
        pin = rules["m.shot_pin"](posture=target.posture)
        _expect("suppression precedes wound check", pin["newly_suppressed"], True)
        target.posture = pin["posture"]
        wound = rules["m.impact_wound"](strength=weapon["strength"], resistance=target.resistance,
                                        die=common["wound"])
        _expect("wound check", wound["wounded"], True)
        save = rules["m.impact_save"](armour_target=armour["ordinary_target"],
                                      penetration=weapon["penetration"], die=common["save"])
        _expect("wound passes protection", save["saved"], False)
        damage = rules["m.impact_damage"](reserve=target.reserve, damage=weapon["damage"],
                                          posture=target.posture, resistance=target.resistance,
                                          injury_dice=[injury_face])
        target.reserve, target.resistance = damage["reserve"], damage["resistance"]
        target.posture = damage["posture"]
        if damage["removed"]:
            remove(target, "casualty")
        neighbours = [other for other in units.values() if other is not target and other.side == target.side
                      and other.departure is None]
        closest_ally = min(target.gap(other, diameter) for other in neighbours)
        _expect("local morale radius clear", closest_ally > 3, True)
        shots.append({"attacker": attacker_id, "target": target_id, "gap_in": gap,
                      "nearest_target_ally_in": closest_ally, "suppressed_before_wounding": True,
                      "supply_face": supply_face, "supply_check_required": supply["alert"], "injury_face": injury_face,
                      "reserve": target.reserve, "posture": target.posture, "departure": target.departure})
        activate(f"B{crew_size + 1 - slot}")

    _expect("first five casualties", [shot["departure"] for shot in shots], ["casualty"] * 4 + [None])
    _expect("first round points", points, {"A": 4, "B": 0})
    _expect("injured B5", (units["B5"].posture, units["B5"].reserve), (INCAPACITATED, 0))
    checkpoints.append({"when": steps[2]["when"], "shots": shots, "points": points.copy()})
    activate("A6")
    activate("B5")
    for number in setup["unit_numbers"][6:]:
        activate(f"A{number}")
    _expect("round one readiness spent", ready_count(), 0)
    _expect("round one units remaining", board_counts(), [10, 6])
    checkpoints.append({"when": steps[3]["when"], "on_board": board_counts(), "ready_units": ready_count()})

    end_faces = steps[4]["dice"]
    _expect("A morale needs no roll", morale("A", False)["dice_used"], 0)
    side_check = morale("B", False, end_faces["B_morale"])
    _expect("B fails morale before recovery", (side_check["total"], side_check["failed"]), (11, True))
    patient = units["B5"]
    for helper in units.values():
        if helper is not patient and helper.side == patient.side and helper.departure is None:
            assist = rules["m.recovery_assist"](helper_posture=helper.posture, friendly=True,
                                                distance_inches=patient.gap(helper, diameter), helper_used=False,
                                                patient_has_helper=False, offer=True)
            _expect("helper outside assist range", assist["eligible"], False)
    recovery = rules["m.recovery_roll"](resistance=patient.resistance, dice=[end_faces["B5_recovery"]],
                                        selected_index=0)
    patient.posture, patient.resistance = recovery["posture"], recovery["resistance"]
    _expect("B5 recovery", (patient.posture, patient.resistance, patient.reserve), (SUPPRESSED, 2, 0))
    _expect("round one continues", rules["m.presence_end"](round_end=True, on_board=board_counts())["ended"], False)
    checkpoints.append({"when": steps[4]["when"], "morale": side_check, "B5_recovery": recovery,
                        "B5_reserve": patient.reserve, "ended": False})

    second_faces = steps[5]["dice"]
    _expect("tie changes priority", new_round(second_faces["priority"]), "B")
    _expect("all remaining units ready before flight", ready_count(), 16)
    flight_checks = []
    remaining = [(key, unit) for key, unit in units.items() if unit.side == "B" and unit.departure is None]
    faces_by_unit = dict(zip((key for key, _ in remaining), second_faces["B_flight_2d6"], strict=True))
    deployed = [{"id": key, "rank": "line_member", "side": unit.side, "composure": profile["t.composure"]}
                for key, unit in units.items() if unit.departure is None]
    flight = rules["m.flight_checks"](priority_order=[priority, next(side for side in sides if side != priority)],
                                      failed_sides=["B"] if side_check["failed"] else [], units=deployed,
                                      distances={}, dice=faces_by_unit)
    _expect("six personal flight checks fail", flight["fled"], list(faces_by_unit))
    for key in flight["fled"]:
        unit = units[key]
        faces = faces_by_unit[key]
        flight_checks.append({"unit": key, "prior_posture": unit.posture, "faces": faces, "total": sum(faces)})
        remove(unit, "flight")
    _expect("all six flee", len(flight_checks), 6)
    _expect("empty after flight", board_counts(), [10, 0])
    _expect("wait for round end", rules["m.presence_end"](round_end=False, on_board=board_counts())["ended"], False)
    checkpoints.append({"when": steps[5]["when"], "priority": priority, "flight_checks": flight_checks,
                        "on_board": board_counts(), "ended": False})

    for number in setup["unit_numbers"]:
        activate(f"A{number}")
    _expect("round two readiness spent", ready_count(), 0)
    _expect("A second morale needs no roll", morale("A", False)["dice_used"], 0)
    # The fixture includes a face for an end-phase retest. A previous failure persists.
    closing_morale = morale("B", side_check["failed"], steps[6]["dice"]["B_end_morale_if_retested"])
    _expect("B remains failed", closing_morale["failed"], True)
    _expect("no remaining recovery", any(u.posture == INCAPACITATED for u in units.values()), False)
    _expect("board-empty verdict now due", rules["m.presence_end"](round_end=True, on_board=board_counts())["ended"], True)
    verdict = rules["m.presence_result"](on_board=board_counts())
    _expect("verdict", (verdict["status"], verdict["winner"]), ("win", 0))
    _expect("final points", points, {"A": 10, "B": 0})
    checkpoints.append({"when": steps[6]["when"], "ended": True, "ready_units": ready_count(),
                        "on_board": board_counts(), "morale_failure_persisted": closing_morale["failed"]})
    return {"example": example["id"], "rounds_completed": 2, "winner": sides[verdict["winner"]],
            "points": points, "on_board": dict(zip(sides, board_counts())), "checkpoints": checkpoints}
