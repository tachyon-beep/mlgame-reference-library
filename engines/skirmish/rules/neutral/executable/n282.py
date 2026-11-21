"""Commercial partnerships and temporary representative crews, pages 282–294."""
from copy import deepcopy
from .ambush import _count
from .cachebattle import _flag
from .checks import characteristic, _records
from .holdings import _draw
from .rounds import d6
from .scenarios import _d3

SUPPORT_LIMITS = {283:10,284:11,285:9,286:10,287:11,288:9}
DEFENCE = ["scenario.container_raid","scenario.guarded_supplies","scenario.moving_cargo","scenario.protected_unit"]
RATINGS = ("movement_allowance","contact_accuracy","ranged_accuracy","strength","resistance","reserve_points",
           "reflex","attack_count","command","composure","resolve","reasoning")


def contract(*, event, enabled=True, campaign=True, both_agree=False, start_or_prebattle=False, eligible_offer=False,
             current_partner=None, phase_lock=False, organizer_override=False, allow_additional_partner=False,
             selected_partner=None, duties=None, benefits=None):
    if event=="form":
        allowed=(_flag(enabled) if _flag(campaign) else _flag(both_agree))
        allowed=allowed and (not campaign or _flag(start_or_prebattle)) and _flag(eligible_offer)
        allowed=allowed and (current_partner is None or _flag(allow_additional_partner))
        allowed=allowed and (not _flag(phase_lock) or _flag(organizer_override))
        if not allowed:
            return {"formed":False}
        if not selected_partner:
            raise ValueError("Choose an offered eligible partner")
        return {"formed":True,"partner":selected_partner,"benefits":list(benefits or []),"obligations":list(duties or []),
                "private_objectives":False,"ordinary_assistance":False}
    if event=="phase_end":
        return {"active":False,"phase_lock":False}
    if event=="side_break":
        return {"active":False,"phase_lock":not _flag(organizer_override)}
    raise ValueError("Unknown partnership event")


def commercial_plan(offering):
    def plan():
        key=f"m.commercial_package_{offering}"
        return deepcopy(next(r['parameters'] for r in _records() if r['id']==key))
    return plan


def support(*, offering, standing, defending, scenario, request=False, die=None, ordinary_count_face=None):
    if offering not in SUPPORT_LIMITS:
        raise ValueError("Choose commercial offering 283–288")
    mandatory=_flag(defending) and scenario in DEFENCE
    if not mandatory and not _flag(request):
        return {"join":False,"strain_test":False}
    if die is None:
        return {"request":"d6"}
    total=_count(standing)+d6(die)
    low=total<=SUPPORT_LIMITS[offering]
    join=mandatory or low
    result={"total":total,"join":join,"strain_test":mandatory and not low,"mandatory":mandatory}
    if join:
        if offering==288 and ordinary_count_face is None:
            return {"request":"count_d3","total":total,"strain_test":mandatory and not low}
        result.update(hire_cost=0,include_even_in_random_crew=True,
                      ordinary_hires=_d3(ordinary_count_face)+2 if offering==288 else 0,
                      delegation_page=None if offering==288 else offering+7)
    return result


def guard_duty(*, side_chooses, bypass=False, die=None):
    if not _flag(side_chooses):
        return {"restricted":False,"strain_test":False}
    if _flag(bypass):
        return {"restricted":False,"strain_test":True}
    if die is None:
        return {"request":"d6"}
    limited=d6(die)<=3
    return {"restricted":limited,"strain_test":False,"must_defend":limited,"scenarios":list(DEFENCE) if limited else None}


def levy(*, reward, refuse=False, face=None):
    reward=_count(reward)
    if reward==0 or _flag(refuse):
        return {"pay":0,"retain":reward,"strain_test":reward>0}
    if face is None:
        return {"request":"d3"}
    due=10*_d3(face)
    pay=min(reward,due)
    return {"pay":pay,"retain":reward-pay,"strain_test":due>reward}


def recovery(*, already_employs, end_experience_step=False, absent=False, die=None):
    improved=_flag(already_employs)
    result={"free_support_member":not improved,"recovery_target":5 if improved else 6}
    if _flag(end_experience_step) and _flag(absent):
        if die is None:
            return {"request":"recovery_d6",**result}
        result["clear_absence"]=d6(die)>=result["recovery_target"]
    return result


def enhanced_supply(*, qualifying_family=False, combination_includes_family=False, has_burning=False, scarce=False, plentiful=False):
    eligible=any(map(_flag,(qualifying_family,combination_includes_family,has_burning)))
    restricted=_flag(scarce)
    return {"scarce":restricted and not eligible,"plentiful":_flag(plentiful) or (eligible and not restricted)}


def injury_retry(*, first_code, retry, replacement=None):
    def code_valid(code):
        return type(code) is int and 1<=code//10<=6 and 1<=code%10<=6
    if not code_valid(first_code):
        raise ValueError("Supply a D66 injury code")
    if not _flag(retry):
        return {"injury_code":first_code}
    if replacement is None:
        return {"request":"new_ordered_d66"}
    if not code_valid(replacement):
        raise ValueError("Supply a D66 replacement")
    return {"injury_code":replacement}


def critical_levy(*, casualty_codes, drawn=None, escort=False):
    pool=[u for u,cs in casualty_codes.items() if any(61<=c<=65 for c in cs)]
    if not pool:
        return {"remove":None,"strain_test":False}
    pending=_draw(pool,drawn)
    if pending:
        return pending
    keep=_flag(escort)
    return {"remove":None if keep else drawn,"eligible_for_medical_escort":drawn if keep else None,"strain_test":keep}


def temporary_skill(*, rank, available, permitted_primary_slots, chosen_slot=None):
    if rank not in ("commander","deputy") or not _flag(available) or chosen_slot is None:
        return {"granted":None}
    if chosen_slot not in permitted_primary_slots:
        raise ValueError("Choose a primary skill permitted for this member")
    return {"granted":chosen_slot,"duration":"this_battle"}


def captive_levy(*, disposition, value):
    value=_count(value)
    if disposition not in ("transfer","retain","ordinary_sale","ransom_instead_of_rescue"):
        raise ValueError("Unknown captive disposition")
    if disposition=="ransom_instead_of_rescue":
        return {"disposition":"release","ransom":5*((value+9)//10),"strain_test":False,"break_immediately":True}
    return {"disposition":disposition,"strain_test":disposition!="transfer","break_immediately":False}


def reward_die(*, base_d6, multiplier, extra_face=None, fixed_reward=None):
    if fixed_reward is not None:
        return {"unresolved":"no_multiplier_for_fixed_reward","fixed_currency":_count(fixed_reward)}
    if extra_face is None:
        return {"request":"one_extra_d6"}
    return {"currency":(sum(d6(f) for f in base_d6)+d6(extra_face))*_count(multiplier)}


def equipment_trade(*, standard_market_ranged, price, rarity, stronger=False, face=None):
    price=_count(price)
    if not _flag(standard_market_ranged):
        return {"price":price,"rarity":rarity,"strain_test":False}
    if face is None:
        return {"request":"d3"}
    return {"price":max(5,price-_d3(face)*(20 if _flag(stronger) else 10)),
            "rarity":None if rarity is None else _count(rarity)-2,"strain_test":stronger}


def equipment_surrender(*, dead_in_battle_or_critical, carried_items, retain=False):
    eligible=_flag(dead_in_battle_or_critical)
    keep=_flag(retain)
    return {"transfer":list(carried_items) if eligible and not keep else [],"strain_test":eligible and keep}


def representative(*, event, page, selected=None, group_lead_role=None, own_party=False, purpose=None, removed_role=None,
                   leader_gone=False, deputy_gone=False):
    if page not in range(290,295):
        raise ValueError("Choose a representative roster")
    full=["leader","deputy","guard_1"]+([] if page==290 else ["guard_2"])
    if event=="selection":
        chosen=list(selected or [])
        valid=not chosen or len(chosen)==len(full) and set(chosen)==set(full)
        return {"permitted":valid,"crew_slots":int(bool(chosen)) if valid else None,"full_party":full}
    if event=="command":
        applies=group_lead_role in ("leader","deputy") and _flag(own_party)
        if purpose=="order":
            applies=group_lead_role=="leader" and own_party
        elif purpose not in ("group_activation","flight_example"):
            raise ValueError("Choose a delegated command benefit")
        return {"applies":applies}
    if event=="casualty":
        if removed_role not in full:
            raise ValueError("Supply the removed representative")
        return {"lasting_roll":False,"lasting_code_band":[12,26]}
    if event=="guard_morale":
        return {"guards_treated_as_side_failed":_flag(leader_gone) and _flag(deputy_gone)}
    raise ValueError("Unknown delegation step")


def shield(*, leader_hit_by_ranged, chosen_guard=None, guard_distances=None):
    if not _flag(leader_hit_by_ranged) or chosen_guard is None:
        return {"transfer_hit_and_effects":None}
    if chosen_guard not in (guard_distances or {}) or not 0<=guard_distances[chosen_guard]<=2:
        raise ValueError("Choose an eligible own bodyguard within two inches")
    return {"transfer_hit_and_effects":chosen_guard}


def editorial_rating(*, offering, editorial=False, ordinary_equipment_values=None):
    stored={283:600,284:700,285:600,286:800,287:550}
    if offering not in SUPPORT_LIMITS:
        raise ValueError("Unknown commercial offering")
    if not _flag(editorial):
        return {"added_crew_rating":0,"editorial":False}
    if offering==288:
        if ordinary_equipment_values is None:
            raise ValueError("Supply equipment values for each contributed ordinary hire")
        value=sum(30+_count(v) for v in ordinary_equipment_values)
    else:
        value=stored[offering]
    return {"added_crew_rating":value,"editorial":True}


def agents(page):
    def profile(*, leader_choice=None, guard_choices=None, flash_reading=None, three_members=None):
        data=deepcopy(next(r['parameters'] for r in _records() if r['id']==f"m.commercial_delegation_{page}"))
        units={}
        for role,unit in data['members'].items():
            units[role]=deepcopy(unit)
        if page==293:
            opts=units['leader'].pop('equipment_options')
            if leader_choice not in opts:
                return {"request":"leader_equipment_choice","options":list(opts)}
            units['leader']['equipment']+=opts[leader_choice]
        if page in (291,294):
            guards=['guard_1','guard_2']
            opts=units['guard_1']['equipment_options']
            if guard_choices is None:
                return {"request":"guard_equipment_choices","options":list(opts),"must_match":page==291}
            if len(guard_choices)!=2 or any(c not in opts for c in guard_choices) or page==291 and len(set(guard_choices))!=1:
                raise ValueError("Supply a permitted choice for each guard; choices must match on 291")
            for guard,choice in zip(guards,guard_choices):
                units[guard]['equipment']+=units[guard].pop('equipment_options')[choice]
        if page==291:
            if flash_reading is None:
                return {"unresolved":"three_profiles_or_three_individuals","members":units}
            if flash_reading=="all_profiles":
                marked=list(units)
            elif (flash_reading=="three_individuals" and len(three_members or [])==3
                  and len(set(three_members))==3 and set(three_members)<=set(units)):
                marked=three_members
            else:
                raise ValueError("Identify a printed reading and eligible recipients")
            for unit in marked:
                units[unit]['equipment'].append('m.profile_catalogue_throw_flash')
        return {"crew_slots":1,"members":units}
    return profile


def capture_bonus(*, leader_casualty, other_members_casualties):
    if len(other_members_casualties)!=2:
        raise ValueError("Supply both other members' casualty flags")
    return {"capture_modifier":int(not _flag(leader_casualty))+sum(not _flag(v) for v in other_members_casualties)}


def immediate_redemption(*, captured, sell, owner_pays, value):
    if not _flag(captured) or not _flag(sell):
        return {"ordinary_custody":True}
    ransom=_flag(owner_pays)
    return {"ordinary_custody":False,"owner_regains_unit":ransom,"source_of_payment":"owner" if ransom else "buyer",
            "owner_debit":_count(value) if ransom else 0,"currency_to_holder":_count(value),"available_for_rescue":False}


def darkness(*, event, enable=False, end=False, already_dark=False):
    if event=="after_crew_before_deployment":
        return {"dark":_flag(enable) or _flag(already_dark)}
    if event=="end_phase":
        return {"dark":_flag(already_dark) and not _flag(end)}
    raise ValueError("Unknown lighting window")


def exit_flash(*, member_removed):
    return {"attack_at_piece_before_removal":"m.profile_catalogue_throw_flash" if _flag(member_removed) else None}


def critical_convert(*, casualty_during_battle, injury_code, carried_items, die=None):
    if not _flag(casualty_during_battle) or injury_code not in range(61,66):
        return {"injury_code":injury_code,"reserve_items":[]}
    if die is None:
        return {"request":"d6"}
    converted=d6(die)==6
    return {"injury_code":66 if converted else injury_code,"reserve_items":list(carried_items) if converted else []}


def junior_result(*, candidates, drawn=None, die=None, reward_face=None):
    pool=[u for u,r in candidates.items() if r["counts_as_line_or_trainee"] and r["enemy_removed_by"] in ("contact","finish")]
    if not pool:
        return {"eligible":[]}
    pending=_draw(pool,drawn)
    if pending:
        return pending
    if die is None:
        return {"request":"d6"}
    face=d6(die)
    if face==6 and reward_face is None:
        return {"request":"reward_d3"}
    return {"delete_unit_and_equipment":drawn if face==1 else None,"currency":10*_d3(reward_face) if face==6 else 0}


def seize_role(*, defending, between_steps_two_and_three, attempt, command=None, faces=None, selected_scenario=None):
    if not all(map(_flag,(defending,between_steps_two_and_three,attempt))):
        return {"changed":False}
    if faces is None:
        return {"request":"command_2d6"}
    if not characteristic("t.command",command,faces)["passed"]:
        return {"changed":False}
    options=["scenario.open_ambush","scenario.central_ambush"]
    if selected_scenario is None:
        return {"request":"choose_scenario","options":options}
    if selected_scenario not in options:
        raise ValueError("Choose a permitted reversal encounter")
    return {"changed":True,"allied_side_attacks":True,"scenario":selected_scenario,"stake_change":False}


RULES={"m.campaign_partner_contract":contract,"m.commercial_support":support,"m.commercial_defence_duty":guard_duty,
       "m.commercial_currency_levy":levy,"m.commercial_recovery_support":recovery,"m.commercial_supply":enhanced_supply,
       "m.commercial_injury_retry":injury_retry,"m.commercial_critical_levy":critical_levy,
       "m.commercial_primary_skill":temporary_skill,"m.commercial_captive_levy":captive_levy,"m.commercial_reward_die":reward_die,
       "m.commercial_market_discount":equipment_trade,"m.commercial_dead_equipment":equipment_surrender,
       "m.commercial_representatives":representative,"m.commercial_shield":shield,"m.commercial_rating_option":editorial_rating,
       "m.commercial_capture_bonus":capture_bonus,"m.commercial_immediate_redemption":immediate_redemption,
       "m.commercial_darkness":darkness,"m.commercial_exit_flash":exit_flash,"m.commercial_critical_conversion":critical_convert,
       "m.commercial_junior_reward":junior_result,"m.commercial_reverse_roles":seize_role}
RULES.update({f"m.commercial_package_{p}":commercial_plan(p) for p in SUPPORT_LIMITS})
RULES.update({f"m.commercial_delegation_{p}":agents(p) for p in range(290,295)})
