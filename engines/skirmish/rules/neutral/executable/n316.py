"""Optional ongoing and successor campaign formats on pp316–318."""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _flag


def phases(*, phase=None, cycle=1, mode="asset_cycles"):
    if mode=="unstructured":
        return {"continue_campaign":True,"formal_phase_change":False,"automatic_campaign_end":False}
    if mode!="asset_cycles":
        raise ValueError("supply the unstructured or asset-cycle procedure")
    if type(cycle) is not int or cycle < 1:
        raise ValueError("number cycles from one")
    sequence=["claim","downtime","contest","cycle_downtime"]
    if phase not in sequence:
        raise ValueError("supply the current phase of this asset campaign")
    i=sequence.index(phase)
    return {"next_phase":sequence[(i+1)%4],"next_cycle":cycle+int(i==3),
            "ordinary_downtime_rules":i in (0,2),"roster_transition_window":i==2}


def assets(*, refresh, owners, new_roster_categories, total_players, seed_draws=None, shuffled_remaining=None):
    """Supply contestable holdings; permanent home assets are tracked separately."""
    if not _flag(refresh):
        return {"refresh":False}
    total=_count(total_players)
    if not 3<=total<=8:
        return {"unresolved":"player_count_outside_printed_asset_table"}
    if len(owners)+len(new_roster_categories)!=total:
        raise ValueError("include each retained and newly joining participant once")
    kept=[];released=[]
    for row in owners:
        pool=set(_unit_ids(row["held"]))
        selection=_unit_ids(row["keep"])
        if not set(selection)<=pool or len(selection)>_count(row["roster_rating"])//1000:
            raise ValueError("retained holdings exceed ownership or allowance")
        kept.extend(selection)
        released.extend(uid for uid in row["held"] if uid not in selection)
    categories=list(dict.fromkeys(new_roster_categories))
    result={"refresh":True,"retained":kept,"released":released,"total_pool_size":3*total,
            "guaranteed_draw_categories":categories}
    if seed_draws is None and shuffled_remaining is None:
        return result
    if seed_draws is None or shuffled_remaining is None or set(seed_draws)!=set(categories):
        raise ValueError("provide one random enhanced draw for each distinct new category and the remaining shuffled deck")
    reserved=_unit_ids(kept+[seed_draws[c] for c in categories])
    deck=_unit_ids(shuffled_remaining)
    if set(reserved)&set(deck):
        raise ValueError("the remaining deck must exclude retained and already drawn cards")
    needed=3*total-len(reserved)
    if not 0<=needed<=len(deck):
        return {**result,"unresolved":"available_cards_do_not_fill_pool"}
    return {**result,"revealed_pool":reserved+deck[:needed],"unselected":deck[needed:]}



def cross_format(*, changes_format, card_ids, unique_to_old_format):
    ids=_unit_ids(card_ids)
    unique=set(_unit_ids(unique_to_old_format))
    if not unique<=set(ids):
        raise ValueError("unique-card IDs must exist in the supplied collection")
    return {"return_to_manager":[uid for uid in ids if uid in unique and _flag(changes_format)]}


def crew_cap(*, enabled, unlimited_chosen_selection, roster_rating, ordinary_units, hired_units, benefit_units):
    ordinary=_unit_ids(ordinary_units); hired=set(_unit_ids(hired_units)); benefit=set(_unit_ids(benefit_units))
    if set(ordinary)&(hired|benefit):
        raise ValueError("ordinary slots must exclude exempt fighters")
    size=len(ordinary)+len(hired|benefit)
    if not _flag(enabled) or not _flag(unlimited_chosen_selection):
        return {"additional_cap_applies":False,"total_units":size}
    rating=_count(roster_rating)
    if rating<=1000:
        return {"unresolved":"no_printed_cap_for_rating_at_or_below_1000","total_units":size}
    cap=15 if rating<=2000 else 20 if rating<=3000 else 25
    return {"ordinary_limit":cap,"within_limit":len(ordinary)<=cap,"total_units":size}


def successor(*, previous_units, chosen, new_recruit_cost, founding_budget, ordinary_composition_legal):
    ids=_unit_ids(chosen)
    selected=[previous_units[uid] for uid in ids]
    if sum(row["rank"]=="deputy" for row in selected)!=1:
        raise ValueError("choose exactly one previous deputy to lead the new roster")
    ranks={"deputy":"commander","line":"line","trainee":"deputy","specialist":"deputy"}
    result={};spend=_count(new_recruit_cost)
    for uid,row in zip(ids,selected):
        if row["rank"] not in ranks:
            raise ValueError("previous unit rank cannot transfer by this procedure")
        result[uid]=deepcopy(row)
        result[uid]["rank"]=ranks[row["rank"]]
        spend+=_count(row["value"])
    if spend>_count(founding_budget) or not _flag(ordinary_composition_legal):
        return {"permitted":False,"cost":spend}
    return {"permitted":True,"cost":spend,"budget_left":founding_budget-spend,"returning_units":result}


BENEFITS=["holdings","opposing_casualties","wealth","battles","standing"]
SUPPORT=["supply","exploration","observation","medical","provisioning"]


def distinctions(*, tallies):
    """Each side supplies final holdings/wealth/standing and campaign casualty/battle totals."""
    if not tallies:
        raise ValueError("provide the campaign participants")
    result={}
    for category in BENEFITS:
        best=max(_count(row[category]) for row in tallies.values())
        tied=[sid for sid,row in tallies.items() if row[category]==best]
        result[category]=tied[0] if len(tied)==1 else None
    return {"awards":result}


def carry_awards(*, founded_successor, awards, old_recruits, xp_recipients, support=None,
                previous_starting_choices_finished=False, first_battle_role=None,
                available_holdings=None, random_holding=None):
    selection=set(_unit_ids(awards))
    if not selection<=set(BENEFITS):
        raise ValueError("supply categories of actual prior awards")
    if not _flag(founded_successor):
        return {"benefits_apply":False}
    pool=set(_unit_ids(old_recruits));recipients=_unit_ids(xp_recipients)
    if len(recipients)>3 or not set(recipients)<=pool or (recipients and "opposing_casualties" not in selection):
        raise ValueError("give at most one experience per eligible prior-roster recruit")
    if support is not None and (support not in SUPPORT or "standing" not in selection):
        raise ValueError("choose one of the five free support profiles when entitled")
    if first_battle_role is not None and (first_battle_role not in ("attacker","defender") or "battles" not in selection):
        raise ValueError("the first-battle role choice needs the battles award")
    ready="holdings" in selection and _flag(previous_starting_choices_finished)
    if random_holding is not None and (not ready or random_holding not in _unit_ids(available_holdings or [])):
        raise ValueError("the random holding must come from all holdings after ordinary starting choices")
    return {"benefits_apply":True,"extra_random_holding_now":ready, "random_holding":random_holding,
            "experience":{uid:1 for uid in recipients},"unassigned_experience":(3-len(recipients)) if "opposing_casualties" in selection else 0,
            "starting_reserve_bonus":100 if "wealth" in selection else 0,
            "starting_standing_bonus":3 if "battles" in selection else 0,"first_battle_role":first_battle_role,
            "free_support":support,"expires":"campaign_end"}


def budget(*, enabled, valuation, roster_values, crew_values, minimum_gap=0):
    if valuation not in ("roster","crew"):
        raise ValueError("use the valuation specified by the scenario")
    values=roster_values if valuation=="roster" else crew_values
    if not isinstance(values,list) or len(values)!=2:
        raise ValueError("compare the two opponents")
    left,right=map(_count,values)
    gap=abs(left-right)
    if not _flag(enabled) or gap==0 or gap<_count(minimum_gap):
        return {"replace_extra_random_cards":False,"recipient":None,"credits":0}
    return {"replace_extra_random_cards":True,"recipient":int(right<left),"credits":100*(gap//100)}


MENU={"random_tactical":(5,100),"selected_tactical":(2,200),"random_secondary":(1,100),
      "selected_secondary":(1,200),"support":(None,None),"line":(3,None),"trainee":(None,None),
      "unique_hire":(1,None),"contract_hunter":(1,None),"generic_hire":(5,None)}


def spend(*, credits, fixed_choices, hires, kit_costs, trainee_composition_ok=True, trainee_reading=None):
    remaining=_count(credits);counts={key:0 for key in MENU}
    for kind,qty in fixed_choices.items():
        if kind not in MENU or MENU[kind][1] is None:
            raise ValueError("fixed-price choices are cards or secondary objectives")
        counts[kind]=_count(qty)
        remaining-=counts[kind]*MENU[kind][1]
    hire_ids=_unit_ids([h["id"] for h in hires])
    for h in hires:
        kind=h["kind"]
        if kind not in MENU or MENU[kind][1] is not None:
            raise ValueError("supply a listed temporary hire category")
        counts[kind]+=1
        remaining-=_count(h["cost"])
    if not set(kit_costs)<=set(hire_ids):
        raise ValueError("benefit funds may only equip units hired from this benefit")
    remaining-=sum(_count(price) for price in kit_costs.values())
    if any(cap is not None and counts[k]>cap for k,(cap,_) in MENU.items()) or remaining<0:
        return {"permitted":False}
    if counts["trainee"] and not _flag(trainee_composition_ok):
        if trainee_reading is None:
            return {"unresolved":"trainee_composition_footnote_conflicts_with_prose"}
        if trainee_reading not in ("apply_ordinary","explicit_exemption"):
            raise ValueError("supply the agreed composition ruling")
        if trainee_reading=="apply_ordinary":
            return {"permitted":False}
    return {"permitted":True,"spent":credits-remaining,"unused_lost":remaining,
            "temporary_crew_additions":hire_ids,"additional_kit_recipients":list(kit_costs)}


def benefit_service(*, kind):
    if kind not in MENU or MENU[kind][1] is not None:
        raise ValueError("supply the temporary unit's benefit category")
    return {"crew_addition":True,"roster_addition":False,"ordinary_crew_cap_slot":False,
            "may_join_group_activation":False,"counts_for_starting_morale_strength":False,
            "service_battles":1,"bonus_equipment_retained":False,"contract_extension_eligible":False if kind=="contract_hunter" else None}


def retirement(*, rating, threshold, choice):
    if choice not in ("retire","final_encounter"):
        raise ValueError("choose ordinary retirement or a final encounter")
    if choice=="retire":
        return {"permitted":True,"final_encounter":False}
    permitted=_count(rating)>_count(threshold)
    return {"permitted":permitted,"final_encounter":permitted}


RULES={"m.campaign_repeat_phases":phases,"m.campaign_repeat_assets":assets,"m.cycle_change_format":cross_format,
       "m.cycle_crew_cap":crew_cap,"m.cycle_successor":successor,"m.cycle_distinctions":distinctions,
       "m.cycle_successor_awards":carry_awards,"m.cycle_gap_budget":budget,"m.cycle_benefit_purchase":spend,
       "m.cycle_benefit_service":benefit_service,"m.cycle_retirement":retirement}
