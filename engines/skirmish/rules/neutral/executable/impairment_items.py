"""Two item-specific impairment tables on pages 76–77."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .dice import direction
from .rounds import d6


def dose_table(movement_item):
    def resolve(event, markers, minor_injuries=0, face=None, standing=True, item_present=True,
                second_consecutive=False, reflex=None, degrees=None, marked_arrow=False,
                intended=None, distances=None, random_draw=None):
        markers = _count(markers)
        if event == "battle_end":
            return {"markers": 0}
        if event == "use":
            if not (_flag(standing) and _flag(item_present)):
                return {"permitted": False}
            return {"permitted": True, "markers": markers + 1,
                    "minor_injuries": max(0, _count(minor_injuries) - 1),
                    "discard_item": d6(face) <= (3 if movement_item else 2)}
        tier = min(markers, 3)
        if event == "modifiers":
            return {"ranged_hit": -tier if movement_item else [0, -1, -1, -2][tier],
                    "contact_hit": -int(movement_item and tier == 3),
                    "composure_roll": tier if movement_item else [0, 2, 3, 0][tier],
                    "composure_automatic": not movement_item and tier == 3}
        if event == "ordinary_move" and movement_item:
            if tier == 3:
                if face is None or degrees is None:
                    return {"request": "movement_d6_and_direction"}
                return {"inches": d6(face), "direction": direction(marked_arrow, degrees)}
            if tier == 2 and _flag(second_consecutive):
                if face is None:
                    return {"request": "reflex_check_after_move"}
                return {"become_prone": not characteristic("t.reflex", reflex, [face])["passed"]}
            return {"use_ordinary_move": True}
        if event == "choose_target" and not movement_item:
            if intended is None:
                raise ValueError("Identify the declared target")
            if tier != 2:
                return {"target": intended}
            if distances is None:
                return {"request": "measure_from_intended_target"}
            pool = [intended] + [unit for unit, gap in distances.items()
                                 if unit != intended and _distance(gap) <= 6]
            if random_draw is None:
                return {"request": "random_target", "pool": pool}
            if random_draw not in pool:
                raise ValueError("Draw a target within the eligible pool")
            return {"target": random_draw}
        raise ValueError("Choose an event for the applicable item")
    return resolve


RULES = {"m.dose_movement_table": dose_table(True), "m.dose_target_table": dose_table(False)}
