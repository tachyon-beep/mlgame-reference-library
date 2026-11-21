"""Resolve environmental event triggers against observed tabletop state.

Each matching transition emits a JSON operation. The caller supplies physical
observations and results of requested checks as named facts at the indicated window.
An environment-specific transition may replace another transition by name.
"""
from copy import deepcopy
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import _records
from .rounds import d6

RECORDS={r["id"]:r for r in _records()}
ENVIRONMENTS=["industrial","abyss","sea","vegetation","unstable_mind","unstable_structure"]


def generate_environment(face, walled):
    environment=ENVIRONMENTS[d6(face)-1]
    if _flag(walled) and environment in ("abyss","sea"):
        return {"reroll":True}
    return {"environment":environment}


def generate_event(tens, units, previous=None):
    tens_face, units_face = d6(tens), d6(units)
    table = RECORDS["m.field_event_generate"]["parameters"]
    rule = table["tens_die_rows"][str(tens_face)][(units_face - 1) // 2]
    if rule.removeprefix("m.field_event_") == previous:
        rule = table["repeat_odd_tens" if tens_face % 2 else "repeat_even_tens"]
    return {"event": rule.removeprefix("m.field_event_"), "rule": rule}


def discard(event, completed_rounds, face=None):
    if event=="collapse":
        retire=True
    else:
        threshold=RECORDS["m.field_event_"+event]["parameters"]["discard"]
        retire=_count(completed_rounds)>=3 or d6(face)>=threshold
    return {"remove_generated_effects":retire,"generate_replacement_immediately":retire}


_DREAD_LEGACY_WINDOWS = {
    "nerve_test": "panic_check",
    "failed_nerve": "failed_panic_check",
    "failed_nerve_within_half_inch_of_edge": "failed_panic_check_within_half_inch_of_edge",
    "activation_start_or_end_within_three_of_plant": "activation_start_or_end_within_three_inches_of_plant",
}


def transition(key):
    def apply(environment, window, facts):
        if environment not in ENVIRONMENTS:
            raise ValueError("Unknown environment")
        if key == "m.field_event_rain" and window == "before_discard":
            window = "end_phase_before_discard_check"
        legacy_plant_prompt = False
        if key == "m.field_event_dread":
            legacy_plant_prompt = window == "activation_start_or_end_within_three_of_plant"
            window = _DREAD_LEGACY_WINDOWS.get(window, window)
        spec=RECORDS[key]["parameters"]
        candidates=[r for r in spec["transitions"] if r["window"]==window and
                    r.get("environment",environment)==environment]
        replaced={r["replaces"] for r in candidates if "replaces" in r}
        ops=[]
        for row in candidates:
            if row["name"] in replaced:
                continue
            if all(facts.get(name)==value for name,value in row.get("when",{}).items()):
                operation = deepcopy(row["emit"])
                if "stray_max_distance_from_shot_line_inches" in operation and "distance_from_shot_line_inches" in facts:
                    operation["within_stray_distance"] = (
                        _distance(facts["distance_from_shot_line_inches"]) <= operation["stray_max_distance_from_shot_line_inches"]
                    )
                if legacy_plant_prompt and "panic_check" in operation:
                    operation["nerve_test"] = operation.pop("panic_check")
                ops.append(operation)
        return {"operations":ops}
    return apply


def industry(terrain_face=None, reward_totals=None, no_scenario_currency=False, victor_face=None):
    if terrain_face is not None:
        return {"trigger_industrial_feature":d6(terrain_face)>=4}
    if _flag(no_scenario_currency):
        return {"winner_currency":10*d6(victor_face)}
    if not isinstance(reward_totals,list) or len(reward_totals) not in (1,2):
        raise ValueError("Supply the ordinary reward or both rolled totals")
    return {"currency":max(_count(v) for v in reward_totals)}


def cache(face, allies_within_six, environment):
    total=d6(face)+_count(allies_within_six)
    made=total>=(4 if environment=="industrial" else 6)
    return {"place_touching_container":made,"resolve_check_on_failure":not made and environment=="unstable_mind"}


def injuries(removed_by_environment, agreed_override=False):
    return {"lasting_rolls":1 if _flag(removed_by_environment) and not _flag(agreed_override) else None}


def collapse(unit_ids):
    from .ambush import _unit_ids
    return {"suppress":_unit_ids(unit_ids),"new_environment_now":True,"discard_now":True,"check_ledge_falls":True}


RULES={key:transition(key) for key,row in RECORDS.items() if key.startswith("m.field_") and "transitions" in row.get("parameters",{})}
RULES.update({"m.field_environment_generate":generate_environment,"m.field_event_generate":generate_event,
              "m.field_event_discard":discard,"m.field_environment_industrial":industry,"m.field_cache_search":cache,
              "m.field_event_campaign_injury":injuries,"m.field_event_collapse":collapse})
