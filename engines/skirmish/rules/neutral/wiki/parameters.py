"""Select play data from the digest-reviewed parameter inventory."""
import hashlib
import json

# Private concordance positions are never table cells. Other page-indexed
# choices below have play meanings and are translated before publication.
OMIT = {
    "page", "first_page", "source_table", "source_table_row", "source_row",
    "source_order", "row", "profile_page", "companion_profile_page",
    "printed_positions", "printed_distribution_reference", "reference",
}
RENAME = {
    "alternative_deck_suits_in_printed_note_order": "alternative_deck_suits",
    "abilities_by_printed_position": "abilities_in_order",
    "printed_extensions": "extensions", "printed_bands": "bands",
}
SCENARIOS = {
    332: "container_collection", 338: "container_raid", 344: "central_defence",
    347: "crowded_board", 349: "narrow_approach", 350: "moving_cargo",
    352: "resource_harvest", 355: "protected_unit", 358: "concealed_unit",
    360: "designated_commander",
}
ROSTERS = dict(zip((97, 99, 101, 103, 105, 107), ("ordinary_"+c for c in "ABCDEF")))
ROSTERS.update({109: "flexible", 110: "flexible", 113: "patrol", 122: "ranked",
                125: "ritual", 129: "ritual", 131: "converted_contact", 132: "contact",
                119: "converted_patron"})
PIECES = ("tiles", "doors", "barricades", "containers", "door_controls",
          "wall_passages", "stationary_hazards")


def scenarios(values):
    if isinstance(values, dict):
        return {partner: scenarios(choices) for partner, choices in values.items()}
    return [SCENARIOS[n] for n in values]


def play_value(value):
    if isinstance(value, list):
        return [play_value(item) for item in value]
    if isinstance(value, str):
        if value == "base_times_1_25_round_up_to_5":
            return "Base price × 1.25, rounded up to a multiple of 5"
        if value == "2d6_times_10":
            return "2D6 × 10"
        if value.startswith("roster_") and value[7:].isdigit():
            return ROSTERS[int(value[7:])] + "_roster"
        if value == "roster_109_with_commander_origin":
            return "flexible_roster_with_matching_commander_origin"
        return value.replace("page 272 creature", "fixed-profile creature").replace(
            "converted_119", "converted_roster")
    if not isinstance(value, dict):
        return value
    result = {}
    for key, item in value.items():
        if key in OMIT:
            continue
        if key in ("pages", "compulsory_scenario_pages"):
            result["encounters"] = scenarios(item)
        elif key in ("category_order_by_first_roster_page", "eligible_lists_by_founding_profile_page"):
            result["ordinary_rosters_in_order"] = [ROSTERS[n] for n in item]
        elif key in ("fixed_first_roster_page", "fixed_fifth_roster_page", "free_choice_template_page"):
            category = {"fixed_first_roster_page": "category_one", "fixed_fifth_roster_page": "category_five",
                        "free_choice_template_page": "free_choice"}[key]
            result[category] = ROSTERS[item]
        elif key in ("delegation_page", "class_one_delegation_page"):
            result["representative_group"] = None if item is None else item - 289
        else:
            label = RENAME.get(key, key)
            if key.isdigit() and 283 <= int(key) <= 288:
                label = "m.commercial_package_" + key
            result[play_value(label)] = play_value(item)
    return result


def play_table(rule):
    params = rule["parameters"]
    if rule["id"] == "m.legacy_box_diagram":
        return {"setup_inventory": {name: {piece: len(layout[piece]) for piece in PIECES}
                                    for name, layout in params["layouts"].items()}}
    return play_value(params)


def table_digest(entries):
    tables = {e["id"]: e["table"] for e in entries if "table" in e}
    canonical = json.dumps(tables, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()
