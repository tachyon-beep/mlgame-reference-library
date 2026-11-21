"""Optional manager roles and five historical area-campaign variants."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _d3


def governance(*, manager_present):
    managed = _flag(manager_present)
    return {"cycle_records": "manager" if managed else "participants",
            "bookkeeping": "participants", "cycle_event_decider": "manager" if managed else "participants_collectively"}


def shared_site(*, event, area_gain=0, income_faces=None, site=None, rarity=None):
    if event == "area_gain":
        if len(income_faces or []) != _count(area_gain):
            raise ValueError("One die per point of foregone area")
        return {"gain_area": 0, "income": 50 * sum(map(d6, income_faces or []))}
    if event == "market":
        return {"rarity": _count(rarity) - 2}
    if event != "new_cycle" or not site:
        raise ValueError("Supply the newly drawn site")
    return {"shared_site_for_cycle": site, "replaces_previous": True}


def single_cycle(*, removed):
    return {"cycles": 1, "gain_area": False, "gain_sites": False, "recruit": False,
            "contract_hires": False, "buy_gear": True, "permanent_deaths": _unit_ids(removed)}


def initialize_map(*, owners, links, sites):
    holdings = set(owners)
    neighbors = {k: set() for k in holdings}
    for a, b in links:
        if a == b or a not in holdings or b not in holdings:
            raise ValueError("Each link connects two different mapped regions")
        neighbors[a].add(b)
        neighbors[b].add(a)
    if set(sites) != holdings or any(len(v) != 3 for v in sites.values()):
        return {"eligible": False}
    for owner in set(owners.values()):
        group = {k for k, v in owners.items() if v == owner}
        if len(group) != 3 or any(not (neighbors[k] & group) for k in group):
            return {"eligible": False}
    return {"eligible": bool(owners), "founding_budget": 3000, "area_per_roster": 30, "area_per_region": 10}


def select_region(*, owners, links, destination, participants, chooser=None, ratings=None):
    sides = _unit_ids(participants)
    if len(sides) != 2:
        raise ValueError("Supply two participants")
    if chooser is None:
        a,b = sides
        if ratings[a] == ratings[b]:
            return {"unresolved": "equal_ratings_on_fixed_encounter"}
        chooser = min(sides, key=lambda k: _count(ratings[k]))
    if chooser not in sides or destination not in owners:
        raise ValueError("Unknown participant or region")
    legal = owners[destination] == next(s for s in sides if s != chooser) and any(
        (b == destination and owners[a] == chooser) or (a == destination and owners[b] == chooser) for a,b in links)
    return {"chooser": chooser, "legal_target": legal}


def take_region(*, victorious, region_area, face=None):
    old = _count(region_area)
    if old == 0:
        raise ValueError("Specify an occupied region with area")
    loss = min(old, 1 + _d3(face)) if _flag(victorious) else 0
    conquered = old == loss
    return {"former_owner_area_loss": loss, "region_area_after": 10 if conquered else old-loss,
            "change_owner_with_all_sites": conquered, "attacker_area_gain": 10 if conquered else 0}


def scattered(*, event, sites, site_faces=None, chosen=None, no_site_face=None):
    owned = _unit_ids(sites)
    if event == "income":
        if not owned:
            return {"income_after_game": 10 * d6(no_site_face)}
        if set(site_faces) != set(owned):
            raise ValueError("Each owned site earns an extra die of income")
        return {"extra_site_income": 20 * sum(map(d6, site_faces.values()))}
    if event == "gain_area":
        if not owned:
            return {"transfer_opposing_site": None}
        if chosen is None and len(owned) > 1:
            return {"unresolved": "opponent_has_multiple_sites", "candidates": owned}
        if chosen is not None and chosen not in owned:
            raise ValueError("Select a site held by the opponent")
        return {"transfer_opposing_site": chosen or owned[0]}
    if event != "cycle_start":
        raise ValueError("Unknown scattered-site event")
    if len(owned) > 1 and chosen not in owned:
        return {"choose_one_to_keep": owned}
    return {"retain": [chosen] if len(owned) > 1 else owned}


def factions(*, roster_sides):
    values = list(roster_sides.values())
    if set(values) - {"restricted", "sponsored"}:
        raise ValueError("Unknown starting side")
    if values.count("restricted") != (len(values)+1)//2:
        return {"eligible": False}
    return {"eligible": True, "restricted_start_area": 10, "restricted_random_sites": 1,
            "sponsored_extra_founding_budget": 250}


def restricted_area(*, area, change, opponent_sponsored, lost_site=False):
    if type(change) is not int:
        raise ValueError("Provide the signed area change")
    permitted_change = min(0, change) if _flag(opponent_sponsored) else change
    new = min(10, max(0, _count(area) + permitted_change))
    switch = _flag(lost_site) or new == 0
    return {"area": new, "lose_site": new == 0, "acquire_extra_sites": False, "become_sponsored": switch}


def purge_end(*, manager_ended, sides):
    return {"ended": _flag(manager_ended), "sponsored_side_wins": "restricted" not in sides if manager_ended else None}


RULES = {"m.legacy_variant_" + fn.__name__: fn for fn in
         (governance, shared_site, single_cycle, initialize_map, select_region, take_region,
          scattered, factions, restricted_area, purge_end)}
