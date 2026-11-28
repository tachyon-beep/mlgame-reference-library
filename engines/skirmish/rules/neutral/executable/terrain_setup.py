"""Default two-participant tabletop setup (pp325–327). All distances are in inches.

Call each phase with its own defender or observed roll-off. Sides 0 and 1 identify
participants throughout. The scenario supplies the board format, tile limit,
crew selection and any special instructions. The tabletop supplies geometry.
A 'next' mechanic starts a separate phase and determines its own first player.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .doors import site_controls, state as door_state
from .n008x import designate_impassable, site_connector
from .n147 import _rolloff
from .rounds import d6


def _side(value):
    if type(value) is not int or value not in (0, 1):
        raise ValueError("Supply side 0 or 1")
    return value


def _first(defender, roll_pairs):
    if defender is None:
        return _rolloff(roll_pairs)
    if roll_pairs:
        raise ValueError("Only roll for first placement when neither side defends")
    return _side(defender)


def _pair(values):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError("Supply two entries in side order")
    return values


def _feature(height, across, placement_class=None, difficult=False, hazardous=False, impassable=False):
    h, w = _distance(height), _distance(across)
    printed = "obstacle" if max(h, w) <= 2 else "structure" if min(h, w) > 2 else None
    if placement_class is not None and (placement_class not in ("structure", "obstacle")
                                        or printed not in (None, placement_class)):
        raise ValueError("Only assign a placement class consistent with the printed dimensions")
    return {"printed_class": printed, "placement_class": printed or placement_class,
            "difficult": _flag(difficult), "hazardous": _flag(hazardous),
            **designate_impassable(board="open", feature="other", designated_impassable=impassable)}


def open_board(*, stage="prepare", features=None, board_inches=None, defender=None, roll_pairs=None,
               placed=None, stopped_by=None, final_piece=None, outside_board=None, special_setup=False):
    """Prepare the agreed inventory, then run a structures pass and an obstacles pass.

    'features' maps piece IDs to height, across and optional agreed terrain flags.
    'placed' lists IDs at chosen board locations in ordinary placement order.
    Either side can stop at any point. With a stopper, final_piece is the other
    side's optional last placement, or null to decline. Supply outside_board for
    proposed pieces observed beyond the playing area.
    """
    if _flag(special_setup):
        return {"use_default": False}
    inventory = {} if features is None else {key: _feature(**value) for key, value in features.items()}
    if stage == "prepare":
        size = [48, 48] if board_inches is None else [_distance(n) for n in _pair(board_inches)]
        if min(size) == 0:
            raise ValueError("The board dimensions must be positive")
        return {"suggested_inches": [48, 48], "board_inches": size, "features": inventory,
                "next_pass": "structures"}
    if stage not in ("structures", "obstacles"):
        raise ValueError("Choose prepare, structures or obstacles")
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    ordinary = _unit_ids([] if placed is None else placed)
    if final_piece is not None and stopped_by is None:
        raise ValueError("A final piece follows a participant's decision to stop")
    ids = _unit_ids(ordinary + ([] if final_piece is None else [final_piece]))
    kind = "structure" if stage == "structures" else "obstacle"
    outside = set(_unit_ids([] if outside_board is None else outside_board))
    if not outside <= set(ids):
        raise ValueError("Outside-board observations must identify proposed pieces")
    for key in ids:
        if key in outside:
            return {"legal": False, "piece": key, "reason": "outside_board"}
        if key not in inventory:
            raise ValueError("Every proposed piece needs an inventory entry")
        info = inventory[key]
        if info["placement_class"] is None:
            return {"request": "agree_mixed_dimension_class", "piece": key}
        if info["placement_class"] != kind:
            return {"legal": False, "piece": key, "reason": "wrong_pass"}
    order = [(first + i) % 2 for i in range(len(ordinary))]
    if stopped_by is None:
        return {"placed_by": order, "next_placer": (first + len(order)) % 2, "either_may_stop": True}
    other = 1 - _side(stopped_by)
    return {"placed_by": order + ([] if final_piece is None else [other]), "final_option_side": other,
            "next": "obstacles" if kind == "structure" else "m.default_containers"}


def tile_place(*, maximum, tiles=None, defender=None, roll_pairs=None, special_setup=False):
    """Each proposed tile supplies its two side lengths, walls and contact measurements.

    Contacts are individual continuous overlaps of ONE edge with ONE previously
    laid tile. Do not add lengths from multiple edges or different neighbors.
    """
    if _flag(special_setup):
        return {"use_default": False}
    if _count(maximum) == 0:
        raise ValueError("Supply the scenario's positive tile limit")
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    order = []
    for i, tile in enumerate(tiles or []):
        if i >= maximum:
            return {"legal": False, "index": i, "reason": "scenario_maximum"}
        sizes = [_distance(n) for n in _pair(tile["sides_inches"])]
        if sizes != [12, 12] or not _flag(tile["walls"]):
            return {"legal": False, "index": i, "reason": "requires_walled_12_inch_square"}
        contacts = [_distance(n) for n in tile.get("contacts", [])]
        if any(n > 12 for n in contacts) or (i == 0 and contacts):
            raise ValueError("Contacts must be observed against previously placed tiles")
        if i and max(contacts, default=0) < 6:
            return {"legal": False, "index": i, "reason": "insufficient_single_edge_contact"}
        order.append((first + i) % 2)
    if len(order) == maximum:
        return {"placed_by": order, "next": "m.tile_place_doors"}
    return {"placed_by": order, "next_placer": (first + len(order)) % 2}


def tile_doors(*, doors=None, defender=None, roll_pairs=None, stopped_by=None, final_door=None,
               special_setup=False):
    """Door proposals carry the actual placing side and optional control placements.

    The text identifies the opening participant without specifying a per-turn
    door quota. Preserve the ordinary placements by each side as supplied.
    A stop closes the pass; final_door=null means the other side declines.
    """
    if _flag(special_setup):
        return {"use_default": False}
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    proposals = list(doors or [])
    if proposals and _side(proposals[0]["side"]) != first:
        return {"legal": False, "reason": "wrong_first_placer"}
    if stopped_by is not None:
        other = 1 - _side(stopped_by)
        if len(proposals) < 3:
            return {"legal": False, "reason": "three_doors_before_stopping"}
        if final_door is not None:
            if _side(final_door["side"]) != other:
                return {"legal": False, "reason": "other_side_has_final_option"}
            proposals.append(final_door)
    elif final_door is not None:
        raise ValueError("A final door follows a participant's decision to stop")
    states = []
    for i, door in enumerate(proposals):
        controls = site_controls(placements=door.get("controls", []))
        if not controls["valid"]:
            return {"legal": False, "index": i, "reason": "invalid_control_positions"}
        states.append({"side": _side(door["side"]), **door_state(door.get("opened", False), controls["locked"])})
    if stopped_by is not None:
        return {"doors": states, "final_option_side": other, "next": "m.tile_place_obstacles"}
    return {"first": first, "doors": states, "either_may_stop": len(states) >= 3}


def tile_obstacles(*, defender=None, roll_pairs=None, reading=None, dice=None, on_board=None,
                   passages=None, special_setup=False):
    """Use an explicit table ruling on D6 ownership. Dice and passages are in side order.

    on_board gives one measured legality flag per successive obstacle. Once all
    obstacles are placed, each participant may decline (null) or supply the
    measurements used by m.site_connector. No passage order is prescribed.
    """
    if _flag(special_setup):
        return {"use_default": False}
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    if reading is None:
        return {"request": "agree_d6_ownership", "options": ["shared", "per_side"]}
    if reading not in ("shared", "per_side"):
        raise ValueError("Use an agreed shared or per-side roll")
    if dice is None:
        return {"request": "d6", "count": 1 if reading == "shared" else 2, "reading": reading}
    if reading == "shared":
        if len(dice) != 1:
            raise ValueError("The shared reading uses one D6")
        order = [(first + i) % 2 for i in range(d6(dice[0]))]
    else:
        limits = [min(3, d6(face)) for face in _pair(dice)]
        order = [side for i in range(max(limits)) for side in (first, 1-first) if i < limits[side]]
    placements = [] if on_board is None else [_flag(flag) for flag in on_board]
    if len(placements) > len(order) or not all(placements):
        return {"legal": False, "reason": "obstacle_count_or_position"}
    if len(placements) < len(order):
        if passages is not None:
            return {"legal": False, "reason": "place_obstacles_before_passages"}
        return {"reading": reading, "order": order, "next_placer": order[len(placements)]}
    if passages is None:
        return {"reading": reading, "order": order, "request": "optional_passage_per_side"}
    legal = [p is None or site_connector(**p)["place_entrances"] for p in _pair(passages)]
    if not all(legal):
        return {"legal": False, "passage_legal_by_side": legal}
    return {"reading": reading, "order": order, "passages_placed": [p is not None for p in passages],
            "next": "m.default_containers"}


def _placements(crews, positions):
    """Enforce full crews when testing placement. Unit identifiers are unique across the board."""
    a, b = (_unit_ids(crew) for crew in _pair(crews))
    if set(a) & set(b) or not isinstance(positions, dict) or set(a + b) != set(positions):
        raise ValueError("Propose a position for every distinct member of both starting crews")
    return [a, b]


def _accessible(position):
    return not _flag(position["enclosed_by_walls"]) or _flag(position.get("has_traversable_wall_duct", False))


def tile_deploy(*, defender=None, roll_pairs=None, zones=None, opposite_edge=None,
                whole_tiles_between=None, crews=None, positions=None, reserve_position=None,
                special_zones=False):
    """Zones are supplied in deployment order as {kind: tile|edge, id: board_label}.

    The board identifies the edge opposite the first zone (also when the
    first zone is a tile), or counts complete intervening tiles. Tile positions
    supply tile_id; strip positions give gap_to_selected_edge. All give the
    enclosure observations. For a reserve check only the enclosure here; use
    m.reserve_deploy or the scenario for arrival, controller and edge restrictions.
    """
    if reserve_position is not None:
        return {"enclosure_allows_entry": _accessible(reserve_position), "arrival_rule": "m.reserve_deploy"}
    if _flag(special_zones):
        result = {"use_default_zones": False, "enclosure_check_still_applies": True}
        if positions is not None:
            side_crews = _placements(crews, positions)
            result["enclosure_allows_by_unit"] = {
                unit: _accessible(positions[unit]) for crew in side_crews for unit in crew
            }
        return result
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    order = [first, 1-first]
    if zones is None:
        return {"deployment_order": order, "first": ["one_tile", "edge_strip_3"],
                "second": ["tile_one_full_tile_away", "opposite_edge_strip_2"]}
    first_zone, second_zone = _pair(zones)
    for zone in zones:
        if zone["kind"] not in ("tile", "edge") or not isinstance(zone["id"], str) or not zone["id"]:
            raise ValueError("Identify the selected tile or edge for each zone")
    same_zone = (first_zone["kind"], first_zone["id"]) == (second_zone["kind"], second_zone["id"])
    if second_zone["kind"] == "edge":
        if opposite_edge is None:
            return {"request": "identify_edge_opposite_first_zone"}
        valid = second_zone["id"] == opposite_edge and not same_zone
    else:
        if whole_tiles_between is None:
            return {"request": "count_complete_intervening_tiles"}
        valid = _count(whole_tiles_between) >= 1 and not same_zone
    if not valid:
        return {"zones_legal": False}
    if positions is None:
        return {"deployment_order": order, "zones_legal": True}
    legal = {}
    side_crews = _placements(crews, positions)
    for i, (side, zone) in enumerate(zip(order, zones)):
        for unit in side_crews[side]:
            pos = positions[unit]
            inside = (pos["tile_id"] == zone["id"] if zone["kind"] == "tile"
                      else _distance(pos["gap_to_selected_edge"]) <= (3, 2)[i])
            legal[unit] = inside and _accessible(pos)
    return {"deployment_order": order, "zones_legal": True, "legal_by_unit": legal, "legal": all(legal.values())}


def deploy_halves(*, defender=None, roll_pairs=None, first_half=None, equal_halves=True,
                  crews=None, positions=None, special_zones=False):
    """Label the halves 0/1. Each crew position supplies a half and its gap to the dividing line."""
    if _flag(special_zones):
        return {"use_default_zones": False}
    if not _flag(equal_halves):
        return {"legal": False, "reason": "divide_into_equal_halves"}
    first = _first(defender, roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    if first_half is None:
        return {"request": "choose_half", "chooser": first}
    halves = [None, None]
    halves[first] = _side(first_half)
    halves[1-first] = 1-first_half
    result = {"deployment_order": [first, 1-first], "halves_by_side": halves, "minimum_line_gap": 12}
    if positions is not None:
        legal = {}
        for side, crew in enumerate(_placements(crews, positions)):
            for unit in crew:
                p = positions[unit]
                legal[unit] = _side(p["half"]) == halves[side] and _distance(p["line_gap"]) >= 12
        result.update(legal_by_unit=legal, legal=all(legal.values()))
    return result


RULES = {"m.terrain_open_board": open_board, "m.tile_place": tile_place, "m.tile_place_doors": tile_doors,
         "m.tile_place_obstacles": tile_obstacles, "m.tile_deploy": tile_deploy, "m.deploy_halves": deploy_halves}
