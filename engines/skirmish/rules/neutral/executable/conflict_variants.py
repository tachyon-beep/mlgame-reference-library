"""Overrides for six optional faction-conflict campaigns."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _d3


OPTIONS = {
    "reverse": (["late","break","early"],2,"ordinary","highest_class_two_rating"),
    "open_war": (["early","break","late"],2,"fixed","most_destroyed"),
    "four_factions": (["late","break","late"],4,"fixed","highest_rating_per_faction"),
    "hunger": (["early","break","late"],2,"ordinary","most_consumed_holdings"),
    "survival": (["late","break","late"],0,"none","most_improved_holdings"),
    "conversion": (["early","break","late"],2,"one_way","most_enemy_members_marked"),
}


def configure(variant):
    phases,count,policy,award=OPTIONS[variant]
    return {"phases":phases,"factions":count,"allegiance_changes":policy,"additional_award":award}


def reverse(stage, holdings, ruined, first_faction_leading=False, chosen=None):
    pool=_unit_ids(holdings)
    if stage=="setup":
        return {"ruined":pool}
    if stage!="early_week_close":
        raise ValueError("Unknown reversed campaign window")
    eligible=_unit_ids(ruined)
    if not set(eligible)<=set(pool):
        raise ValueError("Only controlled holdings can be restored")
    if not _flag(first_faction_leading) or not eligible:
        return {"restore":None}
    if chosen is None:
        return {"choose_one":eligible}
    if chosen not in eligible:
        raise ValueError("Select a ruined holding")
    return {"restore":chosen}


def stipend(faction, dice):
    if faction!="one":
        return {"currency":0}
    if len(dice)!=2:
        raise ValueError("Supply two dice for the weekly stipend")
    return {"currency":10*sum(d6(f) for f in dice)}


def war(faction, market, captured=False, destroy=False):
    if faction not in ("one","two"):
        raise ValueError("All sides declare for one of the two factions")
    return {"side_fixed":True,"same_faction_battle_allowed":True,
            "all_items_common_and_available_at_founding":market=="standard",
            "remove_captured_holding":_flag(captured) and _flag(destroy)}


def top(values):
    if not values:
        return []
    scores={key:_count(n) for key,n in values.items()}
    return [key for key,n in scores.items() if n==max(scores.values())]


def four_factions(wins_or_weeks, stage):
    if len(wins_or_weeks)!=4 or stage not in ("week_end","campaign_end"):
        raise ValueError("Supply all four faction totals and the tally window")
    winners=top(wins_or_weeks)
    if len(winners)>1:
        return {"unresolved_tie":winners}
    return {"scenario_choice_faction" if stage=="week_end" else "campaign_winner":winners[0]}


def hunger(stage, phase, portions=0, already_bought=0, members=0, price_faces=(), rarity_score=None):
    if stage=="capture":
        return {"remove_captured_holding":True,"exempt_from_feeding_until_week_end":True}
    if stage=="reward":
        return {"may_replace_currency_with_scenario_rations":phase=="early"}
    if stage!="purchase":
        raise ValueError("Unknown transaction")
    quantity=_count(portions)
    if rarity_score is None or _count(rarity_score)<10 or quantity+_count(already_bought)>_count(members):
        return {"permitted":False}
    if len(price_faces)!=quantity:
        raise ValueError("Supply a D3 price per portion")
    return {"permitted":True,"currency_cost":10*sum(_d3(f) for f in price_faces)}


def survival(stage, salvage=0, ruined=False, improved=False, hungry=False, fed=False,
             resistance=None, face=None, reward_dice=0, flat_reward=0):
    if stage=="scenario_reward":
        return {"dice":2*_count(reward_dice),"flat":2*_count(flat_reward)}
    if stage=="improve":
        ok=_flag(ruined) and not _flag(improved) and _count(salvage)>=10
        return {"permitted":ok,"salvage_spent":10 if ok else 0,"new_ration_multiplier":2 if ok else None}
    if stage!="needs_food":
        raise ValueError("Unknown survival event")
    at_risk=_flag(hungry) and not _flag(fed)
    dies=at_risk and not characteristic("t.resistance",resistance,[face])["passed"]
    return {"remove_member":dies,"clear_hunger":hungry and fed}


def convert(stage, aligned, roster_locked=False, hostile_contact_removal=False, marked_members=(),
            resolve=None, dice=None, every_side_converted=False):
    if stage=="week_start":
        return {"end_campaign_and_score":_flag(every_side_converted)}
    if stage=="declare":
        return {"must_join_and_remain":_flag(aligned) or _flag(roster_locked)}
    if stage=="casualty":
        test=not _flag(aligned) and _flag(hostile_contact_removal)
        failed=test and not characteristic("t.resolve",resolve,dice)["passed"]
        return {"mark_member":failed}
    if stage!="week_end":
        raise ValueError("Unknown conversion window")
    test=not _flag(aligned) and len(_unit_ids(marked_members))>=3
    failed=test and not characteristic("t.resolve",resolve,dice)["passed"]
    return {"convert_roster_and_lock_allegiance":failed}


def award(variant, scores, factions):
    if set(scores)!=set(factions):
        raise ValueError("Each scored roster needs an affiliation")
    if variant=="four_factions":
        return {"highest_by_faction":{str(i):top({k:n for k,n in scores.items() if factions[k]==i}) for i in range(1,5)}}
    if variant=="reverse":
        scores={k:n for k,n in scores.items() if factions[k]=="two"}
    return {"highest":top(scores),"measure":OPTIONS[variant][3]}


RULES = {"m.conflict_variant_setup":configure,"m.scarcity_reverse_sequence":reverse,"m.scarcity_reverse_subsidy":stipend,
         "m.conflict_open_war":war,"m.conflict_four_factions":four_factions,"m.conflict_variant_hunger":hunger,
         "m.conflict_variant_survival":survival,"m.conflict_variant_conversion":convert,"m.conflict_variant_awards":award}
