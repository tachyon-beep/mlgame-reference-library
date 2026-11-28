"""Historical escape from custody and the creature hunt, pages 463–465."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .n147 import _pair, _rolloff
from .rounds import d6
from .scenarios import _d3


def roles(*, campaign_chooser=None, pairs=None, winner_attacks=None):
    if campaign_chooser in (0, 1):
        return {"attacker": campaign_chooser}
    winner = _rolloff(pairs)
    if winner is None:
        return {"request": "roll_off_pair"}
    if winner_attacks is None:
        return {"chooser": winner, "request": "choose_role"}
    return {"attacker": winner if _flag(winner_attacks) else 1-winner}


def setup(*, board, attacker_deck, defender_deck, count_face=None, sold_members=None):
    if board not in {"open", "walled"}:
        raise ValueError("Unknown board")
    attackers, defenders = _unit_ids(attacker_deck), _unit_ids(defender_deck)
    if sold_members is not None:
        crew = _unit_ids(sold_members)
    else:
        crew = attackers[:2 + _d3(count_face)]
    return {"captives": crew, "sentries": defenders[:5], "defender_reserve": defenders[5:],
            "attacker_chosen_cards_up_to": 3, "defender_random_cards": 2,
            "defender_cards_require_alarm": True, "defender_sets_board": True}


def deploy(*, nearest_central_site, enclosed_room_or_raised_platform, captive_pair_gaps,
           sentry_in_captive_area, sentry_pair_gaps):
    return {"legal": _flag(nearest_central_site) and _flag(enclosed_room_or_raised_platform)
            and all(_distance(gap) <= 2 for gap in captive_pair_gaps) and not _flag(sentry_in_captive_area)
            and all(_distance(gap) >= 8 for gap in sentry_pair_gaps)}


def locks(*, board, door_ids, chosen_cell_door=None):
    doors = _unit_ids(door_ids)
    if board not in {"open", "walled"} or (board == "walled" and chosen_cell_door not in doors):
        raise ValueError("Identify the already unlocked cell door on a walled board")
    return {"locked": [d for d in doors if board != "walled" or d != chosen_cell_door],
            "only_starting_weapon": "m.profile_catalogue_rear_contact_penetration"}


def escape(*, end_phase, edge_gap, engaged):
    return {"may_escape": _flag(end_phase) and _distance(edge_gap) <= 1 and not _flag(engaged)}


def scavenge(*, captive_removed_defender_in_contact, face=None):
    if not _flag(captive_removed_defender_in_contact):
        return {"eligible": False}
    return {"eligible": True, "reward": "single_use_door_code" if d6(face) <= 3 else "take_one_weapon_until_battle_end"}


def reserves(*, alarm_raised_this_or_previous_round, start_end_phase, reserve_deck, count_face=None):
    pool = _unit_ids(reserve_deck)
    count = min(len(pool), _d3(count_face)) if pool and _flag(alarm_raised_this_or_previous_round) and _flag(start_end_phase) else 0
    return {"arrive": pool[:count], "remaining": pool[count:]}


def result(*, on_board, escaped):
    ongoing = all(_count(n)>0 for n in _pair(on_board))
    return {"ends": not ongoing, "winner": None if ongoing else "attacker" if _count(escaped)>=2 else "defender"}


def rewards(*, participants, captive_crew, escaped, defender_removals, all_escape_face=None,
            defender_face=None, agreed_defender_experience_each=None):
    members, crew, exits = _unit_ids(participants), _unit_ids(captive_crew), _unit_ids(escaped)
    if not set(exits) <= set(crew) <= set(members) or set(defender_removals) - (set(members)-set(crew)):
        raise ValueError("Identify members of the original crews")
    all_out = bool(crew) and len(exits)==len(crew)
    awards = {k: 1 + 2*int(k in exits) for k in members}
    kills = {k: _count(n) for k,n in defender_removals.items() if n}
    out = {"experience": awards, "standing": [1+2*len(exits)+(_d3(all_escape_face) if all_out else 0),
            1+(_d3(defender_face)+1 if len(exits)<=1 else 0)]}
    if agreed_defender_experience_each is None and kills:
        return {**out, "unpriced_defender_removals": kills}
    for k,n in kills.items():
        awards[k] += n * _count(agreed_defender_experience_each)
    return out


def hunt_setup(*, board, shuffled_crews, count_faces, crew_values):
    if board not in {"open", "walled"}:
        raise ValueError("Unknown board")
    a,b = (_count(v) for v in _pair(crew_values))
    return {"crews": [_unit_ids(deck)[:7+_d3(f)] for deck,f in zip(_pair(shuffled_crews),_pair(count_faces))],
            "chosen_general_cards": [2+max(0,(b-a)//100),2+max(0,(a-b)//100)],
            "layout": "m.legacy_setup_layout", "deployment": "m.legacy_setup_deploy"}


def hunt_experience(*, destroyed_marker, killing_blow_face=None, moderated_removal_faces=(),
                    agreed_participation=None):
    bonus = int(_flag(destroyed_marker)) + (d6(killing_blow_face) if killing_blow_face is not None else 0)
    bonus += sum(_d3(f) for f in moderated_removal_faces)
    if agreed_participation is None:
        return {"known_bonus": bonus, "unresolved": "participation_award_amount"}
    return {"experience": _count(agreed_participation) + bonus}


RULES = {"m.legacy_captive_" + fn.__name__: fn for fn in
         (roles,setup,deploy,locks,escape,scavenge,reserves,result,rewards)}
RULES.update({"m.legacy_hunt_setup": hunt_setup, "m.legacy_hunt_experience": hunt_experience})
