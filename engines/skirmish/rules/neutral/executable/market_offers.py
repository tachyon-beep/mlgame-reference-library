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
