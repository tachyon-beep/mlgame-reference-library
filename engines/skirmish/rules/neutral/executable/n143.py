"""Persistent campaign procedures, pp143–146 and 169–172.

Game values and physical statuses are caller inputs. Roster state updates here
concern custody, injury absence or advancement only; apply the usual independent
eligibility checks when scheduling a member for battle or post-battle duties.
"""
from copy import deepcopy

from .ambush import _count
from .cachebattle import _flag
from .checks import characteristic
from .holdings import _draw
from .binding import wrap as binding_wrap
from .impact import INCAPACITATED, POSTURES, SUPPRESSED, UPRIGHT_ENGAGED, UPRIGHT_FREE
from .lasting import persistent_table, persistent_bounds
from .progression import purchase_upgrade, upgrade_price
from .rounds import d6
from .scenarios import _d3
from .skill_data import groups
from .skills import acquire


def market_purchase(*, role, choice, experience, value, advancements, previous_purchases=0, current=None, base=None,
                    group=None, tier=None, owned=None, unusable=None, chosen_face=None, faces=None):
    quote=upgrade_price(choice,role,previous_purchases)
    if not quote["eligible"] or _count(experience)<quote["experience_cost"] or choice.startswith("t."):
        return purchase_upgrade(role,choice,experience,value,advancements,previous_purchases,current,base)
    if group not in groups() or tier not in ("primary","secondary","other"):
        raise ValueError("Supply a roster-eligible group and access tier")
    if choice!="random_skill_any_set" and tier!=("secondary" if choice=="random_secondary_skill" else "primary"):
        return {"applied":False,"reason":"ineligible_set"}
    if (chosen_face is not None) != (choice=="chosen_primary_skill"):
        raise ValueError("Supply a chosen face only for a selected skill")
    selection=acquire(group,[group],"two_market",owned or [],faces,chosen_face,unusable)
    if not selection.get("applied"):return selection
    slots=[row["id"] for row in groups()[group]]
    final_face=slots.index(selection["skill"])+1
    chosen=choice=="chosen_primary_skill"
    update=purchase_upgrade(role,choice,experience,value,advancements,previous_purchases,
                            skill_set={"tier":tier,"skills":slots},owned_skills=owned,
                            chosen_skill=selection["skill"] if chosen else None,dice=None if chosen else [final_face])
    return {**update,"effects":selection["effects"],"dice_used":selection["dice_used"]}


def specialist(*, unit_role):
    if unit_role not in ("t.line_member","t.specialist"):raise ValueError("Supply a line-member role")
    advanced=unit_role=="t.specialist"
    return {"counts_as_line_member":True,"equipment_role":"t.line_member","uses_chosen_advancements":advanced,
            "skill_access_role":unit_role}


def absence(*, step, was_absent=False, new_absence=False):
    old, fresh=_flag(was_absent),_flag(new_absence)
    if step=="injury":mark=old or fresh
    elif step=="next_side_battle_wrap":mark=fresh
    elif step=="intervening":mark=old
    else:raise ValueError("Choose an injury event, intermediate activity or the next battle wrap")
    return {"absent":mark,"eligible_under_injury_rule":not mark,"games_remaining":int(mark)}


def market_bounds(*, profile, worsen, injury_result):
    if type(injury_result) is not int or not (1<=injury_result//10<=6 and 1<=injury_result%10<=6):
        raise ValueError("Supply the ordered D66 injury identifier")
    if not isinstance(worsen,list) or not worsen or len(set(worsen))!=len(worsen):raise ValueError("Supply distinct affected ratings")
    extra={"t.attack_count","t.reserve_points"}
    ordinary=[key for key in worsen if key not in extra]
    updated=persistent_bounds(profile,ordinary)["profile"] if ordinary else dict(profile)
    for k in set(worsen)&extra:
        val=profile[k]
        if type(val) is not int or val<1:raise ValueError("Source minimum is one")
        updated[k]=max(1,val-1)
    return {"profile":updated,"mark_absence":True,"value_change":0,"record_injury_code":injury_result}


def critical_care(*, escorted, phase, funds, pay, fee_faces=None, fee_override=None, treatment_face=None,
                  injury_units_face=None):
    if phase not in ("ordinary","early","late"): raise ValueError("Supply ordinary, early or late campaign treatment")
    balance=_count(funds)
    if not _flag(escorted): return {"outcome":"dead","paid":0,"balance":balance}
    if fee_override is not None:
        fee=_count(fee_override)
    elif phase=="late":
        if not isinstance(fee_faces,list) or len(fee_faces)!=1:raise ValueError("Roll D3 for late-phase rations")
        fee=_d3(fee_faces[0])
    else:
        if not isinstance(fee_faces,list) or len(fee_faces)!=2:raise ValueError("Roll 2D6 for ordinary currency")
        fee=10*sum(map(d6,fee_faces))
    if not _flag(pay) or balance<fee:return {"outcome":"dead","paid":0,"balance":balance}
    if treatment_face is None:return {"request":"treatment_d6","fee":fee}
    face=d6(treatment_face)
    out={"paid":fee,"balance":balance-fee}
    if face==1:return {**out,"outcome":"dead"}
    if face==6:return {**out,"outcome":"absence_without_penalty"}
    if injury_units_face is None:return {"request":"units_d6_for_5x_injury","fee":fee}
    return {**out,"outcome":"apply_injury","injury_code":50+d6(injury_units_face),
            "injury":persistent_table(50+injury_units_face,False)}


def market_capture(*, sole_side_present, removed, capture_bonus_hires, dice=None, drawn_unit=None, bound_enemy_ids=None):
    return custody_threshold(11, sole_side_present, removed, capture_bonus_hires, dice, drawn_unit, bound_enemy_ids)


def custody_threshold(threshold, sole_side_present, removed, capture_bonus_hires, dice, drawn_unit, bound_enemy_ids):
    if not _flag(sole_side_present):return {"rolled":False,"capture":None}
    if dice is None:return {"request":"two_d6"}
    if len(dice)!=2:raise ValueError("Supply two capture dice")
    extras=binding_wrap([] if bound_enemy_ids is None else bound_enemy_ids)
    pool=extras["additional_candidates"].copy()
    if set(pool)&set(removed):raise ValueError("A still-bound unit is not also a casualty")
    total=sum(map(d6,dice))+len(removed)+_count(capture_bonus_hires)+extras["custody_modifier"]
    for uid,codes in removed.items():
        if any(type(code) is not int or not 1<=code//10<=6 or not 1<=code%10<=6 for code in codes):
            raise ValueError("Supply valid D66 outcomes for each casualty")
        if not any(61<=code<=66 for code in codes):pool.append(uid)
    if total<threshold or not pool:return {"rolled":True,"capture":None,"total":total}
    pending=_draw(pool,drawn_unit)
    if pending:return {**pending,"total":total}
    return {"rolled":True,"capture":drawn_unit,"total":total}


def custody(*, unit, owner, holder):
    if not all(isinstance(x,str) and x for x in [unit,owner]):raise ValueError("Supply unit and owner IDs")
    if holder is not None and (not isinstance(holder,str) or not holder):raise ValueError("Supply a holder ID or null")
    if holder==owner:raise ValueError("A roster cannot hold its own unit captive")
    held=holder is not None
    return {"owner_unit_record":{"unit":unit,"held_by":holder},
            "holder_inventory_entry":{"unit":unit,"owner":owner} if held else None,
            "battle_allowed_by_custody":not held,"post_battle_allowed_by_custody":not held}


def rescue(*, held, mode, owner_elects, matching_sides, captor_accepts=None):
    if mode not in ("asset_control","two_market"):raise ValueError("Supply the campaign procedure")
    if not (_flag(held) and _flag(matching_sides) and _flag(owner_elects)):
        return {"replace_scenario":False,"release":False}
    if captor_accepts is None:return {"request":"captor_challenge_response"}
    if not _flag(captor_accepts):return {"replace_scenario":False,"release":True}
    return {"replace_scenario":True,"release":False,"stake":"captive_only"}


def market_trade_permitted(holder_class, recipient_class):
    if holder_class not in (1,2) or recipient_class not in (1,2):
        raise ValueError("Supply holding and receiving roster classifications")
    return holder_class == 2 or recipient_class == 1


def exchange(*, holder_accepts, owner_accepts, agreed_consideration, campaign="asset_control",
             holder_class=None, owner_class=None):
    if campaign not in ("asset_control", "two_market"):
        raise ValueError("Supply a custody procedure")
    if campaign == "two_market" and not market_trade_permitted(holder_class, owner_class):
        return {"released_to_owner":False, "transfer_agreed_consideration":None}
    agreed=_flag(holder_accepts) and _flag(owner_accepts)
    return {"released_to_owner":agreed,"transfer_agreed_consideration":deepcopy(agreed_consideration) if agreed else None}


def market_disposition(*, holder_class, captive_owner_class, rescue_status, option, able_to_trade=True,
                       both_accept=False, declined_third_party_reading=None, recipient_class=None, sacrifice_eligible=False):
    if holder_class not in (1,2) or captive_owner_class not in (1,2):raise ValueError("Use classification 1 or 2")
    if rescue_status not in ("not_offered","declined","failed","freed"):raise ValueError("Identify the rescue opportunity")
    if option not in ("owner_trade","third_party_trade","bounty","dispose","sacrifice","keep"):raise ValueError("Unknown option")
    if rescue_status=="freed":return {"permitted":False}
    if option=="keep":return {"permitted":True,"result":"retain_custody"}
    if option=="owner_trade":
        if not market_trade_permitted(holder_class, captive_owner_class) or not _flag(able_to_trade):
            return {"permitted":False}
        return {"permitted":True,"result":"release_to_owner" if _flag(both_accept) else "retain_custody"}
    if rescue_status=="not_offered":return {"permitted":False}
    if option=="third_party_trade":
        if not market_trade_permitted(holder_class, recipient_class) or not _flag(able_to_trade):return {"permitted":False}
        if rescue_status=="declined":
            if declined_third_party_reading is None:return {"unresolved":"decline_versus_failed_rescue_for_third_party"}
            if declined_third_party_reading not in ("require_failure","allow_decline"):raise ValueError("Choose a printed reading")
            if declined_third_party_reading=="require_failure":return {"permitted":False}
        return {"permitted":True,"result":"transfer_custody" if _flag(both_accept) else "retain_custody"}
    allowed=holder_class==1 and captive_owner_class==2 if option=="bounty" else holder_class==2
    if not allowed or (option=="sacrifice" and not _flag(sacrifice_eligible)):return {"permitted":False}
    return {"permitted":True,"result":"m.market_class_bounty" if option=="bounty" else "sacrifice_captive" if option=="sacrifice" else "dispose_of_captive"}


def elect(*, test_required, elect_failure):
    valid=_flag(test_required) and _flag(elect_failure)
    return {"failed_without_roll":valid,"must_roll":test_required and not valid}


def declare(*, action_phase_start, side_failed, declare_flight, units):
    allowed=all(map(_flag,(action_phase_start,side_failed,declare_flight)))
    if any(p not in POSTURES for p in units.values()):raise ValueError("Supply on-board unit postures")
    return {"declared":allowed,"immediate_flight":[u for u,p in units.items() if allowed and p in (UPRIGHT_FREE,SUPPRESSED)],
            "breakaway_check":[u for u,p in units.items() if allowed and p==UPRIGHT_ENGAGED],
            "remain_incapacitated":[u for u,p in units.items() if allowed and p==INCAPACITATED]}


def contact(*, engaged, withdrawal_declared, reflex=None, face=None):
    if not (_flag(engaged) and _flag(withdrawal_declared)):return {"checked":False}
    if face is None:return {"request":"reflex_d6"}
    success=characteristic("t.reflex",reflex,[face])["passed"]
    return {"checked":True,"flees":success,"posture":None if success else INCAPACITATED}


def close(*, declared, remaining):
    if any(p not in POSTURES for p in remaining.values()):raise ValueError("Supply on-board postures")
    condition=_flag(declared) and all(p==INCAPACITATED for p in remaining.values())
    return {"ended":condition,"wrap_injury_checks":list(remaining) if condition else []}


def qualified_line_purchase(*, campaign, profile_eligible, purchase):
    """An external profile grants chosen advancement; never confer a rank through this override."""
    if campaign not in ("asset_control", "two_market"):
        raise ValueError("Supply the campaign procedure")
    if not _flag(profile_eligible):
        rule = "m.line_upgrade_reset" if campaign == "two_market" else "m.campaign_line_upgrade"
        return {"applied": False, "use_rule": rule}
    if purchase["choice"] == "specialist_to_deputy_plus_random_primary_skill":
        return {"applied": False, "reason": "promotion_requires_specialist"}
    # Both roles pay the standard repeat price. Actual skill access comes from the caller's profile.
    resolver = market_purchase if campaign == "two_market" else purchase_upgrade
    result = resolver(role="t.deputy", **purchase)
    if result.get("applied"):
        result["role"] = "t.line_member"
    return result


def class_bounty(*, holder_class, opposing_class, standing, kind, rescue_opportunity=False,
                 value=None, faces=None):
    if holder_class not in (1, 2) or opposing_class not in (1, 2):
        raise ValueError("Supply both roster classifications")
    if kind not in ("captive", "immediate_death"):
        raise ValueError("Supply the qualifying result")
    if holder_class != 1 or opposing_class != 2 or _count(standing) < 1:
        return {"eligible": False}
    if kind == "captive":
        if not _flag(rescue_opportunity):
            return {"eligible": False}
        base = _count(value)
    else:
        if faces is None:
            return {"request": "two_d6"}
        if len(faces) != 2:
            raise ValueError("Roll two independent D6 per qualifying death")
        base = sum(map(d6, faces)) * 10
    award = 2 * base if standing >= 20 else base + (base + 1) // 2 if standing >= 10 else base
    return {"eligible": True, "currency": award, "notify_owner_and_delete_captive": kind == "captive"}


RULES={
"m.qualified_line_purchase":qualified_line_purchase,"m.market_class_bounty":class_bounty,
"m.market_chosen_upgrade":market_purchase,"m.specialist_access":specialist,"m.campaign_absence_duration":absence,
"m.market_injury_floors":market_bounds,"m.injury_critical_care":critical_care,"m.market_custody_check":market_capture,
"m.custody_unavailability":custody,"m.custody_rescue":rescue,"m.custody_exchange":exchange,
"m.market_custody_disposition":market_disposition,"m.withdraw_elect_failure":elect,"m.withdraw_declare":declare,
"m.withdraw_contact":contact,"m.withdraw_close":close,
}
