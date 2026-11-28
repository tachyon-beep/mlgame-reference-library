"""Resolve supplied tabletop rolls, retaining the observations needed for rerolls."""
from math import isfinite
from .cachebattle import _flag
from .rounds import d6
from .round_extensions import rolloff


def _integer(value):
    if type(value) is not int:
        raise ValueError("Supply an integer")
    return value


def read(faces, form="single"):
    values = [d6(face) for face in faces]
    if not values or form not in {"single", "sum", "separate"}:
        raise ValueError("Choose a roll form and supply at least one result")
    if form == "single" and len(values) != 1:
        raise ValueError("Supply one face for a single roll")
    return values if form == "separate" else sum(values)


def modify(result, modifier=0, divisor=1, rounding="up"):
    numerator = _integer(result) + _integer(modifier)
    if _integer(divisor) < 1 or rounding not in {"up", "down"}:
        raise ValueError("Supply a positive divisor and a rounding convention")
    return -(-numerator // divisor) if rounding == "up" else numerator // divisor


def natural(face, modifier=0, one_always_fails=False):
    return {"natural": d6(face), "modified": face + _integer(modifier),
            "automatic_failure": _flag(one_always_fails) and face == 1}


def direction(marked, degrees):
    if type(degrees) not in (int, float) or not isfinite(degrees) or not 0 <= degrees < 360:
        raise ValueError("Supply the observed arrow direction in degrees from 0 to below 360")
    return {"marked": _flag(marked), "direction_degrees": degrees}


def three(face):
    return (d6(face) + 1) // 2


def paired(first, second):
    return 10 * d6(first) + d6(second)


def reroll(faces, replacements, form, already_rerolled=(), permitted=True):
    """Each parallel replacement is either a new face or null to keep that die."""
    previous = read(faces, "separate")
    if len(replacements) != len(previous):
        raise ValueError("Supply a replacement or null for each die")
    used = set(already_rerolled)
    indexes = set(range(len(previous)))
    if any(type(i) is not int for i in used) or not used <= indexes:
        raise ValueError("Invalid prior reroll index")
    changed = {i for i, new in enumerate(replacements) if new is not None}
    allowed = _flag(permitted) and not (changed & used) and (form != "sum" or changed == indexes)
    accepted = bool(changed) and allowed
    current = previous.copy()
    if accepted:
        for i in changed:
            current[i] = d6(replacements[i])
        used.update(changed)
    return {"accepted": accepted, "faces": current, "result": read(current, form), "rerolled": sorted(used)}


def dispute(interpretations, agreed=None, rounds=(), tied_pool_reading=None):
    if agreed is not None:
        return {"interpretation": agreed}
    decision = rolloff(sides=list(interpretations), rounds=list(rounds), tied_pool_reading=tied_pool_reading)
    if "winner" in decision:
        return {"interpretation": interpretations[decision["winner"]], "winner": decision["winner"]}
    return decision


RULES = {"m.dice_read_expression": read, "m.dice_modify_result": modify, "m.dice_natural_face": natural,
         "m.dice_direction": direction, "m.dice_three": three, "m.paired_dice_index": paired,
         "m.reroll": reroll, "m.settle_rule_dispute": dispute}
