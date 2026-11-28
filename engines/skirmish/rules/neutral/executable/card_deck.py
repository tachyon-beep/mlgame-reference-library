"""Build the page 326 ordinary tactical deck from its printed card entries."""
import json
from pathlib import Path

from .ambush import _unit_ids

INDEX = Path(__file__).resolve().parents[1] / "tactical-cards.json"


def assemble(board, eligible_roster_decks, additional_cards=None):
    """Extra owned cards use stable catalogue IDs, or a neutral ID with explicit deck and board."""
    if board not in ("walled", "open"):
        raise ValueError("Supply a supported board format")
    roster_decks = _unit_ids(eligible_roster_decks)
    if any(not name.startswith("roster_") for name in roster_decks):
        raise ValueError("Identify eligible roster decks with their roster keys")
    eligible = {"general", *roster_decks}
    catalogue = json.loads(INDEX.read_text())["cards"]
    lookup = {r["id"]: r for r in catalogue}

    def allowed(card):
        return card["deck"] in eligible and card.get("board", board) == board

    copies = [r["id"] for r in catalogue if allowed(r)]
    for extra in additional_cards or []:
        if isinstance(extra, str):
            if extra not in lookup:
                raise ValueError("Unknown card ID")
            record = lookup[extra]
        else:
            if not isinstance(extra, dict) or not isinstance(extra.get("id"), str) or not extra["id"]:
                raise ValueError("An external card needs an ID, deck and any board restriction")
            record = lookup.get(extra["id"], extra)
            if "deck" not in record or record.get("board", board) not in ("walled", "open"):
                raise ValueError("Invalid external card metadata")
        if allowed(record):
            copies.append(record["id"])
    return {"cards": copies, "count": len(copies)}


RULES = {"m.card_deck": assemble}
