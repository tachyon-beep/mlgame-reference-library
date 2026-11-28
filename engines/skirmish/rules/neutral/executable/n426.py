"""Three restricted card lists on pp426–428. Calls resolve a held card in its
printed play window, or an ongoing effect previously put in play. The roster
key enforces the relevant deck. Board distances are in game inches.
"""
from copy import deepcopy
from functools import wraps

from .ambush import _count, _distance, _unit_ids
from .burning import burn_apply
from .cachebattle import _flag
from .checks import characteristic
from .impact import recovery_outcome
from .rounds import d6
from .scenarios import _d3

RULES = {}
PAGE_ROWS = {426: [], 427: [], 428: []}
DECKS = {426:"roster_097",427:"roster_122",428:"roster_099"}


def card(page, key):
    def register(fn):
        @wraps(fn)
        def resolve(**kwargs):
            if kwargs["roster_id"] != DECKS[page]:
                return {"eligible":False,"reason":"restricted_deck"}
            return fn(**kwargs)
        rule="m.card_"+key
        RULES[rule]=resolve
        PAGE_ROWS[page].append(rule)
        return resolve
    return register


@card(426,"restricted_accuracy")
def special_accuracy(*, roster_id, attack_method, normal_accuracy):
    return {"use_normal_ranged_accuracy":_count(normal_accuracy) if attack_method in ("blind","through_duct") else None}


@card(426,"crew_expansion")
def expand(*, roster_id, extra_face, shuffled_available):
    count=_d3(extra_face)
    deck=_unit_ids(shuffled_available)
    if len(deck)<count: return {"unresolved":"short_extra_crew_draw","required":count}
    return {"added":deck[:count],"exceeds_cap_allowed":True}


@card(426,"phase_morale_pass")
def auto_pass(*, roster_id, test_required):
    return {"automatic_pass":_flag(test_required)}


@card(426,"commander_composure")
def command(*, roster_id, event, rating=None, dice=None):
    if event=="commander_casualty": return {"trigger":"each_friendly_immediate_composure_check"}
    if event not in ("commander_check","triggered_ally_check"): raise ValueError("Choose a covered event")
    result=characteristic("t.composure",rating,dice,roll_modifier=2 if event=="commander_check" else 0)
    return {"total":result["total"],"passed":result["passed"],"gain_panic":event=="triggered_ally_check" and not result["passed"]}


@card(426,"exposure_site")
def zone(*, roster_id, site_kind, diameter=None, event, die=None):
    if site_kind not in ("tile","terrain"): raise ValueError("Supply tile or terrain")
    valid=site_kind=="tile" or _distance(diameter)>=6
    if not valid or event not in ("entered","began_turn_in_area"): return {"test":False}
    return {"test":True,"applied":burn_apply(hit=True,on_board=True,die=die)["applied"]}


@card(426,"failed_check_charge")
def failed_charge(*, roster_id, failed_composure, enemy_in_charge_range):
    if not _flag(failed_composure): return {"replace_failure":False}
    return {"replace_failure":True,"effect":"charge_nearest_enemy" if _flag(enemy_in_charge_range) else "suppressed"}


@card(426,"act_while_burning")
def burn_actions(*, roster_id, friendly, burning):
    use=_flag(friendly) and _flag(burning)
    return {"normal_movement_and_actions":use,"ordinary_burn_damage":use,"contact_adds_burning":use}


@card(426,"casualty_rank_bonus")
def rank(*, roster_id, rank, previous_friendly_casualties):
    bonus=min(3,_count(previous_friendly_casualties)) if rank in ("commander","deputy") else 0
    return {"strength_bonus":bonus,"attack_bonus":bonus}


@card(426,"ranged_burning")
def ranged_burn(*, roster_id, friendly, ranged_item):
    return {"add_burning":_flag(friendly) and _flag(ranged_item)}


@card(426,"worst_recovery")
def worst(*, roster_id, enemy_incapacitated, resistance, faces):
    if not _flag(enemy_incapacitated): return {"card_applies":False}
    if len(faces)!=2: raise ValueError("Roll two injury faces")
    states=[recovery_outcome(resistance,f) for f in faces]
    # Removal is worse than continuing incapacitation, which is worse than recovery.
    scores=[(s["removed"],s["posture"]=="t.incapacitated") for s in states]
    indexes=[i for i,v in enumerate(scores) if v==max(scores)]
    return {"card_applies":True,"worst_indices":indexes,"outcomes":[states[i] for i in indexes]}


@card(426,"casualty_area_hit")
def casualty_area(*, roster_id, friendly_casualty, models_under_marker):
    return {"hit_units":_unit_ids(models_under_marker) if _flag(friendly_casualty) else [],
            "diameter":3,"strength":3,"penetration":0,"damage":1,"displacement":True}


@card(426,"forced_advance_and_retry")
def round_advance(*, roster_id, event, friendly, initial_wound_success=None, engaged=None, charge_possible=None):
    own=_flag(friendly)
    if event=="wound_roll":
        return {"must_reroll":own and _flag(initial_wound_success)}
    if event!="activation": raise ValueError("Choose the wound or activation clause")
    move=own and not _flag(engaged)
    return {"required_action":None if not move else "charge_nearest" if _flag(charge_possible) else "spend_activation_approaching"}


@card(426,"visible_command")
def visible(*, roster_id, chosen_rank, ally_rank, ally_sees_chosen, chosen_passed):
    if chosen_rank not in ("commander","deputy"): raise ValueError("Select a commander or deputy")
    works=_flag(ally_sees_chosen) and _flag(chosen_passed) and (chosen_rank=="commander" or ally_rank not in ("commander","deputy"))
    return {"ally_auto_passes_flight":works,"chosen_benefits_from_cover":False}


@card(427,"contact_advancement")
def improve(*, roster_id, friendly_source, enemy_casualty, contact_trait, contact_accuracy):
    match=all(map(_flag,(friendly_source,enemy_casualty,contact_trait)))
    return {"attach":match,"effective_target":_count(contact_accuracy)-int(match)}


@card(427,"ranged_hit_free_move")
def hit_move(*, roster_id, upright_free_friendly, ranged_hit, choose_move):
    match=_flag(upright_free_friendly) and _flag(ranged_hit)
    return {"prevent_suppression":match,"immediate_repeatable_move":match and _flag(choose_move)}


@card(427,"finisher_restoration")
def finisher(*, roster_id, friendly_finisher, remaining_minor_injuries, enemy_printed_wounds):
    before=_count(remaining_minor_injuries)
    return {"remaining_minor_injuries":max(0,before-_count(enemy_printed_wounds)) if _flag(friendly_finisher) else before}


@card(427,"remove_enemy_readiness")
def force_move(*, roster_id, enemy_ready, gap, visible_from_friendly, rating=None, dice=None):
    ok=_flag(enemy_ready) and _distance(gap)<=9 and _flag(visible_from_friendly)
    if not ok:return {"eligible":False}
    fail=not characteristic("t.composure",rating,dice)["passed"]
    return {"eligible":True,"lose_readiness":fail,"immediate_panic_style_move":fail}


@card(427,"contact_critical_damage")
def rend(*, roster_id, friendly, contact_trait):
    return {"grant":"m.profile_six_wound_damage" if _flag(friendly) and _flag(contact_trait) else None}


@card(427,"nearby_casualty_fight")
def reply(*, roster_id, friendly_casualty, chosen_friendly_upright_engaged, gap, sees_casualty, elect):
    ok=_flag(friendly_casualty) and _flag(chosen_friendly_upright_engaged) and _distance(gap)<=9 and _flag(sees_casualty)
    return {"eligible":ok,"immediate_basic_fight":ok and _flag(elect)}


@card(427,"basic_charge_cost")
def cheap_charge(*, roster_id, friendly, performed_discounted_charge, contact_accuracy):
    own=_flag(friendly)
    used=own and _flag(performed_discounted_charge)
    return {"charge_slots":1 if own else 2,"basic_charge":own,"contact_accuracy_target":_count(contact_accuracy)+int(used)}


@card(427,"engagement_attack_bonus")
def many(*, roster_id, own_standing_engaged, engaged_enemies):
    return {"added_attacks":_count(engaged_enemies) if _flag(own_standing_engaged) else 0}


@card(428,"outside_arc_ranged_bonus")
def flank(*, roster_id, ranged_attack, attacker_outside_target_arc):
    return {"hit_modifier":2*int(_flag(ranged_attack) and _flag(attacker_outside_target_arc))}


@card(428,"stop_shot")
def stop_shot(*, roster_id, enemy_ranged_attack, reasoning=None, dice=None):
    fail=_flag(enemy_ranged_attack) and not characteristic("t.reasoning",reasoning,dice)["passed"]
    return {"automatic_miss":fail,"end_activation":fail}


@card(428,"round_darkness")
def darkness(*, roster_id, stage, round_number, after_priority=False, opponent_die=None):
    if stage=="play":
        return {"permitted":_count(round_number)>1 and _flag(after_priority)}
    if stage!="final_phase": raise ValueError("Choose play or final phase of an existing effect")
    return {"darkness_persists":opponent_die is None or d6(opponent_die)!=6}


@card(428,"opposing_commander_penalty")
def uneasy(*, roster_id, opposing_commander_available):
    present=_flag(opposing_commander_available)
    return {"discard":not present,"opposing_commander_composure_modifier":-int(present)}


@card(428,"temporary_optics")
def optics(*, roster_id, already_equipped, action_type, target_upright_free, choose_ignore_cover):
    has=_flag(already_equipped)
    ok=has and action_type=="basic_shoot" and _flag(target_upright_free)
    return {"gains_optics":not has,"can_ignore_cover":ok,"ignore_cover":ok and _flag(choose_ignore_cover)}


@card(428,"swap_two_units")
def swap(*, roster_id, units):
    if len(units)!=2 or len({u["id"] for u in units})!=2:raise ValueError("Choose two distinct units")
    ok=all(_flag(u["friendly_on_board"]) and not _flag(u["severely_injured"]) and
           u["role"] not in ("commander","deputy","heavy_auxiliary","hired_unit") for u in units)
    return {"permitted":ok,"positions":{u["id"]:deepcopy(units[1-i]["position"] if ok else u["position"]) for i,u in enumerate(units)}}


@card(428,"temporary_untargetable")
def disguise(*, roster_id, assigned_unit_attacks_enemy):
    active=not _flag(assigned_unit_attacks_enemy)
    return {"card_active":active,"enemy_may_target":not active,"ignore_mutual_enemy_one_inch_exclusion":active}


@card(428,"temporary_ranged_evasion")
def evasion(*, roster_id, stage, face=None):
    if stage=="ranged_attack": return {"ranged_hit_modifier":-1}
    if stage!="final_phase":raise ValueError("Choose incoming attack or final phase")
    return {"discard":d6(face)==1}


@card(428,"alter_obstacles")
def obstacles(*, roster_id, option, face, displacements=None):
    if option=="move":
        n=d6(face)
        if displacements is None:return {"request":"obstacle_displacements","count":n}
        if len(displacements)!=n:raise ValueError("Supply a distance per selected obstacle")
        return {"count":n,"legal":all(_distance(v)<=3 for v in displacements)}
    if option not in ("add","remove"):raise ValueError("Choose move, add or remove")
    return {"operation":option,"count":_d3(face)}


@card(428,"grant_group_deployment")
def infiltrate(*, roster_id, face, crew, chosen):
    n=_d3(face)
    pool=_unit_ids(crew)
    if len(pool)<n:return {"unresolved":"short_crew","required":n}
    picks=_unit_ids(chosen)
    if len(picks)!=n or not set(picks)<=set(pool):raise ValueError("Choose rolled number from crew")
    return {"units":picks,"skill":"m.skill_deferred_deployment"}


@card(428,"redirect_enemy_move")
def redirect(*, roster_id, enemy_repeatable_move, face=None, chosen_direction=None, first_terrain_gap=None):
    if not _flag(enemy_repeatable_move):return {"replaced":False}
    travel=d6(face)
    if not isinstance(chosen_direction,str) or not chosen_direction:raise ValueError("Supply a chosen direction")
    return {"replaced":True,"direction":chosen_direction,
            "distance":travel if first_terrain_gap is None else min(travel,_distance(first_terrain_gap))}


@card(428,"expand_random_cap")
def cap(*, roster_id, method, normal_count, elect=True, face=None):
    return {"crew_draw":_count(normal_count)+(_d3(face) if method=="random" and _flag(elect) else 0)}


@card(428,"end_on_failed_morale")
def vanish(*, roster_id, final_phase, just_failed_side_morale, friendly_on_board):
    ok=_flag(final_phase) and _flag(just_failed_side_morale)
    return {"end_battle":ok,"remove":_unit_ids(friendly_on_board) if ok else []}
