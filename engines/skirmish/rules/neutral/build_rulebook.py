"""Build the Markdown edition from the neutral rule collections and editorial discussions."""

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

    def write_chapter(c, s):
        (output_directory / chapter_filename(c)).write_text(
            "# " + display(c) + "\n\n[Contents](README.md)\n\n" + s.rstrip() + "\n"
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
                " · ".join(f"{inline(k)} = {inline(val)}" for k, val in v.items())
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
                    ["Entry"] + [title(k) for k in keys],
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
                lines.extend(["**" + inline(k) + "**", detail(x)])
            else:
                simple.append([inline(k), inline(x)])
        flush()
        return "\n\n".join(lines)

    def parameter_table(key, parameters, editorial):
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
        if key == "m.minor_editorial_profile":
            names = iter(editorial["profile_names"])
            columns = [
                "Move",
                "Contact",
                "Ranged",
                "Strength",
                "Resistance",
                "Wounds",
                "Reflex",
                "Attacks",
                "Command",
                "Composure",
                "Resolve",
                "Reasoning",
            ]
            fields = [
                "movement_allowance",
                "contact_accuracy",
                "ranged_accuracy",
                "strength",
                "resistance",
                "reserve_points",
                "reflex",
                "attack_count",
                "command",
                "composure",
                "resolve",
                "reasoning",
            ]
            rows = []
            for page, entries in parameters["source_order"].items():
                for entry in entries:
                    ratings = parameters["profiles"][entry]["ratings"]
                    values = [
                        inline(ratings[field])
                        + (
                            "+"
                            if i in (1, 2, 6, 8, 9, 10, 11)
                            and ratings[field] is not None
                            else ""
                        )
                        for i, field in enumerate(fields)
                    ]
                    rows.append([page, next(names), *values])
            return "\n\n".join(
                [
                    editorial["profile_intro"],
                    table(["Page", "Profile", *columns], rows).rstrip(),
                    *editorial["profile_use"],
                ]
            )
        return detail(parameters)

    def pages(ps):
        return ", ".join(str(p) for p in ps)

    def links(v):
        return " · ".join(ref(k) for k in v)

    def slot(n):
        return f"topic-{n}"

    for number, c in enumerate(list(chapters)[:9], 1):
        section_starts = [n for n, r in ranges_by_start.items() if r["section"] == c]
        parts = list(edition["chapters"][f"{number:02}"])
        for n in section_starts:
            topic = edition["topics"][str(n)]
            parts += [
                anchor(slot(n)),
                "## " + topic["heading"],
                *topic["discussion"],
                "### Specification",
                *topic["specification_intro"],
            ]
            primary = set()
            for k in topic["rules"]:
                r = rules_by_id[k]
                primary.add(k)
                extras = edition["rule_notes"].get(k, {})
                parts += [
                    anchor(k),
                    "#### " + r["label"],
                    *extras.get("introduction", ()),
                    f"**When** — {r['timing']}  \n**Actor** — {ref(r['actor'])}",
                ]
                if r["conditions"]:
                    parts += ["**Applies when** — " + " ".join(r["conditions"])]
                for key, lab in [
                    ("choice", "Choice"),
                    ("check", "Check"),
                    ("effect", "Result"),
                ]:
                    if r.get(key):
                        parts += ["**" + lab + "** — " + r[key]]
                if r["exceptions"]:
                    parts += [
                        "**Exceptions and limits**\n\n"
                        + "\n".join("- " + s for s in r["exceptions"])
                    ]
                if k in notes:
                    parts += [
                        "**Compilation interpretation** — " + notes[k]["explanation"]
                    ]
                if r.get("parameters"):
                    parts.append(parameter_table(k, r["parameters"], extras))
                if extras.get("example"):
                    parts.append(extras["example"])
                if r.get("lookup_table"):
                    parts += [
                        "Use the [skill lookup tables]("
                        + chapter_filename("B")
                        + "#skills)."
                    ]
                if audits[k]["mechanical"] == "source_ambiguity":
                    parts += [
                        "*Qualified ruling.* See the stated limits and the source pages below."
                    ]
                if r["context"].startswith("optional_"):
                    parts += ["*Optional rule.*"]
                if r["refs"]:
                    parts += ["**Related rules** — " + links(r["refs"])]
                parts += [f"`{k}` · Source pp. " + pages(r["pages"])]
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
    revision_rows = [
        [entry["revision"] or "Handover", entry["summary"]]
        for entry in edition["revision_register"]
    ]
    write_chapter(
        "X",
        "\n\n".join(
            [
                *edition["chapters"]["10"],
                table(["Revision", "Recorded change"], revision_rows),
            ]
        ),
    )
    parts = [
        "Use the glossary to distinguish a unit’s state, the action it may take and the event that changes that state. The relationship entries describe which participants or objects are involved in one instance of a rule.",
        "## Terms",
    ]
    for r in sorted(terms, key=lambda r: r["label"]):
        parts += [
            anchor(r["id"]),
            "### " + r["label"],
            r["description"],
            f"`{r['id']}` · Source pp. " + pages(r["pages"]),
        ]
    parts += [
        "## Relationships",
        "Cardinality applies to one instance. A unit can participate in successive instances over a battle.",
    ]
    for r in relationships:
        parts += [
            anchor(r["id"]),
            "### " + labels[r["id"]],
            r["description"],
            table(
                ["Role", "Participant or object", "Cardinality"],
                [
                    [words(z["role"]), ref(z["term"]), str(z["cardinality"])]
                    for z in r["roles"]
                ],
            ),
            f"`{r['id']}` · Source pp. " + pages(r["pages"]),
        ]
    write_chapter("A", "\n\n".join(parts))
    ss = load("skill-sets")
    parts = [
        anchor("skills"),
        "## Skill selection",
        "Use the group allowed by the unit’s access rules. Where a rule calls for a random entry, read the individual die face in that group. Follow every linked procedure for the selected entry.",
        "**Role access**",
        detail(ss["role_access"]),
        "The extended groups are "
        + ", ".join(ss["extended_groups"])
        + ". Source pp. "
        + pages(ss["lookup_pages"]),
    ]
    for name, rs in ss["groups"].items():
        parts += [
            "### " + title(name),
            table(
                ["Face", "Skill effect", "Source page"],
                [[str(r["face"]), links(r["refs"]), str(r["effect_page"])] for r in rs],
            ),
        ]
    parts += [
        "## Card decks",
        "Read each row as one physical copy. Retain repeated effects when building the deck. Eligibility and timing come from the linked rule.",
    ]
    cards = load("tactical-cards")["cards"]
    for deck in dict.fromkeys(z["deck"] for z in cards):
        parts += [
            "### " + title(deck),
            table(
                ["Page", "Row", "Restriction", "Effect"],
                [
                    [
                        str(z["page"]),
                        str(z["row"]),
                        inline(z.get("board")),
                        ref(z["rule"]),
                    ]
                    for z in cards
                    if z["deck"] == deck
                ],
            ),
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
    parts = [
        "Select the agreed encounter and follow each row from left to right. During play, test the ending at its specified window. In a campaign, settle awards after establishing the verdict."
    ]
    for r in sc:
        parts += [
            "## " + title(r["id"].split(".")[1]),
            table(
                ["Stage", "Procedures in order"],
                [
                    [label, links(r[k]) or "—"]
                    for k, label in [
                        ("setup", "Setup"),
                        ("during_battle", "During play"),
                        ("ending", "Ending"),
                        ("campaign_rewards", "Campaign awards"),
                    ]
                ],
            ),
        ]
        if r["arguments"]:
            parts += ["**Encounter-specific settings**", detail(r["arguments"])]
        parts += ["Source pp. " + pages(r["pages"])]
    write_chapter("C", "\n\n".join(parts))
    b = load("battle-slice")
    parts = [
        b["purpose"],
        "## Set up the board and crews",
        detail(b["setup"]),
        "## Play sequence",
    ]
    for i, r in enumerate(b["procedure"], 1):
        parts += [f"{i}. " + r["instruction"] + " " + links(r["refs"])]
    parts += [
        "## Worked play",
        "The dice and decisions below are fixed example inputs. For a new game, participants make their own legal choices and roll at each indicated check.",
    ]
    for r in b["worked_play"]:
        parts += ["### " + r["when"], r["choice"]]
        if r.get("dice"):
            parts += ["**Dice**", detail(r["dice"])]
        parts += [r["expected"], links(r["refs"])]
    parts += ["## Boundary examples"]
    for r in b["boundary_checks"]:
        parts += [r["given"] + " " + r["expected"] + " " + links(r["refs"])]
    write_chapter("D", "\n\n".join(parts))
    (output_directory / "README.md").write_text("\n\n".join(edition["contents"]) + "\n")


if __name__ == "__main__":
    main()
