"""Six-tile scenario with one of three asymmetric objectives (printed p333).

Unit IDs in each crew/deck represent distinct, eligible roster members with their
legal loadouts already selected. The caller supplies the shuffled defender deck
and all die results. Ordinary role choice, cards, end bonus, victory and campaign
rewards use the shared procedures referenced by the corpus.
"""

from .ambush import _count, _distance, _unit_ids
from .scenarios import _d3


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")


def _objective(value):
    if value not in ("rank_bonus", "designated_target", "qualified_exit"):
        raise ValueError("Unknown attacker objective")


def setup(*, attacker_pool, chosen_attackers, defender_deck, defender_size_d3):
    available = _unit_ids(attacker_pool)
    chosen = _unit_ids(chosen_attackers)
    deck = _unit_ids(defender_deck)
    count = _d3(defender_size_d3) + 2
    if len(chosen) != 6 or not set(chosen) <= set(available):
        raise ValueError("Choose exactly six eligible attackers")
    if len(deck) < count:
        raise ValueError("The example needs enough eligible defenders for the required draw")
    return {"tiles": 6, "attacking_crew": list(chosen), "defending_crew": deck[:count],
            "defender_reserves": deck[count:], "home_side": "defender",
            "board_rule": "m.tile_place", "deployment_rule": "m.tile_deploy"}


def objective(*, die, defending_starting_crew=None, nominee=None):
    """The designation for the middle branch occurs after deployment."""
    face = _d3(die)
    option = ("rank_bonus", "designated_target", "qualified_exit")[face - 1]
    if option == "designated_target":
        if nominee is None:
            return {"objective": option, "request": "nominate_after_deployment"}
        if nominee not in _unit_ids(defending_starting_crew):
            raise ValueError("The nominee must be in the defending starting crew")
    elif nominee is not None:
        raise ValueError("Only the designated-target objective accepts a nominee")
    return {"objective": option, "nominee": nominee}


def casualty_score(*, points, scorer, objective, departure, victim_rank="other", is_nominee=False,
                   finishing_action=False, attacker_failed_morale=False, counts_as_scenario_casualty=False):
    """Use once per opposing departure. A qualified objective exit counts only for morale."""
    _count(points)
    _objective(objective)
    if scorer not in ("attacker", "defender"):
        raise ValueError("Unknown scoring side")
    for flag in (is_nominee, finishing_action, attacker_failed_morale, counts_as_scenario_casualty):
        _flag(flag)
    if departure not in ("casualty", "flight", "qualified_exit", "other"):
        raise ValueError("Unknown opposing departure type")
    casualty = departure == "casualty" or (departure != "qualified_exit" and counts_as_scenario_casualty)
    gain = int(casualty)
    if scorer == "attacker":
        if attacker_failed_morale:
            gain = 0
        elif casualty and objective == "rank_bonus":
            gain += {"commander": 2, "deputy": 1}.get(victim_rank, 0)
        elif casualty and objective == "designated_target" and is_nominee:
            gain += 2 if finishing_action else 1
    return {"added": gain, "points": points + gain}


def qualified_exit(*, objective, is_attacker, previously_qualified, inflicted_severe_injury,
                   at_action_end, short_edge_distance_in, take_exit, attacker_failed_morale=False):
    """Track one individual through an injury and its current or a later action."""
    _objective(objective)
    for flag in (is_attacker, previously_qualified, inflicted_severe_injury, at_action_end,
                 take_exit, attacker_failed_morale):
        _flag(flag)
    _distance(short_edge_distance_in)
    qualified = (is_attacker and objective == "qualified_exit"
                 and (previously_qualified or inflicted_severe_injury))
    eligible = qualified and at_action_end and short_edge_distance_in <= 1
    left = eligible and take_exit
    return {"qualified": qualified, "eligible": eligible, "departed": left,
            "added": int(left and not attacker_failed_morale),
            "counts_as_casualty_for_side_morale": left}


def defender_reserves(*, reserve_deck, count_d3):
    """Invoke at the start of each final phase. Supply an already randomized reserve deck."""
    deck = _unit_ids(reserve_deck)
    count = _d3(count_d3)
    return {"entering": deck[:count], "reserve_deck": deck[count:], "placer": "defender"}


def defender_reentry(*, edge_distance_in, attacker_distances_in, otherwise_legal):
    """Check one proposed placement after normal board restrictions have been evaluated."""
    _flag(otherwise_legal)
    edge = _distance(edge_distance_in)
    if not isinstance(attacker_distances_in, list):
        raise ValueError("Supply the legal distances to attacking units")
    enemy = [_distance(gap) for gap in attacker_distances_in]
    return {"legal": otherwise_legal and edge <= 1 and all(gap > 12 for gap in enemy)}


def defender_morale_override(*, encounter, elect_withdrawal=False):
    """pp333,350. Resolve the encounter override for the defender, retaining the option to leave."""
    _flag(elect_withdrawal)
    if encounter not in ("raider", "moving_objective"):
        raise ValueError("Unknown defender morale override")
    return {"ordinary_test": "automatic_pass" if encounter == "raider" else "exempt",
            "voluntary_failure": elect_withdrawal, "dice_used": 0}


RULES = {
    "m.defender_withdraw_override": defender_morale_override,
    "m.tile_raider_setup": setup,
    "m.tile_raider_objective": objective,
    "m.tile_raider_casualty_points": casualty_score,
    "m.tile_raider_qualified_exit": qualified_exit,
    "m.tile_defender_reserves": defender_reserves,
    "m.tile_defender_reentry": defender_reentry,
}
