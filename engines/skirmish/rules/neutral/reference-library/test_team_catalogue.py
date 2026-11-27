"""Verify the distributed drafting interface against the independent gameplay rules."""
from copy import deepcopy
from importlib import import_module
from itertools import product
import json
from pathlib import Path
import unittest

from rules.neutral.executable.event_formats import base_skill
from rules.neutral.executable.founding_tables import RULES as founding_tables
from rules.neutral.executable.roster_extensions import founders

builder = import_module("sample-factions.team_builder")
DATA = json.loads((Path(__file__).parent / "sample-factions/team-catalogue.json").read_text())


class TeamCatalogueTest(unittest.TestCase):
    def test_independent_rule_checks(self):
        for faction, letter in (("faction_1", "a"), ("faction_2", "b")):
            drafts = [DATA["starter_teams"][faction], DATA["full_teams"][faction]]
            drafts.extend(builder.generate(DATA, faction, seed, preset)
                          for preset in ("sample", "full") for seed in range(500))
            selected_skills, purchased_items, distinct = set(), set(), set()
            visible_perks = set()
            expected_perks = {key for role in DATA["factions"][faction]["roles"].values() for key in role["rank_perks"]}
            for draft in drafts:
                # Ignore roster order, equipment order and permutations of equivalent units.
                distinct.add(tuple(sorted((m["role"], tuple(sorted(m["equipment"])), tuple(m["skills"]))
                                          for m in draft["members"])))
                scored = builder.check_team(DATA, draft)
                budget = DATA["draft_formats"][draft.get("format", "sample")]["credits"]
                roles, purchases = {}, []
                expected_cost = 0
                for index, member in enumerate(draft["members"]):
                    owner = f"unit_{index}"
                    roles[owner] = member["role"]
                    card = scored["cards"][index]
                    visible_perks.update(card["rank_perks"])
                    for modes in card["mode_perks"].values():
                        for properties in modes.values():
                            visible_perks.update(properties)
                    for group in [*card["equipment_perks"].values(), *card["hosted_perks"].values(), *card["skill_perks"].values()]:
                        visible_perks.update(group)
                    expected_cost += founding_tables[f"m.roster_standard_{letter}_profiles"](member["role"])["cost"]
                    for skill in member["skills"]:
                        actual = base_skill(rank=member["role"], choice=skill, affiliation=letter)
                        self.assertTrue(actual["accepted"])
                        self.assertEqual(actual["effects"], DATA["skills"][skill]["perks"])
                        selected_skills.add(skill)
                        expected_perks.update(actual["effects"])
                    for pos, item in enumerate(member["equipment"]):
                        purchases.append({"list": letter, "role_permits": item in DATA["factions"][faction]["roles"][member["role"]]["eligible_purchases"],
                                          "owner_id": owner, "category": DATA["equipment"][item]["category"], "item_id": item})
                        purchases[-1]["instance_id"] = f"{owner}.{pos}"
                        hosts = member.get("hosts", {})
                        host = hosts.get(str(pos))
                        if host is not None:
                            purchases[-1]["host_instance"] = f"{owner}.{host}"
                        quoted = founding_tables[f"m.roster_{letter}_founding_prices"](
                            purchases[-1]["category"], item, budget, owned_hosts=member["equipment"], owner_role=member["role"])
                        self.assertTrue(quoted["permitted_by_listing"], (member, item))
                        expected_cost += quoted["offer"]["credits"]
                        record = DATA["equipment"][item]
                        self.assertEqual(quoted["offer"].get("weapon_slots", 0),
                                         record.get("listed_weapon_slots", record["weapon_slots"]))
                        self.assertEqual(quoted["offer"]["rule"], record["source"])
                        expected_perks.update(record["perks"])
                        for mode in record.get("profiles", {}).values():
                            expected_perks.update(mode["properties"])
                        purchased_items.add(item)
                result = founders(affiliation=letter, mode="standalone", funds=budget,
                                  purchases=purchases, recruit_roles=roles, complete_roster=True)
                self.assertTrue(result["permitted"], draft)
                self.assertEqual(scored["credits"], expected_cost)
                self.assertEqual(sum(card["credits"] for card in scored["cards"]), scored["credits"])
            self.assertGreaterEqual(len(distinct), 990)
            self.assertEqual(visible_perks, expected_perks)
            self.assertTrue(visible_perks <= DATA["perks"].keys())
            self.assertEqual(purchased_items, DATA["factions"][faction]["prices"].keys())
            expected = {s for r in DATA["factions"][faction]["roles"].values() for s in r["eligible_skills"]}
            self.assertEqual(selected_skills, expected)

    def test_illegal_choices(self):
        def change(index, **fields):
            draft = deepcopy(DATA["starter_teams"]["faction_1"])
            draft["members"][index].update(fields)
            return draft
        cases = [
            ("starting skills", change(0, skills=[])),
            ("ineligible skills", change(1, skills=["skill.command.6"])),
            ("ineligible equipment", change(5, equipment=["long_reduced_supply_burst"])),
            ("ineligible equipment", change(5, equipment=["low_light_goggles"])),
            ("ineligible equipment", change(0, equipment=["long_easy_supply"])),
            ("duplicate", change(0, equipment=["light_area_armour"])),
            ("weapon-slot", change(1, equipment=["sidearm_variable_strength"] * 4)),
            ("above", change(4, equipment=["long_reduced_supply_burst","low_light_goggles"])),
            ("Too few line", change(2, role="trainee", equipment=[], skills=[])),
            ("one commander", change(0, role="line member", skills=[])),
            ("exactly", change(0, perks=["m.flight_command"])),
        ]
        for error, draft in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                builder.check_team(DATA, draft)

    def test_specialist_allocation(self):
        for faction in DATA["factions"]:
            team = deepcopy(DATA["starter_teams"][faction])
            units = team["members"]
            for unit in units:
                unit["equipment"] = []
            rifle = "long_displacement_accuracy"
            units[1]["equipment"] = [rifle]
            units[2]["equipment"] = [rifle]
            builder.check_team(DATA, team)
            for index in (2, 3):
                units[index]["equipment"].append(rifle)
                with self.assertRaisesRegex(ValueError, "shared specialist"):
                    builder.check_team(DATA, team)
                units[index]["equipment"].pop()
            units[5]["equipment"] = [rifle]
            with self.assertRaisesRegex(ValueError, "ineligible equipment"):
                builder.check_team(DATA, team)

    def test_contact_slots_and_trainee_price_limit(self):
        team = deepcopy(DATA["starter_teams"]["faction_1"])
        commander = team["members"][0]
        commander["skills"] = ["skill.physical.2"]
        commander["equipment"] = ["twohand_push", "sidearm_variable_strength"]
        self.assertEqual(builder.check_team(DATA, team)["cards"][0]["purchase_credits"], 40)
        commander["equipment"].append("sidearm_variable_strength")
        with self.assertRaisesRegex(ValueError, "weapon-slot"):
            builder.check_team(DATA, team)
        team = deepcopy(DATA["starter_teams"]["faction_2"])
        team["members"][2]["equipment"] = []
        team["members"][5]["equipment"] = ["direct_injury"]
        self.assertEqual(builder.check_team(DATA, team)["credits"], 460)
        team["members"][5]["equipment"] = ["extended_auto"]
        with self.assertRaisesRegex(ValueError, "ineligible equipment"):
            builder.check_team(DATA, team)

    def test_profile_and_perk_grants(self):
        rules = {r["id"]: r for r in json.loads(
            (Path(__file__).resolve().parents[1] / "mechanics.json").read_text())["mechanics"]}
        groups = json.loads((Path(__file__).resolve().parents[1] / "skill-sets.json").read_text())["groups"]
        accessed = set()
        for n, letter in enumerate("ab", 1):
            faction = DATA["factions"][f"faction_{n}"]
            access = rules[f"m.roster_standard_{letter}_skills"]["parameters"]
            self.assertEqual(access, faction["skill_access"])
            for matrix in access.values():
                accessed.update(g for g, permission in matrix.items() if permission != "unavailable")
            for rank in ("commander", "deputy"):
                expected = {s["id"] for g, permission in access[rank].items() if permission == "primary" for s in groups[g]}
                self.assertEqual(expected, set(faction["roles"][rank]["eligible_skills"]))
            offers = rules[f"m.roster_{letter}_founding_prices"]["parameters"]
            expected_prices = {o["item_id"]: o["credits"] for entries in offers.values() for o in entries}
            self.assertEqual(faction["prices"], expected_prices)
            for entries in offers.values():
                for offer in entries:
                    key = offer["item_id"]
                    item = DATA["equipment"][key]
                    if not offer["rule"].startswith("m.profile_catalogue_"):
                        continue
                    modes = rules[offer["rule"]]["parameters"]
                    included = offer.get("included_modes", ["standard"] if "standard" in modes else list(modes))
                    expected = {m: {k:v for k,v in modes[m].items() if not k.startswith("source_")} for m in included}
                    self.assertEqual(item["profiles"], expected)
                    common = set.intersection(*(set(p["properties"]) for p in expected.values()))
                    self.assertEqual(common, set(item["perks"]))
        self.assertEqual({s["id"] for g in accessed for s in groups[g]}, DATA["skills"].keys())
        for key, perk in DATA["perks"].items():
            self.assertEqual(perk, {k: rules[key][k] for k in
                                    ("label", "timing", "conditions", "choice", "check", "effect", "exceptions", "parameters")
                                    if rules[key].get(k)})
            self.assertIn(key, DATA["sources"])

    def test_officer_skill_combinations(self):
        for faction, entry in DATA["factions"].items():
            draft = deepcopy(DATA["starter_teams"][faction])
            for commander, deputy in product(entry["roles"]["commander"]["eligible_skills"],
                                             entry["roles"]["deputy"]["eligible_skills"]):
                draft["members"][0]["skills"] = [commander]
                draft["members"][1]["skills"] = [deputy]
                self.assertEqual(builder.check_team(DATA, draft)["credits"], 460)

    def test_full_roster_boundaries(self):
        def stripped(faction):
            team = deepcopy(DATA["full_teams"][faction])
            for member in team["members"]:
                member["equipment"] = []
                member.pop("hosts", None)
            return team

        for faction, wrong_item in (("faction_1", "patrol_sensor"), ("faction_2", "group_command_emblem")):
            team = stripped(faction)
            team["members"][0]["equipment"] = [wrong_item]
            with self.assertRaisesRegex(ValueError, "ineligible equipment"):
                builder.check_team(DATA, team)
        one = stripped("faction_1")
        commander = one["members"][0]
        for items, hosts in [
            (["displacement_injury_ammunition"], {}),
            (["contact_burst_pair", "displacement_injury_ammunition"], {"1": 0}),
            (["stronger_sidearm_ammunition", "sidearm_variable_strength"], {"0": 2}),
        ]:
            commander.update(equipment=items, hosts=hosts)
            with self.assertRaisesRegex(ValueError, "host"):
                builder.check_team(DATA, one)
        commander.update(equipment=["stronger_sidearm_ammunition", "sidearm_variable_strength"], hosts={"0": 1})
        card = builder.check_team(DATA, one)["cards"][0]
        self.assertIn("increased strength", card["mode_perks"]["stronger_sidearm_ammunition"])
        self.assertNotIn("increased strength", card["mode_perks"]["sidearm_variable_strength"])
        commander.update(equipment=["group_command_emblem"], hosts={})
        deputy = next(m for m in one["members"] if m["role"] == "deputy")
        deputy["equipment"] = ["group_command_emblem"]
        with self.assertRaisesRegex(ValueError, "Team exceeds"):
            builder.check_team(DATA, one)
        two = stripped("faction_2")
        officer = two["members"][0]
        officer.update(equipment=["long_easy_supply", "aim_optic", "cover_optic"], hosts={"1": 0, "2": 0})
        with self.assertRaisesRegex(ValueError, "conflicting optic"):
            builder.check_team(DATA, two)
        officer["equipment"].append("long_easy_supply")
        officer["hosts"]["2"] = 3
        builder.check_team(DATA, two)
        officer["equipment"][2] = "aim_optic"
        builder.check_team(DATA, two)
        officer["hosts"]["2"] = 0
        with self.assertRaisesRegex(ValueError, "conflicting optic"):
            builder.check_team(DATA, two)
        officer.update(equipment=["long_burst_options", "cover_optic"], hosts={"1": 0})
        with self.assertRaisesRegex(ValueError, "incompatible host"):
            builder.check_team(DATA, two)
        officer.update(equipment=["supply"] * 3 + ["auxiliary_three_inch_reach"] * 10, hosts={})
        builder.check_team(DATA, two)
        officer["equipment"].append("auxiliary_three_inch_reach")
        with self.assertRaisesRegex(ValueError, "auxiliary"):
            builder.check_team(DATA, two)

    def test_worked_substitution(self):
        draft = deepcopy(DATA["starter_teams"]["faction_1"])
        self.assertEqual(builder.check_team(DATA, draft)["credits"], 460)
        officer = draft["members"][0]
        officer["equipment"].remove("low_light_goggles")
        officer["equipment"].extend(["platform_descent_gear", "access_bonus_kit"])
        officer["skills"] = ["skill.command.6"]
        result = builder.check_team(DATA, draft)
        self.assertEqual((result["credits"], result["cards"][0]["credits"]), (450, 145))
        self.assertEqual(result["cards"][0]["skill_perks"]["skill.command.6"], ["m.skill_rally_nearby"])
        self.assertEqual(DATA["skills"]["skill.mobility.1"]["perks"],
                         ["m.skill_reduce_fall_distance","m.skill_keep_fall_posture"])
