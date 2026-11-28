"""Run neutral rule procedures independently of any simulator."""
import argparse
import csv
from copy import deepcopy
from hashlib import sha256
from importlib import import_module
import inspect
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ("legacy_box_encounters", "legacy_wall_escape", "legacy_captives", "legacy_dark_encounter", "legacy_variants", "legacy_box_rosters", "legacy_events", "legacy_setup", "legacy_post", "legacy_finale", "legacy_sites", "legacy_linked", "legacy_regions", "terrain_storage", "terrain_supplies", "terrain_energy", "terrain_nest", "terrain_platforms", "terrain_groves", "terrain_clocks", "terrain_cycles", "terrain_setup", "terrain_visibility", "terrain_access", "terrain_fields", "terrain_turns", "terrain_salvage", "terrain_water", "terrain_recovery", "terrain_geometry", "terrain_lifts", "terrain_objectives", "panel_controls", "hatches", "containers", "doors", "rounds", "checks", "tables", "skills", "activation", "supply", "holdings", "impact", "progression",
           "scenarios", "lasting", "binding", "burning", "panic", "walled", "guarded", "ambush", "cachebattle", "disguise", "tilethird", "relic", "stealth", "open_presence", "open_patrol", "open338", "open339", "open340", "holdout", "n345", "n347", "n349", "moving_cargo", "harvest", "n354", "n355", "n356", "leader_encounter", "crossing", "n358", "n361", "n363", "bridge", "series_selection", "witnessed", "n367", "n368", "n369", "recruitment", "supply_search", "n374", "n375", "n377", "offering", "multiplayer", "surrounded", "n383", "n385", "n388", "collapse", "retirement", "independent", "n396", "n398", "n401", "compensation", "general_cards", "n417", "later_cards", "n408", "n413", "n421", "roster_cards", "card_deck", "n426", "n429", "n316", "territories", "enterprise_cycle", "n137", "n143", "enterprises", "n147", "n181", "scarcity_cycle", "n173", "conflict_variants", "n212", "market_offers", "assistance", "complications", "n195", "n218", "n232", "companions", "field_events", "alternative_partners", "n273", "n243", "n282", "profile_catalogue", "founding_tables", "n301", "n008x", "n066x", "round_extensions", "dice", "measurement", "event_formats", "unknown_devices", "impairment_items", "prestige_goods", "combat_core", "accessories", "roster_extensions", "charge_and_trade", "drawn_equipment", "personal_gear", "consumable_tables", "special_gear", "combat_properties", "rank_equipment", "gear71", "skill_extensions", "combat_followups", "darkness", "crew_admin")


def registry():
    result = {}
    for name in MODULES:
        module = import_module(f".{name}", __package__)
        for key, fn in module.RULES.items():
            if key in result:
                raise ValueError(f"Duplicate executable ID {key}")
            result[key] = fn
    return result


def fixtures():
    for name in MODULES:
        yield from json.loads((HERE / f"{name}_cases.json").read_text())


def review_fields(audit):
    return {"mechanical_review": audit["mechanical"], "mechanical_note": audit["mechanical_note"],
            "neutrality_review": audit["neutrality"], "neutrality_note": audit["neutrality_note"],
            "source_qualification": audit["mechanical_note"] if audit["mechanical"] != "pass" else None}


def describe(key, fn, entry, audit):
    result = {"rule": key, "procedure": entry, "executable": fn is not None,
              "prose_revision": audit["record_sha256"], **review_fields(audit)}
    if fn is None:
        return {**result, "inputs": None, "decision_table": None, "module_revision": None, "examples": []}
    inputs = {}
    for name, parameter in inspect.signature(fn).parameters.items():
        inputs[name] = ({"required": True} if parameter.default is inspect.Parameter.empty
                        else {"required": False, "default": parameter.default})
    from .tables import TABLES
    table = TABLES.get(key)
    if table:
        inputs = {name: {"required": True, "type": kind} for name, kind in table["inputs"].items()}
    return {**result, "inputs": inputs, "decision_table": table,
            "module_revision": sha256(Path(inspect.getfile(fn)).read_bytes()).hexdigest(),
            "examples": [row for row in fixtures() if row["rule"] == key]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("encounter").add_argument("encounter_id")
    card_parser = sub.add_parser("card")
    card_parser.add_argument("page", type=int)
    card_parser.add_argument("row", type=int)
    territory = sub.add_parser("territory")
    territory.add_argument("suit", choices=("diamonds","spades"))
    territory.add_argument("rank", type=int, choices=range(1,14))
    territory.add_argument("--roster")
    coverage = sub.add_parser("coverage")
    coverage.add_argument("--pending", action="store_true",
                          help="List English-only mechanics in source order with pages and review notes")
    sub.add_parser("replay")
    sub.add_parser("check")
    sub.add_parser("describe").add_argument("rule")
    run = sub.add_parser("run")
    run.add_argument("rule")
    run.add_argument("inputs", help="JSON object of named inputs")
    args = parser.parse_args()
    rules = registry()
    entries = {r["id"]: r for r in json.loads((HERE.parent / "mechanics.json").read_text())["mechanics"]}
    with (HERE.parent / "rule-audit.csv").open(newline="") as stream:
        audits = {r["id"]: r for r in csv.DictReader(stream)}
    if args.command == "list":
        out = sorted(rules)
    elif args.command == "territory":
        row = entries["m.campaign_holding_card_key"]["parameters"]["by_suit"][args.suit][args.rank-1]
        key = row["benefit_rule"]
        out = {**row, "suit": args.suit, "pages": entries[key]["pages"],
               "mechanic": entries[key], **review_fields(audits[key]), **rules[key](roster=args.roster)}
    elif args.command == "card":
        index = json.loads((HERE.parent / "tactical-cards.json").read_text())["cards"]
        card = next((row for row in index if (row["page"], row["row"]) == (args.page, args.row)), None)
        if card is None:
            parser.error("No card at that printed page and row")
        key = card["rule"]
        out = {**card, "mechanic": entries[key], **review_fields(audits[key]),
               "examples": [case for case in fixtures() if case["rule"] == key and args.page in case["pages"]]}
    elif args.command == "encounter":
        scenarios = [row for name in ("walled-encounters", "open-encounters", "narrative-encounters", "environment-encounters", "campaign-encounters",
                                    "campaign-multiplayer-encounters", "multiplayer-encounters", "retirement-encounter")
                     for row in json.loads((HERE.parent / f"{name}.json").read_text())["encounters"]]
        record = next((row for row in scenarios if row["id"] == args.encounter_id), None)
        if record is None:
            parser.error("Unknown encounter. Choose " + ", ".join(row["id"] for row in scenarios))
        out = {"id": record["id"], "pages": record["pages"]}
        for phase in ("setup", "during_battle", "ending", "campaign_rewards"):
            out[phase] = [{"rule": key, "label": entries[key]["label"], "executable": key in rules,
                           "arguments": record["arguments"].get(key, {}),
                           **review_fields(audits[key])}
                          for key in record[phase]]
    elif args.command == "coverage":
        from .tables import TABLES
        if args.pending:
            out = [{"rule": key, "label": entries[key]["label"], "pages": entries[key]["pages"],
                    "references": entries[key]["refs"], **review_fields(audits[key])}
                   for key in sorted(entries.keys() - rules.keys(), key=lambda k: (min(entries[k]["pages"]), k))]
        else:
            out = {key: ("decision_table" if key in TABLES else "python_procedure" if key in rules
                         else "english_only") for key in sorted(entries)}
    elif args.command == "replay":
        from .replay import replay
        out = replay()
    elif args.command == "check":
        covered = set()
        page_examples = {}
        count = 0
        for case in fixtures():
            key = case["rule"]
            if not case["pages"] or not set(case["pages"]) <= set(entries[key]["pages"]):
                raise ValueError(f"Case lacks matching source pages: {key}")
            before = deepcopy(case["inputs"])
            actual = rules[key](**case["inputs"])
            if before != case["inputs"]:
                raise ValueError(f"{key} mutated the supplied inputs")
            if json.dumps(actual, sort_keys=True) != json.dumps(case["expected"], sort_keys=True):
                raise ValueError(f"{key} {case['inputs']} returned {actual}, expected {case['expected']}")
            for page in case["pages"]:
                page_examples.setdefault((key, page), []).append(case["inputs"])
            covered.add(key)
            count += 1
        if covered != rules.keys():
            raise ValueError(f"Missing cases for {sorted(rules.keys()-covered)}")
        cards = json.loads((HERE.parent / "tactical-cards.json").read_text())["cards"]
        for card in cards:
            requested = card.get("arguments", {})
            examples = page_examples.get((card["rule"], card["page"]), [])
            if not any(all(kwargs.get(k) == v for k, v in requested.items()) for kwargs in examples):
                raise ValueError(f"No matching case for card copy {card['id']}")
        out = {"executables": len(rules), "passing_cases": count, "english_entries": len(entries),
               "card_rows_checked": len(cards)}
    elif args.command == "describe":
        if args.rule not in entries:
            parser.error(f"Unknown rule {args.rule}")
        out = describe(args.rule, rules.get(args.rule), entries[args.rule], audits[args.rule])
    else:
        if args.rule not in rules:
            parser.error(f"No executable registered for {args.rule}")
        try:
            inputs = json.loads(args.inputs)
            if not isinstance(inputs, dict):
                raise ValueError("Supply a JSON object")
            out = rules[args.rule](**inputs)
        except (TypeError, ValueError, KeyError) as error:
            parser.error(str(error))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
