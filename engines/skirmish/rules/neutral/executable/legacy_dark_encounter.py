"""Historical darkness encounter and campaign rewards on page 462."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .n147 import _pair


def setup(*, board, crew_values):
    if board not in {"open", "walled"}:
        raise ValueError("Unknown board")
    a,b = [_count(v) for v in _pair(crew_values)]
    return {"board_rule": "m.legacy_setup_layout", "deployment_rule": "m.legacy_setup_deploy",
            "crew": "custom", "random_general_cards_each": 2,
            "extra_cards": [max(0,(b-a)//100), max(0,(a-b)//100)], "isolation_rule": "m.isolation_event"}


def sight(*, action, distance, target_burning=False, target_flash=False, target_field=False, enhanced=False):
    exposed = _flag(target_burning) or _flag(target_flash) or _flag(target_field)
    if action not in {"shoot", "charge"}:
        raise ValueError("Unknown targeting action")
    reach = 12 if action == "shoot" and _flag(enhanced) else 3
    return {"within_darkness_limit": exposed or _distance(distance) <= reach}


def flash(*, event, fired_using_energy_or_powder=False, marked=(), shooter=None):
    members = _unit_ids(list(marked))
    if event == "end_phase":
        return {"marked": []}
    if event != "shoot":
        raise ValueError("Unknown flash event")
    if _flag(fired_using_energy_or_powder):
        if not shooter:
            raise ValueError("Identify the shooter")
        if shooter not in members:
            members.append(shooter)
    return {"marked": members}


def creature(*, event, visible, move_distance=0, movement=0, manager_swaps=False):
    if event == "end_phase":
        if _distance(move_distance) > _distance(movement):
            return {"legal": False}
        return {"legal": True, "representation": "model" if _flag(visible) else "counter",
                "may_reassign_concealed_identities": _flag(manager_swaps)}
    if event != "visibility":
        raise ValueError("Unknown creature event")
    return {"representation": "model" if _flag(visible) else "counter"}


def result(*, on_board):
    counts = [_count(v) for v in _pair(on_board)]
    remaining = [i for i,n in enumerate(counts) if n]
    return {"ends": len(remaining) < 2, "sole_surviving_side": remaining[0] if len(remaining)==1 else None}


def rewards(*, participants, removed_enemy_counts, active_sides, monster_removals, moderated=False):
    ids = _unit_ids(participants)
    if not set(removed_enemy_counts) <= set(ids):
        raise ValueError("Only participating members earn experience")
    active = _pair(active_sides)
    survivors = [i for i,v in enumerate(active) if _flag(v)]
    kills = [_count(v) for v in _pair(monster_removals)]
    if not _flag(moderated) and any(kills):
        raise ValueError("Independent creatures belong to the moderated option")
    return {"experience": {k: 1 + int(_count(removed_enemy_counts.get(k,0))>0) for k in ids},
            "standing": [1 + 2*int(survivors==[i]) + n for i,n in enumerate(kills)]}


RULES = {"m.legacy_dark_" + fn.__name__: fn for fn in (setup,sight,flash,creature,result,rewards)}
