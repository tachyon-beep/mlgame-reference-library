"""Final cycle, regional final and between-season procedures from pages 451–453."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .n147 import _advance
from .rounds import d6


def morale(*, standings, side, faces):
    values = [_count(v) for v in standings]
    if len(values) < 2 or _count(side) >= len(values):
        raise ValueError("Identify one of the participating sides")
    disadvantaged = values[side] < max(values)
    if len(faces) != 1 + int(disadvantaged):
        raise ValueError("Supply the number of dice this side rolls")
    return {"morale_die": min(d6(v) for v in faces)}


def consolidation(*, area, lost):
    return {"area": max(1, _count(area) - int(_flag(lost)))}


def standing(*, winner_standing, loser_standing):
    transfer = int(_count(winner_standing) < _count(loser_standing))
    return {"winner_adjustment": transfer, "loser_adjustment": -transfer}


def finalists(*, region_rosters):
    if len(region_rosters) < 2:
        raise ValueError("Supply at least two regional rosters")
    ranks = {k: (_count(v["standing"]), _count(v["rating"])) for k, v in region_rosters.items()}
    threshold = sorted(ranks.values(), reverse=True)[1]
    guaranteed = sorted(k for k, v in ranks.items() if v > threshold)
    tied = sorted(k for k, v in ranks.items() if v == threshold)
    if len(guaranteed) + len(tied) > 2:
        return {"qualified": guaranteed, "unresolved_cutoff": tied, "places_left": 2 - len(guaranteed)}
    return {"qualified": guaranteed + tied}


def prepare(*, completed, both_present):
    return _advance(("first_battle_income", "post_battle_duties",
                     "update_roster_without_recovery", "report_changes"), completed, both_present)


def final_morale(*, voluntary_failure=False):
    return {"passed": not _flag(voluntary_failure)}


def title(*, sides, winner=None):
    if len(sides) != 2:
        raise ValueError("Supply both finalists")
    if winner is not None:
        if winner not in sides:
            raise ValueError("Winner must be a finalist")
        return {"title_holder": winner}
    ranks = {k: tuple(_count(row[f]) for f in ("standing", "rating", "area")) for k, row in sides.items()}
    best = max(ranks.values())
    tied = [k for k, v in ranks.items() if v == best]
    return {"title_holder": tied[0]} if len(tied) == 1 else {"unresolved": "all_tiebreakers_equal"}


def downtime(*, completed):
    return _advance(("clear_recovery", "release_captives", "promote_trainees"), completed, True)


def clear_recovery(*, recovering):
    return {"clear_recovery_for": _unit_ids(recovering)}


def release(*, captive_values):
    return {"released": list(captive_values), "captor_income": sum(
        5 * ((_count(value) + 9) // 10) for value in captive_values.values())}


def promote(*, role, advancements):
    return {"role": "deputy" if role == "trainee" and _count(advancements) >= 5 else role}


RULES = {"m.legacy_final_" + fn.__name__: fn for fn in
         (morale, consolidation, standing, finalists, prepare, final_morale, title,
          downtime, clear_recovery, release, promote)}


def registration(*, returning, route):
    options = ["new", "continue", "offshoot"] if _flag(returning) else ["new"]
    return {"eligible": route in options, "routes": options,
            "founding_budget": 1000 if route in options and route != "continue" else None}


def continuation(*, title_holder, area, rating, retired_values, area_face=None):
    title = _flag(title_holder)
    previous = _count(rating)
    limit = 3000 if title else 2000
    reduced = _count(area) if title else max(1, _count(area) - d6(area_face))
    shed = sum(_count(v) for v in retired_values.values())
    if shed > previous:
        raise ValueError("Retired value exceeds roster rating")
    if previous > limit and previous - shed >= limit:
        return {"request": "retire_members", "rating_must_be_below": limit}
    if retired_values and previous <= limit:
        raise ValueError("Seasonal compulsory retirement does not apply")
    return {"area": reduced, "rating": previous - shed, "archive_member_cards": list(retired_values)}


def rehire(*, in_next_season_market, archived_member, funds):
    if not _flag(in_next_season_market):
        return {"eligible": False}
    cost = _count(archived_member["value"])
    if _count(funds) < cost:
        return {"eligible": False}
    return {"eligible": True, "funds": funds - cost, "restored_member": {**archived_member, "experience": 0}}


def offshoot(*, former_members, commander, followers, recruits_cost=0):
    selected = [commander, *_unit_ids(followers)]
    if len(_unit_ids(selected)) != len(selected) or not set(selected) <= set(former_members):
        raise ValueError("Select members from the former roster")
    if former_members[commander]["role"] != "deputy":
        return {"eligible": False, "reason": "commander_must_be_former_deputy"}
    roles = [former_members[x]["role"] for x in followers]
    line_roles = {"line_member", "specialist"}
    available = sum(m["role"] in line_roles for m in former_members.values())
    if (roles.count("trainee") > 2 or sum(r in line_roles for r in roles) * 2 > available
            or set(roles) - line_roles - {"trainee"}):
        return {"eligible": False, "reason": "follower_composition"}
    spent = sum(_count(former_members[k]["value"]) for k in selected) + _count(recruits_cost)
    if spent > 1000:
        return {"eligible": False, "reason": "over_budget"}
    transferred = {k: dict(former_members[k]) for k in selected}
    transferred[commander]["role"] = "commander"
    return {"eligible": True, "transferred": transferred, "remove_from_former": selected,
            "former_roster_active_this_season": False, "funds": 1000 - spent}


def season_regions(*, assignments, returning_title_regions, registration_closed, all_submitted):
    if not (_flag(registration_closed) and _flag(all_submitted)):
        return {"request": "finish_registration"}
    mismatched = [k for k, region in returning_title_regions.items() if assignments.get(k) != region]
    return {"eligible": not mismatched, "must_restore_prior_region": mismatched}


def start(*, all_ready, start_date, cycle_length, cycles):
    if not _flag(all_ready):
        return {"request": "confirm_readiness"}
    if not start_date or not cycle_length or _count(cycles) < 1:
        raise ValueError("Supply a start date, cycle duration and positive cycle count")
    return {"start": start_date, "cycle_length": cycle_length, "cycles": cycles}


RULES.update({"m.legacy_next_" + fn.__name__: fn for fn in
              (registration, continuation, rehire, offshoot, season_regions, start)})
