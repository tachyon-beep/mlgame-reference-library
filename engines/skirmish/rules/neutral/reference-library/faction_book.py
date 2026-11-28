"""Publish the two sample rosters and check their unit records against the rules."""
from contextlib import closing
from datetime import datetime
from html import escape
from importlib import import_module
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, OUTPUT, PARSER, edition_id, page
from companion_links import REMOTE_PDF, SKIRMISH, link_uri, make_citations_portable
from table_layout import folio_link, format_tables
from team_catalogue import catalogue_pages, compile_catalogue

DIRECTORY = HERE / "sample-factions"
MANUSCRIPT = DIRECTORY / "README.md"
ITEMS = {"Reference Automatic Firearm 1": "long_reduced_supply_burst",
         "Reference Automatic Firearm 2": "long_burst_options",
         "Reference Sidearm 1": "sidearm_variable_strength", "Low-light goggles": "low_light_goggles"}
ABILITIES = {"Group coordination": ("command", "m.skill_group_capacity"),
             "Contact assistance": ("contact", "m.skill_contact_crowd"),
             "Climbing": ("mobility", "m.skill_climb"),
             "Ranged accuracy in cover": ("ranged", "m.skill_cover_accuracy")}
ATTRIBUTES = {"Movement": "move_inches", "Strength": "strength", "Resistance": "resistance",
              "Wounds": "reserve", "Attacks": "attack_count", "Reflex": "initiative_target",
              "Contact": "contact_target", "Ranged": "ranged_target", "Command": "command_target",
              "Composure": "composure_target", "Resolve": "resolve_target", "Reasoning": "reasoning_target"}


def validate_cards(text, catalogue):
    corpus = json.loads((HERE.parent / "mechanics.json").read_text())["mechanics"]
    rules = {r["id"]: r for r in corpus}
    groups = json.loads((HERE.parent / "skill-sets.json").read_text())["groups"]
    totals = []
    starters = {}
    skill_ids = {skill["name"]: key for key, skill in catalogue["skills"].items()}
    for n, letter in enumerate("ab", 1):
        prices = {row["item_id"]: row for rows in rules[f"m.roster_{letter}_founding_prices"]["parameters"].values()
                  for row in rows}
        cards = re.findall(rf"^### {n}\.(\d+) · ([\w ]+) · (\d+) credits\n\n([\s\S]+?)(?=\n##|\Z)", text, re.M)
        if [int(c[0]) for c in cards] != list(range(1, 7)) or [c[1] for c in cards] != [
                "Commander", "Deputy", "Line member", "Line member", "Line member", "Trainee"]:
            raise ValueError(f"Incomplete membership on Sample Faction {n}")
        faction = f"faction_{n}"
        starters[faction] = {"faction": faction, "members": []}
        total = 0
        for number, role, price, card in cards:
            profile = rules[f"m.roster_standard_{letter}_profiles"]["parameters"][role.lower()]
            for label, key in ATTRIBUTES.items():
                suffix = "+" if key.endswith("_target") else "″" if key == "move_inches" else ""
                if not re.search(rf"\b{label} {profile[key]}{re.escape(suffix)}(?= ·|\s*\n|\s*$)", card):
                    raise ValueError(f"Incorrect {label} on card {n}.{number}")
            items = re.search(r"\*\*Issued\*\* (.+?)\. *\n", card)[1].split(", ")
            gear = [prices[ITEMS[name]] for name in items]
            cost = sum(row["credits"] for row in gear)
            armour = {"ordinary area-resistant layer": "Light protective armour", "none": "None"}[profile["starting_protection"]]
            if (f'**Recruitment** {profile["cost"]} · **Equipment** {cost} ' not in card
                    or int(price) != profile["cost"] + cost or f"**Armour** {armour} " not in card
                    or sum(row.get("weapon_slots", 0) for row in gear) > 3):
                raise ValueError(f"Invalid issue or cost for {n}.{number}")
            skill = re.search(r"\*\*Starting skill\*\* ([^\n]+)", card)[1]
            if role in ("Commander", "Deputy"):
                group, rule = ABILITIES[skill]
                access = rules[f"m.roster_standard_{letter}_skills"]["parameters"][role.lower()]
                if access[group] != "primary" or not any(rule in skill["refs"] for skill in groups[group]):
                    raise ValueError(f"Ineligible starting skill on {n}.{number}")
            elif skill != "None":
                raise ValueError(f"Unexpected extra skill on {n}.{number}")
            if role == "Trainee" and (items != ["Reference Sidearm 1"] or cost > 20):
                raise ValueError(f"Unexpected trainee issue on {n}.{number}")
            starters[faction]["members"].append({"role": role.lower(), "equipment": [ITEMS[name] for name in items],
                                                "skills": [] if skill == "None" else [skill_ids[skill]]})
            total += int(price)
        totals.append(total)
    if totals != [460, 460]:
        raise ValueError(f"Roster totals disagree with the agreed limit: {totals}")
    for name, item in ITEMS.items():
        if not name.startswith("Reference"):
            continue
        rule = rules["m.profile_catalogue_" + item]["parameters"]["standard"]
        prices = [row["credits"] for letter in "ab"
                  for offers in rules[f"m.roster_{letter}_founding_prices"]["parameters"].values()
                  for row in offers if row["item_id"] == item]
        if len(set(prices)) != 1:
            raise ValueError(f"Record separate faction prices for {name}")
        short, long = rule["short_range_inches"], rule["long_range_inches"]
        cells = [name, prices[0], f'≤{short}″ ({rule["short_hit_modifier"]:+})',
                 f'>{short}–{long}″ ({rule["long_hit_modifier"]})', rule["strength"],
                 rule["penetration"], rule["damage"], f'{rule["ammo_target"]}+']
        if "| " + " | ".join(map(str, cells)) + " |" not in text:
            raise ValueError(f"Equipment register differs from the standard profile for {name}")
    return totals, starters


def validate_sources(text, doc):
    with closing(doc[0]) as pg, closing(pg.get_textpage()) as tp:
        edition = re.search(r'text edition `(SK-[0-9a-f]{12})`', text)[1]
        if "Text edition " + edition not in " ".join(tp.get_text_bounded().split()):
            raise ValueError("Sample factions require the cited Skirmish edition")
    refs = re.findall(r'\[`(m\.\w+)` · Skirmish, Book p\. (\d+)\]\(([^)]+)\)', text)
    for rule, folio, link in refs:
        if link != f"{REMOTE_PDF}#page={folio}":
            raise ValueError(f"Incorrect locator for {rule}")
        with closing(doc[int(folio)-1]) as pg, closing(pg.get_textpage()) as tp:
            if rule + " · Source p" not in " ".join(tp.get_text_bounded().split()):
                raise ValueError(f"Missing {rule} on Skirmish p. {folio}")
    return edition, len(refs)


def check_printed_options(doc, options, pages):
    count = 0
    for section in re.split(r"^## ", options, flags=re.M)[1:]:
        title, body = section.split("\n", 1)
        index = pages[title.lower().replace(" ", "-")] - 1
        with closing(doc[index]) as pg, closing(pg.get_textpage()) as tp:
            text = "".join(tp.get_text_bounded().replace("\x02", "-").split())
        cursor = 0
        for row in body.splitlines():
            if row.startswith("| ") and not row.startswith("| ---"):
                printed = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", row)
                phrase = "".join(printed.replace("|", "").split())
                match = text.find(phrase, cursor)
                if match < 0:
                    raise ValueError(f"Missing or reordered row on {title}: {row}")
                cursor = match + len(phrase)
                count += 1
    return count


def contents_directory(entries):
    # Reading order is deliberate: both ready-made formats precede the drafting rules.
    def group(title, targets):
        rows = []
        for target in targets:
            label = entries.pop(target)
            rows.append(f'<li><a href="#{target}"><span>{label}</span>'
                        f'<span class="folio" data-folio="{target}">0000</span></a></li>')
        return (f'<section><div class="directory-heading"><h3>{title}</h3><span>Book p.</span></div>'
                '<ul>' + "".join(rows) + '</ul></section>')

    play = group("Play an issued roster", ["game-agreement", "sample-faction-1", "sample-faction-2",
                 "equipment-register", "skills-and-rank-procedures", "faction-1-full-roster", "faction-2-full-roster"])
    draft = group("Draft a roster", [k for k in entries if k == "build-a-team" or k.startswith("faction-")])
    profiles = group("Look up equipment", [k for k in entries if k.endswith("-profiles")
                     or k in ("protection-and-personal-equipment", "attachments-and-unit-equipment")])
    skills = group("Choose a skill", [k for k in entries if k.endswith("-skills")])
    properties = group("Resolve a property", [k for k in entries if k.startswith("properties-")])
    if entries:
        raise ValueError(f"Sections missing from the contents: {list(entries)}")
    return f'<nav class="book-directory"><div>{play}{draft}</div><div>{profiles}{skills}{properties}</div></nav>'


def check_lookup_routes(doc, text, pages):
    count = 0
    for section in re.split(r"^## ", text, flags=re.M)[1:]:
        title, body = section.split("\n", 1)
        links = re.findall(r'\[([^\]]+)\]\(#([\w-]+)\)', body)
        if not links:
            continue
        with closing(doc[pages[title.lower().replace(" ", "-")]-1]) as pg, closing(pg.get_textpage()) as tp:
            actual = "".join(tp.get_text_bounded().split())
            destinations = set()
            for j in range(raw.FPDFPage_GetAnnotCount(pg)):
                annot = raw.FPDFPage_GetAnnot(pg, j)
                try:
                    link = raw.FPDFAnnot_GetLink(annot)
                    dest = raw.FPDFLink_GetDest(doc, link) if link else None
                    if dest:
                        destinations.add(raw.FPDFDest_GetDestPageIndex(doc, dest) + 1)
                finally:
                    raw.FPDFPage_CloseAnnot(annot)
            for label, target in links:
                folio = pages[target]
                if "".join(f"{label} (Book p. {folio})".split()) not in actual or folio not in destinations:
                    raise ValueError(f"Broken lookup from {title} to {target}")
                count += 1
    return count


def publish_factions(paginate, digest, verify):
    text = MANUSCRIPT.read_text()
    cited_pdf = OUTPUT / SKIRMISH
    with pdfium.PdfDocument(cited_pdf) as doc:
        cited, _ = validate_sources(text, doc)
        catalogue = compile_catalogue(doc, cited)
        totals, starters = validate_cards(text, catalogue)
        catalogue["starter_teams"] = starters
        builder = import_module("sample-factions.team_builder")
        catalogue["full_teams"] = json.loads((DIRECTORY / "full-drafts.json").read_text())
        if set(catalogue["full_teams"]) != set(catalogue["factions"]):
            raise ValueError("Each faction requires a full draft")
        for faction, draft in catalogue["full_teams"].items():
            if draft["faction"] != faction or draft.get("format") != "full":
                raise ValueError(f"Incorrect faction or format on the issued roster for {faction}")
            if builder.check_team(catalogue, draft)["credits"] != catalogue["draft_formats"]["full"]["credits"]:
                raise ValueError("The issued full roster must spend the stated budget")
        options = catalogue_pages(catalogue)
        text += "\n" + options
        _, ref_count = validate_sources(text, doc)
    for faction, starter in starters.items():
        if builder.check_team(catalogue, starter)["credits"] != 460:
            raise ValueError(f"Draft and printed roster costs differ for {faction}")
        builder.check_team(catalogue, builder.generate(catalogue, faction, seed=17))
    front, *sections = re.split(r'^## ', text, flags=re.M)
    title, purpose = front.strip().split("\n\n")
    title = escape(title.removeprefix("# "))
    with TemporaryDirectory() as temporary:
        supplement = Path(temporary) / "draft-options.md"
        supplement.write_text(options)
        edition = edition_id([MANUSCRIPT, supplement], "SF")
    catalogue["sample_factions_text_edition"] = edition
    body = [f'<article><header class="cover"><div class="series"><strong>ML Game</strong> Reference Library</div>'
            f'<div class="titleblock"><h1>{title}</h1><p class="purpose">{PARSER.renderInline(purpose)}</p></div>'
            f'<dl class="imprint"><div><dt>Text edition</dt><dd>{edition}</dd></div>'
            f'<div><dt>Cited Skirmish text edition</dt><dd>{cited}</dd></div></dl></header></article>']
    directory, articles = {}, []
    for section in sections:
        label, content = section.split("\n", 1)
        target = label.lower().replace(" ", "-")
        directory[target] = {"sample-faction-1": "Faction 1 · six units", "sample-faction-2": "Faction 2 · six units",
                             "faction-1-full-roster": "Faction 1 · ten units", "faction-2-full-roster": "Faction 2 · ten units"}.get(target, label)
        html = PARSER.render(content)
        html = re.sub(r'<a href="#[\w-]+">[^<>]+</a>', lambda m: folio_link(m[0]), html)
        if label.startswith("Sample Faction"):
            intro, *cards = html.split("<h3>")
            html = intro + '<div class="cards-grid">' + "".join('<section class="unit"><h3>'+card+'</section>' for card in cards) + '</div>'
        html = html.replace('<p><a href="../skirmish/', '<p class="rule-sources"><a href="../skirmish/')
        articles.append(f'<article id="{target}"><h2>{label}</h2>{format_tables(html, True, False)}</article>')
    body.append('<article id="contents"><h2>Contents</h2>' + contents_directory(directory) +
                '<section class="citation"><h3>Citing a unit</h3><p><cite>ML Game Reference Library. '
                f'Sample factions.</cite> Text edition {edition}. Sample Faction 1, unit 1.1, '
                '<a href="#sample-faction-1">Book p. <span data-folio="sample-faction-1">0000</span></a>.</p></section></article>')
    css = (HERE / "faction.css").read_text()
    with TemporaryDirectory(dir=HERE) as temp:
        stage = Path(temp)
        master, draft, pdf = stage/"master.html", stage/"draft.pdf", stage/"ML Game - Sample Factions.pdf"
        master.write_text(page("".join(body+articles), title).replace("</style>", css+"</style>", 1))
        pages, count = paginate(master, draft)
        make_citations_portable(draft, pdf)
        expected_links = set(re.findall(r'\]\((\.\./[^)]+)\)', text))
        with pdfium.PdfDocument(pdf) as doc:
            option_rows = check_printed_options(doc, options, pages)
            lookup_count = check_lookup_routes(doc, text, pages)
            found = set()
            for index in range(len(doc)):
                with closing(doc[index]) as pg:
                    if any(pg.get_objects(filter=[raw.FPDF_PAGEOBJ_IMAGE])):
                        raise ValueError("The sample faction manual must be art-free")
                    for j in range(raw.FPDFPage_GetAnnotCount(pg)):
                        annot = raw.FPDFPage_GetAnnot(pg, j)
                        try:
                            link = raw.FPDFAnnot_GetLink(annot)
                            uri = link_uri(doc, link) if link else None
                            if uri:
                                found.add(uri)
                        finally:
                            raw.FPDFPage_CloseAnnot(annot)
            if found != expected_links:
                raise ValueError("The printed roster sheets have missing or incorrect companion links")
            for n in (1, 2):
                with closing(doc[pages[f"sample-faction-{n}"]-1]) as pg, closing(pg.get_textpage()) as tp:
                    if any(f"{n}.{i} · " not in tp.get_text_bounded() for i in range(1,7)):
                        raise ValueError("Keep all six unit cards on the roster sheet")
        record = {"volume": title, "pdf": pdf.name, "text_edition": edition, "pdf_sha256": digest(pdf),
                  "pages": count, "automated_proof_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                  "browser_preflight": ["A4 equipment table, scoped headers, minimum type size"],
                  "finished_pdf": {"directories": pages, "printed_lookup_links": lookup_count, "unit_cards": 12, "option_table_rows_with_headers": option_rows, "embedded_images": 0},
                  "roster_credits": totals, "skirmish_rule_citations": ref_count,
                  "cited_skirmish": {"text_edition": cited, "pdf_sha256": digest(cited_pdf)}}
        data_file = stage / "team-catalogue.json"
        data_file.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n")
        supplement = stage / "draft-options.md"
        supplement.write_text(options)
        record["team_catalogue"] = {"file": data_file.name, "sha256": digest(data_file),
                                    "equipment": len(catalogue["equipment"]), "skills": len(catalogue["skills"]),
                                    "perks": len(catalogue["perks"]), "validated_starters": len(starters),
                                    "validated_full_drafts": len(catalogue["full_teams"]),
                                    "founding_offers": {k: len(f["prices"]) for k, f in catalogue["factions"].items()}}
        proof = stage / "proof.json"
        proof.write_text(json.dumps(record, indent=2)+"\n")
        verify(pdf)
        data_file.replace(DIRECTORY / data_file.name)
        supplement.replace(DIRECTORY / supplement.name)
        pdf.replace(DIRECTORY / pdf.name)
        proof.replace(DIRECTORY / proof.name)
    print(f"Published {title}, {edition}, {count} pages. Both six-unit rosters cost 460 credits.")
