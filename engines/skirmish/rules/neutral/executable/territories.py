"""Asset-control campaign holdings. Monetary values are changes to the owner's reserve."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import _records, characteristic
from .holdings import holding_benefits
from .rounds import d6
from .scenarios import _d3


def _spec(key):
    rule = "m.territory_" + key
    for record in _records():
        if record["id"] == rule and "ordinary" in record.get("parameters", {}):
            return record["parameters"]
    raise ValueError("Unknown holding")


def profile(key):
    def select(roster=None, held=True):
        spec = _spec(key)
        eligible = roster is not None and roster == spec["enhanced_roster"]
        return holding_benefits(spec["ordinary"], spec["enhanced"], eligible, held)
    return select


def income(holding, roster, faces, controlled=None, preceding_deletions=0, assigned_captives=0, attached_guides=0):
    package = profile(holding)(roster)["active_benefits"].get("income", {})
    if "dice" not in package:
        raise ValueError("Use this procedure only for a holding with a dice-income specification")
    linked = package.get("linked") in (controlled or [])
    count = package.get("linked_dice", package["dice"]) if linked else package["dice"]
    if package.get("per") == "preceding_roster_deletion":
        count *= _count(preceding_deletions)
    if package.get("extra_die_per") == "assigned_captive":
        count += _count(assigned_captives)
    if len(faces) != count:
        raise ValueError(f"Supply {count} income dice")
    total = sum((_d3 if package["sides"] == 3 else d6)(f) for f in faces)
    if package.get("add_before_scaling") == "attached_guides":
        total += _count(attached_guides)
    multiplier = package.get("linked_multiplier", package["multiplier"]) if linked else package["multiplier"]
    return {"currency": total * multiplier,
            "random_absences": int(package.get("duplicate") == "random_next_battle_absence" and faces[0] == faces[1])}


def grant_traits(choices, selected, controlled):
    if choices not in (1, 2):
        raise ValueError("Use the active holding's trait allowance")
    if not _flag(controlled):
        return {"retain_granted_traits": False}
    traits = _unit_ids(selected)
    if len(traits) != choices or set(traits) - {"ignition", "radiation", "seismic", "shock"}:
        raise ValueError("Select one common trait set of the allowed size")
    return {"traits_for_each_selected_item": traits + ["unstable"], "applies_to_later_purchases": True}


def composure_retry(failed, elect, already_marked):
    reroll = _flag(failed) and _flag(elect)
    marked = _flag(already_marked) or reroll
    return {"reroll": reroll, "marked": marked, "hit_modifier": -int(marked)}


def impair(enemies):
    units = _unit_ids(enemies)
    if len(units) != 3:
        return {"unresolved": "three_enemy_nominations_required"}
    return {"marked": units, "test_and_check_modifier": -1, "expires": "battle_end"}


def exclude_enemy(nominee):
    return {"misses_battle": nominee}


def blackout(stage, active=False, elect=False, face=None):
    if stage == "before_priority":
        return {"darkness": _flag(active) or _flag(elect)}
    if stage != "before_final_phase_morale":
        raise ValueError("Unknown lighting check window")
    return {"darkness": _flag(active) and d6(face) < 5}


def captive_work(assigned):
    units = _unit_ids(assigned)
    return {"remaining_with_holding_on_transfer": units, "ineligible_for_sale": units,
            "may_attempt_rescue_any_time": bool(units)}


def arrival(groups, selected_groups, crew, gaps=None):
    if groups not in (1, 2):
        raise ValueError("Use the active holding's group allowance")
    all_units = [u for group in selected_groups for u in group]
    eligible = (len(selected_groups) <= groups and all(0 < len(group) <= 3 for group in selected_groups)
                and len(all_units) == len(set(all_units)) and set(all_units) <= set(_unit_ids(crew)))
    if gaps is not None:
        eligible = eligible and set(gaps) == set(all_units) and all(_distance(d) <= 2 for d in gaps.values())
    return {"legal": eligible, "arrival": "end_round_one", "point_level": "ground"}


def supply_retry(ignition_trait, elect):
    return {"retry_supply_check": _flag(ignition_trait) and _flag(elect)}


def recruit_roll(elect, faces=()):
    if not _flag(elect):
        return {"offer": None}
    if len(faces) != 2:
        raise ValueError("Roll two recruitment dice")
    sixes = sum(d6(f) == 6 for f in faces)
    return {"offer": [None, "trainee", "line_member"][sixes]}


def chemical_price(item, traits, price, discount):
    eligible = item in ("chemical_amplifier", "medical_kit", "temporary_stimulant") or bool(set(traits) & {"gas", "toxin"})
    value = _count(price)
    return {"treat_as_common": eligible, "price": (value + 1) // 2 if eligible and _flag(discount) else value}


def care(enhanced, action, exceptional_death=False):
    if action not in ("remove_existing", "reroll_new"):
        raise ValueError("Unknown injury-care choice")
    allowed = _flag(enhanced) or (action == "reroll_new" and not _flag(exceptional_death))
    return {"permitted": allowed, "maximum_injuries": int(allowed)}


def bargain(rank, dice, prestige_garment=False, item_price=None, rarity=None, common=False):
    if rank not in ("commander", "deputy"):
        return {"eligible": False}
    if len(dice) != 2:
        raise ValueError("Supply two bargaining dice")
    total = sum(d6(f) for f in dice) + int(_flag(prestige_garment))
    if total <= 3:
        return {"acquire": False}
    legal = _flag(common) if total < 7 else (not common and rarity == total)
    return {"acquire": legal, "price": _count(item_price) // 2 if legal else None,
            "common_only": total < 7, "exact_rarity": total if total >= 7 else None}


def priority_payment(holder, battle_sides, payers):
    sides, pay = _unit_ids(battle_sides), _unit_ids(payers)
    if len(sides) != 2 or not set(pay) <= set(sides) or holder in pay:
        raise ValueError("Supply two opposing participants and eligible buyers")
    if holder in sides and pay:
        return {"unresolved": "payment_against_holder_not_granted"}
    priority = holder if holder in sides else pay[0] if len(pay) == 1 else None
    return {"first_round_priority": priority, "payments": {p: 20 for p in pay}, "holder_income": 20 * len(pay)}


def edge_reserve(maximum, selected, crew, stage, face=None):
    if maximum not in (3, 6):
        raise ValueError("Unknown crew allowance")
    members = _unit_ids(selected)
    if len(members) > maximum or not set(members) <= set(_unit_ids(crew)):
        return {"eligible": False}
    if stage == "deployment":
        return {"held_back": members, "entrance_count": 2, "entrance_width": 2, "ground_edge_only": True}
    if stage == "battle_ended_before_entry":
        return {"did_not_participate": members}
    if stage != "priority":
        raise ValueError("Unknown reserve window")
    enter = d6(face) >= 4
    return {"arrived": members if enter else [], "may_group_activate": enter, "must_use_one_entrance": enter}


def challenge_override(phase, challenged, defending_own=False, elect=False, reasoning=None, faces=None):
    if not _flag(challenged) or not _flag(elect):
        return {"override": None}
    if phase == "claim":
        return {"override": "challenged_side_selects_stake"}
    if phase != "contest":
        raise ValueError("Unknown active phase")
    success = _flag(defending_own) and characteristic("t.reasoning", reasoning, faces)["passed"]
    return {"override": "choose_ambush_as_attacker" if success else None}


def optional_features(holding, moderator_elects, suitable_terrain):
    if not _flag(moderator_elects) or not _flag(suitable_terrain):
        return {"features": []}
    table = next(r["parameters"] for r in _records() if r["id"] == "m.territory_optional_features")
    return {"features": table.get(holding, [])}


RULES = {r["id"]: profile(r["id"].removeprefix("m.territory_")) for r in _records()
         if r["id"].startswith("m.territory_") and "enhanced_roster" in r.get("parameters", {})}
RULES.update({
    "m.territory_yield": income, "m.territory_grant_traits": grant_traits,
    "m.territory_composure_retry": composure_retry, "m.holding_impose_impairment": impair,
    "m.territory_exclude_enemy": exclude_enemy, "m.territory_blackout": blackout,
    "m.territory_assign_captives": captive_work, "m.territory_arrival_point": arrival,
    "m.territory_supply_retry": supply_retry, "m.territory_recruit_roll": recruit_roll,
    "m.territory_chemical_price": chemical_price, "m.territory_injury_choice": care,
    "m.territory_bargain": bargain, "m.territory_priority_payment": priority_payment,
    "m.territory_edge_reserve": edge_reserve, "m.territory_challenge_override": challenge_override,
    "m.territory_optional_features": optional_features,
})
