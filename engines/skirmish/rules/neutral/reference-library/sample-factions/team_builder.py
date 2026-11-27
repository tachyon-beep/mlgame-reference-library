"""Generate or validate a Sample Factions draft in the six- or ten-unit format. Uses only Python's standard library."""
import argparse
from collections import Counter
from itertools import combinations_with_replacement
import json
from pathlib import Path
import random
import sys


def line_specialist(role, item):
    return role == "line member" and item["category"] == "specialist ranged"


def host_choices(gear, purchases, assigned, accessory):
    """Return eligible host positions for this one accessory in this equipment set."""
    occupied = {pos for index, pos in assigned.items() if gear[purchases[int(index)]].get("exclusive_attachment")}
    already_assigned = {pos for index, pos in assigned.items() if purchases[int(index)] == accessory}
    item = gear[accessory]
    return [i for i, key in enumerate(purchases) if key in item["eligible_hosts"] and i not in already_assigned
            and not (item.get("exclusive_attachment") and i in occupied)]


def check_team(catalogue, team):
    """Accept choices only. Derive all costs, statistics and granted perks from the catalogue."""
    if not isinstance(team, dict) or set(team) not in ({"faction", "members"}, {"faction", "members", "format"}):
        raise ValueError("A draft requires faction and members, with optional format")
    faction_id = team["faction"]
    if not isinstance(faction_id, str) or faction_id not in catalogue["factions"]:
        raise ValueError("Unknown faction")
    faction = catalogue["factions"][faction_id]
    limits = catalogue["format"]
    preset = team.get("format", "sample")
    if not isinstance(preset, str) or preset not in catalogue["draft_formats"]:
        raise ValueError("Unknown draft format")
    limits = {**limits, **catalogue["draft_formats"][preset]}
    members = team["members"]
    if not isinstance(members, list) or len(members) != limits["units"]:
        raise ValueError(f'Expected {limits["units"]} members')
    total = 0
    line_specialists = 0
    counts = Counter()
    ranks = Counter()
    cards = []
    for index, member in enumerate(members, 1):
        if not isinstance(member, dict) or set(member) not in ({"role", "equipment", "skills"}, {"role", "equipment", "skills", "hosts"}):
            raise ValueError(f"Member {index} requires exactly role, equipment and skills, with optional hosts")
        role = member["role"]
        if not isinstance(role, str) or role not in faction["roles"]:
            raise ValueError(f"Member {index} has an unknown rank")
        profile = faction["roles"][role]
        for field, allowed in (("equipment", "eligible_purchases"), ("skills", "eligible_skills")):
            choices = member[field]
            if not isinstance(choices, list) or any(not isinstance(k, str) or k not in profile[allowed] for k in choices):
                raise ValueError(f"Member {index} has ineligible {field}")
        skills = member["skills"]
        if len(skills) != profile["starting_skill_count"]:
            raise ValueError(f"Member {index} has the wrong number of starting skills")
        purchases = member["equipment"]
        carried = profile["included_equipment"] + purchases
        gear = catalogue["equipment"]
        assigned = member.get("hosts", {})
        required = {str(i) for i, key in enumerate(purchases) if "eligible_hosts" in gear[key]}
        if not isinstance(assigned, dict) or set(assigned) != required:
            raise ValueError(f"Member {index} must assign each accessory or ammunition purchase to a host")
        used_hosts = {}
        for i, pos in assigned.items():
            if type(pos) is not int or pos not in host_choices(gear, purchases, used_hosts, purchases[int(i)]):
                raise ValueError(f"Member {index} has an incompatible host or conflicting optic")
            used_hosts[i] = pos
        if sum(gear[k]["weapon_slots"] for k in carried) > limits["weapon_slots_per_unit"]:
            raise ValueError(f"Member {index} exceeds the weapon-slot limit")
        line_specialists += sum(line_specialist(role, gear[k]) for k in carried)
        if line_specialists and line_specialists > limits["line_member_specialist_weapon_limit"]:
            raise ValueError("Line members exceed the shared specialist weapon allowance")
        for item, copies in Counter(carried).items():
            counts[item] += copies
            if "maximum_per_team" in gear[item] and counts[item] > gear[item]["maximum_per_team"]:
                raise ValueError(f"Team exceeds the limit for {item}")
            if "auxiliary_limit" in gear[item]:
                if copies > gear[item]["auxiliary_limit"]:
                    raise ValueError(f"Member {index} exceeds the auxiliary carrying limit")
            elif "eligible_hosts" in gear[item] and limits.get("hosted_copies_per_host"):
                continue
            elif not gear[item]["weapon_slots"] and copies > limits["maximum_copies_per_nonweapon_per_unit"]:
                raise ValueError(f"Member {index} has duplicate personal equipment or protection")
        purchase_cost = sum(faction["prices"][key] for key in purchases)
        cost = profile["credits"] + purchase_cost + sum(catalogue["skills"][k]["credits"] for k in skills)
        ranks[role] += 1
        total += cost
        cards.append({"member": index, "role": role, "credits": cost, "recruitment_credits": profile["credits"],
                      "purchase_credits": purchase_cost, "ratings": profile["ratings"],
                      "included_equipment": profile["included_equipment"], "purchased_equipment": purchases,
                      "skills": skills, "rank_perks": profile["rank_perks"],
                      "hosts": dict(assigned),
                      "equipment_perks": {k: gear[k]["perks"] for k in carried if "eligible_hosts" not in gear[k]},
                      "hosted_perks": {i: gear[purchases[int(i)]]["perks"] for i in assigned},
                      "mode_perks": {k: {m: p["properties"] for m, p in gear[k]["profiles"].items()}
                                     for k in carried if "profiles" in gear[k]},
                      "skill_perks": {k: catalogue["skills"][k]["perks"] for k in skills}})
    if ranks["commander"] != limits["commanders"]:
        raise ValueError("The team requires one commander")
    if ranks["line member"] < (len(members) - ranks["line member"]) * limits["minimum_line_per_other_member"]:
        raise ValueError("Too few line members for this composition")
    if total > limits["credits"]:
        raise ValueError(f'Team costs {total} credits, above the {limits["credits"]}-credit limit')
    return {"faction": faction_id, "format": preset, "credits": total, "unspent_credits": limits["credits"] - total, "cards": cards}


def generate(catalogue, faction_id, seed, preset="sample"):
    """Sample legal rank compositions, then fill affordable equipment slots."""
    rng = random.Random(seed)
    faction = catalogue["factions"][faction_id]
    roles = faction["roles"]
    limits = {**catalogue["format"], **catalogue["draft_formats"][preset]}
    compositions = []
    for other in combinations_with_replacement([r for r in roles if r != "commander"], limits["units"]-1):
        ranks = ("commander", *other)
        line = ranks.count("line member")
        if line >= (len(ranks)-line) * limits["minimum_line_per_other_member"]:
            if sum(roles[r]["credits"] for r in ranks) <= limits["credits"]:
                compositions.append(ranks)
    ranks = rng.choice(compositions)
    members = []
    for rank in ranks:
        profile = roles[rank]
        members.append({"role": rank, "equipment": [],
                        "skills": rng.sample(profile["eligible_skills"], profile["starting_skill_count"])})
    team = {"faction": faction_id, "members": members}
    if preset != "sample":
        team["format"] = preset
    counts = Counter()
    balance = limits["credits"] - sum(roles[r]["credits"] for r in ranks)
    order = list(range(len(members)))
    # Offer one affordable weapon to each member first, then draw optional purchases.
    line_specialists = 0
    weapons_only = True
    while balance > 0:
        bought = False
        rng.shuffle(order)
        for i in order:
            member = members[i]
            profile = roles[member["role"]]
            held = profile["included_equipment"] + member["equipment"]
            gear = catalogue["equipment"]
            used = sum(gear[k]["weapon_slots"] for k in held)
            choices = [k for k in profile["eligible_purchases"] if faction["prices"][k] <= balance
                       and (not line_specialist(member["role"], gear[k])
                            or line_specialists < limits["line_member_specialist_weapon_limit"])
                       and used + gear[k]["weapon_slots"] <= limits["weapon_slots_per_unit"]
                       and counts[k] < gear[k].get("maximum_per_team", float("inf"))
                       and ("eligible_hosts" not in gear[k] or host_choices(gear, member["equipment"], member.get("hosts", {}), k))
                       and (gear[k]["weapon_slots"] or ("auxiliary_limit" in gear[k] and held.count(k) < gear[k]["auxiliary_limit"])
                            or (not weapons_only and (k not in held or
                                ("eligible_hosts" in gear[k] and limits.get("hosted_copies_per_host")))))]
            if choices and (weapons_only or rng.random() < 0.75):
                item = rng.choice(choices)
                bought = True
                if "eligible_hosts" in gear[item]:
                    hosts = member.setdefault("hosts", {})
                    hosts[str(len(member["equipment"]))] = rng.choice(host_choices(gear, member["equipment"], hosts, item))
                member["equipment"].append(item)
                counts[item] += 1
                line_specialists += line_specialist(member["role"], gear[item])
                balance -= faction["prices"][item]
        if not weapons_only and (not bought or rng.random() < 0.25):
            break
        weapons_only = False
    check_team(catalogue, team)
    return team


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--generate", choices=("faction_1", "faction_2"))
    actions.add_argument("--starter", choices=("faction_1", "faction_2"))
    actions.add_argument("--check", metavar="DRAFT.json", type=Path)
    parser.add_argument("--format", choices=("sample", "full"), default="sample", help="Draft preset for --generate or --starter")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    catalogue = json.loads(Path(__file__).with_name("team-catalogue.json").read_text())
    if args.check:
        result = check_team(catalogue, json.loads(args.check.read_text()))
    elif args.starter:
        result = catalogue["full_teams" if args.format == "full" else "starter_teams"][args.starter]
    else:
        result = generate(catalogue, args.generate, args.seed, args.format)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
