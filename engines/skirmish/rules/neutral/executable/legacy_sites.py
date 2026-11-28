"""Historical D66 site awards and benefits on page 454."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .holdings import _roll
from .rounds import d6


NAMES = ("paired_income", "recruit_income", "worker_income", "ground_arrival", "raised_arrival",
         "standing_income", "custody_contact", "medical_discount", "search_bonus",
         "risk_income", "persistent_absence")


def draw(*, tens, units):
    row, face = d6(tens), d6(units)
    index = 0 if row == 1 else 2 * row - 3 + int(face > 3)
    return {"site_rule": "m.legacy_site_" + NAMES[index]}


def paired_income(*, worker=None, available_line_members=(), faces=None):
    if worker is None:
        return {"income": 0}
    if worker not in available_line_members:
        raise ValueError("Choose an available line member")
    total = _roll(faces, 2)
    return {"income": 0, "lasting_injury_roll_for": worker} if faces[0] == faces[1] else {"income": 10 * total}


def recruit_income(*, keep, line_members, others):
    if not _flag(keep):
        return {"income": 10, "recruit": None}
    if _count(line_members) < _count(others) + 1:
        return {"request": "take_referral_fee"}
    return {"income": 0, "recruit": "trainee"}


def worker_income(*, available_line_members, captives, faces_by_worker):
    free, held = set(_unit_ids(available_line_members)), set(_unit_ids(captives))
    if free & held or len(faces_by_worker) > 3 or set(faces_by_worker) - (free | held):
        raise ValueError("Choose up to three distinct eligible workers")
    rolls = {k: d6(v) for k, v in faces_by_worker.items()}
    return {"income": 10 * sum(v for v in rolls.values() if v > 1),
            "miss_next": [k for k, v in rolls.items() if v == 1 and k in free]}


def arrival(raised):
    def resolve(*, open_board, in_crew, groups, sites, event):
        if event not in {"deployment", "first_round_end"}:
            return {"available": False}
        if raised and not _flag(open_board):
            return {"available": False}
        members = set(_unit_ids(in_crew))
        if len(groups) > _count(sites):
            raise ValueError("Each group needs its own site")
        assigned = []
        for group in groups:
            units = _unit_ids(group["units"])
            if len(units) > 2:
                raise ValueError("At most two crew members can use one site")
            if event == "first_round_end":
                height = _distance(group["height"])
                if (height < 3 if raised else height != 0):
                    return {"valid": False}
                gaps = group["distances"]
                if len(gaps) != len(units) or any(_distance(d) > 2 for d in gaps):
                    return {"valid": False}
            assigned.extend(units)
        if not set(_unit_ids(assigned)) <= members:
            raise ValueError("Only the selected crew may use these sites")
        return {"valid": True, "declare_and_set_aside" if event == "deployment" else "place": assigned}
    return resolve


def standing_income(*, standing):
    return {"income": min(80, 10 * _count(standing))}


def custody_contact(*, event, value=None, face=None):
    if event == "sell":
        return {"payment": _count(value)}
    if event != "own_member_sold":
        raise ValueError("Unknown custody event")
    return {"return_member_and_equipment": d6(face) >= 4, "seller_keeps_payment": True}


def medical_discount(*, cost):
    return {"cost": max(0, _count(cost) - 10)}


def search_bonus(*, trade_duty, used_in_sequence, availability, rarity):
    eligible = _flag(trade_duty) and not _flag(used_in_sequence)
    return {"within_site_allowance": eligible and _count(rarity) <= _count(availability) + 2}


def risk_income(*, faces):
    if len(faces) > 5:
        raise ValueError("At most five dice")
    rolls = list(map(d6, faces))
    return {"income": 10 * sum(v for v in rolls if v < 5), "lose_site": sum(v >= 5 for v in rolls) >= 3}


def persistent_absence(*, event, face=None, worker=None, available_line_members=()):
    if event == "collect" and worker is None:
        return {"income": 0, "mark_persistent_absence": False}
    if not worker:
        raise ValueError("Identify the worker")
    roll = d6(face)
    if event == "clear_absence":
        return {"worker": worker, "remains_absent": roll < 4}
    if event != "collect" or worker not in available_line_members:
        raise ValueError("An eligible line member is required for collection")
    return {"income": 0 if roll == 1 else 10 * roll, "mark_persistent_absence": roll == 1}


RULES = {"m.legacy_site_" + name: fn for name, fn in zip(NAMES,
         (paired_income, recruit_income, worker_income, arrival(False), arrival(True), standing_income,
          custody_contact, medical_discount, search_bonus, risk_income, persistent_absence), strict=True)}
RULES["m.legacy_site_draw"] = draw
