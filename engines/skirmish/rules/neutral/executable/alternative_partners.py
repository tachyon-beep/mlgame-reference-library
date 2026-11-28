"""Obligations and benefits specific to the second family of campaign partners."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .holdings import _draw
from .rounds import d6
from .scenarios import _d3

PRESS=["designated_commander","protected_unit","central_defence"]
ACQUISITION=["container_raid","container_collection","moving_cargo"]
DELIVERY=["crowded_board","resource_harvest","designated_commander"]
FAMILIES=["importers","sponsors","workshop","distributors","dissidents","ability_network"]


def offer(classification, partner):
    if classification not in (1,2) or partner not in FAMILIES:
        raise ValueError("Unknown class or alternative partnership")
    return {"eligible":classification==2}


def scenario(partner, has_choice, bypass=False, face=None):
    limits={"importers":PRESS,"sponsors":ACQUISITION,"distributors":DELIVERY}
    if not _flag(has_choice) or partner not in limits:
        return {"restriction":None}
    if _flag(bypass):
        return {"restriction":None,"test_partnership":True}
    applies=d6(face)<=3
    return {"restriction":limits[partner] if applies else None,"required_role":"attacker" if applies and partner!="sponsors" else None}


def contingent(partner, encounter, elected, imposed_by_partner=False, roster_has_substitute=False,
               designated_opponent=False, count_face=None):
    if partner not in FAMILIES:
        raise ValueError("Unknown partner")
    mandatory={"importers":encounter in PRESS and _flag(imposed_by_partner),
               "sponsors":encounter in ["concealed_unit","narrow_approach","protected_unit"],
               "workshop":encounter in PRESS or _flag(roster_has_substitute),
               "distributors":encounter in DELIVERY,"dissidents":_flag(designated_opponent),
               "ability_network":encounter=="resource_harvest"}[partner]
    if not _flag(elected):
        return {"include":False,"test_partnership":mandatory}
    count=_d3(count_face)+2 if partner=="distributors" else 1
    return {"include":True,"fee":0,"crew_slots":count,"override_random_selection":True,
            "as_group":partner in ("importers","workshop")}


def trade_access(partner, item_type, listed_score):
    score=_count(listed_score)
    if partner=="importers":
        return {"effective_score":score-2 if item_type=="imported_legality" else score}
    if partner!="distributors":
        raise ValueError("Unknown trade benefit")
    applies=item_type in ("consumable_rarity","consumable_legality")
    return {"effective_score":score-2 if applies else score,"check_supplier_exhaustion":False if applies else None}


def gift(active, market_candidates, selected=None):
    if not _flag(active):
        return {"withdraw_commander_gift":True}
    pool=_unit_ids(market_candidates)
    pending=_draw(pool,selected)
    return pending or {"add_to_commander_card":selected}


def investigation(fielded, available, accept=True, drawn=None):
    if not _flag(fielded):
        return {"applies":False}
    if not _flag(accept):
        return {"test_partnership":True}
    pool=_unit_ids(available)
    if not pool:
        return {"unresolved":"no_member_outside_recovery"}
    return _draw(pool,drawn) or {"miss_next_game":drawn}


def sponsor(event, protected_side=None, acting_side=None, used=False, face=None, bypass=False):
    if event=="week_start":
        return {"protect_for_week":protected_side,"ignored_actions_available":1}
    if event=="would_be_reclassified":
        return {"may_ignore":acting_side==protected_side and not _flag(used)}
    if event!="settle_after_fielding_representative":
        raise ValueError("Unknown sponsor event")
    return {"test_partnership":True} if _flag(bypass) else {"becomes_class_two":d6(face)==6}


def workshop(event, crew_has_substitute=False, carries_substitute=False):
    if event=="support":
        return {"counts_as_ammunition_support":True,"counts_toward_support_limit":False}
    if event=="choose_crew":
        return {"opponent_may_hire_free_specialist":_flag(crew_has_substitute)}
    if event=="sell_prisoner":
        return {"use_full_member_value":_flag(carries_substitute)}
    raise ValueError("Unknown workshop window")


def tithe(partner, scenario_currency, reserve, pay, face=None):
    if partner not in ("distributors","dissidents"):
        raise ValueError("Unknown tithe")
    if partner=="distributors" and not _count(scenario_currency):
        return {"due":0}
    if not _flag(pay):
        return {"test_partnership":True}
    due=10*_d3(face)
    if due>_count(reserve):
        return {"test_partnership":True} if partner=="dissidents" else {"unresolved":"insufficient_currency_for_rolled_share","due":due}
    return {"pay":due,"reserve":reserve-due}


def opposition(event, designated, opponent_class_one=False, won=False, accepts=True, faces=()):
    if event=="stake_challenge":
        return {"must_accept_or_test":_flag(designated),"test_partnership":designated and not _flag(accepts)}
    if event!="victory":
        raise ValueError("Unknown opposition event")
    if not _flag(won) or not (designated or opponent_class_one):
        return {"currency":0,"standing":0}
    count=2 if _flag(designated) else 1
    if len(faces)!=count:
        raise ValueError("Supply one or two award dice as applicable")
    return {"currency":10*sum(d6(f) for f in faces),"standing":int(designated)}


def power_link(stage, value=0, reserve=0, pay=False, face=None):
    if stage=="form":
        if face is None:
            return {"request":"random_power_die"}
        return {"power_face":d6(face),"use_power_table_page":80,"permanent":True,"unlicensed":True}
    if stage!="break":
        raise ValueError("Unknown power grant window")
    cost=_count(value)
    keep=_flag(pay) and _count(reserve)>=cost
    return {"remove_member":not keep,"paid":cost if keep else 0}


def power_risk(stage, available, skip=False, drawn=None, resolve=None, faces=None, power_used=False,
               unlicensed_count=0, face=None):
    pool=_unit_ids(available)
    if stage=="pre_crew":
        if _flag(skip):
            return {"test_partnership":True}
        if not pool:
            return {"unresolved":"no_member_outside_recovery"}
        pending=_draw(pool,drawn)
        if pending:
            return pending
        return {"unit":drawn,"may_select":characteristic("t.resolve",resolve,faces)["passed"]}
    if stage!="settlement":
        raise ValueError("Unknown window")
    if not _flag(power_used):
        return {"lasting_rolls":0}
    if _flag(skip):
        return {"test_partnership":True}
    if d6(face)+_count(unlicensed_count)<7:
        return {"lasting_rolls":0}
    return _draw(pool,drawn) or {"unit":drawn,"lasting_rolls":1}


RULES={"m.alternative_partner_offer":offer,"m.alternative_mandated_scenario":scenario,"m.alternative_contingent":contingent,
       "m.alternative_trade_access":trade_access,"m.alternative_commander_gift":gift,"m.alternative_investigation":investigation,
       "m.alternative_weekly_protection":sponsor,"m.alternative_workshop":workshop,"m.alternative_partner_tithe":tithe,
       "m.alternative_opposition":opposition,"m.alternative_power_grant":power_link,"m.alternative_power_risk":power_risk}
