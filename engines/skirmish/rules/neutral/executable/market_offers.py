"""Resolve market prices from page and table row, in the published reading order."""
from copy import deepcopy
from .ambush import _count
from .checks import _records
from .rounds import d6


def quotation(rows):
    def quote(row, roster=None, base_price=None, faces=None):
        if type(row) is not int or not 1 <= row <= len(rows):
            raise ValueError("Select a listed offer by its one-based row")
        record = deepcopy(rows[row-1])
        price = record["price"]
        if price == "2d6_times_10":
            if not isinstance(faces,list) or len(faces)!=2:
                raise ValueError("Supply two D6 for the variable price")
            price = 10 * sum(d6(f) for f in faces)
        elif price == "base_times_1_25_round_up_to_5":
            price = 5*((_count(base_price)+3)//4)
        return {**record, "quoted_price":price,
                "effective_score":record.get("roster_rarity",{}).get(roster,record["score"])}
    return quote


RULES = {r["id"]:quotation(r["parameters"]["offers"]) for r in _records() if r["id"].startswith("m.market_list_")}


def implant_grade(family, improved):
    from .cachebattle import _flag
    first = {"reasoning": 5, "control": 7}[family]
    offer = RULES["m.market_list_228"](row=first + int(_flag(improved)))
    return {"item": offer["item"], "price": offer["quoted_price"], "rarity": offer["effective_score"]}


def attachment_category(category, explicit_exception=False):
    from .cachebattle import _flag
    restricted = category in {"imported_weapons", "altered_weapons"}
    return {"blocked_by_category": restricted and not _flag(explicit_exception)}


def accessory_listing(row, host_class, installed_rows=(), compatible_light_weapon=False):
    from .cachebattle import _flag
    if type(row) is not int or row not in range(48, 55):
        raise ValueError("Use an attachment row from page 226")
    quote = RULES["m.market_list_226"]
    offer = quote(row)
    ranged = host_class in {"sidearm", "basic", "special", "heavy"}
    allowed = offer["compatible_with"]
    compatible = (host_class in allowed or ("any_ranged" in allowed and ranged)
                  or ("compatible_light_weapon" in allowed and _flag(compatible_light_weapon)))
    if any(type(other) is not int or other not in range(48, 55) for other in installed_rows):
        raise ValueError("Use page 226 attachment rows for installed items")
    conflict = offer.get("exclusive_optic", False) and any(quote(other).get("exclusive_optic") for other in installed_rows)
    return {"compatible_host": compatible, "exclusive_conflict": conflict, "may_attach": compatible and not conflict}


RULES.update({"m.market_implant_tiers": implant_grade, "m.market_no_attachment_categories": attachment_category,
              "m.attachment_attachment_market": accessory_listing})
