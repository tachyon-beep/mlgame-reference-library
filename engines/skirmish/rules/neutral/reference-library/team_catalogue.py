"""Compile the sample founding pool and its print tables from reviewed game records."""
from contextlib import closing
import json

from build import HERE
from companion_links import REMOTE_PDF


# Keys are stable corpus item IDs. Prices, eligibility and profiles come from the founding lists.
ITEM_NAMES = {
    "long_reduced_supply_burst": "Reference Automatic Firearm 1",
    "long_burst_options": "Reference Automatic Firearm 2",
    "sidearm_variable_strength": "Reference Sidearm 1",
    "long_easy_supply": "Reference Rifle 1",
    "sidearm_reduced_supply_burst": "Reference Sidearm 2",
    "burst": "Reference Sidearm 3",
    "long_displacement_accuracy": "Reference Specialist Rifle 1",
    "positive_armour_contact": "Reference Contact Item 1",
    "twohand_strong": "Reference Contact Item 2",
    "twohand_push": "Reference Contact Item 3",
    "direct_injury": "Reference Contact Item 4",
    "extended_auto": "Reference Contact Item 5",
    "bind_rear": "Reference Restraint 1",
    "compact_multi_hit": "Reference Rifle 2",
    "contact_burst_pair": "Reference Combination Item 1",
    "contact_area_pair": "Reference Combination Item 2",
    "strength_suppress_reaction": "Reference Contact Item 6",
    "rear_contact_penetration": "Reference Contact Item 7",
    "boosted_reaction_penalty": "Reference Contact Item 8",
    "twohand_penetrating_reach": "Reference Contact Item 9",
    "auxiliary_three_inch_reach": "Reference Contact Item 10",
    "strength_scaled_direct_injury": "Reference Rifle 3",
    "mixed_spread_supply": "Reference Rifle 4",
    "supply": "Reference Sidearm 4",
    "silent": "Reference Sidearm 5",
    "sidearm_variable_output": "Reference Sidearm 6",
    "burning": "Reference Sidearm 7",
    "sidearm_silent_binding": "Reference Sidearm 8",
    "combined_repeating_template": "Reference Specialist Rifle 2",
    "strength_four_template": "Reference Specialist Rifle 3",
    "repeat_or_surge": "Reference Specialist Rifle 4",
    "quiet_binding_template": "Reference Specialist Rifle 5",
    "slow_area_special_strength": "Reference Specialist Rifle 6",
    "three_damage_short_removal": "Reference Specialist Rifle 7",
    "double_band_area_choice": "Reference Heavy Item 1",
    "long_repeater_options": "Reference Heavy Item 2",
    "strong_burning_template": "Reference Heavy Item 3",
    "throw_cloud": "Reference Thrown Item 1",
    "throw_small_displacement": "Reference Thrown Item 2",
    "throw_large_displacement": "Reference Thrown Item 3",
    "throw_large_burning": "Reference Thrown Item 4",
    "throw_contact_scenery": "Reference Thrown Item 5",
    "throw_gas": "Reference Thrown Item 6",
    "throw_reflex": "Reference Thrown Item 7",
    "throw_flash": "Reference Thrown Item 8",
    "throw_gas_panic": "Reference Thrown Item 9",
    "five_plus_armour": "Protective armour 2",
    "stronger_sidearm_ammunition": "Reference Ammunition 1",
    "displacement_injury_ammunition": "Reference Ammunition 2",
    "aim_optic": "Aim optic",
    "cover_optic": "Cover optic",
    "quiet_attachment": "Signature reduction attachment",
    "mobile_token_item": "Mobile token",
    "group_command_emblem": "Group command equipment",
    "patrol_sensor": "Patrol sensor",
    "custody_escape_item": "Custody release kit",
    "light_area_armour": "Light protective armour",
    "low_light_goggles": "Low-light goggles",
    "platform_descent_gear": "Platform descent equipment",
    "access_bonus_kit": "Access control kit",
    "disposable_gas_protection": "Disposable breathing protection",
    "ordinary_breathing_protection": "Respirator",
    "straight_transit_item": "Direct movement device",
    "binding_recovery_item": "Restraint recovery kit",
}

GEAR_EFFECTS = {
    "five_plus_armour": "Ordinary save 5+ before modifiers. Use one ordinary armour save for a hit.",
    "aim_optic": "On its assigned standard, specialist or heavy ranged item, change the prepared hit bonus from +1 to +2. One marked optic per host copy.",
    "cover_optic": "On its assigned eligible ranged mode, use 0 for partial cover and −1 for full cover. Permit targeting through smoke and within 12″ in darkness. Exclude variable-hit and circular modes. One marked optic per host copy.",
    "quiet_attachment": "Assign to a sidearm or standard ranged item. Its attack skips the sentry alarm roll and leaves a concealed bearer hidden in darkness.",
    "mobile_token_item": "Once per activation spend one action. Assign a carried thrown profile, place a token in base contact and check supply. Test reasoning. On a pass choose direction, otherwise scatter. Move up to 6″. Apply the route, endpoint and subsequent token rules.",
    "group_command_emblem": "One bearer per side, commander or deputy only. Add one ready ally within 3″ to its ordinary group limit. The resulting limits are three for a commander and two for a deputy.",
    "patrol_sensor": "During patrol observation, the bearer may check outside its forward arc. Add 1 to its detection D6. An unmodified 1 fails.",

    "custody_escape_item": "When captured at battle end, the bearer may roll D6. On 1–2 it remains in custody. On 3–4 it escapes and rolls a persistent injury. On 5–6 it escapes unharmed by this check. Remove the kit after a successful escape.",
    "light_area_armour": "Save on 6+ ordinarily or 5+ against circular markers and projected flame templates, before modifiers.",
    "low_light_goggles": "Attack through smoke. In darkness, make ranged attacks against concealed units within 12″. Add 1 to reflex checks against flash hits. Apply any additional scenario benefit.",
    "platform_descent_gear": "An upright, unengaged bearer within 1″ of a platform edge may spend one action, once per activation. Move up to 3″ horizontally and up to 12″ down.",
    "access_bonus_kit": "Add 2 to the bearer’s reasoning check to operate a door terminal or bypass a container lock.",
    "disposable_gas_protection": "Add 1 to resistance for a gas-effect check. Remove the used item at battle end. Agree how long one use lasts within the battle before play.",
    "ordinary_breathing_protection": "Use resistance +2 for a gas-effect check, or +3 when combined with the specified protective suit.",
    "straight_transit_item": "An upright, unengaged bearer spends both action slots to move up to 12″ in one straight segment. The endpoints may be at different elevations. Terrain blocks the segment.",
    "binding_recovery_item": "For the bearer’s own binding recovery add one injury die. When assisting another bound unit add two. In either case choose one result to apply.",
}

# Values for the particular equipment subtype offered here. The rule record can cover several subtypes.
GEAR_PARAMETERS = {
    "five_plus_armour": {"ordinary_save_target": 5},
    "aim_optic": {"prepared_hit_bonus": 2},
    "cover_optic": {"partial_cover_modifier": 0, "full_cover_modifier": -1, "darkness_range_inches": 12},
    "quiet_attachment": {"skip_sentry_alarm_roll": True, "retain_darkness_concealment": True},
    "mobile_token_item": {"actions": 1, "uses_per_activation": 1, "maximum_initial_move_inches": 6},
    "group_command_emblem": {"additional_ready_units": 1, "range_inches": 3},
    "patrol_sensor": {"detection_modifier": 1, "outside_forward_arc": True, "natural_one_fails": True},

    "custody_escape_item": {"die_sides": 6, "remain_in_custody": [1, 2], "escape_with_injury_roll": [3, 4],
                           "escape_unharmed": [5, 6], "remove_on_escape": True},
    "light_area_armour": {"ordinary_save_target": 6, "area_save_target": 5},
    "low_light_goggles": {"ignore_smoke_for_targeting": True, "concealed_darkness_range_inches": 12, "flash_reflex_bonus": 1},
    "platform_descent_gear": {"action_slots": 1, "uses_per_activation": 1, "edge_distance_inches": 1,
                              "maximum_horizontal_inches": 3, "maximum_descent_inches": 12},
    "access_bonus_kit": {"reasoning_bonus": 2, "checks": ["door_terminal", "container_lock"]},
    "disposable_gas_protection": {"gas_resistance_bonus": 1, "remove_used_item_at_battle_end": True,
                                  "use_duration_within_battle": "requires_ruling"},
    "ordinary_breathing_protection": {"gas_resistance_bonus": 2, "total_bonus_with_protective_suit": 3},
    "straight_transit_item": {"action_slots": 2, "maximum_distance_inches": 12, "straight_segment": True,
                              "may_cross_terrain": False},
    "binding_recovery_item": {"extra_own_recovery_dice": 1, "extra_assisted_recovery_dice": 2, "results_applied": 1},
}

# Each row selects a numbered skill in skill-sets.json, including every effect of a multi-rule skill.
SKILLS = {
    "skill.resolve.1": ("Charge die", "Add one contact die to the pool granted by charging, in addition to the usual charge bonus."),
    "skill.resolve.2": ("Follow-up distance", "After a contact exchange, increase maximum follow-up movement to 4″."),
    "skill.resolve.3": ("Charge resolve check", "An enemy charging to make a contact attack against this unit tests resolve first. Failure prevents movement and ends its activation."),
    "skill.resolve.4": ("Suppression check", "When hit by a ranged attack, test composure. On a pass the bearer may retain its posture. Resolve all other hit effects."),
    "skill.resolve.5": ("Injury dice adjustment", "Against a damage 1 attack, roll two injury dice and choose one. On other injury rolls, roll one fewer die. The rule specifies no minimum pool."),
    "skill.resolve.6": ("Recovery adjustment", "Immediately before recovery roll D6. On 4+ remove one prior minor injury and restore the lost resistance point. With no prior minor injury, roll one extra recovery die and discard one. On 1–3 use ordinary recovery."),
    "skill.logistics.1": ("Preparation check", "When preparing a ranged shot, test reasoning. On a pass add 1 to the usual preparation hit bonus."),
    "skill.logistics.2": ("Additional purchase duty", "Under the ordinary market rules gain one additional purchase duty after battle. The changing-resource campaign substitutes a different skill."),
    "skill.logistics.3": ("Reserve income", "A bearer outside custody and injury absence earns 10 × D3 credits at the scenario reward step, including when absent from the battle."),
    "skill.logistics.4": ("Assisted recovery reroll", "When helping with recovery, reroll each initial removal face once. Keep each replacement and apply ordinary recovery selection."),
    "skill.logistics.5": ("Supply reroll", "After the bearer or an ally within 6″ fails a supply check, it may reroll once and must retain the replacement."),
    "skill.logistics.6": ("Market availability and cost", "On the bearer’s primary-market duty add 1 to rare availability and reduce one eligible purchase by 20 credits. Other copies retain their price. The source specifies no price floor. The changing-resource campaign substitutes a different skill."),

    "skill.command.4": ("Nearby experience award", "When another friendly unit within 6″ earns one experience point, test the bearer’s command. A pass increases this award to two. A failure leaves it at one."),
    "skill.command.5": ("Assigned actions", "An upright, unengaged bearer may spend both slots to give a friendly unit within 6″ two immediate actions. The recipient can act without readiness and retains any ready marker."),
    "skill.contact.2": ("Reaction dice for misses", "Gain one reaction die per original contact attack that ultimately missed, including a hit lost to a defensive effect. A saved hit or failed wound still counts as a hit. Agree how to count split attacks before play."),
    "skill.contact.5": ("Contact hit avoidance", "Test reflex against one contact hit per opponent. A pass converts it to a miss. A failure spends the attempt. Agree whether a second combat against the same opponent in the round resets the allowance."),
    "skill.physical.1": ("Charge strength adjustment", "During the contact attack granted by a charge, a contact-trait item gains +1 strength and displacement on hit."),
    "skill.physical.4": ("Contact impact", "An upright engaged bearer may spend one action once per activation against an engaged enemy. Roll two D6. If either reaches resistance, the enemy takes one hit at bearer strength +2, damage 2. Otherwise the bearer takes one hit at own strength, damage 1."),
    "skill.physical.5": ("Contact relocation", "An upright engaged bearer may spend one action once per activation. Select an engaged enemy in base contact or an incapacitated enemy within 1″. On a failed reflex test move it D3″ in any direction and suppress it if upright. Terrain or an upright unit stops movement. Each participant in a collision takes a strength 3, damage 1 hit. Suppress a struck unit."),
    "skill.mobility.3": ("Wound avoidance", "After suffering a wound, before a save, roll D6. On 6 cancel remaining ordinary attack effects. Against a circular or tapered area, on 6 move up to 2″ with 1″ enemy clearance and recheck coverage."),
    "skill.concealment.1": ("Rear contact strength", "When a contact item attacks from outside the target’s forward arc, add 1 strength, or 2 if it already had this property. The optional interpretation excludes ranged use of an extended-contact item."),
    "skill.concealment.4": ("Deferred placement", "Defer placement until after ordinary deployment, before round one. Place invisible to every enemy and more than 6″ from each. If both sides defer units, roll off and alternate placements."),
    "skill.concealment.5": ("Prone targeting limit", "While prone, the bearer can only be targeted within the item’s short band. An item with no short band bypasses this limit. Apply other targeting conditions."),
    "skill.concealment.6": ("Action interruption", "When a visible enemy declares an action, an upright, unengaged, ready bearer may spend readiness to shoot it immediately. If the shot suppresses or severely injures that enemy, end its activation before the declared action."),
    "skill.ranged.3": ("Movement and shot", "An upright unengaged bearer may spend both slots. Move up to twice its movement, then make a ranged attack at an additional −1 to hit. The item must lack the cumbersome property."),
    "skill.ranged.4": ("Target selection and damage", "Choose any eligible ranged target without the priority check. On an unmodified successful 6 with a non-circular item, double damage for its first hit only."),

    "skill.command.3": ("Collective morale adjustment", "While the bearer is on the board and is not incapacitated, subtract 1 from the side’s collective morale roll. Compare the adjusted total with starting crew size."),
    "skill.physical.2": ("Single-hand equipment use", "The bearer may use a cumbersome item in one hand and select a second eligible contact item. A two-slot item still occupies two carrying slots."),
    "skill.physical.3": ("Designated contact die", "Before rolling a contact pool, the bearer may mark one die allocated to an item other than a sidearm. If it hits, add 1 to strength and damage for that attack only."),
    "skill.contact.3": ("Reaction restriction", "Give the selected contact item the reaction restriction. On a final unmodified hit die of 6, the target uses the unarmed profile for reactions in this combat. If the item already had the property, apply it on 5–6."),
    "skill.contact.4": ("Contact hit reroll", "With no deflection item, choose one eligible successful enemy contact hit for the attacker to reroll. With a deflection item, increase the normal allowance by one. Apply the item’s restrictions. Reroll each die at most once."),
    "skill.mobility.4": ("Gap allowance", "Ignore the first 2″ of a gap when measuring a leap. A gap of 2″ or less requires no reflex test. Apply the other leap requirements."),
    "skill.mobility.5": ("Stand on activation", "When a suppressed bearer activates, test reflex on D6 with applicable modifiers. On a pass it may stand for zero slots. On a failure standing costs one slot."),
    "skill.concealment.2": ("Retreat and custody checks", "Add 2 to the departing bearer’s reflex roll for ordinary retreat. An unmodified 1 fails. At battle end, a captured bearer with a custody release kit may add 1 to the kit roll. Agree the outcome of a modified 7 before using that bonus."),
    "skill.ranged.1": ("Repeat ranged action", "A shooting action with an item that lacks the cumbersome property is repeatable at one slot per use. Ignoring a restriction on a cumbersome item leaves its property in effect."),
    "skill.ranged.2": ("Paired sidearm allocation", "When the bearer qualifies for the ordinary paired-sidearm procedure, omit its −1 modifier on both rolls. The bearer may assign the two items to different eligible targets. Keep other modifiers."),
    "skill.command.1": ("Group coordination", "When leading a group, add one to the normal limit of additional ready units. Apply the ordinary distance and nomination rules."),
    "skill.contact.1": ("Contact assistance", "Ignore enemy-interference penalties on this unit’s contact attacks. It may give the usual +1 assist while engaging other enemies. Keep other modifiers."),
    "skill.mobility.2": ("Climbing", "Use the ladder movement rate on ordinary climbs. Apply the usual route and landing requirements."),
    "skill.ranged.6": ("Ranged accuracy in cover", "On an ordinary ranged hit roll, use 0 for target engagement, 0 for partial cover and −1 for full cover. Keep other modifiers."),
    "skill.command.2": ("Composure support", "When a friendly unit within 6″ fails a composure check, test the bearer’s command. A pass converts the ally’s failure to a success."),
    "skill.command.6": ("Local rally", "At the end of its activation an upright, unengaged bearer may test command. A pass immediately clears panic on every friendly panicked unit within 6″."),
    "skill.physical.6": ("Unarmed contact defence", "When another unit makes an unarmed contact attack against the bearer, use resistance +2 for that attack."),
    "skill.contact.6": ("Repeat contact action", "Treat the ordinary contact attack as repeatable. Each use costs one action slot and requires an eligible attack."),
    "skill.mobility.1": ("Fall recovery", "For a fall or jump down, halve the vertical distance and round up to a whole inch. After a fall, if the unit remains on the board and is not incapacitated, test reflex. A pass leaves it upright. A failure permits ordinary suppression."),
    "skill.mobility.6": ("Extended second move", "When taking two ordinary moves in one activation, the bearer may double its movement allowance for the second move only."),
    "skill.concealment.3": ("Open-ground hit modifier", "While upright, unengaged and in the open, apply −2 to the enemy hit roll at long range or −1 at other bands. Apply only the current band’s modifier."),
    "skill.ranged.5": ("Unmodified six", "When the hit die shows an unmodified 6 with an item that lacks the circular-area trait, disallow the armour save for that shot."),
}


def compile_catalogue(doc, edition):
    records = json.loads((HERE.parent / "mechanics.json").read_text())["mechanics"]
    rules = {r["id"]: r for r in records}
    groups = json.loads((HERE.parent / "skill-sets.json").read_text())["groups"]
    skills = {}
    for group, rows in groups.items():
        for row in rows:
            if row["id"] in SKILLS:
                name, summary = SKILLS[row["id"]]
                skills[row["id"]] = dict(name=name, group=group, face=row["face"], credits=0,
                                          summary=summary, perks=row["refs"])
    if skills.keys() != SKILLS.keys():
        raise ValueError("Unresolved skill in the founding pool")
    equipment = {}
    factions = {}
    role_perks = ["m.group_nominate", "m.flight_command"]
    refs = {"m.event_base_skill", "m.event_founding_limit", "m.roster_line_ratio", "m.roster_slot_budget",
            "m.roster_select_founders", *role_perks}
    for n, letter in enumerate("ab", 1):
        faction = f"faction_{n}"
        profile_id, access_id, price_id = (f"m.roster_standard_{letter}_profiles", f"m.roster_standard_{letter}_skills",
                                           f"m.roster_{letter}_founding_prices")
        refs.update((profile_id, access_id, price_id))
        offers = {}
        for category, rows in rules[price_id]["parameters"].items():
            for offer in rows:
                key = offer["item_id"]
                rule = offer["rule"]
                refs.add(rule)
                item = {"name": ITEM_NAMES[key], "category": category, "source": rule,
                        "weapon_slots": offer.get("weapon_slots", 0)}
                if rule.startswith("m.profile_catalogue_"):
                    modes = rules[rule]["parameters"]
                    included = offer.get("included_modes", ["standard"] if "standard" in modes else list(modes))
                    profiles = {name: {k: v for k, v in modes[name].items() if not k.startswith("source_")}
                                for name in included}
                    item["profiles"] = profiles
                    # Equipment-level grants must be true for every included mode.
                    item["perks"] = [p for p in profiles[included[0]]["properties"]
                                     if all(p in mode["properties"] for mode in profiles.values())]
                    if "standard" in profiles:
                        item["standard_profile"] = {k: v for k, v in profiles["standard"].items() if k != "properties"}
                    if key == "three_damage_short_removal":
                        item["parameters"] = {"zero_reserve_removal_band": "short"}
                    if "requires_host" in offer:
                        item["eligible_hosts"] = [offer["requires_host"]]
                    if "m.property_auxiliary_item" in item["perks"]:
                        item.update(listed_weapon_slots=item["weapon_slots"], weapon_slots=0, auxiliary_limit=10)
                else:
                    item.update(summary=GEAR_EFFECTS[key], parameters=GEAR_PARAMETERS[key], perks=[rule])
                    if key == "mobile_token_item":
                        item["perks"].extend(["m.equipment_mobile_token_route", "m.equipment_mobile_token_endpoint",
                                              "m.equipment_mobile_token_autonomous_move", "m.equipment_attack_mobile_token"])
                    if key == "group_command_emblem":
                        item.update(eligible_roles=["commander", "deputy"], maximum_per_team=1)
                    if offer.get("exclusive_attachment"):
                        item["exclusive_attachment"] = True
                if key in equipment and item != equipment[key]:
                    raise ValueError(f"Faction entries disagree on the profile for {key}")
                equipment[key] = item
                offers[key] = offer["credits"]

        roles = {}
        for role, profile in rules[profile_id]["parameters"].items():
            officer = profile.get("free_primary_skills", 0)
            primary = rules[access_id]["parameters"].get(role, {})
            restrictions = profile.get("equipment_restrictions")
            eligible = list(offers)
            if restrictions:
                categories = restrictions["weapon_categories"] + restrictions["equipment_categories"]
                eligible = [key for key in eligible if equipment[key]["category"] in categories
                            and offers[key] <= restrictions["item_cost_cap_before_first_campaign_advancement"]]
            eligible = [key for key in eligible if role in equipment[key].get("eligible_roles", [role])
                        and not (role == "line member" and equipment[key]["category"] == "heavy ranged")]
            roles[role] = {
                "credits": profile["cost"],
                "ratings": {k: v for k, v in profile.items() if type(v) is int and k not in ("cost", "free_primary_skills")},
                "included_equipment": {"none": [], "ordinary area-resistant layer": ["light_area_armour"]}[profile["starting_protection"]],
                "eligible_purchases": eligible, "starting_skill_count": officer,
                "eligible_skills": [k for k, s in skills.items() if officer and primary[s["group"]] == "primary"],
                "rank_perks": role_perks if officer else [],
            }
        factions[faction] = {"name": f"Sample Faction {n}", "prices": offers, "roles": roles,
                             "sources": [profile_id, price_id, access_id],
                             "skill_access": rules[access_id]["parameters"]}
    if equipment.keys() != ITEM_NAMES.keys():
        raise ValueError("Unresolved item in the founding pool")
    for accessory, categories in {
        "quiet_attachment": ("sidearm", "standard ranged"),
        "aim_optic": ("standard ranged", "specialist ranged", "heavy ranged"),
        "cover_optic": ("sidearm", "standard ranged", "specialist ranged", "heavy ranged"),
    }.items():
        hosts = {}
        for key, item in equipment.items():
            if item["category"] not in categories:
                continue
            modes = [mode for mode, profile in item["profiles"].items()
                     if accessory != "cover_optic" or
                     not {"m.shot_variable_hits", "m.area_circle_declare"}.intersection(profile["properties"])]
            if modes:
                hosts[key] = modes
        equipment[accessory].update(eligible_hosts=list(hosts), eligible_host_modes=hosts)
    founding_skills = {k for f in factions.values() for role in f["roles"].values() for k in role["eligible_skills"]}
    for key, skill in skills.items():
        if key not in founding_skills:
            skill["credits"] = None
    profile_properties = sorted({p for item in equipment.values() for mode in item.get("profiles", {}).values()
                                 for p in mode["properties"]})
    perks = set(role_perks)
    for item in equipment.values():
        for mode in item.get("profiles", {}).values():
            perks.update(mode["properties"])
    for entry in [*skills.values(), *equipment.values()]:
        perks.update(entry["perks"])
    refs.update(perks)
    bookmarks = {}
    for mark in doc.get_toc():
        bookmarks.setdefault("".join(mark.get_title().split()), []).append(mark.get_dest().get_index())
    sources = {}
    for key in sorted(refs):
        record = rules[key]
        for index in bookmarks.get("".join(record["label"].split()), []):
            with closing(doc[index]) as pg, closing(pg.get_textpage()) as tp:
                if key + " · Source p" in " ".join(tp.get_text_bounded().split()):
                    sources[key] = {"skirmish_page": index+1, "source_pages": record["pages"]}
                    break
        else:
            raise ValueError(f"Missing cited rule in the companion PDF: {key}")
    return {"schema_version": 3, "draft_formats": {"sample": {"credits": 460, "units": 6},
                                                  "full": {"credits": 1250, "units": 10, "hosted_copies_per_host": 1}}, "skirmish_text_edition": edition,
            "format": {"credits": 460, "units": 6, "commanders": 1, "minimum_line_per_other_member": 1,
                       "line_member_specialist_weapon_limit": 1, "weapon_slots_per_unit": 3, "equipment_sets_per_unit": 1,
                       "maximum_copies_per_nonweapon_per_unit": 1, "optional_extra_skills": 0},
            "factions": factions, "equipment": equipment, "skills": skills,
            "property_codes": {f"P{i:02}": p for i, p in enumerate(profile_properties, 1)},
            "perks": {key: {f: rules[key][f] for f in ("label", "timing", "conditions", "choice", "check", "effect", "exceptions", "parameters")
                            if rules[key].get(f)} for key in sorted(perks)}, "sources": sources}


def catalogue_pages(data):
    def cite(keys):
        links = []
        for key in dict.fromkeys(keys):
            n = data["sources"][key]["skirmish_page"]
            links.append(f'[`{key}` · Skirmish, Book p. {n}]({REMOTE_PDF}#page={n})')
        return " · ".join(links)

    factions = list(data["factions"].values())

    sections = ["""## Build a team

Choose a format before recruiting. The sample format allows six units and 460 credits. The full format allows ten units and 1,250 credits. Both use one equipment set per unit, the complete founding list and the same rank restrictions.

1. Recruit one commander. Choose deputies, line members and trainees for the remaining places. The number of line members must equal or exceed the combined number of commanders, deputies and trainees.
2. Pay each rank’s recruitment cost from its faction sheet. Copy all twelve ratings. The commander, deputies and line members receive their listed armour at recruitment. A trainee starts without armour.
3. Buy from the founding price register for the chosen faction. Record each purchase on its bearer. A trainee may purchase sidearms, contact items, thrown items, protection and personal equipment at up to 20 credits per item. Only commanders and deputies may carry heavy items or group command equipment. Across all line members, assign at most one specialist ranged weapon. Officer purchases count toward their own slots and the team budget. They leave the line-member allowance available.
4. Use one equipment set per member, with up to three weapon slots and one copy of each nonweapon item, including issued protection. In the ten-unit format this limit applies separately to each host for ammunition and attachments. Use the slot value in the price register. Auxiliary contact items have a separate limit of ten copies per unit. Assign ammunition and attachments to a compatible purchased item on the same member. Each host copy accepts at most one marked optic.
5. Choose one free starting skill from the eligible entries for each commander and deputy. Line members and trainees receive zero starting skills. Apply rank effects and the properties of the selected equipment mode. Sum recruitment and purchase costs, then discard unused credits.

**Example adjustment.** On card 1.1, replace the 35-credit goggles before purchase with platform descent equipment (10) and an access control kit (15). Replace group coordination with local rally. The commander costs 145 credits and the six-unit team costs 450. The remaining 10 credits expire at founding.

**Machine-readable records.** In the distributed set, `team-catalogue.json` lists the ranks, purchases, skills and granted effects by stable ID. Submit the faction, format and member records to `team_builder.py`. Each member lists its role, purchased equipment IDs and starting skill IDs. Use a member’s hosts map to assign each ammunition or attachment purchase. Its key is the accessory’s zero-based position in equipment, and its value is the host’s zero-based position. The checker derives costs and effects. Run these commands in the sample-factions directory.

```sh
python3 team_builder.py --generate faction_1 --format full --seed 17 > draft.json
python3 team_builder.py --check draft.json
```

""" + cite(["m.roster_select_founders", "m.roster_line_ratio", "m.roster_slot_budget", "m.event_base_skill"])]
    items = data["equipment"]

    def section(title, intro, headers, rows, refs, lookup=""):
        def line(cells):
            return "| " + " | ".join(map(str, cells)) + " |"
        table = [line(headers), line(["---"] * len(headers)), *map(line, rows)]
        sections.append(f"## {title}\n\n{intro}\n\n" + "\n".join(table) + ("\n\n" + lookup if lookup else "") + "\n\n" + cite(refs))

    for n, faction in enumerate(factions, 1):
        matrix = faction["skill_access"]
        rows = [[group.title(), *[matrix[role][group].title() for role in matrix]] for group in next(iter(matrix.values()))]
        section(f"Faction {n} skill access",
                "Each commander and deputy selects one primary skill at founding. Trainees start with zero. "
                "The specialist row applies after advancement. Ordinary line members have no skill-access row.",
                ["Group", *map(str.title, matrix)], rows, [faction["sources"][2]])

    categories = ["standard ranged", "sidearm", "contact", "specialist ranged", "heavy ranged", "thrown",
                  "protection", "personal equipment"]
    families = [("Ordinary weapons", categories[:3]), ("Specialist and heavy weapons", categories[3:5]),
                ("Thrown items and equipment", categories[5:])]
    for n, faction in enumerate(factions, 1):
        for title, groups in families:
            rows = [[items[k]["name"], items[k]["category"].title(), cost, items[k]["weapon_slots"]]
                    for k, cost in faction["prices"].items() if items[k]["category"] in groups]
            destinations = []
            for category in groups:
                if category == "protection":
                    destinations.append(("Armour and personal gear", "protection-and-personal-equipment"))
                elif category == "personal equipment":
                    destinations.append(("Attachments and unit equipment", "attachments-and-unit-equipment"))
                    if any(items[key].get("profiles") and items[key]["category"] == category for key in faction["prices"]):
                        destinations.append(("Ammunition", "ammunition-profiles"))
                else:
                    destinations.append((category.capitalize(), category.replace(" ", "-") + "-profiles"))
            lookup = "**Profiles and effects** · " + " · ".join(f"[{label}](#{target})" for label, target in destinations)
            section(f"Faction {n} {title.lower()}", "Prices are founding credits for one copy. Slots are ordinary carrying slots. "
                    "A purchase includes only the modes in its profile entry.", ["Item", "Category", "Credits", "Slots"], rows,
                    [faction["sources"][1], "m.roster_slot_budget"], lookup)

    property_ids = list(data["property_codes"].values())
    codes = {p: code for code, p in data["property_codes"].items()}

    def value(v):
        if isinstance(v, dict):
            if "user_modifier" in v:
                return f'S{v["user_modifier"]:+}' if v["user_modifier"] else "S"
            return f'{v["user_strength_multiplier"]}×S'
        return {None: "—", "engagement": "Contact", "template": "Template"}.get(v, str(v))

    for category in categories:
        profiles = [(k, name, m) for k, item in items.items() if item["category"] == category
                    for name, m in item.get("profiles", {}).items()]
        if not profiles:
            continue
        rows, refs = [], []
        # Keep modes in source order within each item and numbered item families in lookup order.
        def item_order(entry):
            name = items[entry[0]]["name"]
            family, _, number = name.rpartition(" ")
            return (family, int(number)) if number.isdigit() else (name, 0)

        for k, name, m in sorted(profiles, key=item_order):
            item = items[k]
            bands = [f'{value(m[f"{b}_range_inches"])} ({m[f"{b}_hit_modifier"]:+})' for b in ("short", "long")]
            save = f'+{m["penetration"]}' if (m["penetration"] or 0) > 0 else value(m["penetration"])
            supply = "—" if m["ammo_target"] is None else f'{m["ammo_target"]}+'
            desc = item["name"] + (f" · {name}" if name != "standard" else "")
            if item.get("eligible_hosts"):
                desc += " · " + items[item["eligible_hosts"][0]]["name"]
            properties = ", ".join(codes[p] for p in m["properties"])
            if k == "three_damage_short_removal":
                properties += " · removal at short range"
            if "area_diameter_inches" in m:
                properties += f' · Ø {m["area_diameter_inches"]}″'
            if "rapid_fire_dice" in m:
                properties += f' · {m["rapid_fire_dice"]} variable-hit {"die" if m["rapid_fire_dice"] == 1 else "dice"}'
            rows.append([desc, *bands, value(m["strength"]), save, value(m["damage"]), supply, properties])
            refs.append(item["source"])
        title = "Ammunition" if category == "personal equipment" else category.capitalize()
        used = {p for _, _, mode in profiles for p in mode["properties"]}
        lookups = []
        for start in range(0, len(property_ids), 6):
            block = property_ids[start:start+6]
            if used.intersection(block):
                lo, hi = codes[block[0]], codes[block[-1]]
                lookups.append(f"[{lo}–{hi}](#properties-{lo.lower()}-to-{hi.lower()})")
        section(f"{title} profiles",
                "Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. "
                "S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. "
                "A dash means no listed value. Use the properties of the selected mode.",
                ["Item and mode", "Short", "Long", "Strength", "Save", "Damage", "Supply", "Properties"],
                rows, refs, "**Property register** · " + " · ".join(lookups))
    for group, keys in [
        ("Protection and personal equipment", [k for k in GEAR_EFFECTS if k not in
            {"aim_optic", "cover_optic", "quiet_attachment", "mobile_token_item", "group_command_emblem", "patrol_sensor"}]),
        ("Attachments and unit equipment", ["aim_optic", "cover_optic", "quiet_attachment", "mobile_token_item",
                                             "group_command_emblem", "patrol_sensor"]),
    ]:
        section(group, "Use the price register for the bearer’s faction. A host is one purchased item on the same unit.",
                ["Item", "Gameplay effect"], [[items[k]["name"], items[k]["summary"]] for k in keys],
                [p for k in keys for p in items[k]["perks"]])
    for group in ("command", "physical", "contact", "mobility", "concealment", "ranged", "resolve", "logistics"):
        rows, refs = [], []
        for key, skill in data["skills"].items():
            if skill["group"] != group:
                continue
            units = [f'{n} {rank}' for n, f in enumerate(factions, 1) for rank, role in f["roles"].items()
                     if key in role["eligible_skills"]]
            rows.append([skill["face"], skill["name"], ", ".join(units) or "—", skill["summary"]])
            refs.extend(skill["perks"])
        section(f"{group.title()} skills", "The number before each rank identifies its faction. Each eligible officer "
                "selects one starting skill at zero credits. A dash means advancement access only.",
                ["D6", "Skill", "Founding ranks", "Effect"], rows, refs)
    for i in range(0, len(property_ids), 6):
        group = property_ids[i:i+6]
        rows = []
        for key in group:
            rule = data["perks"][key]
            effect = " ".join(rule[f] for f in ("choice", "check", "effect") if rule.get(f))
            if key == "m.profile_zero_reserve_casualty":
                effect = "Specialist Rifle 7 uses the short-band version. When its wound reduces reserve to zero at short range, treat each resulting injury die as a removal."
            elif key == "m.property_rear_strength":
                effect = "Add 1 strength to an attack made from outside the target’s forward arc."
            elif key == "m.profile_extended_contact":
                effect += " Use only in the bearer’s activation. To react from extended distance, the target needs its own sufficient reach."
            elif key == "m.profile_silent_attack":
                effect += " Skip the sentry noise roll when the scenario uses that procedure."
            folio = data["sources"][key]["skirmish_page"]
            rows.append([codes[key], rule["label"], effect.replace("|", "/"), f"[{folio}]({REMOTE_PDF}#page={folio})"])
        section(f"Properties {codes[group[0]]} to {codes[group[-1]]}",
                "Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.",
                ["Code", "Property", "Resolution", "Skirmish · Book p."], rows, group)
    for faction_id, draft in data["full_teams"].items():
        faction = data["factions"][faction_id]
        number = faction_id[-1]
        rows = []
        for n, member in enumerate(draft["members"], 1):
            role = faction["roles"][member["role"]]
            purchases = member["equipment"]
            cost = role["credits"] + sum(faction["prices"][k] for k in purchases)
            names = [items[k]["name"].removeprefix("Reference ") for k in purchases]
            for i, host in member.get("hosts", {}).items():
                names[int(i)] += f" (on {items[purchases[host]]['name'].removeprefix('Reference ')})"
            skills = ", ".join(data["skills"][k]["name"] for k in member["skills"]) or "—"
            rows.append([f"{n}. {member['role'].title()}", cost, ", ".join(names), skills])
        section(f"Faction {number} full roster", "Ten units, 1,250 credits, zero unspent. The cost includes "
                "recruitment and purchases. Add the issued light armour for each commander, deputy and line member. "
                "A dash means zero starting skills. Parentheses identify the attachment’s host.",
                ["Unit", "Credits", "Purchased items", "Starting skill"], rows, faction["sources"])
    return "\n\n".join(sections) + "\n"
