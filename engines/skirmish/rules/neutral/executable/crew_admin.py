"""Reference cards, crew selection and campaign bookkeeping for tabletop scenarios."""

import json
from collections import Counter
from copy import deepcopy

from .ambush import _count, _unit_ids
from .card_deck import INDEX as CARD_CATALOGUE
from .cachebattle import _flag
from .holdings import contested_stake, replace_rewards
from .n147 import sample_card
from .rounds import d6, morale


def reference_card(
    *, piece, member, name, rank, ratings, attack_items, skills, equipment, advanced=False, value=None
):
    if not all(isinstance(x, str) and x for x in (piece, member, name, rank)):
        raise ValueError("Identify the board piece, member, display name and rank")
    if not isinstance(ratings, dict):
        raise ValueError("Supply the unit's rating record")
    office = rank if rank in ("commander", "deputy") else None
    return {
        "piece": piece,
        "member": member,
        "name": name,
        "command_office": office,
        "value": _count(value) if _flag(advanced) else None,
        "ratings": deepcopy(ratings),
        "attack_items": list(attack_items),
        "skills": list(skills),
        "equipment": list(equipment),
    }


def _pool(cards_by_member, unavailable):
    if not isinstance(cards_by_member, dict):
        raise ValueError("Identify the cards of every roster member")
    roster = _unit_ids(list(cards_by_member))
    excluded = set(_unit_ids(unavailable))
    if not excluded <= set(roster):
        raise ValueError("Excluded members must belong to this roster")
    available = {m: choices for m, choices in cards_by_member.items() if m not in excluded}
    _unit_ids([card for choices in available.values() for card in _unit_ids(choices)])
    if any(not choices for choices in available.values()):
        raise ValueError("Each eligible member needs at least one reference card")
    return available


def _number(available, count, adjudicated_count):
    if count is None:
        return None
    fixed = _count(count)
    if adjudicated_count is not None:
        if fixed <= len(available) or _count(adjudicated_count) > len(available):
            raise ValueError("A shortfall determination must fit the available roster")
        return adjudicated_count
    return fixed


def choose(
    *,
    cards_by_member,
    unavailable,
    selected=None,
    count=None,
    configuration_choices=None,
    adjudicated_count=None,
):
    pool = _pool(cards_by_member, unavailable)
    number = _number(pool, count, adjudicated_count)
    if number is not None and number > len(pool):
        return {"request": "resolve_selection_shortfall", "required": number, "eligible": list(pool)}
    if selected is None:
        return {"request": "choose_members", "eligible": list(pool), "required": number}
    members = _unit_ids(selected)
    if not set(members) <= set(pool):
        raise ValueError("Only eligible members may join the starting crew")
    if number is not None and len(members) != number:
        raise ValueError("Choose exactly the required number")
    if not set(configuration_choices or {}) <= set(members):
        raise ValueError("Choose configurations for selected members only")
    variants = sample_card(
        cards_by_member={m: pool[m] for m in members}, random_crew=False, selected=configuration_choices
    )
    if "request" in variants:
        return variants
    return {"members": members, "cards": [variants["one_card_per_member"][m] for m in members]}


def historical_choose(*, cards_by_member, unavailable, selected=None, count=None, configuration_choices=None):
    pool = _pool(cards_by_member, unavailable)
    maximum = len(pool) if count is None else min(_count(count), len(pool))
    if selected is None:
        return {"request": "choose_secret_crew", "eligible": list(pool), "maximum": maximum}
    if len(_unit_ids(selected)) > maximum:
        raise ValueError("Chosen crew exceeds its cap")
    return choose(cards_by_member=cards_by_member, unavailable=unavailable, selected=selected,
                  configuration_choices=configuration_choices)


def sample(
    *,
    cards_by_member,
    unavailable,
    count,
    configuration_draws=None,
    shuffled_card_order=None,
    adjudicated_count=None,
):
    pool = _pool(cards_by_member, unavailable)
    number = _number(pool, _count(count), adjudicated_count)
    if number > len(pool):
        return {"request": "resolve_selection_shortfall", "required": number, "eligible": list(pool)}
    if not set(configuration_draws or {}) <= set(pool):
        raise ValueError("Random configuration draws must concern eligible members")
    variants = sample_card(cards_by_member=pool, random_crew=True, selected=configuration_draws)
    if "request" in variants:
        return variants
    owners = {card: m for m, card in variants["one_card_per_member"].items()}
    if shuffled_card_order is None:
        return {"request": "shuffle", "cards": list(owners), "deal_count": number}
    deck = _unit_ids(shuffled_card_order)
    if set(deck) != set(owners):
        raise ValueError("Supply a permutation of the one-card-per-member deck")
    selected = deck[:number]
    return {
        "members": [owners[c] for c in selected],
        "cards": selected,
        "remaining_cards": deck[number:],
    }


def hand(*, deck, selection_method, count, chosen=None, random_draw=None,
         chosen_pool="eligible", additional_card_decks=None):
    """Duplicate card IDs may represent separate physical copies in the prepared deck."""
    if selection_method not in ("choose", "random"):
        raise ValueError("Choose a scenario card-selection method")
    if not all(isinstance(c, str) and c for c in deck):
        raise ValueError("Cards need identifiers")
    allowance = _count(count)
    if chosen_pool not in {"general", "eligible"}:
        raise ValueError("Unknown starting selection pool")
    available = deck
    if selection_method == "choose" and chosen_pool == "general":
        card_decks = dict(additional_card_decks or {})
        card_decks.update({r["id"]: r["deck"] for r in json.loads(CARD_CATALOGUE.read_text())["cards"]})
        if any(card not in card_decks for card in deck):
            raise ValueError("Identify the deck of each additional card")
        available = [card for card in deck if card_decks[card] == "general"]
    if allowance > len(available):
        return {"request": "resolve_card_shortfall", "deck_size": len(available), "required": allowance}
    if (
        selection_method == "choose"
        and random_draw is not None
        or selection_method == "random"
        and chosen is not None
    ):
        raise ValueError("Use the selection method granted by the scenario")
    selected = chosen if selection_method == "choose" else random_draw
    if selected is None and allowance:
        return {
            "request": "choose_cards" if selection_method == "choose" else "random_draw",
            "count": allowance,
            "deck": list(available),
        }
    selected = [] if selected is None else selected
    if len(selected) != allowance or Counter(selected) - Counter(available):
        raise ValueError("Select exactly the allowance from the available copies")
    remaining = list(deck)
    for card in selected:
        remaining.remove(card)
    return {"hand": list(selected), "remaining_cards": remaining}


def home_morale(*, starting_size, incapacitated, casualties, previously_failed, faces=None):
    req = morale(starting_size, incapacitated, casualties, previously_failed)
    if "request" not in req:
        return req
    if faces is None:
        return {"request": "2d6_keep_lower", "dice_used": 0}
    if len(faces) != 2:
        raise ValueError("The home-side test needs two D6")
    kept = min(d6(face) for face in faces)
    return {
        **morale(starting_size, incapacitated, casualties, previously_failed, kept),
        "dice_used": 2,
        "retained": kept,
    }


def settlement(
    *,
    campaign,
    earned_currency,
    earned_experience_by_member,
    standing_gain,
    standing_loss,
    earned_items=None,
    other_earned_awards=None,
    classification=None,
    stake=None,
    phase=None,
    defeated_enemies=0,
    winner=False,
    claimed_loot=0,
    roster_currency=0,
    roster_items=None,
):
    """Per side, supply rewards already earned under the chosen scenario. Return ledger
    deltas for experience/standing/resources and the resulting currency and equipment stock.
    The stake input supplies owner, challenger, respondent and the resolved battle result.
    """
    if campaign not in ("asset_control", "two_market", "changing_resource"):
        raise ValueError("Unknown campaign")
    change = _count(earned_currency)
    xp = {key: _count(v) for key, v in earned_experience_by_member.items()}
    standing = _count(standing_gain) - _count(standing_loss)
    items = _unit_ids(_unit_ids(roster_items or []) + _unit_ids(earned_items or []))
    record = {
        "currency_award": change,
        "experience_by_member": xp,
        "standing_change": standing,
        "reserve_items": items,
        "other_earned_awards": deepcopy(other_earned_awards or {}),
    }
    if campaign == "asset_control":
        if stake is not None:
            record["stake"] = contested_stake(**stake)
    elif campaign == "two_market":
        if classification not in (1, 2):
            raise ValueError("Supply the side's active classification")
        record["standing_track"] = classification
    else:
        replacement = replace_rewards(
            phase, defeated_enemies, winner, claimed_loot, change, sum(xp.values()), standing
        )
        record.update(
            currency_award=replacement["currency"],
            rations=replacement["rations"],
            salvage_rolls=replacement["salvage_rolls"],
        )
    record["roster_currency"] = _count(roster_currency) + record["currency_award"]
    return record


RULES = {
    "m.unit_reference_card": reference_card,
    "m.crew_choose": choose,
    "m.legacy_choose_crew": historical_choose,
    "m.crew_sample": sample,
    "m.card_hand": hand,
    "m.home_cohesion": home_morale,
    "m.scenario_campaign_settlement": settlement,
}
