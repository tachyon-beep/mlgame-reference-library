"""Control and resolve the 26 enterprises. Keys use h or c and the rank 1–13."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import _records, characteristic
from .rounds import d6

PREFIX = "m.enterprise_card_"
SPECS = {r["id"][len(PREFIX):]:r["parameters"] for r in _records() if r["id"].startswith(PREFIX)}


def portfolio(card, controlled, classification, roster=None, unspecified_threshold=None):
    owned = set(_unit_ids(controlled))
    if owned - SPECS.keys() or card not in SPECS or classification not in (1, 2):
        raise ValueError("Unknown card or classification")
    spec = SPECS[card]
    if card not in owned or roster in spec.get("dormant_rosters", []):
        return {"active": False}
    if classification == 2 and "class_two_converts" in spec:
        return {"replace_with": spec["class_two_converts"]}
    if sum(bool(SPECS[k]["base"].get("exclusive_group")) for k in owned) > 1:
        raise ValueError("A side can control only one exclusive partnership")
    count = sum(bool(owned.intersection(link["any_of"])) if isinstance(link,dict) else link in owned
                for link in spec["links"])
    benefits = dict(spec["base"])
    if classification == 2:
        benefits.pop("class_one_delegation_page", None)
    for threshold, label in [(1,"one_link"),(2,"two_links")]:
        if count >= threshold:
            benefits.update(spec[label])
    out = {"active": True, "links": count, "benefits": benefits, "income_dice": spec["income_d6_by_link_count"][count]}
    if "unspecified_threshold" in spec:
        if unspecified_threshold is None:
            out["unresolved_link_threshold"] = spec["unspecified_threshold"]
        elif type(unspecified_threshold) is not int or not 0 <= unspecified_threshold <= 2:
            raise ValueError("Supply a link threshold from zero to two")
        elif count >= unspecified_threshold:
            benefits.update(spec["unspecified_threshold"])
    return out


def card_profile(key):
    def operation(controlled, classification, roster=None, unspecified_threshold=None, *,
                  event="benefits", bounty=0, power_user=False, commander_reasoning=None, reasoning_faces=None):
        if event == "claim" and key == "c2":
            return {"may_claim": roster not in SPECS[key]["cannot_claim_rosters"]}
        if event == "claim_bounty" and key == "c1":
            state = portfolio(key, controlled, classification, roster)
            powers = state.get("benefits", {})
            identified = False
            if commander_reasoning is not None and "identify_captive_reasoning_pass_multiplier" in powers:
                identified = characteristic("t.reasoning", commander_reasoning, reasoning_faces)["passed"]
            doubled = identified or (_flag(power_user) and "power_user_bounty_multiplier" in powers)
            return {"payment": _count(bounty) * (2 if doubled else 1)}
        if event != "benefits":
            raise ValueError("Unknown enterprise event for this card")
        return portfolio(key, controlled, classification, roster, unspecified_threshold)
    return operation


def income(card, controlled, classification, faces, won=False, roster=None):
    spec = SPECS[card]
    result = portfolio(card, controlled, classification, roster)
    count = result.get("income_dice", 0)
    if spec.get("requires_win") and not _flag(won):
        count = 0
    if len(faces) != count:
        raise ValueError(f"Expected {count} income dice")
    total = sum(d6(face) for face in faces)
    if count and spec.get("add_pip_per_other"):
        total += len(controlled)-1
    if spec.get("cancel_on_repeat") and len(set(faces)) < count:
        total = 0
    return {"income": total*10}


def arena(role, rating, face):
    if role not in ("t.commander", "t.deputy"):
        return {"eligible": False}
    passed = characteristic("t.contact_accuracy",rating,[face],roll_modifier=-1)["passed"]
    return {"permanent_random_skill_from_contact_or_strength": passed, "eligible_groups": ["contact", "physical"] if passed else [],
            "lasting_injury_rolls": int(not passed and face==1)}


def restore(value_with_equipment, faces):
    if len(faces) != 2:
        raise ValueError("Supply two dice")
    score = sum(d6(f) for f in faces)
    return {"pay_holder": _count(value_with_equipment)+100, "restored": score>2,
            "resilience_change": -int(3<=score<=6), "grant_charge_deterrence_if_missing": score>2}


def card_income(chosen, drawn, rank, ace_value=None):
    suits = {"hearts":0,"diamonds":0,"spades":1,"clubs":1}
    if chosen not in suits or drawn not in suits or type(rank) is not int or not 1<=rank<=13:
        raise ValueError("Supply two standard suits and a rank 1–13")
    multiplier = 10 if chosen==drawn else 5 if suits[chosen]==suits[drawn] else 0
    if rank==1 and multiplier:
        if ace_value is None:
            return {"unresolved":"ace_value_unspecified", "multiplier":multiplier}
        rank = _count(ace_value)
    return {"income":rank*multiplier}


RULES = {PREFIX+k:card_profile(k) for k in SPECS}
RULES.update({"m.enterprise_link_effects":portfolio, "m.enterprise_link_income":income,
              "m.enterprise_arena_check":arena, "m.enterprise_restore_member":restore,
              "m.enterprise_suit_draw":card_income})
