"""Four-object open-board extraction encounter, printed p338.

Random draws use a supplied shuffled deck of distinct eligible members. Board
distance inputs are measured after accounting for the board's solid features.
Use the existing m.raid_result for victory, voluntary defender withdrawal and
the campaign currency transfer. Side-indexed outputs put the attacker first.
"""
from .ambush import _count, _distance, _unit_ids
from .impact import POSTURES
from .relic import cards as roster_gap_cards
from .rounds import d6
from .scenarios import _d3


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")
    return value


def crews(*, eligible_attackers, chosen_attackers, shuffled_defenders, count_d3):
    """One selected loadout per unit. The defender deals from the eligible deck."""
    eligible = set(_unit_ids(eligible_attackers))
    chosen = _unit_ids(chosen_attackers)
    deck = _unit_ids(shuffled_defenders)
    count = _d3(count_d3) + 4
    if not set(chosen) <= eligible:
        raise ValueError("Choose only eligible attacking roster members")
    if len(deck) < count:
        raise ValueError("Provide enough eligible defenders for the required draw")
    return {"attacking_crew": list(chosen), "defending_crew": deck[:count], "defender_reserves": deck[count:],
            "home_side": "defender", "board": "m.terrain_open_board", "deployment": "m.raid_initial_placement"}


def cards(*, roster_ratings):
    result = roster_gap_cards(roster_ratings=roster_ratings)
    return {**result, "attacker_chosen_max": 2}


def _objectives(ids):
    if len(_unit_ids(ids)) != 4:
        raise ValueError("Designate four distinct starting container IDs")
    return set(ids)


def deploy(*, objective_ids, defenders_to_containers, escape_edge, attackers_to_edge, other_placement_legal):
    """Supply per-unit distances for the crews selected in m.raid_initial_crews."""
    originals = _objectives(objective_ids)
    if not isinstance(escape_edge, str) or not escape_edge:
        raise ValueError("Select one board edge after defender deployment")
    _flag(other_placement_legal)
    defenders_ok = True
    for distances in defenders_to_containers.values():
        if set(distances) != originals:
            raise ValueError("Measure from each defender to the four original containers")
        nearest = min(_distance(value) for value in distances.values())
        defenders_ok = defenders_ok and nearest <= 3
    attacker_distances = [_distance(value) for value in attackers_to_edge.values()]
    attackers_ok = all(gap <= 6 for gap in attacker_distances)
    return {"legal": other_placement_legal and defenders_ok and attackers_ok, "defenders_ok": defenders_ok,
            "attackers_ok": attackers_ok, "escape_edge": escape_edge}


def claim(*, objective_ids, object_id, status, edge_distance_in, attacker_failed_morale):
    """Invoke for each candidate at the start of the final phase. No carrier is required."""
    originals = _objectives(objective_ids)
    _flag(attacker_failed_morale)
    if status not in ("closed", "opened", "supply", "exhausted_supply", "removed"):
        raise ValueError("Unknown container or converted supply state")
    claimed = (object_id in originals and not attacker_failed_morale and status in ("closed", "opened", "supply")
               and _distance(edge_distance_in) <= 1)
    return {"claimed": claimed, "remove_from_board": claimed}


def escape(*, side, posture, edge_distance_in, elects_escape, attacker_failed_morale):
    """Call on an on-board unit. Capturing a container is a separate automatic event."""
    if side not in ("attacker", "defender") or posture not in POSTURES:
        raise ValueError("Expected the side and posture of an on-board unit")
    _flag(attacker_failed_morale)
    _flag(elects_escape)
    gap = _distance(edge_distance_in)
    eligible = side == "attacker" and gap <= 1
    exited = eligible and elects_escape
    return {"eligible": eligible, "escaped": exited, "counts_as_morale_casualty": exited}


def reserve_deploy(*, count, reserve_deck, placement_die=None, positions=None):
    """Ordinary placement after a scenario fixes the timing and arrival count (p327).

    A position names the chosen edge and supplies flags for touching it and
    satisfying other board restrictions, plus distances to all enemy units.
    On a walled board, an enclosed position requires a traversable wall duct
    connecting the area to the rest of the board.
    Omit positions to receive the draw and placement authority alone.
    """
    _count(count)
    deck = _unit_ids(reserve_deck)
    entering = deck[:count]
    remaining = deck[count:]
    if not entering:
        if placement_die is not None or positions:
            raise ValueError("No reserve arrives to be placed")
        return {"entering": [], "reserve_deck": remaining, "placer": None, "placement_legal": None}
    if placement_die is None:
        return {"entering": entering, "reserve_deck": remaining, "request": "placement_d6"}
    placer = "opponent" if d6(placement_die) <= 2 else "owner"
    legal = None
    if positions is not None:
        if set(positions) != set(entering):
            raise ValueError("Propose one position for each arriving unit")
        legal = {}
        for unit, position in positions.items():
            if not isinstance(position["edge"], str) or not position["edge"]:
                raise ValueError("Choose a board edge")
            on_edge = _flag(position["on_edge"])
            permitted = _flag(position["otherwise_legal"])
            enclosed = _flag(position.get("enclosed_by_walls", False))
            connected = _flag(position.get("has_traversable_wall_duct", False))
            gaps = [_distance(distance) for distance in position["enemy_distances_in"]]
            legal[unit] = on_edge and permitted and (not enclosed or connected) and all(distance > 6 for distance in gaps)
    return {"entering": entering, "reserve_deck": remaining, "placer": placer, "placement_legal": legal}


def reserve_wave(*, round_number, reserve_deck, placement_die=None, positions=None):
    """Call at the start of the final phase. Retain remaining deck after resolving the wave."""
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Rounds start at one")
    return reserve_deploy(count=round_number, reserve_deck=reserve_deck, placement_die=placement_die,
                          positions=positions)


def experience(*, participated, attacking_commander, claimed):
    if not 0 <= _count(claimed) <= 4:
        raise ValueError("Use the number of original containers claimed")
    return {"experience": int(_flag(participated)) + int(_flag(attacking_commander) and claimed >= 2)}


def standing(*, first_meeting, claimed, remaining, introduced_containers_remaining=0):
    if not isinstance(first_meeting, list) or len(first_meeting) != 2:
        raise ValueError("Give each side's first-meeting flag")
    if _count(claimed) + _count(remaining) > 4:
        raise ValueError("The original objectives total at most four")
    a, b = [_flag(flag) for flag in first_meeting]
    delta = [a + claimed - 2 * (remaining == 4), b + remaining - 2 * (claimed == 4)]
    extra = _count(introduced_containers_remaining)
    if extra:
        return {"status": "unresolved", "source_question": "defender_standing_for_added_containers",
                "counting_originals": delta, "counting_all_remaining": [delta[0], delta[1] + extra]}
    return {"standing_delta": delta}


RULES = {
    "m.raid_initial_crews": crews, "m.raid_roster_cards": cards, "m.raid_initial_placement": deploy,
    "m.raid_claim": claim, "m.raid_escape": escape, "m.reserve_deploy": reserve_deploy,
    "m.raid_increasing_reserve": reserve_wave, "m.raid_experience": experience, "m.raid_standing": standing,
}
