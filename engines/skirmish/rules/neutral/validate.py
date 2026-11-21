"""Check the published neutral corpus, its review records and its worked battle."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

if __package__:
    from .build_rulebook import check_build
    from .build_review import review_files
else:
    from build_rulebook import check_build
    from build_review import review_files


HERE = Path(__file__).resolve().parent
SOURCE_HASH = "2a2a744a87c8b13fec9d359664574fb602bcbfc8c818016d5d916b8692f94d78"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_pairs(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"Duplicate JSON key {key}")
        obj[key] = value
    return obj


def load(stem):
    return json.loads((HERE / f"{stem}.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique_pairs)


def table(stem):
    with (HERE / f"{stem}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def signature(row):
    data = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


def numbered_pages(pages):
    return (isinstance(pages, list) and pages and
            all(type(p) is int and 1 <= p <= 490 for p in pages) and
            pages == sorted(set(pages)))


def embedded_ids(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from embedded_ids(k)
            yield from embedded_ids(v)
    elif isinstance(value, list):
        for entry in value:
            yield from embedded_ids(entry)
    elif isinstance(value, str) and re.fullmatch(r"[mtr]\.[a-z][a-z_0-9]*", value):
        yield value


def check_skill_catalogue(mechanics):
    catalogue = load("skill-sets")
    groups = catalogue["groups"]
    require(set(groups) == {"mobility", "physical", "contact", "concealment", "resolve", "command",
                            "patrol", "momentum", "logistics", "ranged"}, "Incomplete campaign skill table")
    require(set(catalogue["extended_groups"]) == {"patrol", "momentum"}, "Incorrect extended skill groups")
    require(catalogue["lookup_pages"] == [90, 144, 170, 205], "Incorrect skill lookup pages")
    replacements = {}
    for group, slots in groups.items():
        require([slot["face"] for slot in slots] == list(range(1, 7)), f"Incomplete skill group {group}")
        for slot in slots:
            key = slot["id"]
            require(key == f"skill.{group}.{slot['face']}", f"Incorrect skill slot ID {key}")
            effects = slot["refs"]
            if "scarcity_replaces_refs" in slot:
                replacements[key] = slot["scarcity_replaces_refs"]
                effects = effects + replacements[key]
            require(slot["refs"] and len(effects) == len(set(effects)), f"Empty or repeated skill effect in {key}")
            for effect in effects:
                require(effect in mechanics and slot["effect_page"] in mechanics[effect]["pages"],
                        f"Uncorroborated skill effect or source page in {key}: {effect}")
    require(replacements == {"skill.logistics.2": ["m.skill_bonus_salvage_duty"],
                             "skill.logistics.6": ["m.skill_salvage_result_adjustment"]},
            "Scarcity substitutions differ from page 94")


def check_profile_catalogue(mechanics):
    fields = {"source_row", "short_range_inches", "long_range_inches", "short_hit_modifier",
              "long_hit_modifier", "strength", "penetration", "damage", "ammo_target", "properties"}
    printed_counts = {55: 29, 56: 11, 57: 40, 58: 33, 59: 37, 60: 10, 61: 36, 63: 22, 64: 41, 65: 32}
    rows_by_page = {}
    reviewed_traits = Counter()
    for key, rule in mechanics.items():
        if not key.startswith("m.profile_catalogue_"):
            continue
        require(len(rule["pages"]) == 1, f"Expected one catalogue table page for {key}")
        page = rule["pages"][0]
        seen = rows_by_page.setdefault(page, set())
        for mode, row in rule["parameters"].items():
            require(fields <= row.keys(), f"Missing profile columns for {key} / {mode}")
            ordinal = row["source_row"]
            require(type(ordinal) is int and ordinal > 0 and ordinal not in seen,
                    f"Invalid or duplicate profile row on page {page}: {ordinal}")
            seen.add(ordinal)
            require(isinstance(row["properties"], list) and all(prop in mechanics for prop in row["properties"]),
                    f"Unknown profile property for {key} / {mode}")
            require(not {"m.supply_reload", "m.alarm_noise"}.intersection(row["properties"]),
                    f"Profile uses a general procedure as its restricted or silent trait: {key} / {mode}")
            reviewed_traits.update(row["properties"])
    require(reviewed_traits["m.profile_restricted_stock"] == 52 and
            reviewed_traits["m.profile_silent_attack"] == 15,
            "Restricted-stock or quiet profile count differs from the source tables")
    for page, count in printed_counts.items():
        require(rows_by_page.get(page) == set(range(1, count + 1)), f"Incomplete profile table on page {page}")


def check_campaign_catalogues(mechanics):
    cards = mechanics["m.campaign_holding_card_key"]["parameters"]["by_suit"]
    require(set(cards) == {"diamonds","spades"}, "Missing territory suit")
    destinations = set()
    for rows in cards.values():
        require([row["rank"] for row in rows] == list(range(1,14)), "Incomplete territory ranks")
        for row in rows:
            key = row["benefit_rule"]
            spec = mechanics[key]["parameters"]
            category = row["enhanced_category"]
            expected = None if category is None else f"roster_{95+2*category:03d}"
            require(expected == spec["enhanced_roster"], f"Incorrect roster mapping for {key}")
            destinations.add(key)
    require(len(destinations)==26, "A territory card is missing its distinct profile")
    keys = {s+str(i) for s in "hc" for i in range(1,14)}
    for key in keys:
        spec = mechanics["m.enterprise_card_"+key]["parameters"]
        require(spec["suit"][0]+str(spec["rank"])==key, f"Enterprise card mismatch {key}")
        for link in spec["links"]:
            targets = set(link["any_of"]) if isinstance(link,dict) else {link}
            require(bool(targets) and targets <= keys and key not in targets, f"Invalid enterprise link {key}")
    for page, size in enumerate([28,54,51,49,20,56,26],start=225):
        offers = mechanics[f"m.market_list_{page}"]["parameters"]["offers"]
        require([r["row"] for r in offers]==list(range(1,size+1)), f"Missing market rows {page}")
        require(len({r["item"] for r in offers})==size, f"Repeated item key on {page}")
        refs = mechanics[f"m.market_list_{page}"]["refs"]
        for offer in offers:
            for field in ("profile", "requires_host_profile"):
                if field in offer:
                    target = offer[field]
                    require(target.startswith("m.profile_catalogue_") and target in mechanics and target in refs,
                            f"Unknown market profile on {page} row {offer['row']}")
                    mode_field = "included_modes" if field == "profile" else "unlocks_modes"
                    modes = offer.get(mode_field, [])
                    require(bool(modes) or bool(offer.get("mode_status")), f"Missing mode disposition for {target}")
                    require(set(modes) <= set(mechanics[target]["parameters"]), f"Unknown market mode for {target}")
            if page == 230 and offer["category"] == "ammunition":
                require("requires_host_profile" in offer, f"Missing ammunition host on page 230 row {offer['row']}")


def check_collections():
    collections = {}
    for category, prefix in (("terms", "t"), ("relationships", "r"), ("mechanics", "m")):
        records = load(category)[category]
        ids = [r["id"] for r in records]
        require(len(ids) == len(set(ids)), f"Duplicate {category} ID")
        for r in records:
            key = r["id"]
            require(re.fullmatch(prefix + r"\.[a-z][a-z_0-9]*", key), f"Invalid ID {key}")
            require(numbered_pages(r["pages"]), f"Invalid pages on {key}")
        collections[category] = {r["id"]: r for r in records}
    terms, relations, mechanics = (collections[c] for c in ("terms", "relationships", "mechanics"))
    labels = [x["label"].casefold() for x in terms.values()]
    require(len(labels) == len(set(labels)), "Two concepts use the same preferred label")
    for r in terms.values():
        require(r["description"].strip() and r["label"].strip(), f"Empty glossary field {r['id']}")
    ids = set(terms) | set(relations) | set(mechanics)
    reachable = set()
    for key, relation in relations.items():
        roles = relation["roles"]
        require(relation["description"].strip() and len(roles) >= 2, f"Invalid relation {key}")
        require(len({r["role"] for r in roles}) == len(roles), f"Repeated role {key}")
        for role in roles:
            require(role["role"] and role["term"] in terms, f"Invalid endpoint {key} {role}")
            bound = re.fullmatch(r"(\d+)(?:\.\.(\d+|\*))?", role["cardinality"])
            require(bound and (bound[2] in (None, "*") or int(bound[2]) >= int(bound[1])),
                    f"Invalid cardinality {key}")
            reachable.add(role["term"])
    alias_ids = set()
    for key, rule in mechanics.items():
        for field in ("label", "timing", "effect", "context"):
            require(isinstance(rule[field], str) and rule[field].strip(), f"Missing {key}.{field}")
        require(rule["actor"] in terms, f"Invalid actor {key}")
        for field in ("conditions", "exceptions", "refs"):
            require(isinstance(rule[field], list) and all(isinstance(s, str) and s.strip()
                    for s in rule[field]), f"Invalid {key}.{field}")
        for field in ("choice", "check"):
            require(rule[field] is None or isinstance(rule[field], str) and rule[field].strip(),
                    f"Invalid {key}.{field}")
        require(rule["refs"] and len(set(rule["refs"])) == len(rule["refs"]), f"Invalid refs {key}")
        links = set(rule["refs"]) | {rule["actor"]} | set(embedded_ids(rule.get("parameters")))
        require(links <= ids, f"Dangling refs in {key}: {links-ids}")
        reachable.update(links)
        for alias in rule.get("aliases", []):
            require(alias not in alias_ids | ids, f"Duplicate alias {alias}")
            alias_ids.add(alias)
    require(set(terms) | set(relations) <= reachable, "Term or relationship has no connection")
    check_profile_catalogue(mechanics)
    check_skill_catalogue(mechanics)
    check_campaign_catalogues(mechanics)
    return terms, relations, mechanics


def check_review(terms, mechanics):
    rows = table("rule-audit")
    indexed = {r["id"]: r for r in rows}
    require(len(rows) == len(indexed) and indexed.keys() == mechanics.keys(),
            "Each mechanic needs exactly one two-part audit")
    for key, row in indexed.items():
        require(row["mechanical"] in {"pass", "source_ambiguity", "pending"} and
                row["neutrality"] in {"pass", "pending"}, f"Invalid audit status {key}")
        require(all(row[f].strip() for f in ("mechanical_note", "neutrality_note")),
                f"Missing independent review notes {key}")
        rule = mechanics[key]
        require(row["record_sha256"] == signature(rule), f"Rule changed after review {key}")
        require(list(map(int, row["pages"].split())) == rule["pages"], f"Audit pages differ {key}")
    crosswalk = table("source-concordance")
    require(len(crosswalk) == len(terms) and {x["term_id"] for x in crosswalk} == terms.keys(),
            "Every glossary concept needs one source lookup")
    for row in crosswalk:
        t = terms[row["term_id"]]
        require(row["source_lookup"] and t["label"] == row["preferred_term"] and
                t["pages"] == list(map(int, row["pages"].split())), f"Stale glossary lookup {t['id']}")
    return indexed


def check_ledger(mechanics, audit):
    next_page = 1
    for row in table("coverage"):
        start, end = int(row["pdf_first"]), int(row["pdf_last"])
        require(start == next_page and end >= start, f"Page gap or overlap at {start}")
        next_page = end + 1
        expected = {key for key, r in mechanics.items() if any(start <= p <= end for p in r["pages"])}
        verified = {k for k in expected if audit[k]["mechanical"] == audit[k]["neutrality"] == "pass"}
        require(set(row["verified_ids"].split()) == verified and
                set(row["qualified_ids"].split()) == expected - verified, f"Stale ledger {start}")
        require(row["status"] in {"partial", "pending", "historical", "reference", "complete"},
                f"Invalid range state {start}")
        if row["status"] != "historical":
            require((row["status"] in {"partial", "complete"}) == bool(expected),
                    f"Range state {start}")
        if row["status"] == "historical":
            require(expected and row["review_note"].strip(), f"Missing historical rules or scope at {start}")
        else:
            require(row["status"] == "complete" or row["pending"].strip(), f"Missing range limits {start}")
    require(next_page == 491, "Incomplete book inventory")


def check_card_catalogue(mechanics):
    page_counts = [17, 18, 18, 19, 21, 14, 13, 13, 8, 13, 12, 13, 15, 9, 14]
    expected = [(p, row) for p, count in enumerate(page_counts, 419) for row in range(1, count + 1)]
    cards = load("tactical-cards")["cards"]
    require([(c["page"], c["row"]) for c in cards] == expected, "Missing or misplaced tactical card row")
    cues = load("review-data/card-concordance")["cards"]
    require([r["card_id"] for r in cues] == [r["id"] for r in cards], "Card lookup order mismatch")
    require(all(r["source_lookup"] and r["pack_code"] for r in cues), "Empty card lookup cue")
    for c in cards:
        page, row, key = c["page"], c["row"], c["rule"]
        require(c["id"] == f"card.p{page}.r{row:02}", "Card copy ID does not match the printed location")
        require(key in mechanics and page in mechanics[key]["pages"], f"Missing card evidence for {key}")
        require(c.get("board") in (None, "walled", "open"), f"Invalid board restriction on {key}")
        require(c["deck"] in ("general", "compensation") or re.fullmatch(r"roster_[0-9]{3}", c["deck"]),
                f"Unknown deck format for {key}")
    compensation = [c["rule"] for c in cards if c["deck"] == "compensation"]
    require(compensation == mechanics["m.compensation_deck_build"]["parameters"]["card_ids"],
            "Physical compensation cards differ from the deck procedure")


def check_encounters(mechanics, name, first_page, last_page, seen, expected_count=6):
    covered = []
    encounters = load(name)["encounters"]
    for encounter in encounters:
        key = encounter["id"]
        require(key.startswith("scenario.") and key not in seen, f"Invalid encounter ID {key}")
        seen.add(key)
        pages = encounter["pages"]
        require(pages == list(range(pages[0], pages[-1] + 1)), f"Disjoint page span in {key}")
        require(not covered or pages[0] in (covered[-1], covered[-1] + 1), f"Unexpected page order in {key}")
        covered.extend(page for page in pages if page not in covered)
        local = set()
        for phase in ("setup", "during_battle", "ending", "campaign_rewards"):
            ids = encounter[phase]
            require(ids and len(ids) == len(set(ids)), f"Empty or duplicate phase entries in {key}")
            for rule in ids:
                require(rule in mechanics and set(mechanics[rule]["pages"]).intersection(pages),
                        f"Missing encounter evidence for {rule} in {key}")
            local.update(ids)
        require(set(encounter["arguments"]) <= local, f"Unused rule arguments in {key}")
    require(len(encounters) == expected_count and covered == list(range(first_page, last_page + 1)), f"Incomplete {name} set")


def check_example(terms, mechanics):
    example = load("battle-slice")
    all_ids = set(terms) | set(mechanics)
    require(set(embedded_ids(example)) <= all_ids, "Unknown ID in playable example")
    for step in example["procedure"] + example["worked_play"] + example["boundary_checks"]:
        require(step["refs"] and set(step["refs"]) <= mechanics.keys(), "Invalid example references")
    setup = example["setup"]
    unit = setup["unit_profile"]
    rules = mechanics["m.presence_setup"]["parameters"]
    board = setup["board"]
    n = len(setup["unit_numbers"])
    require(n == rules["chosen_units"] and len(setup["cards_per_side"]) == rules["chosen_general_cards"],
            "Crew or allocation differs from scenario")
    require(n * setup["unit_value"] == setup["crew_value_per_side"], "Starting crew value")
    radius = board["base_diameter_in"] / 2
    xs = board["base_center_x_in"]
    require(all(abs(x - board["divider_x_in"]) - radius >= 12 for x in xs.values()),
            "Illegal example deployment")
    ys = board["base_center_y_in_for_unit_numbers"]
    require(len(ys) == n and min(b-a for a,b in zip(ys,ys[1:])) - 2*radius > 3,
            "Adjacent allies could trigger local panic")
    distance = xs["B"] - xs["A"] - 2*radius - unit["t.movement_allowance"]
    item = mechanics["m.item_mode_example"]["parameters"]
    armour = mechanics["m.sample_defense"]["parameters"]
    require(distance == 23 and item["short_max_in"] < distance <= item["long_max_in"], "Shot range")
    trace = example["worked_play"]
    volleys = trace[2]["dice"]
    shot = volleys["per_shot"]
    require(shot["supply"] != 1 and shot["hit"] + item["long_accuracy"] >= unit["t.ranged_accuracy"]
            and item["strength"] == unit["t.resistance"] and shot["wound"] >= 4
            and shot["save"] + item["penetration"] < armour["ordinary_target"]
            and unit["t.reserve_points"] == item["damage"], "Example hit, save or injury path")
    injuries = list(volleys["injury_by_target"].values())
    removed = injuries.count(6)
    down = sum(3 <= d <= 5 for d in injuries)
    require((removed,down) == (4,1) and trace[4]["dice"]["B_morale"] + removed + down > n,
            "Example side morale")
    require(trace[4]["dice"]["B5_recovery"] in (1,2) and unit["t.resistance"]-1 == 2,
            "Example recovery")
    order1, order2 = trace[1]["dice"], trace[5]["dice"]["priority"]
    require(order1["A"] > order1["B"] and order2["A"] == order2["B"], "Example priority transfer")
    flight = trace[5]["dice"]["B_flight_2d6"]
    require(len(flight) == n - removed and all(len(ds) == 2 and all(1 <= d <= 6 for d in ds)
            and sum(ds) < unit["t.composure"] for ds in flight), "Example flight checks")
    require((removed + len(flight)) * mechanics["m.presence_points"]["parameters"]["other"] == 10,
            "Example final score")


def check_chapter_reviews(ids):
    directory = HERE / "review-data" / "chapters"
    tracker = (directory / "README.md").read_text()
    chapters = re.findall(r"^\| (Front matter|[IVX]+) \| (\d+)(?:–(\d+))? \| ([^|]+) \| ([^|]+) \|$", tracker, re.M)
    covered = []
    signed = 0
    pending = 0
    mapped_ids = set()
    for chapter, start, end, reviewer, status in chapters:
        pages = set(range(int(start), int(end or start) + 1))
        covered.extend(sorted(pages))
        path = directory / (("Front" if chapter == "Front matter" else chapter) + ".jsonl")
        complete = status.startswith("Signed off")
        require(reviewer.strip(), f"Missing reviewer for {chapter}")
        seen = set()
        locations = set()
        for line in path.read_text().splitlines() if path.exists() else ():
            row = json.loads(line, object_pairs_hook=unique_pairs)
            location = f"{chapter} page {row['page']} {row['locator']}"
            require(row['page'] in pages and row['locator'] and row['kind'] and row['rationale'],
                    f"Incomplete source location {location}")
            identity = row['page'], row['locator']
            require(identity not in locations, f'Duplicate source location {location}')
            locations.add(identity)
            seen.add(row['page'])
            targets = set(row.get('ids', ()))
            mapped_ids.update(targets)
            require(targets <= ids, f"Unknown chapter references at {location}: {targets - ids}")
            if row.get("exclusion"):
                require(not targets and row["mechanical"] == row["terminology"] == "not_applicable",
                        f"An exclusion must be justified separately from a rule mapping at {location}")
            else:
                require(row["mechanical"] in {"pass", "source_ambiguity", "pending"}
                        and row["terminology"] in {"pass", "pending"}, f"Invalid chapter disposition at {location}")
            unresolved = row['mechanical'] == 'pending' or row['terminology'] == 'pending'
            pending += int(unresolved)
            require(targets or row.get('exclusion') or unresolved, f"No disposition at {location}")
            if complete:
                require(not unresolved, f"Signed chapter contains an open finding at {location}")
                if targets:
                    require(row['mechanical'] in {'pass', 'source_ambiguity'} and row['terminology'] == 'pass',
                            f"Missing two-part signoff at {location}")
        if complete:
            require(seen == pages, f"Signed chapter {chapter} lacks page evidence for {sorted(pages - seen)}")
            signed += 1
    require(covered == list(range(1, 491)), "Chapter tracker has overlapping or missing pages")
    if signed == len(chapters):
        missing = {key for key in ids if key.startswith("m.")} - mapped_ids
        require(not missing, f"Procedures without a chapter mapping: {sorted(missing)}")
    return signed, len(chapters), pending


def main():
    pdf = HERE.parent / "necromunda_Official-Rules.pdf"
    require(hashlib.sha256(pdf.read_bytes()).hexdigest() == SOURCE_HASH, "Source revision changed")
    terms, relations, mechanics = check_collections()
    signed, chapter_count, open_rows = check_chapter_reviews(set(terms) | set(relations) | set(mechanics))
    audit = check_review(terms, mechanics)
    check_ledger(mechanics, audit)
    check_example(terms, mechanics)
    check_card_catalogue(mechanics)
    encounter_ids = set()
    check_encounters(mechanics, "walled-encounters", 330, 336, encounter_ids)
    check_encounters(mechanics, "open-encounters", 337, 343, encounter_ids)
    check_encounters(mechanics, "narrative-encounters", 344, 364, encounter_ids, expected_count=13)
    check_encounters(mechanics, "environment-encounters", 365, 371, encounter_ids, expected_count=5)
    check_encounters(mechanics, "campaign-encounters", 372, 391, encounter_ids, expected_count=12)
    check_encounters(mechanics, "multiplayer-encounters", 392, 393, encounter_ids, expected_count=2)
    check_encounters(mechanics, "campaign-multiplayer-encounters", 394, 403, encounter_ids, expected_count=6)
    check_encounters(mechanics, "retirement-encounter", 404, 405, encounter_ids, expected_count=1)
    selector_rows = mechanics["m.campaign_encounter_select"]["parameters"]["rows"]
    expected_codes = [10 * tens + units for tens in range(1, 4) for units in range(1, 7)]
    require([row["code"] for row in selector_rows] == expected_codes, "Campaign selector dice table")
    destinations = {row["encounter"]: row["first_page"] for row in selector_rows}
    require(len(destinations) == len(expected_codes), "Duplicate campaign selection destination")
    for encounter in load("campaign-encounters")["encounters"] + load("campaign-multiplayer-encounters")["encounters"]:
        key = encounter["id"].removeprefix("scenario.")
        require(destinations.get(key) in encounter["pages"], f"Campaign selection page mismatch for {key}")
    for filename, expected in review_files(dict(mechanics=mechanics, terms=terms, relationships=relations)).items():
        require((HERE / filename).read_bytes() == expected.encode("utf-8"),
                f"{filename} is stale. Run python3 rules/neutral/build_review.py")
    check_build(HERE / "rulebook")
    counts = Counter(v["mechanical"] for v in audit.values())
    print(f"{len(terms)} terms, {len(relations)} relationships, {len(mechanics)} mechanics. "
          f"{counts['pass']} mechanical passes, {counts['source_ambiguity']} qualified, "
          f"{counts['pending']} pending record audits. 490 pages inventoried. Example checks passed. "
          f"Independent review: {signed}/{chapter_count} parts signed, {open_rows} open source rows in current ledgers.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as failure:
        sys.exit(f"Validation failed: {failure}")
