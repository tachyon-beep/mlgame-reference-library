"""Optional independent encounter units from pages 267–272."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .n147 import _rolloff
from .n413 import _grade, variable_actions
from .rounds import d6


def arrival(round_number, face=None, in_priority_zone=False, centre_distance=None, nearest_unit=None):
    if _count(round_number)<2:
        return {"arrives":False}
    value=d6(face)
    if value<4:
        return {"arrives":False}
    region={4:"priority_side_deployment",5:"within_six_of_centre",6:"anywhere"}[value]
    region_ok=value==6 or (value==4 and _flag(in_priority_zone)) or (
        value==5 and centre_distance is not None and _distance(centre_distance)<=6)
    return {"region":region,"arrives":bool(region_ok and (nearest_unit is None or _distance(nearest_unit)>6))}


def classify(ratings, family_face=None, selected_grade=None, selected_family=None):
    if not ratings:
        raise ValueError("Supply the participating side ratings")
    low=min(_count(v) for v in ratings)
    grade=_grade(selected_grade) if selected_grade is not None else (
        None if low<1000 else 1 if low<=1300 else 2 if low<=1600 else 3)
    if selected_family not in (None,"ability_user","custom_creature"):
        raise ValueError("Unknown family")
    family=selected_family or ("ability_user" if d6(family_face)<=3 else "custom_creature")
    return {"grade":grade,"family":family,"need_agreed_grade":grade is None}


def controller(moderator_present, pairs=None):
    owner="moderator" if _flag(moderator_present) else _rolloff(pairs)
    return {"request":"roll_off"} if owner is None else {"controller":owner,"duration":"this_activation",
           "targets":"all_fighters","window":"final_phase_before_morale"}


def save(grade, face):
    target=7-_grade(grade)
    return {"target":target,"saved":d6(face)>=target}


def reward(unsaved_wounds, caused_removal):
    killed=int(_flag(caused_removal))
    return {"member_experience":_count(unsaved_wounds)+2*killed,"side_standing":killed}


RULES = {"m.complication_arrival":arrival,"m.complication_class":classify,"m.complication_control":controller,
         "m.complication_invariant_save":save,"m.complication_variable_budget":variable_actions,
         "m.complication_rewards":reward}
