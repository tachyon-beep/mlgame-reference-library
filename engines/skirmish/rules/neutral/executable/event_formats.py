"""Optional independent-play formats and example event packs on pages 319–324.

Input lists used as draws are supplied in sampled order. A regulator or event
organiser supplies any local choice the source leaves open.
"""
from collections import Counter, defaultdict
from copy import deepcopy

from .activation import _ids
from .ambush import _count
from .cachebattle import _flag
from .checks import _records
from .founding_tables import RULES as founding_tables, ordinary_role
from .skill_data import groups
from .round_extensions import rolloff
from .progression import support_capacity, alternate_support_limit, stat_cap


SKILL_LIMITS = {"commander": 2, "deputy": 1, "trainee": 1, "specialist": 1}
SKILL_POOLS = [(1300, 5, 0), (1500, 6, 0), (None, 5, 1)]
PACK_ADVANCES = {"one_day": (2, 1, 2), "two_day": (3, 2, 3)}
PACK_MARKETS = {"one_day": 9, "two_day": 11}
SCORES = {"win": 3, "draw": 1, "loss": 0}
BOARD_RULES = {"walled": "m.tile_place", "open": "m.terrain_open_board"}


def _pack(key):
    packs = next(row["parameters"] for row in _records() if row["id"] == "m.event_example_roster")
    if key not in packs:
        raise ValueError("unknown example event pack")
    return packs[key]


def founding_limit(*, budget, spent, listed, hires=0, support=0, minimum=None, maximum=None):
    ordinary = _count(listed)
    total = ordinary + _count(hires) + _count(support)
    left = _count(budget) - _count(spent)
    within = (minimum is None or ordinary >= _count(minimum)) and (maximum is None or total <= _count(maximum))
    if minimum is not None and maximum is not None and minimum > maximum:
        raise ValueError("reversed roster-size bounds")
    return {"legal": within and left >= 0, "minimum_count": ordinary, "maximum_count": total,
            "unspent_lost_if_founded": max(0, left), "starting_wealth": 0}


def register_members(*, template_composition_legal, members):
    """Each record identifies its card, correct profile, loadout and physical representation."""
    _ids([r["id"] for r in members])
    missing = {}
    for r in members:
        absent = [k for k in ("card", "profile", "equipment_recorded", "representation") if not _flag(r[k])]
        if absent:
            missing[r["id"]] = absent
    return {"legal": _flag(template_composition_legal) and not missing, "missing": missing}


def base_skill(*, rank, choice=None, legal_starting_choices=None, affiliation=None):
    """The roster template supplies its starting skill or ability choices."""
    rank = ordinary_role(rank)
    if rank not in ("commander", "deputy"):
        return {"eligible": False}
    eligible = _ids(legal_starting_choices or [])
    if affiliation is not None:
        if affiliation not in tuple("abcdef"):
            raise ValueError("Choose one of the six ordinary affiliations")
        access = founding_tables[f"m.roster_standard_{affiliation}_skills"]
        options = {slot["id"]: slot["refs"] for group, slots in groups().items()
                   if group not in ("patrol", "momentum") and access(rank, group)["access"] == "primary"
                   for slot in slots}
        eligible = list(options) if legal_starting_choices is None else [key for key in eligible if key in options]
    if choice is None:
        return {"eligible": True, "request": "choose_starting_skill_or_ability", "choices": eligible}
    if choice not in eligible:
        return {"eligible": True, "accepted": False}
    result = {"eligible": True, "accepted": True, "record_on_card": choice, "price": 0}
    if affiliation is not None:
        result["effects"] = list(options[choice])
    return result


def rare_equipment(*, source, price, access_limit=None, rarity=None, can_equip=True, assign_now=True):
    """Null rarity denotes a common entry on the additional market."""
    if source not in ("own_list", "market"):
        raise ValueError("unknown source of equipment")
    cost = _count(price)
    market = source == "market"
    access = not market or (access_limit is not None and
                            (rarity is None or _count(rarity) <= _count(access_limit)))
    equip = access and _flag(assign_now) and _flag(can_equip)
    legal = access and (equip or (market and not assign_now))
    return {"legal": legal, "price": cost if legal else None,
            "destination": ("unit" if equip else "reserve") if legal else None}


def _allocations(allocations, ranks, limits):
    unknown = set(allocations) - set(ranks)
    if unknown:
        raise ValueError("missing ranks for a skill allocation")
    pool = Counter()
    for unit, skills in allocations.items():
        for tier in skills:
            if tier not in ("primary", "secondary"):
                raise ValueError("unknown skill access tier")
        pool.update(skills)
    over = [unit for unit, skills in allocations.items() if len(skills) > limits.get(ranks[unit], 0)]
    return pool, over


def extra_skills(*, budget, ranks, allocations, agreed_specialist_limit, affiliation=None,
                 existing_skills=None):
    """With an ordinary affiliation, allocate concrete slot IDs using each unit's printed access."""
    amount = _count(budget)
    for ceiling, primary, secondary in SKILL_POOLS:
        if ceiling is None or amount <= ceiling:
            break
    ranks = {unit: ordinary_role(rank) for unit, rank in ranks.items()}
    if affiliation is not None:
        access = founding_tables[f"m.roster_standard_{affiliation}_skills"]
        slots = {slot["id"]: group for group, rows in groups().items() for slot in rows}
        tiers = {}
        for unit, selected in allocations.items():
            known = set((existing_skills or {}).get(unit, []))
            tiers[unit] = []
            for key in selected:
                group = slots.get(key)
                if (ranks[unit] not in SKILL_LIMITS or group is None or group in ("momentum", "patrol")
                        or key in known):
                    return {"legal": False, "ineligible_skill": key, "unit": unit}
                tier = access(ranks[unit], group)["access"]
                if tier not in ("primary", "secondary"):
                    return {"legal": False, "ineligible_skill": key, "unit": unit}
                known.add(key)
                tiers[unit].append(tier)
        allocations = tiers
    elif existing_skills is not None:
        raise ValueError("Supply the affiliation and selected slots to check existing skills")
    pool, over = _allocations(allocations, ranks, SKILL_LIMITS)
    specialists = sum(r == "specialist" for r in ranks.values())
    legal = (not over and pool["primary"] <= primary and pool["secondary"] <= secondary
             and specialists <= _count(agreed_specialist_limit))
    return {"legal": legal, "primary_limit": primary, "secondary_limit": secondary,
            "over_unit_limit": over, "rating_change": 0}


def extra_stats(*, extra_skill_count, recipients, roster_ids, campaign_capped_choices=None):
    """Use a member-to-rank map or a list prefiltered to eligible ranks."""
    eligible = ([unit for unit, rank in roster_ids.items()
                 if ordinary_role(rank) in {*SKILL_LIMITS, "line member"}]
                if isinstance(roster_ids, dict) else _ids(roster_ids))
    limit = _count(extra_skill_count) // 2
    legal = len(recipients) <= limit and len(set(recipients)) == len(recipients) and set(recipients) <= set(eligible)
    result = {"legal": legal, "limit": limit, "rating_change": 0}
    if campaign_capped_choices is None:
        return result
    if set(campaign_capped_choices) != set(recipients):
        raise ValueError("Supply one rating choice for each recipient")
    updates = {}
    if legal:
        for unit in recipients:
            choice = campaign_capped_choices[unit]
            change = stat_cap(**choice)
            if not change["allowed"]:
                return {**result, "legal": False, "changes": {}, "at_cap": unit}
            updates[unit] = {choice["rating"]: change["improved"]}
    return {**result, "changes": updates}


def fixed_rating(*, predetermined_rating, scenario_wealth=0, previous_wealth=0):
    return {"rating": _count(predetermined_rating), "wealth": _count(previous_wealth) + _count(scenario_wealth)}


def standing(*, starting_standings=(1,), capacity_schedule="ordinary", cap_by_standing=None, purchased=None, later_standing=None,
             tiebreak_uses_standing=False, organized_event=True):
    """The format's support-cap table may override the common campaign schedule."""
    if not starting_standings:
        raise ValueError("supply a standing for each participant")
    scores = [_count(score) for score in starting_standings]
    if len(set(scores)) != 1:
        if not _flag(organized_event):
            return {"equal_start": False, "sides": [
                standing(starting_standings=[score], capacity_schedule=capacity_schedule,
                         cap_by_standing=cap_by_standing) for score in scores]}
        return {"equal_start": False}
    score = scores[0]
    if cap_by_standing is not None:
        limit = _count(cap_by_standing[str(score)])
    elif capacity_schedule in PACK_ADVANCES:
        pack = _pack(capacity_schedule)
        if pack["standing_score"] != score:
            raise ValueError("example pack fixes its own starting standing")
        limit = pack["support_cap"]
    elif capacity_schedule == "ordinary":
        limit = support_capacity(score, {}, {})["capacity"]
    elif capacity_schedule == "alternate_roster":
        limit = alternate_support_limit(score)["capacity"]
    else:
        raise ValueError("unknown event capacity schedule")
    result = {"equal_start": True, "standing": score, "support_capacity": limit}
    if purchased is not None and later_standing is not None and _count(later_standing) < score and _flag(tiebreak_uses_standing):
        result["retained_after_standing_loss"] = _count(purchased)
    return result


def example_roster(*, pack, spent, listed, hires, support, designated_specialists,
                   eligible_line_members, all_support_represented=True, ordinary_list_legal=True,
                   support_minimum_reading=None):
    limits = _pack(pack)
    result = founding_limit(budget=limits["budget"], spent=spent, listed=listed, hires=hires,
                            support=support, minimum=limits["min_units"], maximum=limits["max_units"])
    other_limits = (spent <= limits["budget"] and result["maximum_count"] <= limits["max_units"]
                    and _count(designated_specialists) <= min(limits["specialist_cap"], _count(eligible_line_members))
                    and support <= limits["support_cap"] and _flag(all_support_represented) and _flag(ordinary_list_legal))
    if eligible_line_members > listed:
        raise ValueError("line-member count exceeds listed members")
    minimum = limits["min_units"]
    if support_minimum_reading not in (None, "general_excludes_support", "pack_excludes_hires_only"):
        raise ValueError("unknown support minimum reading")
    # The packs shorten the minimum-size rule without replacing its support exclusion.
    # Retain the explicit alternative only for callers using their own event convention.
    minimum_count = listed + support if support_minimum_reading == "pack_excludes_hires_only" else listed
    legal = other_limits and minimum_count >= minimum
    answer = {"legal": legal, "budget": limits["budget"], "minimum": minimum, "maximum": limits["max_units"],
              "support_cap": limits["support_cap"], "specialist_cap": limits["specialist_cap"],
              "starting_standing": limits["standing_score"], "starting_wealth": 0,
              "unspent_lost_if_founded": result["unspent_lost_if_founded"]}
    if support_minimum_reading == "pack_excludes_hires_only":
        answer["organizer_override"] = "count_support_toward_minimum"
    return answer


def example_market(*, pack, source, price, rarity=None, can_equip=True):
    return rare_equipment(source=source, price=price, access_limit=PACK_MARKETS[pack],
                          rarity=rarity, can_equip=can_equip)


def example_advances(*, pack, ranks, existing_skills, allocations, increase_recipients):
    """Packed skill caps apply to the total, including the starting free skills."""
    commander, deputy, increases = PACK_ADVANCES[pack]
    ranks = {unit: ordinary_role(rank) for unit, rank in ranks.items()}
    if set(existing_skills) != set(ranks):
        raise ValueError("supply current skill counts for every unit")
    caps = {rank: 1 for rank in ranks.values()}
    caps.update(commander=commander, deputy=deputy)
    pool, _ = _allocations(allocations, ranks, caps)
    over = []
    for unit, rank in ranks.items():
        current = existing_skills[unit]
        count = len(_ids(current)) if isinstance(current, list) else _count(current)
        selected = allocations.get(unit, [])
        if count + len(selected) > caps[rank] or (selected and rank not in SKILL_LIMITS):
            over.append(unit)
    stats = extra_stats(extra_skill_count=2*increases, recipients=increase_recipients, roster_ids=ranks)
    return {"legal": not over and pool["primary"] <= 5 and not pool["secondary"] and stats["legal"],
            "primary_limit": 5, "increase_limit": increases, "over_unit_limit": over, "rating_change": 0}


def crew_policy(*, use_whole_roster, roster, scenario_crew=None):
    available = _ids(roster)
    if _flag(use_whole_roster):
        return {"crew": available.copy(), "selection": "whole_roster"}
    if scenario_crew is None:
        return {"request": "scenario_crew"}
    if not set(_ids(scenario_crew)) <= set(available):
        raise ValueError("scenario crew must belong to roster")
    return {"crew": scenario_crew.copy(), "selection": "scenario"}


def board_format(*, chosen, games_today=1, limited_space=False, two_day_event=False):
    if chosen not in BOARD_RULES:
        raise ValueError("unknown board format")
    return {"board": chosen, "setup": BOARD_RULES[chosen], "suggest_compact": _flag(limited_space) or _count(games_today)>=4,
            "suggest_lower_budget": limited_space, "may_allocate_format_per_day": _flag(two_day_event)}


def moderated_play(*, participants, enabled, controlled_elements, campaign_event=False):
    suggested = _count(participants) >= 3
    active = _flag(enabled) or _flag(campaign_event)
    result = {"suggested": suggested, "enabled": active,
              "moderated_elements": _ids(controlled_elements).copy() if active else []}
    if campaign_event:
        result.update(moderator="event_organizer", independent_rosters_permitted=True)
    return result


def _role_draw(sides, rounds):
    if len(sides) != 2:
        raise ValueError("supply the two sides")
    return rolloff(sides=sides, rounds=rounds)


def home_assignment(*, sides, rounds, applies=True, scenario_home=None, precedence=None):
    if not _flag(applies):
        return {"home": None}
    if scenario_home is not None and scenario_home not in sides:
        raise ValueError("unknown scenario home side")
    if precedence not in (None, "scenario", "general"):
        raise ValueError("unknown home assignment convention")
    if precedence == "scenario" and scenario_home is not None:
        return {"home": scenario_home}
    draw = _role_draw(sides, rounds)
    if "winner" not in draw:
        return {"roll_off": draw}
    home = draw["winner"]
    if scenario_home is not None and home != scenario_home and precedence is None:
        return {"request": "assignment_precedence", "scenario_home": scenario_home, "general_home": home}
    return {"home": home}


def rescue_assignment(*, sides, rounds, winner_role, rosters, detainee, method, convention):
    if convention not in ("general", "specific_encounter") or method not in ("chosen","sampled"):
        raise ValueError("unknown rescue setup method")
    if winner_role not in ("rescuer","holder"):
        raise ValueError("unknown winning participant role")
    draw = _role_draw(sides, rounds)
    if "winner" not in draw:
        return {"roll_off": draw}
    winner = draw["winner"]
    other = next(s for s in sides if s != winner)
    rescuer, holder = (winner,other) if winner_role == "rescuer" else (other,winner)
    if detainee not in _ids(rosters[rescuer]) or (convention == "specific_encounter" and method != "sampled"):
        return {"legal": False, "rescuer": rescuer, "holder": holder}
    return {"legal": True, "rescuer": rescuer, "holder": holder, "detainee": detainee,
            "encounter_home": holder if convention == "specific_encounter" else None}


def reset_units(*, founding_records, casualties):
    if not set(_ids(casualties)) <= set(founding_records):
        raise ValueError("unknown casualty")
    return {"next_game_records": deepcopy(founding_records), "returned_healthy": casualties.copy(),
            "experience_gained": 0, "persistent_injury_rolls": 0}


def scoring(*, outcome, prior_points=0):
    return {"added": SCORES[outcome], "points": _count(prior_points) + SCORES[outcome]}


def optional_points(*, outcome, margin=None, enemy_captives=0, large_win=None, narrow_loss=None,
                    capture_bonus=False):
    if outcome not in SCORES:
        raise ValueError("unknown scenario result")
    lead = None if margin is None else _count(margin)
    large = outcome == "win" and large_win is not None and lead is not None and lead >= _count(large_win)
    narrow = outcome == "loss" and narrow_loss is not None and lead == _count(narrow_loss)
    captured = _count(enemy_captives) if _flag(capture_bonus) else 0
    return {"margin_bonus": int(large or narrow), "capture_bonus": captured,
            "added": int(large or narrow) + captured}


def _pair_groups(groups):
    pairs, left = [], []
    for members in groups:
        pairs.extend([members[i:i+2] for i in range(0,len(members)-1,2)])
        if len(members) % 2:
            left.append(members[-1])
    return pairs, left


def pairing(*, round_number, draw_order, score_by_side=None, records=None, basis="score",
            first_round_order=None):
    """Supply a random draw order. An organiser can reorder the first draw deliberately.

    In later rounds the order only resolves alternatives within matching brackets.
    A leftover participant from any bracket needs an organiser decision.
    """
    participants = _ids(draw_order)
    if _count(round_number) < 1 or basis not in ("score", "record", "both"):
        raise ValueError("invalid round number or matching basis")
    if round_number == 1:
        selected = draw_order if first_round_order is None else _ids(first_round_order)
        if set(selected) != set(participants):
            raise ValueError("draw must contain each participant once")
        pairs, unmatched = _pair_groups([selected])
        return {"pairs": pairs, "unmatched": unmatched, "basis": "random" if first_round_order is None else "organiser_adjusted"}
    groups = defaultdict(list)
    for side in participants:
        key = []
        if basis in ("score","both"):
            key.append(_count(score_by_side[side]))
        if basis in ("record","both"):
            record = records[side]
            if len(record) != 3:
                raise ValueError("supply wins, draws and losses for each side")
            key.extend(_count(total) for total in record)
        groups[tuple(key)].append(side)
    pairs, unmatched = _pair_groups([groups[k] for k in sorted(groups, reverse=True)])
    return {"pairs": pairs, "unmatched": unmatched, "basis": basis}


def top_tie(*, standings, extend_to_multiple=False, postgame_by_side=None):
    """Only the leading points bracket needs the suggested secondary ordering."""
    if not standings:
        raise ValueError("supply at least one participant")
    updates = {}
    if postgame_by_side is not None:
        if not set(postgame_by_side) <= set(standings):
            raise ValueError("unknown participant in post-game adjustment")
        standings = deepcopy(standings)
        for side, change in postgame_by_side.items():
            r = standings[side]
            for field in ("standing", "territory", "wealth"):
                delta = change.get(field, 0)
                if type(delta) is not int:
                    raise ValueError("use integer post-game adjustments")
                value = r.get(field, 0) + delta
                r[field] = max(1, value) if field == "standing" else _count(value)
        updates = {"postgame_records": standings}
    brackets = defaultdict(list)
    for side, r in standings.items():
        brackets[_count(r["points"])].append(side)
    tiers = [brackets[k] for k in sorted(brackets, reverse=True)]
    leaders = tiers[0]
    if len(leaders) > 2 and not _flag(extend_to_multiple):
        return {**updates, "rank_groups": tiers, "winner": None, "unresolved": "more_than_two_top_tied"}
    secondary = defaultdict(list)
    for side in leaders:
        row = standings[side]
        secondary[(_count(row["standing"]), _count(row["wealth"]))].append(side)
    tiers = [secondary[k] for k in sorted(secondary, reverse=True)] + tiers[1:]
    return {**updates, "rank_groups": tiers, "winner": tiers[0][0] if len(tiers[0]) == 1 else None,
            "unresolved": "all_tiebreaks_equal" if len(tiers[0]) > 1 else None}


def team_draw(*, draw_order, template_by_side):
    """Pair two distinct roster-type teams while a cross-team match remains."""
    buckets = defaultdict(list)
    for p in _ids(draw_order):
        buckets[template_by_side[p]].append(p)
    pairs = []
    while True:
        teams = sorted((key for key, members in buckets.items() if members), key=lambda k: -len(buckets[k]))
        if len(teams) < 2:
            break
        pairs.append([buckets[teams[0]].pop(0), buckets[teams[1]].pop(0)])
    return {"teams": dict(template_by_side), "pairs": pairs,
            "unmatched": [side for members in buckets.values() for side in members]}


def map_ranking(*, territory, changes=None):
    """Changes per team are supplied by the organiser's map and battle results."""
    if not territory:
        raise ValueError("supply a territory size for each team")
    if changes is not None and not set(changes) <= set(territory):
        raise ValueError("unknown team for territory change")
    updated = {}
    for team, before in territory.items():
        delta = (changes or {}).get(team, 0)
        if type(delta) is not int:
            raise ValueError("territory change must be an integer")
        updated[team] = _count(_count(before) + delta)
    largest = max(updated.values())
    leaders = [team for team, size in updated.items() if size == largest]
    return {"territory": updated, "leaders": leaders, "winner": leaders[0] if len(leaders)==1 else None,
            "unresolved": "equal_largest_territory" if len(leaders)>1 else None}


RULES = {"m.event_"+fn.__name__: fn for fn in (
    base_skill, board_format, crew_policy, example_advances, example_market,
    example_roster, extra_skills, extra_stats, fixed_rating, founding_limit,
    home_assignment, map_ranking, moderated_play, optional_points, pairing,
    rare_equipment, register_members, rescue_assignment, reset_units, scoring, standing,
    team_draw, top_tie,
)}
