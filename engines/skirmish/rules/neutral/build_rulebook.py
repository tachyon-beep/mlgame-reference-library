"""Build the Markdown edition from the neutral rule collections and editorial discussions."""

from html import escape
from pathlib import Path
import argparse
import csv
import json
import re
import collections
import tempfile

CORPUS_DIR = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=CORPUS_DIR / "rulebook",
        help="Markdown output directory",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare a clean build with the output directory",
    )
    args = parser.parse_args()
    if args.check:
        try:
            count = check_build(args.output)
        except ValueError as error:
            parser.exit(1, f"{error}\n")
        print(f"{count} Markdown files match a clean corpus build.")
    else:
        args.output.mkdir(parents=True, exist_ok=True)
        render(args.output)


def check_build(published):
    def contents(directory):
        return {file.name: file.read_bytes() for file in directory.glob("*.md")}

    with tempfile.TemporaryDirectory() as work:
        render(Path(work))
        expected = contents(Path(work))
    actual = contents(published)
    different = sorted(
        name
        for name in expected.keys() | actual.keys()
        if expected.get(name) != actual.get(name)
    )
    if different:
        raise ValueError("Rulebook differs from the corpus: " + ", ".join(different))
    return len(expected)


def render(output_directory):

    def load(n):
        return json.loads((CORPUS_DIR / (n + ".json")).read_text())

    def read_csv(n):
        with (CORPUS_DIR / (n + ".csv")).open(newline="") as stream:
            return list(csv.DictReader(stream))

    chapters = {
        "I": ("01-battle", "Battle rules"),
        "II": ("02-rosters", "Roster construction"),
        "III": ("03-campaigns", "Campaign play and roster development"),
        "IV": ("04-moderated-play", "Moderated play and campaign options"),
        "V": ("05-standalone", "Standalone games and organized events"),
        "VI": ("06-encounters", "Battlefields and encounters"),
        "VII": ("07-independent-units", "Independent units and devices"),
        "VIII": ("08-tactical-cards", "Tactical cards"),
        "IX": ("09-historical", "Historical campaigns and encounters"),
        "X": ("10-edition", "Edition and revision history"),
        "A": ("appendix-a-glossary", "Glossary and relationships"),
        "B": ("appendix-b-lookups", "Skill and card lookup tables"),
        "C": ("appendix-c-encounters", "Encounter sequences"),
        "D": ("appendix-d-example", "Worked battle"),
    }

    def chapter_filename(c):
        return chapters[c][0] + ".md"

    def display(c):
        return ("Appendix " if c in "ABCD" else "Chapter ") + c + " · " + chapters[c][1]

    # Inherited page references in the compilation prose describe source pages.
    # Book destinations are separately marked and resolved by the PDF publisher.
    source_locator = re.compile(
        r"(?<![\w.])(?<!Book )(?<!Source )(pages? +|pp?\.? *)(\d+(?:[–-]\d+)?)(?!\w|\.\w)", re.I,
    )

    def qualify_source_locator(match):
        plural = match[1].lower().strip(" .") in {"pages", "pp"} or not match[2].isdigit()
        return ("Source pp. " if plural else "Source p. ") + match[2]

    def write_chapter(c, s):
        prose = source_locator.sub(qualify_source_locator, s.rstrip())
        # Retain ordinary word order in locators such as "the page 80 table".
        prose = re.sub(
            r"\b([Tt]he|following) Source p\. (\d+) (creature|table|roster|illustration|profile|procedure|platform)\b",
            r"\1 \3 on Source p. \2", prose,
        )
        (output_directory / chapter_filename(c)).write_text(
            f"# {display(c)}\n\n[Contents](README.md)\n\n{prose}\n"
        )

    ranges = read_csv("coverage")
    ranges_by_start = {int(r["pdf_first"]): r for r in ranges}
    range_start = {
        p: int(r["pdf_first"])
        for r in ranges
        for p in range(int(r["pdf_first"]), int(r["pdf_last"]) + 1)
    }
    edition = load("rulebook-edition")
    terms = load("terms")["terms"]
    relationships = load("relationships")["relationships"]
    mechanics = load("mechanics")["mechanics"]
    audits = {r["id"]: r for r in read_csv("rule-audit")}

    def words(k):
        return k.replace("_", " ")

    def title(k):
        return words(k)[:1].upper() + words(k)[1:]

    labels = {
        r["id"]: r.get("label", title(r["id"].split(".")[-1]))
        for r in terms + relationships + mechanics
    }
    paths = {r["id"]: "A" for r in terms + relationships}
    ledger = collections.defaultdict(list)
    for f in (CORPUS_DIR / "review-data/chapters").glob("*.jsonl"):
        for idx, line in enumerate(f.read_text().splitlines()):
            r = json.loads(line)
            for k in r.get("ids", []):
                ledger[k].append((r["page"], idx))
    rules_by_id = {row["id"]: row for row in mechanics}
    ordered_ids = [
        key for topic in edition["topics"].values() for key in topic["rules"]
    ]
    if collections.Counter(ordered_ids) != collections.Counter(rules_by_id.keys()):
        raise ValueError("Each mechanic must occur exactly once in the edition outline")
    for number, topic in edition["topics"].items():
        for key in topic["rules"]:
            paths[key] = ranges_by_start[int(number)]["section"]
    notes = {row["id"]: row for row in load("review-data/compilation-notes")["notes"]}
    skills = {
        slot["id"]: slot["refs"]
        for slots in load("skill-sets")["groups"].values()
        for slot in slots
    }

    def anchor(k):
        return '<a id="' + k + '"></a>'

    def ref(k):
        if k in paths:
            return "[" + labels[k] + "](" + chapter_filename(paths[k]) + "#" + k + ")"
        return k

    def safe(s):
        return (
            str(s)
            .replace("|", r"\|")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", " ")
        )

    source_fields = {
        "page": "Source p.",
        "first_page": "First · Source p.",
        "profile_page": "Profile · Source p.",
        "companion_profile_page": "Companion profile · Source p.",
        "delegation_page": "Delegation · Source p.",
        "class_one_delegation_page": "Class one delegation · Source p.",
        "compulsory_scenario_pages": "Compulsory encounters · Source pp.",
        "category_order_by_first_roster_page": "Category order by first roster · Source pp.",
        "fixed_first_roster_page": "Fixed first roster · Source p.",
        "fixed_fifth_roster_page": "Fixed fifth roster · Source p.",
        "free_choice_template_page": "Free choice template · Source p.",
        "eligible_lists_by_founding_profile_page": "Eligible lists by founding profile · Source pp.",
    }

    def field_label(key):
        return source_fields[key] if key in source_fields else inline(key)

    def inline(v):
        if v is None:
            return "—"
        if isinstance(v, bool):
            return "Yes" if v else "No"
        if isinstance(v, str):
            if v == "base_times_1_25_round_up_to_5":
                return "Base price × 1.25, rounded up to a multiple of 5"
            if v == "2d6_times_10":
                return "2D6 × 10"
            return (
                ref(v)
                if v in paths
                else safe(words(v) if re.fullmatch("[a-z0-9]+(_[a-z0-9]+)+", v) else v)
            )
        if isinstance(v, dict):
            return (
                " · ".join(f"{field_label(k)} = {inline(val)}" for k, val in v.items())
                or "∅"
            )
        if isinstance(v, list):
            return (
                ", ".join(
                    ("(" + inline(x) + ")")
                    if isinstance(x, (dict, list))
                    else inline(x)
                    for x in v
                )
                or "∅"
            )
        return str(v)

    def table(headers, rows):
        return (
            "\n".join(
                [
                    "| " + " | ".join(headers) + " |",
                    "| " + " | ".join("---" for h in headers) + " |",
                ]
                + ["| " + " | ".join(row) + " |" for row in rows]
            )
            + "\n"
        )

    def detail(v):
        if isinstance(v, list):
            v = {str(i): x for i, x in enumerate(v, 1)}
        if not isinstance(v, dict):
            return inline(v)
        # Show records as a grid when their columns fit on a page.
        if len(v) > 1 and all(isinstance(x, dict) for x in v.values()):
            keys = list(dict.fromkeys(k for z in v.values() for k in z))
            if 0 < len(keys) <= 12 and all(
                len(inline(z.get(k))) < 470 for z in v.values() for k in keys
            ):
                return table(
                    ["Entry"] + [source_fields.get(k, title(k)) for k in keys],
                    [
                        [inline(k)]
                        + [inline(z.get(h)) if h in z else "·" for h in keys]
                        for k, z in v.items()
                    ],
                )
        lines = []
        simple = []

        def flush():
            if simple:
                lines.append(table(["Field", "Value"], simple))
                simple.clear()

        for k, x in v.items():
            if isinstance(x, (dict, list)) and len(inline(x)) > 430:
                flush()
                lines.extend(["**" + field_label(k) + "**", detail(x)])
            else:
                simple.append([field_label(k), inline(x)])
        flush()
        return "\n\n".join(lines)

    rating_fields = {
        "movement_allowance": "Movement (inches)", "contact_accuracy": "Contact accuracy",
        "ranged_accuracy": "Ranged accuracy", "strength": "Strength", "resistance": "Resistance",
        "reserve_points": "Wound reserve", "reflex": "Reflex", "attack_count": "Attacks",
        "command": "Command", "composure": "Composure", "resolve": "Resolve", "reasoning": "Reasoning",
    }
    target_ratings = {"contact_accuracy", "ranged_accuracy", "reflex", "command", "composure",
                      "resolve", "reasoning"}
    rating_aliases = {"movement": "movement_allowance", "attacks": "attack_count"}

    def profile_values(ratings):
        values = {rating_aliases.get(k, k).removeprefix("t."): v for k, v in ratings.items()}
        if values.keys() != rating_fields.keys():
            raise ValueError(f"Unexpected unit profile fields: {list(values)}")
        return [inline(values[k]) + ("+" if k in target_ratings and values[k] is not None else "")
                for k in rating_fields]

    def single_profile(ratings):
        values = profile_values(ratings)
        attributes = list(rating_fields.values())
        # Read down each attribute/value pair to follow the standard profile order.
        rows = [[attributes[i], values[i], attributes[i + 6], values[i + 6]] for i in range(6)]
        return "**Unit profile**\n\n" + table(
            ["Attribute", "Rating", "Attribute (continued)", "Rating"], rows).rstrip()

    def grouped_profiles(members, detail_label, counts=None):
        rating_key = "ratings" if "ratings" in next(iter(members.values())) else "attributes"
        values = [profile_values(member[rating_key]) for member in members.values()]
        rows = [[label, *numbers] for label, *numbers in zip(rating_fields.values(), *values, strict=True)]
        if counts is not None:
            rows.append(["Members in crew", *(inline(counts[role]) for role in members)])
        groups = [table(["Attribute", *map(title, members)], rows).rstrip()]
        for role, member in members.items():
            fields = {k: v for k, v in member.items() if k != rating_key}
            groups += ["**" + title(role) + " " + detail_label + "**", detail(fields)]
        return "\n\n".join(groups)

    def attack_profiles(rule_id, modes):
        fields = {"source_row", "short_range_inches", "long_range_inches", "short_hit_modifier",
                  "long_hit_modifier", "strength", "penetration", "damage", "ammo_target", "properties"}
        extra_labels = {"rapid_fire_dice": "Variable-hit dice", "area_diameter_inches": "Diameter (inches)",
                        "source_table": "Source table", "source_table_row": "Table row",
                        "unresolved_property_count": "Unresolved properties"}
        extras = [k for k in extra_labels if any(k in mode for mode in modes.values())]
        ratings, effects = [], []
        for mode, row in modes.items():
            if not fields <= row.keys() or row.keys() - fields - extra_labels.keys():
                raise ValueError(f"Unmapped attack profile fields in {mode}: {row.keys()}")
            identity = [title(mode), str(row["source_row"])]
            bands = []
            for band in ("short", "long"):
                limit = row[f"{band}_range_inches"]
                if isinstance(limit, dict):
                    distance = f'{limit["user_strength_multiplier"]} × strength'
                else:
                    distance = inline(limit) + ("″" if type(limit) is int else "")
                bands.append(f'{distance} ({row[f"{band}_hit_modifier"]:+})')
            strength = row["strength"]
            if isinstance(strength, dict):
                modifier = strength["user_modifier"]
                strength = f"Bearer {modifier:+}" if modifier else "Bearer"
            save = row["penetration"]
            supply = row["ammo_target"]
            ratings.append([*identity, *bands, inline(strength), f"{save:+}" if save > 0 else str(save),
                            inline(row["damage"]), f"{supply}+" if type(supply) is int else inline(supply)])
            effects.append([*identity, inline(row["properties"]),
                            *(inline(row[k]) if k in row else "·" for k in extras)])
        caption = f'**{source_citation(rules_by_id[rule_id]["pages"])}**\n\n'
        return (caption + table(["Mode", "Source row", "Short (hit)", "Long (hit)", "Strength", "Save modifier", "Damage", "Supply"],
                      ratings) + "\n" + caption +
                table(["Mode", "Source row", "Properties and rulings", *(extra_labels[k] for k in extras)], effects))

    def parameter_table(key, parameters, editorial):
        if key.startswith("m.profile_catalogue_"):
            return attack_profiles(key, parameters)
        if re.fullmatch(r"m\.roster_standard_[a-f]_profiles", key):
            roles = ["commander", "deputy", "line member", "trainee"]
            ratings = {
                "cost": "Recruitment cost", "move_inches": "Movement (inches)",
                "contact_target": "Contact accuracy", "ranged_target": "Ranged accuracy",
                "strength": "Strength", "resistance": "Resistance", "reserve": "Wound reserve",
                "initiative_target": "Reflex", "attack_count": "Attack count",
                "command_target": "Command", "composure_target": "Composure",
                "resolve_target": "Resolve", "reasoning_target": "Reasoning",
            }
            rows = []
            for field, label in ratings.items():
                suffix = "+" if field.endswith("_target") else ""
                rows.append([label, *(inline(parameters[role][field]) + suffix for role in roles)])
            kit = []
            for role in roles:
                profile = parameters[role]
                if role == "trainee":
                    limits = profile["equipment_restrictions"]
                    note = (f"Weapons: {inline(limits['weapon_categories'])}. "
                            f"Other equipment: {inline(limits['equipment_categories'])}. "
                            f"Maximum cost per item before first advancement: "
                            f"{limits['item_cost_cap_before_first_campaign_advancement']}.")
                elif role == "line member":
                    note = " ".join(rules_by_id[key]["exceptions"])
                else:
                    note = f"All weapon types. Free primary skills: {profile['free_primary_skills']}."
                kit.append([title(role), inline(profile["starting_protection"]), note])
            return "\n\n".join([
                table(["Attribute", *map(title, roles)], rows).rstrip(),
                table(["Role at founding", "Included protection", "Founding choices and limits"], kit),
            ])
        if key == "m.legacy_box_scenario_rules":
            sections = []
            for name, sequence in parameters.items():
                number = name.removeprefix("boxed_")
                sections.extend([f"##### Historical boxed encounter {number}", detail(sequence)])
            return "\n\n".join(sections)
        if key == "m.legacy_box_diagram":
            sections = []
            for name, layout in parameters["layouts"].items():
                number = name.removeprefix("boxed_")
                sections += [anchor("boxed-layout-" + number), "##### Boxed layout " + number, detail(layout)]
            return "\n\n".join(sections)
        if key.startswith("m.assistance_table_"):
            family = key.removeprefix("m.assistance_table_").capitalize()
            rows = []
            for outcome in parameters["outcomes"]:
                low, high = outcome["minimum"], outcome["maximum"]
                if high is None:
                    roll = f"{low}+"
                elif low == high:
                    roll = str(low)
                else:
                    roll = f"{low}–{high}"
                rows.append([
                    roll,
                    f"**{title(outcome['outcome'])}.** {outcome['description']}",
                    inline(outcome["parameters"]),
                ])
            caption = f"**{family} assistance outcomes by modified 2D6 total**"
            return caption + "\n\n" + table(["Modified total", f"{family} assistance effect", "Parameters"], rows)
        if key == "m.companion_skill_access":
            groups = parameters["d3_by_group"]
            rows = [
                [str(i + 1)]
                + [
                    " and ".join(ref(effect) for effect in skills[choices[i]])
                    for choices in groups.values()
                ]
                for i in range(3)
            ]
            return table(["D3", *map(title, groups)], rows)
        if key == "m.tile_ranked_cards":
            hands = {
                "general_chosen": "Each side may choose two general cards",
                "asymmetric": "Attacker may choose two eligible cards, defender draws two randomly",
                "eligible_chosen": "Each side may choose two eligible cards",
            }
            return table(
                ["Starting hand", "Encounters using this procedure"],
                [
                    [hand, ", ".join(map(words, parameters[group])).capitalize()]
                    for group, hand in hands.items()
                ],
            ).rstrip()
        if key in {"m.minor_editorial_profile", "m.minor_ordinary_profile"}:
            profiles = parameters["profiles"]
            names = iter(editorial.get("profile_names", ()))
            columns = ["Move (inches)", "Contact", "Ranged", "Strength", "Resistance", "Wounds",
                       "Reflex", "Attacks", "Command", "Composure", "Resolve", "Reasoning"]
            rows = []
            for page, entries in parameters["source_order"].items():
                for entry in entries:
                    label = next(names) if "profile_names" in editorial else title(entry)
                    rows.append([page, label, *profile_values(profiles[entry]["ratings"])])
            matrix = table(["Source p.", "Profile", *columns], rows).rstrip()
            if "profile_use" in editorial:
                return "\n\n".join([editorial["profile_intro"], matrix, *editorial["profile_use"]])
            sections = [matrix]
            for entry, profile in profiles.items():
                rest = {k: v for k, v in profile.items() if k != "ratings"}
                sections += ["**" + title(entry) + " · attacks and protection**", detail(rest)]
            return "\n\n".join(sections)
        members = parameters.get("members")
        if isinstance(members, dict) and members and all(
            isinstance(member, dict) and ("ratings" in member or "attributes" in member)
            for member in members.values()
        ):
            remaining = {k: v for k, v in parameters.items() if k not in {"members", "counts"}}
            matrix = grouped_profiles(members, "equipment and skills", parameters.get("counts"))
            return matrix + ("\n\n" + detail(remaining) if remaining else "")
        if parameters and all(isinstance(v, dict) and "ratings" in v for v in parameters.values()):
            return grouped_profiles(parameters, "profile details")
        # The same unit profile occurs in contract hires, auxiliaries, envoys and an encounter.
        for field in ("attributes", "ratings", "profile", "suggested_profile"):
            profile = parameters.get(field)
            if not isinstance(profile, dict):
                continue
            if "contact_accuracy" in profile or "t.contact_accuracy" in profile:
                remaining = {k: v for k, v in parameters.items() if k != field}
                return single_profile(profile) + "\n\n" + detail(remaining)
            if field == "profile" and "attributes" in profile:
                remaining = dict(parameters)
                remaining[field] = {k: v for k, v in profile.items() if k != "attributes"}
                return single_profile(profile["attributes"]) + "\n\n" + detail(remaining)
        return detail(parameters)

    def pages(ps):
        return ", ".join(str(p) for p in ps)

    def source_citation(page_numbers):
        if len(page_numbers) == 1:
            return f"Source p. {page_numbers[0]}"
        first, last = page_numbers[0], page_numbers[-1]
        if page_numbers == list(range(first, last + 1)):
            return f"Source pp. {first}–{last}"
        return "Source pp. " + pages(page_numbers)

    def links(v):
        return " · ".join(ref(k) for k in v)

    def slot(n):
        return f"topic-{n}"

    cards = load("tactical-cards")["cards"]
    cards_by_rule = collections.defaultdict(list)
    for card in cards:
        cards_by_rule[card["rule"]].append(card)

    def card_eligibility(card):
        deck = title(card["deck"])
        return f"{deck} · {card['board']} board" if card.get("board") else deck

    def card_source(copies):
        rows = ", ".join(str(card["row"]) for card in copies)
        unit = "rows" if len(copies) > 1 else "row"
        card = copies[0]
        affiliation = rules_by_id[card["rule"]].get("parameters", {}).get("affiliation_key")
        deck = card_eligibility(card)
        if affiliation:
            deck += f" · affiliation key {affiliation}"
        return f"{deck} · Source p. {card['page']}, {unit} {rows}"

    def card_specification(card, conditions, parameters):
        # Only remove exact statements whose information the eligibility line supplies.
        deck = card["deck"]
        affiliation = parameters.get("affiliation_key")
        redundant = {
            "The matching general tactical card is available.",
            "The corresponding tactical card is available.",
            "The participant has the corresponding general tactical card.",
            "The participant plays the corresponding general tactical card.",
            "The participant holds and plays this general tactical card.",
            "The participant has the corresponding affiliation-restricted tactical card.",
            "The holder has access to the matching affiliation-specific card.",
            "The player holds the matching compensation card.",
            "The side holds the applicable compensation card.",
            f"The player holds this card from restricted deck {deck}.",
        }
        if deck.startswith("roster_"):
            number = int(deck.removeprefix("roster_"))
            redundant.add(f"The side has access to the restricted deck for the roster on page {number} and holds this card.")
        if affiliation:
            redundant.add(f"The participant holds this card for restricted affiliation {affiliation}.")
        if board := card.get("board"):
            redundant.add(f"Use the {board} board format.")
            if board == "walled":
                redundant.add("Use the walled tile format.")
        remaining_conditions = [
            clause for condition in conditions for clause in re.split(r"(?<=\.) ", condition)
            if clause not in redundant
        ]
        recorded = {"restricted_roster": deck, "source_row": card["row"],
                    "affiliation_key": affiliation, "board_format": board}
        if board == "walled":
            recorded["walled_only"] = True
        return remaining_conditions, {
            key: value for key, value in parameters.items()
            if key not in recorded or recorded[key] != value
        }

    def book_ref(rule, label=None):
        return f'[{label or labels[rule]}]({chapter_filename(paths[rule])}#{rule} "Book page")'

    def hazard_label(card):
        kind = card["arguments"]["kind"]
        profiles = rules_by_id[card["rule"]]["parameters"]["marker_profile_by_kind"]
        return labels[profiles[kind]].removesuffix(" profile")

    def card_finder():
        windows = edition["card_play_windows"]
        groups = [rule for window in windows for rule in window["rules"]]
        if collections.Counter(groups) != collections.Counter(cards_by_rule.keys()):
            raise ValueError("Assign every tactical card procedure to one play window")
        parts = [
            anchor("topic-card-windows"), "## Find a card by play window",
            "Use the finder for a card you hold. Read its trigger, then follow the effect for targets, checks and duration. The deck column includes any printed board restriction. A roster number identifies the first source page of that roster’s rules.",
            " · ".join(
                f'[{window["heading"]}](#{window["anchor"]} "Book page")'
                for window in windows
            ),
        ]
        for window in windows:
            rows = []
            for rule in window["rules"]:
                copies = cards_by_rule[rule]
                timing = rules_by_id[rule]["timing"].rstrip(".")
                condition = edition["rule_notes"].get(rule, {}).get("finder_condition")
                if condition:
                    timing += ". " + condition
                if rule == "m.card_place_carried_hazard":
                    rows.extend(
                        [timing, book_ref(rule, hazard_label(card)), card_eligibility(card)]
                        for card in copies
                    )
                else:
                    rows.append([timing, book_ref(rule), card_eligibility(copies[0])])
            parts += [
                anchor(window["anchor"]), "### " + window["heading"],
                table(["Play window", "Card effect", "Eligible deck"], rows),
            ]
        return parts

    for number, c in enumerate(list(chapters)[:9], 1):
        section_starts = [n for n, r in ranges_by_start.items() if r["section"] == c]
        parts = list(edition["chapters"][f"{number:02}"])
        if c == "VIII":
            parts += card_finder()
        for n in section_starts:
            topic = edition["topics"][str(n)]
            parts += [
                anchor(slot(n)),
                "## " + topic["heading"],
                *topic["discussion"],
            ]
            if n != 426:
                parts.append("### Specification")
            parts += topic["specification_intro"]
            rule_order = topic["rules"]
            if n == 426:
                restricted = [card for card in cards if card["deck"].startswith("roster_")]
                rule_order = [card["rule"] for card in restricted]
                if set(rule_order) - {"m.card_place_carried_hazard"} != set(topic["rules"]):
                    raise ValueError("Restricted card subsections and chapter outline disagree")
                decks = list(dict.fromkeys(card["deck"] for card in restricted))
                parts.append(" · ".join(
                    f'[{title(deck)}](#cards-{deck.replace("_", "-")} "Book page")'
                    for deck in sorted(decks)
                ))
                current_deck = None
            primary = set()
            for entry_index, k in enumerate(rule_order):
                if n == 426:
                    card = restricted[entry_index]
                    deck = card["deck"]
                    if deck != current_deck:
                        current_deck = deck
                        parts += [
                            anchor("cards-" + deck.replace("_", "-")),
                            "### " + title(deck),
                        ]
                    if k not in topic["rules"]:
                        parts += [
                            "#### " + hazard_label(card), card_source([card]),
                            "Assign this card at setup. Use the "
                            + book_ref(k, "carrier’s placement action") + " for its timing and cost.",
                        ]
                        continue
                r = rules_by_id[k]
                primary.add(k)
                extras = edition["rule_notes"].get(k, {})
                qualified = audits[k]["mechanical"] == "source_ambiguity"
                parts += [
                    anchor(k),
                    "#### " + r["label"],
                    f"`{k}` · {source_citation(r['pages'])}",
                    *([card_source(cards_by_rule[k])] if c == "VIII" else []),
                    *extras.get("introduction", ()),
                    f"**When** — {r['timing']}  \n**Actor** — {ref(r['actor'])}",
                ]
                conditions = r["conditions"]
                parameters = r.get("parameters", {})
                if c == "VIII":
                    conditions, parameters = card_specification(cards_by_rule[k][0], conditions, parameters)
                if conditions:
                    parts += ["**Applies when** — " + " ".join(conditions)]
                for key, lab in [
                    ("choice", "Choice"),
                    ("check", "Check"),
                    ("effect", "Result"),
                ]:
                    if r.get(key):
                        label = "Result · qualified ruling" if key == "effect" and qualified and not r["exceptions"] else lab
                        parts += ["**" + label + "** — " + r[key]]
                if r["exceptions"]:
                    heading = "Qualified ruling · exceptions and limits" if qualified else "Exceptions and limits"
                    parts += [
                        f"**{heading}**\n\n"
                        + "\n".join("- " + s for s in r["exceptions"])
                    ]
                if k in notes:
                    parts += [
                        "**Compilation interpretation** — " + notes[k]["explanation"]
                    ]
                if parameters:
                    parts.append(parameter_table(k, parameters, extras))
                if extras.get("example"):
                    parts.append(extras["example"])
                if r.get("lookup_table"):
                    parts += [
                        "Use the [skill lookup tables]("
                        + chapter_filename("B")
                        + "#skills)."
                    ]
                if r["context"].startswith("optional_"):
                    parts += ["*Optional rule.*"]
                if r["refs"]:
                    parts += ["**Related rules** — " + links(r["refs"])]
            shared = sorted(
                {
                    k
                    for k in ledger
                    if k.startswith("m.")
                    and k not in primary
                    and any(range_start[p] == n for p, i in ledger[k])
                },
                key=lambda k: labels[k],
            )
            if shared:
                parts += [
                    "**Procedures specified elsewhere**\n\n"
                    + " · ".join(ref(k) for k in shared)
                ]
        write_chapter(c, "\n\n".join(parts))
    register = list(edition["chapters"]["10"])
    rows = []
    for entry in edition["revision_register"]:
        if entry["revision"]:
            rows.append([entry["revision"], entry["summary"]])
        else:
            register += [table(["Source revision", "Recorded change"], rows),
                         "### Compiler handover", entry["summary"]]
            rows = []
    register.append(table(["Source revision", "Recorded change"], rows))
    write_chapter("X", "\n\n".join(register))
    term_entries = sorted(terms, key=lambda entry: labels[entry["id"]])
    relationship_entries = sorted(relationships, key=lambda entry: labels[entry["id"]])

    def first_entries_by_letter(entries):
        first_entries = {}
        for entry in entries:
            entry_id = entry["id"]
            first_entries.setdefault(labels[entry_id][0].upper(), entry_id)
        return first_entries

    def glossary_link(entry_id):
        return f'[{labels[entry_id]}](#{entry_id} "Book page")'

    def glossary_citation(entry):
        return f"`{entry['id']}` · " + source_citation(entry["pages"])

    first_terms = first_entries_by_letter(term_entries)
    first_relationships = first_entries_by_letter(relationship_entries)
    parts = [
        "Use **Terms** to look up a definition. Use **Relationships** to see who or what takes part and how many can fill each role.",
        "## Find an entry",
        "Choose the first letter of the entry’s name. Each column points to the first entry under that letter. A dash means the list has no entry there.",
        table(
            ["Initial", "Terms", "Relationships"],
            [
                [
                    letter,
                    glossary_link(first_terms[letter]) if letter in first_terms else "—",
                    glossary_link(first_relationships[letter]) if letter in first_relationships else "—",
                ]
                for letter in sorted(first_terms.keys() | first_relationships.keys())
            ],
        ),
        "## Terms",
    ]
    for r in term_entries:
        parts += [
            '<section class="glossary-entry">',
            anchor(r["id"]),
            "### " + r["label"],
            r["description"],
            glossary_citation(r),
            "</section>",
        ]
    parts += [
        "## Relationships",
        "Read the roles together for one instance of the relationship. The same unit can take part again in a later instance. Follow a participant or object to its glossary definition.",
    ]
    role_counts = {
        "1": "Exactly 1", "0..1": "0 or 1", "0..2": "0 to 2",
        "0..*": "0 or more", "1..*": "1 or more",
    }
    for r in relationship_entries:
        parts += [
            '<section class="glossary-entry">',
            anchor(r["id"]),
            "### " + labels[r["id"]],
            r["description"],
            table(
                ["Role", "Participant or object", "Per instance"],
                [
                    [words(z["role"]), glossary_link(z["term"]), role_counts[z["cardinality"]]]
                    for z in r["roles"]
                ],
            ),
            glossary_citation(r),
            "</section>",
        ]
    write_chapter("A", "\n\n".join(parts))
    ss = load("skill-sets")
    access_rows = []
    for role, rule, label in [
        ("commander", "m.patrol_skill_matrix", "Patrol commander"),
        ("deputy", "m.ranked_roster_skill_groups", "Four-rank roster deputy"),
    ]:
        matrix = rules_by_id[rule]
        tier = matrix["parameters"][role]["command"]
        access_rows.append([
            title(role), title(ss["role_access"][role]["command"]),
            book_ref(rule, label) + " lists " + tier + ".", pages(matrix["pages"]),
        ])
    parts = [
        anchor("skills"),
        "## Skill selection",
        "Check the unit’s affiliation, role and purchase for eligible groups. For a chosen skill, select an entry. "
        "For a random skill, declare the group before rolling a D6. Reroll duplicates. In two-market and "
        "changing-resource campaigns, also reroll skills the unit cannot use. "
        + book_ref("m.skill_access_draw", "Skill acquisition") + ".",
        "**Command group access**",
        table(["Unit role", "General access", "Conflicting roster entry", "Source pp."], access_rows),
        "For either conflicting roster entry, agree which access tier applies and record it before selecting a skill. "
        "The extended groups are " + " and ".join(ss["extended_groups"]) + ". " + source_citation(ss["lookup_pages"]) + ".",
        "Read all effects for the selected face as one skill. "
        + book_ref("m.skill_draw_outcomes", "Die-face procedure")
        + '. For physical card copies, turn to [Card decks](#card-decks "Book page").',
    ]
    def lookup_navigation(label, names):
        links = " · ".join(
            f'<a href="#{name.replace("_", "-")}">{escape(title(name))}</a>' for name in names
        )
        return f'<nav class="topics" aria-label="{label}">{links}</nav>'

    parts.append(lookup_navigation("Skill groups", ss["groups"]))
    for name, entries in ss["groups"].items():
        rows = []
        for entry in entries:
            effect = " · ".join(book_ref(rule) for rule in entry["refs"])
            if alternate := entry.get("scarcity_replaces_refs"):
                effect = "**Ordinary** — " + effect + ". **Scarcity campaign instead** — " + " · ".join(
                    book_ref(rule) for rule in alternate
                ) + "."
            rows.append([str(entry["face"]), effect, str(entry["effect_page"])])
        parts += [
            "### " + title(name),
            table(["Face", title(name) + " skill effect", "Source p."], rows),
        ]
    deck_order = list(dict.fromkeys(card["deck"] for card in cards))
    parts += [
        "## Card decks",
        "Read each row as one physical copy. Keep repeated effects when building the deck. "
        "Match the source page and row to identify the copy. A dash means the card list gives no board restriction. "
        "Follow the effect for its eligibility and timing, or "
        '[find a card by play window](08-tactical-cards.md#topic-card-windows "Book page").',
        lookup_navigation("Card decks", sorted(deck_order, key=lambda name: (name != "general", name))),
    ]
    for deck in deck_order:
        rows = []
        for card in cards:
            if card["deck"] != deck:
                continue
            rule = card["rule"]
            label = hazard_label(card) if rule == "m.card_place_carried_hazard" else None
            rows.append([
                f"{card['page']}, {card['row']}",
                title(card["board"]) if card.get("board") else "—",
                book_ref(rule, label),
            ])
        parts += [
            "### " + title(deck),
            table(["Source p., row", "Board limit", title(deck) + " effect"], rows),
        ]
    write_chapter("B", "\n\n".join(parts))
    sc = sorted(
        (
            r
            for f in CORPUS_DIR.glob("*encounter*.json")
            for r in json.loads(f.read_text())["encounters"]
        ),
        key=lambda r: r["pages"],
    )
    encounter_names = {r["id"]: title(r["id"].split(".")[1]) for r in sc}
    finder = " · ".join(
        f'<a href="#{key.split(".")[1].replace("_", "-")}">{encounter_names[key]}</a>'
        for key in sorted(encounter_names)
    )
    parts = [
        "Find the agreed encounter by name. The finder gives Book pages. Complete its numbered setup steps. During play, use each procedure when its trigger occurs. Check the stopping condition at the stated time, then determine the winner and settle any campaign awards.",
        f'<nav class="topics" aria-label="Encounters by name">{finder}</nav>',
    ]

    # Some records give a window under timing and the actual stop condition
    # under check or effect. Bring them together for the at-table question.
    empty_at_round_end = "At round end, stop if either side has no units on the board."
    sole_at_round_start = "At round start, stop if exactly one side has units on the board."
    stop_cues = {
        "m.tile_score_end": empty_at_round_end,
        "m.cross_ambush_end": empty_at_round_end,
        "m.container_end": empty_at_round_end,
        "m.raid_result": empty_at_round_end + " Voluntary defender withdrawal gives the attacker victory.",
        "m.border_result": empty_at_round_end + " Voluntary withdrawal gives the opponent victory.",
        "m.rescue_result": empty_at_round_end + " Voluntary defender withdrawal gives the attacker victory.",
        "m.holdout_result": empty_at_round_end + " Check the defender’s position at the start of round seven.",
        "m.crowd_result": "At round end, stop if either crew is absent. Bystanders belong to neither crew.",
        "m.narrow_survivor_result": empty_at_round_end,
        "m.vault_end": "Stop if either side is empty at round end, or immediately if one side voluntarily fails morale and flees.",
        "m.protected_result": "Stop on extraction or casualty removal of the protected unit, on voluntary defending withdrawal followed by flight, or if either side is empty at round end.",
        "m.injured_search_result": "Stop immediately if the injured unit escapes or becomes a casualty. Otherwise stop if either side is empty at round end.",
        "m.infiltrator_result": "At round end, stop if either ordinary side is empty or the revealed independent unit has left the board.",
        "m.course_end": "Stop immediately if an attacker opens the objective container, or at round start if every member of either crew has been removed as a casualty.",
        "m.edge_extract_result": empty_at_round_end,
        "m.three_site_result": "Stop immediately when the third distinct site triggers. Otherwise stop if either side is empty at round end.",
        "m.spreading_area_result": "At final-phase start, stop at nine or more markers. At round end, stop if either side is empty.",
        "m.bridge_result": empty_at_round_end + " After round three, exclusive presence within 12 inches of the bridge centre also ends the battle.",
        "m.recruit_result": "Continue while both sides have units on the board. Check presence during play.",
        "m.landmark_contest_result": rules_by_id["m.landmark_contest_result"]["check"],
        "m.rolling_board_result": sole_at_round_start + " Otherwise stop at the end of round nine. Agree how the opening check interacts with the attacker’s delayed entry.",
        "m.counter_end": "Stop after resolving the terminal counter result. At round start, stop if exactly one side has units on the board.",
        "m.offering_result": sole_at_round_start + " Otherwise stop at the end of round nine.",
        "m.compulsory_end": sole_at_round_start,
        "m.conference_result": "At round end, stop if exactly one side has units on the board.",
        "m.arena_result": "Stop immediately when only one deputy remains. If every deputy is a casualty, stop at round end.",
        "m.external_end": sole_at_round_start + " Otherwise stop at the end of round nine.",
        "m.temporary_arms_result": "At round end, stop if exactly one side still has units on the board.",
        "m.collapse_end": "Stop when the expanding area covers the whole board, or at round start if exactly one side has units present.",
        "m.single_scout_end": "Stop at round end if exactly one side has units on the board. Otherwise finish round ten.",
    }

    def sequence_rule(encounter, rule):
        procedure = book_ref(rule)
        settings = encounter["arguments"].get(rule, {})
        if settings:
            values = ", ".join(f"{words(k)} = {inline(v)}" for k, v in settings.items())
            procedure += f" ({values})"
        return procedure

    def ending_details(rule):
        # Preserve checks that define the operands in the outcome (for example
        # which containers to compare), and retain unresolved cases verbatim.
        return " ".join(
            text for text in (rule["choice"], rule["check"], rule["effect"]) if text
        )

    def add_exceptions(procedure, rule):
        return "<br>".join([procedure, *rules_by_id[rule]["exceptions"]])

    for r in sc:
        name = encounter_names[r["id"]]
        rows = []
        for field, stage in [("setup", "Setup"), ("during_battle", "During play")]:
            for number, rule in enumerate(r[field], 1):
                rows.append([f"{stage} {number}", sequence_rule(r, rule)])
        verdict = r["ending"][-1]
        stop = r["ending"][0]
        closing = rules_by_id[stop]
        when = stop_cues.get(stop, closing["timing"])

        for rule in r["ending"][:-1]:
            when += " " + ending_details(rules_by_id[rule]) + " " + sequence_rule(r, rule)
            when = add_exceptions(when, rule)
        ruling = ending_details(rules_by_id[verdict]) + " " + sequence_rule(r, verdict)
        # These qualifications change the stopping test itself.
        if verdict in {"m.vault_end", "m.rolling_board_result"}:
            when = add_exceptions(when, verdict)
        else:
            ruling = add_exceptions(ruling, verdict)
        rows.extend([["When to stop", when], ["How to decide the winner", ruling]])
        awards = [
            f"{n}. {sequence_rule(r, rule)}" for n, rule in enumerate(r["campaign_rewards"], 1)
        ]
        if awards:
            label = "Campaign awards and retained items" if "m.harvest_consume" in r["campaign_rewards"] else "Campaign awards"
            records = [label, *awards]
            if stop in {"m.tile_score_end", "m.presence_end"}:
                points = rules_by_id[r["during_battle"][0]]["effect"]
                records.insert(0, f"{points} Record each departure as flight or a casualty.")
            if stop == "m.presence_end":
                records.insert(1, "If the points leader differs from the battle winner, record which side receives the higher income and the command experience bonus.")
            rows.append(["What else to record", "<br>".join(records)])
        citation = source_citation(r["pages"])
        parts += [
            "## " + name,
            table(["Stage", f"{name} · {citation}"], rows),
        ]
    write_chapter("C", "\n\n".join(parts))
    b = load("battle-slice")
    setup = b["setup"]
    board = setup["board"]
    weapon, armour = setup["loadout"]
    attack = rules_by_id[weapon]["parameters"]
    save = rules_by_id[armour]["parameters"]
    targets = {"t.contact_accuracy", "t.ranged_accuracy", "t.reflex", "t.command",
               "t.composure", "t.resolve", "t.reasoning"}

    def rulings(ids):
        return " · ".join(book_ref(k) for k in ids)

    parts = [
        b["purpose"],
        'To reproduce the result, set up both crews, [deploy them](#deployment "Book page"), then follow the [fixed replay](#fixed-replay "Book page"). '
        'For a fresh game with the same position, use the [play sequence](#play-sequence "Book page") with your own choices and rolls.',
        "## Set up the crews",
        setup["rosters"],
        f"Number each side’s units {setup['unit_numbers'][0]}–{setup['unit_numbers'][-1]}. "
        f"Each unit costs {setup['unit_value']} currency and each crew is worth {setup['crew_value_per_side']}. "
        + setup["status"],
        "**Shared unit profile**",
        table(["Rating", "Value"], [
            [book_ref(k), f"{value} inches" if k == "t.movement_allowance" else
             str(value) + ("+" if k in targets else "")]
            for k, value in setup["unit_profile"].items()
        ]),
        f"**Ranged item.** Through {attack['short_max_in']} inches, apply {attack['short_accuracy']:+} to hit. "
        f"Beyond that distance through {attack['long_max_in']} inches, the modifier is {attack['long_accuracy']}. "
        f"Strength {attack['strength']}, penetration {attack['penetration']}, damage {attack['damage']}. "
        f"Supply target {attack['supply_target']}+. {book_ref(weapon)} · {book_ref(attack['reload_rule'])}.",
        f"**Protection.** Save on {save['ordinary_target']}+ against an ordinary hit or {save['area_target']}+ "
        f"against a circular or projected area marker, before modifiers. {book_ref(armour)}.",
        "**Cards per side.** " + setup["card_choices"] + " " + " · ".join(
            f"{book_ref(rule)} (`{copy}`)" for rule, copy in
            zip(setup["cards_per_side"], setup["chosen_card_copies"], strict=True)
        ),
        source_citation(setup["pages"]) + ".",
        anchor("deployment"), "## Deploy the crews",
        "Measure from the lower-left corner of the plan. The x-coordinate increases to the right and y increases upward.",
        "**Board**",
        table(["Field", "Value"], [
            ["Board dimensions", f"{board['width_in']} × {board['depth_in']} inches"],
            ["Dividing line", f"x = {board['divider_x_in']} inches"],
            ["Base diameter", f"{board['base_diameter_in']} inch"],
            ["Facing at deployment", inline(board["facing"])],
        ]),
        "**Base centres from the lower-left corner, in inches**",
        table(["Unit pair", "Side A · x", "Side B · x", "Shared y"], [
            [f"A{number} and B{number}", str(board["base_center_x_in"]["A"]),
             str(board["base_center_x_in"]["B"]), str(y)]
            for number, y in zip(setup["unit_numbers"], board["base_center_y_in_for_unit_numbers"], strict=True)
        ]),
        "**Objective centres from the same corner, in inches**",
        table(["Objective", "x", "y"], [[str(i), str(x), str(y)]
              for i, (x, y) in enumerate(board["objective_container_centers_in"], 1)]),
        board["geometry"],
        anchor("fixed-replay"), "## Replay the fixed battle",
        "Use the stated decisions and dice in order. Check the board against the recorded result after each step.",
    ]
    for r in b["worked_play"]:
        if "B_end_morale_if_retested" in r.get("dice", {}):
            parts.append("**Predict the verdict.** Side B has left the board. At what point can side A claim the win?")
        parts += ["### " + r["when"], r["choice"]]
        dice = r.get("dice", {})
        if "per_shot" in dice:
            shared = dice["per_shot"]
            parts += ["**Fixed rolls for the five attacks**", table(
                ["Target", *map(title, shared), "Injury"],
                [[target, *map(str, shared.values()), str(injury)]
                 for target, injury in dice["injury_by_target"].items()],
            )]
        elif dice:
            names = {"B_morale": "Side B · morale", "B5_recovery": "B5 · recovery",
                     "B_flight_2d6": "Side B · six flight checks (2D6 each)",
                     "B_end_morale_if_retested": "Side B · end-phase morale, if retested"}
            parts += ["**Fixed rolls**", table(
                ["Roll", "Result"], [[names.get(k, title(k)), inline(v)] for k,v in dice.items()])]
        parts.append("**Board check.** " + r["expected"])
    parts += ['<section class="boundary-examples">', "## Boundary examples"]
    for r in b["boundary_checks"]:
        parts += [r["given"] + " " + r["expected"] + " " + rulings(r["refs"])]
    parts += ["</section>", anchor("play-sequence"), "## Play sequence",
              "Use these steps in order for a fresh game. The numbers beside the rulings give their Book pages."]
    for i, r in enumerate(b["procedure"], 1):
        links = " · ".join(
            f'<a href="{chapter_filename(paths[rule])}#{rule}">{escape(labels[rule])}</a>'
            for rule in r["refs"]
        )
        parts += [
            '<section class="play-step">', f"### {i}. {r['instruction']}",
            f'<nav class="topics" aria-label="Rulings for step {i}">{links}</nav>', "</section>",
        ]
    extra_refs = sorted({rule for step in b["worked_play"] for rule in step["refs"]} -
                        {rule for step in b["procedure"] for rule in step["refs"]})
    if extra_refs:
        parts += ["**Additional rulings used in the fixed replay**", rulings(extra_refs)]
    write_chapter("D", "\n\n".join(parts))
    (output_directory / "README.md").write_text("\n\n".join(edition["contents"]) + "\n")


if __name__ == "__main__":
    main()
