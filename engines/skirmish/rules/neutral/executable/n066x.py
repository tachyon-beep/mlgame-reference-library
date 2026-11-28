"""Armour, protection fields, injury equipment and related campaign implants.

Coordinates and distances are in tabletop inches. Numerical save thresholds
returned by these helpers are inputs to the ordinary saving procedure. Only
a successful field check provides its own hit cancellation.
"""
import math
from .ambush import _count
from .cachebattle import _flag
from .checks import characteristic
from .impact import recovery_outcome
from .progression import stat_cap
from .rounds import d6


def equip(*, primary_count, fitted_layer=False, ordinary_underlayer=False, overlay=False, field=False):
    compatible=_count(primary_count)<=1 and not (_flag(fitted_layer) and _flag(ordinary_underlayer))
    return {"permitted":compatible,"overlay_allowed":_flag(overlay) and compatible,
            "separate_field_option":_flag(field) and compatible}


def fixed_targets(*, version):
    return {"base_target":{"light_rigid":4,"mesh":5}[version]}


def area_layers(*, version, circular_marker, tapered_flame):
    if version not in ("ordinary","hardened","layered","hardened_layered"):
        raise ValueError("Choose one of the four area-armour profiles")
    base=5 if version in ("layered","hardened_layered") else 6
    return {"base_target":base-int(_flag(circular_marker) or _flag(tapered_flame)),
            "separate_ranged_penetration_rule":version in ("hardened","hardened_layered")}


def directional(*, version, had_facing_before_hit, attacker_centre_in_front=False, circular_marker=False, marker_centre_in_front=False):
    if version not in ("heavy","light_plates","mail"):
        raise ValueError("Choose a directional suit")
    face=_flag(had_facing_before_hit)
    circular=_flag(circular_marker)
    front=face and (_flag(marker_centre_in_front) if circular else _flag(attacker_centre_in_front))
    enhanced=front or (version=="mail" and circular)
    return {"base_target":(4 if version=="heavy" else 6)-int(enhanced)}


def heavy_charge(*, charge, ordinary_reflex_interpretation=None):
    if _flag(charge):
        return {"movement_inches_modifier":-1,"reflex_target_modifier":1}
    if ordinary_reflex_interpretation is None:
        return {"movement_inches_modifier":0,"unresolved":"reflex_penalty_outside_charge"}
    if ordinary_reflex_interpretation not in ("charge_only","always"):
        raise ValueError("Choose one reading of the printed qualification")
    return {"movement_inches_modifier":0,"reflex_target_modifier":int(ordinary_reflex_interpretation=="always")}


def underlayer(*, current_target=None, layer, other_layer=False, affiliation=None, additional_injury_property=False,
               immunity_overridden=False):
    if layer not in ("fitted","ordinary"):
        raise ValueError("Choose the fitted or ordinary layer")
    if _flag(other_layer):
        return {"permitted":False}
    return {"permitted":True,"target":6 if current_target is None else current_target-1,
            "ignore_additional_minor_injury":affiliation=="roster_107" and _flag(additional_injury_property) and not _flag(immunity_overridden)}


def overlay(*, prior_hits, prior_required_saves, hit, save_required, ordinary_target=None, spend_reading=None):
    h,s=_count(prior_hits),_count(prior_required_saves)
    hit,save=_flag(hit),_flag(save_required)
    if s>h or (save and not hit):
        raise ValueError("A required save relates to a hit")
    if spend_reading is None and (h!=s or hit!=save):
        return {"unresolved":"spend_on_hit_or_required_save"}
    if spend_reading not in (None,"hits","required_saves"):
        raise ValueError("Choose a printed trigger")
    before=h if spend_reading=="hits" else s
    bonus=max(0,2-before) if save else 0
    after=before+int(hit if spend_reading=="hits" else save)
    target=ordinary_target
    if bonus:
        target=(7 if ordinary_target is None else ordinary_target)-bonus
    return {"save_target":target,"save_bonus":bonus,"spent_for_battle":after>=2,"retain_for_future_battles":True}


def save_floor(*, penetration=0, other_save_roll_modifier=0, save_permitted=True):
    if type(penetration) is not int or type(other_save_roll_modifier) is not int:
        raise ValueError("Supply integer modifiers")
    return {"required":min(6,5-penetration-other_save_roll_modifier) if _flag(save_permitted) else None}


def ranged_penetration(*, enemy_ranged, penetration, neutral_reading=None):
    if type(penetration) is not int or penetration>0:
        raise ValueError("Supply zero or a negative modifier")
    if not _flag(enemy_ranged):
        return {"penetration":penetration}
    if penetration==0:
        if neutral_reading is None:
            return {"unresolved":"already_neutral_penetration"}
        if neutral_reading not in ("keep_neutral","literal_floor"):
            raise ValueError("Choose an interpretation of the printed minimum")
        return {"penetration":0 if neutral_reading=="keep_neutral" else -1}
    return {"penetration":min(-1,penetration+1)}


def sight_shield(*, standing, origin_in_sight):
    visible=_flag(origin_in_sight)
    return {"ordinary_move":"basic","save_roll_bonus":2 if _flag(standing) and visible else 0,
            "ignore_short_range_removal_property":visible}


def reaction_shield(*, engaged, reaction_attack, ranged):
    active=_flag(engaged) and _flag(reaction_attack) and not _flag(ranged)
    return {"save_roll_bonus":int(active),"compatible_with_armour":True}


def cloak(*, battlefield_peril, environmental):
    return {"base_target":5 if _flag(battlefield_peril) or _flag(environmental) else 6}


def shroud(*, family, penetration):
    if type(penetration) is not int:
        raise ValueError("Provide the weapon’s penetration modifier")
    return {"base_target":5,"effective_penetration":0 if family in ("light_beam","variable_output","fusion") else penetration}


def breathing(*, advanced, hazard_suit, gas_check, resistance):
    bonus=(3 if _flag(advanced) else 2)+int(_flag(hazard_suit)) if _flag(gas_check) else 0
    return {"check_resistance":_count(resistance)+bonus,"temporary_bonus":bonus}


def hazard_suit(*, breathing_item=None, property=None):
    if breathing_item not in (None,"ordinary","advanced"):
        raise ValueError("Supply a compatible breathing item")
    return {"base_target":6,"ignore_property":property in ("burning","extra_radiation_injury"),
            "gas_check_bonus":0 if breathing_item is None else 4 if breathing_item=="advanced" else 3}


def air_reserve(*, event, used_this_battle, active=False, elect=False):
    if event not in ("activation","between_activations","new_battle"):
        raise ValueError("Supply an air-reserve event")
    used=_flag(used_this_battle)
    if event=="new_battle":
        used=enabled=False
    elif event=="activation":
        enabled=_flag(elect) and not used
        used=used or enabled
    else:
        enabled=_flag(active)
    return {"used_this_battle":used,"active":enabled,"gas_immunity":enabled,"normal_actions_while_burning":enabled,
            "burning_damage_still_possible":True,"can_ignore_air_effects":enabled}


def disposable(*, event, used=False, use=False, gas_hit=False, resistance=None, later_hit_reading=None):
    if event=="battle_end":
        return {"remove_item":_flag(used)}
    if event!="gas_check":
        raise ValueError("Choose the gas check or end of battle")
    if not _flag(gas_hit):
        return {"check_resistance":_count(resistance),"used":_flag(used)}
    if _flag(used) and use and later_hit_reading is None:
        return {"unresolved":"one_check_or_rest_of_battle"}
    if later_hit_reading not in (None,"whole_battle","single_check"):
        raise ValueError("Choose a duration interpretation")
    apply=_flag(use) and (not used or later_hit_reading=="whole_battle")
    return {"check_resistance":_count(resistance)+int(apply),"used":used or apply}


def ability_mantle(*, event, face=None, resolve=None, resolve_faces=None):
    if event=="ordinary":
        return {"base_target":5}
    if event=="ability":
        if face is None:
            return {"request":"unmodified_d6","target":4}
        return {"immune_for_this_effect":d6(face)>=4,"ability_cancelled":False}
    if event=="round_end":
        if resolve_faces is None:
            return {"request":"resolve_2d6"}
        return {"gain_unstable":not characteristic("t.resolve",resolve,resolve_faces)["passed"]}
    raise ValueError("Unknown mantle event")


def field_select(*, choice, available_field=None, forbidden=False, hits=1, multiple_hit_reading=None,
                 armor_save_permitted=True):
    if choice not in ("ordinary","field") or available_field not in (None,"displace","flash","burnout"):
        raise ValueError("Select ordinary or an equipped field option")
    n=_count(hits)
    ordinary_allowed = _flag(armor_save_permitted)
    if _flag(forbidden) or not n or (choice == "ordinary" and not ordinary_allowed):
        return {"checks":0}
    if choice=="ordinary":
        return {"checks":n,"procedure":"m.impact_save"}
    if available_field is None:
        raise ValueError("No field equipped")
    if n>1 and multiple_hit_reading is None:
        return {"unresolved":"field_check_per_hit_or_per_attack"}
    if multiple_hit_reading not in (None,"per_hit","per_attack"):
        raise ValueError("Choose a printed check unit")
    return {"checks":n if multiple_hit_reading!="per_attack" else 1,"procedure":"m.field_"+available_field,
            "ordinary_save_in_addition":False,"penetration_modifier":0,"positive_save_bonus":0}


def field_burnout(*, save_face, burnout_face=None):
    if d6(save_face)<5:
        return {"ignore_hit":False,"remove_field":False}
    if burnout_face is None:
        return {"ignore_hit":True,"request":"burnout_d6"}
    return {"ignore_hit":True,"remove_field":d6(burnout_face)==1}


def field_flash(*, save_face, wearer_id, distances):
    protected=d6(save_face)>=5
    return {"ignore_hit":protected,"sensory_hits":[u for u,dist in distances.items() if protected and u!=wearer_id and 0<=dist<=3]}


def point(value):
    if not isinstance(value,(list,tuple)) or len(value)!=2 or any(type(c) not in (int,float) for c in value):
        raise ValueError("Supply a board point [x,y]")
    return list(value)


def field_displace(*, strength, save_face=None, direction_degrees=None, origin=None, obstructed=False, legal_clear_points=None):
    if strength is None:
        return {"ignore_hit":False,"movement_inches":0}
    if _count(strength)<1:
        raise ValueError("Supply a positive numerical strength or null")
    if save_face is None:
        return {"request":"field_d6"}
    if d6(save_face)<4:
        return {"ignore_hit":False,"movement_inches":0}
    if direction_degrees is None:
        return {"ignore_hit":True,"request":"scatter_direction"}
    p=point(origin)
    angle=math.radians(direction_degrees)
    dest=[round(p[0]+strength*math.cos(angle),10),round(p[1]+strength*math.sin(angle),10)]
    if _flag(obstructed):
        if not legal_clear_points:
            return {"ignore_hit":True,"proposed":dest,"request":"nearest_legal_base_placement"}
        valid=[point(v) for v in legal_clear_points]
        best=min(math.dist(v,dest) for v in valid)
        closest=[v for v in valid if math.isclose(math.dist(v,dest),best,abs_tol=1e-9)]
        if len(closest)>1:
            return {"ignore_hit":True,"proposed":dest,"equally_near_legal_points":closest}
        dest=closest[0]
    return {"ignore_hit":True,"movement_inches":strength,"endpoint":dest,"enemy_clearance_required":False}


def field_landing(*, off_board, support, reflex=None, face=None):
    if _flag(off_board):
        return {"casualty":True,"fall":False}
    if support not in ("full","partial","none"):
        raise ValueError("Supply the part of the base supported after displacement")
    if support=="partial" and face is None:
        return {"request":"reflex_d6"}
    fall=support=="none" or (support=="partial" and not characteristic("t.reflex",reflex,[face])["passed"])
    return {"casualty":False,"fall":fall}


LOCATIONS={46:("t.command","t.composure"),51:("t.reasoning","t.resolve"),52:("t.ranged_accuracy",),
           53:("t.contact_accuracy",),54:("t.movement_allowance",),55:("t.strength",),56:("t.resistance",)}


def integrated(*, injury_code=None, already_replaced=False):
    recognized=injury_code in LOCATIONS
    return {"base_target":4,"apply_ordinary_injury":injury_code is not None and not recognized,
            "ignore_repeat_location":recognized and _flag(already_replaced),
            "add_protected_implant":injury_code if recognized and not already_replaced else None,"rating_increase":0}


def implant_count(*, count, activation=False, face=None):
    count=_count(count)
    if count>=6:
        return {"remove_from_roster":True,"gain_unstable":False}
    if _flag(activation) and face is None:
        return {"request":"activation_d6"}
    return {"remove_from_roster":False,"gain_unstable":activation and d6(face)<count}


def implant_ratings(*, injury_code, improved=False, selected_rating=None):
    affected=LOCATIONS.get(injury_code,())
    if not affected or (_flag(improved) and len(affected)!=2):
        return {"available":False}
    if improved or len(affected)==1:
        return {"available":True,"ratings":list(affected)}
    if selected_rating is None:
        return {"request":"choose_one_rating","eligible":list(affected)}
    if selected_rating not in affected:
        raise ValueError("Select a rating actually reduced by this injury")
    return {"available":True,"ratings":[selected_rating]}


def implant_fit(*, injury_code, profile, type_base, permanent_rating_loss, available, was_absent, already_fitted,
                improved=False, selected_rating=None):
    if not _flag(permanent_rating_loss) or not _flag(available) or _flag(already_fitted):
        return {"installed":False}
    selected=implant_ratings(injury_code=injury_code,improved=improved,selected_rating=selected_rating)
    if not selected.get("available"):
        return selected if "request" in selected else {"installed":False}
    after=dict(profile)
    for rating in selected["ratings"]:
        after[rating]=stat_cap(rating,profile[rating],type_base[rating])["improved"]
    return {"installed":True,"profile":after,"absent":_flag(was_absent),"extra_installation_cost":0}


def implant_repeat(*, first_face, damage_face=None):
    if d6(first_face)<=3:
        return {"apply_injury":True,"remove_implant_and_benefits":False}
    if damage_face is None:
        return {"request":"implant_damage_d6"}
    destroyed=d6(damage_face)==1
    return {"apply_injury":destroyed,"remove_implant_and_benefits":destroyed}


def injury_buffer(*, original_dice, used_this_battle):
    n=_count(original_dice)
    if n<1:
        raise ValueError("An injury roll has at least one die")
    if _flag(used_this_battle):
        return {"roll_dice":n,"owner_discards":0,"used_this_battle":True}
    return {"roll_dice":2 if n==1 else n-1,"owner_discards":int(n==1),"used_this_battle":True}


def recovery_kit(*, assisting_friendly, original_pool_size, dice=None, discard_index=None, selected_index=None, resistance=None):
    n=_count(original_pool_size)
    if n<1:
        raise ValueError("Supply the ordinary recovery pool, including assistance")
    if not _flag(assisting_friendly):
        return {"use_kit":False,"roll_dice":n}
    if dice is None:
        return {"use_kit":True,"roll_dice":n+1,"discard":1}
    if len(dice)!=n+1:
        raise ValueError("Roll one additional injury die")
    rolled=[d6(v) for v in dice]
    if type(discard_index) is not int or not 0<=discard_index<len(rolled):
        raise ValueError("Identify the injury die to discard")
    remaining=[v for i,v in enumerate(rolled) if i!=discard_index]
    if selected_index is None:
        return {"remaining":remaining,"request":"choose_recovery_result"}
    if type(selected_index) is not int or not 0<=selected_index<len(remaining):
        raise ValueError("Choose one of the remaining results")
    return {"remaining":remaining,"chosen_face":remaining[selected_index],
            "outcome":recovery_outcome(resistance,remaining[selected_index])}


RULES={"m.protection_equip":equip,"m.protection_fixed_targets":fixed_targets,"m.protection_area_layers":area_layers,
       "m.protection_directional_plates":directional,"m.protection_heavy_charge":heavy_charge,"m.protection_armoured_underlayer":underlayer,
       "m.protection_overlay":overlay,"m.protection_save_floor":save_floor,"m.protection_ranged_penetration_limit":ranged_penetration,
       "m.protection_sight_shield":sight_shield,"m.protection_reaction_shield":reaction_shield,
       "m.protection_environment_cloak":cloak,"m.protection_energy_shroud":shroud,"m.protection_hazard_suit":hazard_suit,
       "m.protection_ability_mantle":ability_mantle,"m.protection_integrated_implant":integrated,"m.protection_implant_count":implant_count,
       "m.field_select":field_select,"m.field_flash":field_flash,"m.field_burnout":field_burnout,"m.field_landing":field_landing,
       "m.field_displace":field_displace,"m.equipment_breathing_protection":breathing,"m.equipment_breathing_reserve":air_reserve,
       "m.equipment_disposable_gas_protection":disposable,"m.injury_buffer":injury_buffer,"m.recovery_kit":recovery_kit,
       "m.repair_implant_attributes":implant_ratings,"m.repair_implant_fit":implant_fit,"m.repair_implant_repeat":implant_repeat}
