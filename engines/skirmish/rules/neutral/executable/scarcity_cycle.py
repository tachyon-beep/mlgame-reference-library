"""Faction-conflict pre-battle, wrap-up and roster procedures."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .n143 import custody_threshold
from .n147 import _advance
from .holdings import _draw
from .rounds import d6

ORDERS = {
    "prepare": ["challenge","weekly_modifier","advancements_and_hires","assign_allegiances","scenario","board","crew","cards","deploy"],
    "settle": ["end_events","transfer_territory","scenario_rewards","officer_duties","update_roster","report"],
    "update_roster": ["delete_or_retire","resupply","allocate_equipment","update_rating"],
}


def sequence(stage, completed, both_present):
    return _advance(ORDERS[stage], completed, both_present)


def roles(first, second, roll_pairs=(), unaligned_choice=None):
    opposite = {"one":"two","two":"one"}
    if first not in (*opposite,"unaligned") or second not in (*opposite,"unaligned"):
        raise ValueError("Supply one, two or unaligned for each roster")
    if first != second:
        return {"battle_roles":[opposite[second] if first=="unaligned" else first,
                                opposite[first] if second=="unaligned" else second]}
    for pair in roll_pairs:
        a,b = map(d6,pair)
        if a!=b:
            winner = int(a<b)
            choice = unaligned_choice if first=="unaligned" else first
            if choice is None:
                return {"request":"winning_side_choice","side":winner}
            if choice not in opposite:
                raise ValueError("Select one or two")
            assigned = [opposite[choice],opposite[choice]]
            assigned[winner] = choice
            return {"battle_roles":assigned}
    return {"request":"roll_off"}


def encounter(dice, battle_roles, leading_faction=None, scenario_choice_faction=None):
    """Use the ordinary leading faction or the four-faction weekly choice result.

    Four-faction campaign labels are the same identifiers used by the weekly
    tally. Ordinary battle roles come from the two-side role assignment.
    """
    if len(dice) != 2 or len(battle_roles) != 2:
        raise ValueError("Supply two dice and two participating factions")
    if any(not isinstance(faction, str) or not faction for faction in battle_roles):
        raise ValueError("Participating factions must have nonempty identifiers")
    ordinary_factions = {"one", "two"}
    winner = scenario_choice_faction if scenario_choice_faction is not None else leading_faction
    if not isinstance(winner, str) or not winner:
        raise ValueError("Supply the faction with scenario choice this week")
    variant = (scenario_choice_faction is not None or winner not in ordinary_factions
               or not set(battle_roles) <= ordinary_factions)
    if not variant and set(battle_roles) != ordinary_factions:
        raise ValueError("Ordinary campaign battles need opposing battle roles")
    total = sum(d6(face) for face in dice)
    if total <= 3 or total >= 10:
        options = ["any"]
    elif total <= 5:
        options = ["scenario.bystander_collection"]
    elif total <= 7:
        options = ["scenario.quick_raid", "scenario.witnessed_removal"]
    else:
        options = ["scenario.area_clearance"]
    if len(options) == 1 and options != ["any"]:
        return {"options": options, "choosing_side": None}
    representatives = [index for index, faction in enumerate(battle_roles) if faction == winner]
    if len(representatives) == 1:
        return {"options": options, "choosing_side": representatives[0]}
    return {"options": options, "choosing_side": None, "needs_chooser_ruling": True,
            "representatives_of_winning_faction": representatives}


def capture(sole_side_present, removed, capture_bonus_hires, dice=None, drawn_unit=None, bound_enemy_ids=None):
    return custody_threshold(13,sole_side_present,removed,capture_bonus_hires,dice,drawn_unit,bound_enemy_ids)


def rescue(still_held, sides_meet, owner_declares, previous_opportunity=False):
    eligible = _flag(still_held) and _flag(sides_meet)
    if eligible and _flag(owner_declares):
        return {"replace_challenge_and_scenario":"timed_release"}
    return {"may_execute_after_battle":_flag(still_held) and (eligible or _flag(previous_opportunity)),
            "sale_allowed":False}


def disposal(phase, captives, eligible, choices=None, faces=None, late_reading=None):
    ids=_unit_ids(captives)
    if not set(ids)<=set(_unit_ids(eligible)):
        return {"permitted":False}
    if phase=="early":
        if faces is None or len(faces)!=len(ids):
            raise ValueError("One die per executed captive")
        return {"delete_and_notify":ids,"currency":10*sum(d6(f) for f in faces)}
    if phase!="late":
        raise ValueError("Choose early or late")
    if late_reading is None:
        return {"request":"choose_direct_conversion_or_execution_duty"}
    if late_reading=="phase_summary":
        return {"delete_and_notify":ids,"rations":len(ids)}
    if late_reading!="execution_duty" or choices is None or set(choices)!=set(ids) or set(choices.values())-{"rations","salvage"}:
        raise ValueError("Select the reading and an eligible reward for every captive")
    return {"delete_and_notify":ids,**{k:2*list(choices.values()).count(k) for k in ("rations","salvage")}}


def transfer(won, inflicted, suffered, holdings, protected, drawn=None, ratio_reading=None):
    eligible=[h for h in _unit_ids(holdings) if h not in _unit_ids(protected)]
    a,b=_count(inflicted),_count(suffered)
    if not _flag(won) or not eligible or a<3*b:
        return {"transfer":None}
    if a==b==0 or a>3*b:
        if ratio_reading is None:
            return {"unresolved":"exact_or_at_least_tripled_and_zero_denominator"}
        if ratio_reading not in ("positive_at_least_threefold","exact_positive_threefold"):
            raise ValueError("Unknown ratio reading")
        if a==0 or ratio_reading=="exact_positive_threefold":
            return {"transfer":None}
    pending=_draw(eligible,drawn)
    return pending or {"transfer":drawn}


def refit(phase, action, optional_market=False):
    if phase not in ("early","late"):
        raise ValueError("Choose early or late")
    if action in ("standard_market","restricted_market"):
        return {"permitted":_flag(optional_market),"use_market_sequence":action if optional_market else None}
    if action not in ("template_hire","sell_stored","template_purchase","allocate","salvage"):
        raise ValueError("Unknown resupply operation")
    return {"permitted":action=="allocate" or (phase=="late")== (action=="salvage")}


def report(sides, winner, transfer, ruined, removals, ratings, wealth):
    ids=_unit_ids(sides)
    if len(ids)!=2 or winner not in (None,*ids) or any(set(t)!=set(ids) for t in (removals,ratings,wealth)):
        raise ValueError("Identify both sides in every total")
    return {"sides":ids,"winner":winner,"holding_transferred":transfer,"newly_ruined":_unit_ids(ruined),
            **{key:{s:_count(v) for s,v in values.items()} for key,values in
               (("enemy_removals",removals),("final_ratings",ratings),("final_wealth",wealth))}}


RULES = {"m.conflict_cycle":sequence,"m.conflict_battle_roles":roles,"m.conflict_encounter_table":encounter,
         "m.conflict_capture_check":capture,"m.conflict_rescue_choice":rescue,"m.conflict_captive_duty":disposal,
         "m.conflict_transfer":transfer,"m.conflict_resupply":refit,"m.conflict_report":report}
