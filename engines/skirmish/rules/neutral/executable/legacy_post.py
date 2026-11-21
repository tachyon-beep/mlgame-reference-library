"""Historical post-battle bookkeeping, market and territorial rewards."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .holdings import _roll
from .n147 import _advance
from .rounds import d6


def post(*, completed, both_present):
    return _advance(("wrap", "income", "rewards", "duties", "roster", "report"), completed, both_present)


def roster(*, completed, both_present):
    return _advance(("recover", "remove", "market", "distribute", "rating"), completed, both_present)


def area(*, change, amount, face, owned_sites=(), drawn_site=None):
    amount = _count(amount)
    if not amount or change not in {"gain", "loss", "theft"}:
        raise ValueError("Supply a positive change and valid operation")
    if change == "gain":
        return {"area_change": amount, "draw_new_site": d6(face) + amount >= 7}
    theft = change == "theft"
    result = {"area_change": -amount}
    if theft:
        result.update(recipient_area_change=amount, ordinary_checks="source_unspecified_whether_additional")
    sites = list(owned_sites)
    if d6(face) > amount or not sites:
        return result
    if drawn_site is None:
        return {**result, "request": "random_owned_site", "pool": sites}
    if drawn_site not in sites:
        raise ValueError("The draw must select an owned site")
    return {**result, "remove_site": drawn_site, **({"transfer_site": drawn_site} if theft else {})}


def duty(*, role, recovering, captive, dead, critical, used, editorial=True):
    permitted = role in {"commander", "deputy"} and not _flag(recovering) and not _flag(captive) and not _flag(used)
    if _flag(editorial) and (_flag(dead) or _flag(critical)):
        permitted = False
    return {"permitted": permitted}


def area_work(*, face):
    return {"income_now": 10 * d6(face)}


def hire(*, line_members, commanders, deputies, trainees, standing, new_role):
    officers = _count(commanders) + _count(deputies) + _count(trainees)
    if _count(line_members) < officers and new_role != "line_member":
        return {"permitted_by_composition": False}
    return {"permitted_by_composition": not (new_role == "deputy" and _count(standing) < 10 and deputies >= 2)}


def rare(*, buyers, standing, faces, offers, funds, resolved=False):
    if _flag(resolved):
        return {"permitted": False, "reason": "already_resolved"}
    if any(v not in {"commander", "deputy"} for v in buyers.values()) or list(buyers.values()).count("commander") > 1:
        raise ValueError("Identify the officers who performed the trade duty")
    if not buyers:
        return {"permitted": False, "reason": "no_buyers"}
    availability = _roll(faces, 2) + _count(standing) // 10 + sum(2 if v == "commander" else 1 for v in buyers.values())
    if not set(offers) <= set(buyers):
        raise ValueError("Each buyer can purchase at most one item")
    spent = sum(_count(offer["price"]) for offer in offers.values())
    permitted = spent <= _count(funds) and all(_count(offer["rarity"]) <= availability for offer in offers.values())
    return {"permitted": permitted, "availability": availability,
            "funds": funds - spent if permitted else funds,
            "to_reserve": [offer["item"] for offer in offers.values()] if permitted else []}


def assigned(*, event, category):
    if category not in {"weapon", "grenade", "gear"}:
        raise ValueError("Unknown equipment category")
    return {"may_remove": event in {"death", "retirement"}, "must_show_on_model": category == "weapon"}


def report(*, participants, winner, final_records):
    ids = _unit_ids(participants)
    if len(ids) != 2 or (winner is not None and winner not in ids) or set(ids) != set(final_records):
        raise ValueError("Supply the two participants, their records and the result")
    return {"participants": ids, "winner": winner, "final_records": {
        k: {field: _count(final_records[k][field]) for field in ("rating", "standing", "area")} for k in ids}}


RULES = {"m.legacy_post_" + fn.__name__: fn for fn in
         (post, roster, area, duty, area_work, hire, rare, assigned, report)}
