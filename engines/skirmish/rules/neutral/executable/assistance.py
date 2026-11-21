"""Optional campaign assistance. Table rows are stored with their English entries."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import _records, characteristic
from .rounds import d6
from .scenarios import _d3

TABLES = {r["id"].split("m.assistance_table_")[1]:r["parameters"]["outcomes"]
          for r in _records() if r["id"].startswith("m.assistance_table_")}


def eligible(template, restricted=False, commander_origin=False):
    if template=="ordinary":
        return ["independent" if _flag(restricted) else "founding"]
    if template=="roster_109":
        return ["independent","founding"] if _flag(commander_origin) else ["independent"]
    if template in ("roster_131","roster_132"):
        return ["hybrid"]
    if template in ("roster_119","roster_122","roster_125"):
        return ["ritual"]
    return []


def roll(template, table, own_rating, other_ratings, faces, enabled=True, restricted=False, commander_origin=False):
    if not _flag(enabled) or table not in eligible(template,restricted,commander_origin):
        return {"permitted":False}
    if len(faces)!=2:
        raise ValueError("Supply two dice")
    advantage=min(3,sum(_count(n)>_count(own_rating) for n in other_ratings))
    total=sum(map(d6,faces))+advantage
    return {"permitted":True,"total":total,"table_rule":"m.assistance_table_"+table,
            "selected_row":lookup(table)(total)}


def lookup(table):
    def find(total):
        if type(total) is not int or total<2:
            raise ValueError("Minimum assistance total is two")
        return next(r for r in TABLES[table] if r["minimum"]<=total and (r["maximum"] is None or r["maximum"]>=total))
    return find


def retry(table,total):
    return {"may_retry_after_next_battle":table=="founding" and 3<=total<=5}


def recruits(selected):
    units=_unit_ids(selected)
    if len(units)>3:
        raise ValueError("Choose up to three distinct recruits")
    return {"free_unequipped":units,"lasting_rolls_each":max(0,len(units)-1)}


def training(count_face, selected, experience_faces):
    ids=_unit_ids(selected)
    if len(ids)!=_d3(count_face)+1 or len(experience_faces)!=len(ids):
        raise ValueError("Choose D3+1 recipients and supply a separate experience die per member")
    return {"experience":{k:d6(f) for k,f in zip(ids,experience_faces)}}


def removal(face, cumulative_bonus, used_ratings, selected_rating=None):
    used=_unit_ids(used_ratings)
    bonus=_count(cumulative_bonus)
    score=d6(face)+bonus
    if score==1:
        return {"earn_removal_experience":False}
    if score<=3:
        return {"add_to_next_roll":1}
    if selected_rating is None:
        return {"choose_new_rating":True,"already_improved":used}
    if selected_rating in used:
        raise ValueError("A different characteristic must be selected each time")
    return {"improve_to_battle_end":selected_rating}


def hired_flight(command,faces):
    return {"leave_board":not characteristic("t.command",command,faces)["passed"]}


def moderator_force(kind, unit_ids, end_phase=False, budget=None, chosen_skills=()):
    ids=_unit_ids(unit_ids)
    if kind=="auxiliary_side":
        return {"independent_build":True,"budget":_count(budget),"members":ids,"skills":list(chosen_skills)}
    if kind not in ("external_creature","bystander"):
        raise ValueError("Unknown moderator group")
    return {"controller":"moderator","activate":ids if _flag(end_phase) else [],
            "profile":"m.crowd_profile" if kind=="bystander" else "moderator_selected"}


RULES = {"m.assistance_table_"+k:lookup(k) for k in TABLES}
RULES.update({"m.campaign_assistance_roll":roll,"m.campaign_assistance_repeat":retry,
              "m.assistance_training":training,"m.assistance_extra_recruits":recruits,
              "m.assistance_removal_reward":removal,"m.assistance_hire_flight":hired_flight,
              "m.assistance_moderator_force":moderator_force})
