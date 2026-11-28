"""Postflight the rendered Skirmish PDF against its text and named destinations."""
from contextlib import closing
from pathlib import Path
import json
import re

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import CHAPTERS, SOURCE, edition_id
from study_proof import check_study


def destination_position(doc, dest):
    """Include the view coordinates so two headings on one page remain distinct."""
    target = pdfium.PdfDest(dest, doc)
    return target.get_index(), target.get_view(seqtype=tuple)


def internal_positions(doc, page_index):
    positions = []
    with closing(doc[page_index]) as pg:
        for i in range(raw.FPDFPage_GetAnnotCount(pg)):
            annotation = raw.FPDFPage_GetAnnot(pg, i)
            try:
                link = raw.FPDFAnnot_GetLink(annotation)
                dest = raw.FPDFLink_GetDest(doc, link) if link else None
                if dest:
                    position = destination_position(doc, dest)
                    if not positions or positions[-1] != position:
                        positions.append(position)
            finally:
                raw.FPDFPage_CloseAnnot(annotation)
    return positions


def compact(text):
    # PDFium represents some hyphens at visual line breaks as character 2.
    return "".join(text.replace("\x02", "-").split())


def check_dense_references(folios, body_text):
    printed = compact(" ".join(body_text))
    cursor = lists = entries = 0
    for chapter in CHAPTERS:
        for line in chapter.read_text().splitlines():
            if not line.startswith("**Related rules** — "):
                continue
            locators = []
            for item in line.removeprefix("**Related rules** — ").split(" · "):
                link = re.fullmatch(r'\[([^\]]+)\]\(([^()#]+)#([\w.-]+)\)', item)
                if not link:
                    raise ValueError(f"Missing related-rule destination in {chapter.name}: {item}")
                label, filename, rule = link.groups()
                target = f"{Path(filename).stem}--{rule}"
                if target not in folios:
                    raise ValueError(f"Missing printed locator for {target}")
                locators.append(f"{label} ({folios[target]})")
            expected = compact("Related rules · Book pages — " + " · ".join(locators))
            start = printed.find(expected, cursor)
            if start < 0:
                raise ValueError(f"Printed related-rule list differs from {chapter.name}: {line[:150]}")
            cursor = start + len(expected)
            lists += 1
            entries += len(locators)
    return {"lists": lists, "entries": entries}


def check_encounter_continuations(body_text, folios):
    source = (SOURCE / "appendix-c-encounters.md").read_text()
    tables = {}
    for part in re.split(r'^## ', source, flags=re.M)[1:]:
        headings = re.search(r'^\| Stage \| ([^|]+) \|$', part, re.M)
        if headings:
            header = "Stage " + headings[1].strip()
            rows = re.findall(r'^\| ([^|]+?) \|', part, re.M)[1:]
            tables[header] = [row.strip() for row in rows if row.strip(" -")]
    if not tables:
        raise ValueError("No encounter tables available for the continuation check")
    start = folios["appendix-c-encounters"]
    end = folios["appendix-d-example"]
    prior = ""
    breaks = []
    for n in range(start + 1, end):
        before, after = body_text[n-2:n]
        # A multi-page finder can precede the first encounter table.
        seen = [(before.rfind(header), header) for header in tables if header in before]
        if seen:
            prior = max(seen)[1]
        if not prior:
            continue
        if any(after.startswith(header.removeprefix("Stage ").split(" · Source")[0] + " Stage ")
               for header in tables):
            continue  # A fresh encounter starts on this page.
        if not after.startswith(prior + " "):
            raise ValueError(f"Missing encounter/source identity on continuation p. {n}: {prior}")
        if not any(after[len(prior)+1:].startswith(row + " ") for row in tables[prior]):
            raise ValueError(f"Missing encounter stage after the repeated header on p. {n}")
        breaks.append({"before": n-1, "after": n, "header": prior})
    return breaks


def check_attack_profiles(folios, body):
    """Read each printed ratings row and property row in the authored order."""
    def locator(match):
        filename, rule = match[2].split("#")
        return f"{match[1]} (Book p. {folios[Path(filename).stem + '--' + rule]})"

    pages = compact(" ".join(body))
    cursor = ratings = properties = 0
    for part in re.split(r'^<a id="', (SOURCE / "01-battle.md").read_text(), flags=re.M):
        if not part.startswith("m.profile_catalogue_"):
            continue
        rule_id = part.partition('"')[0]
        kind = None
        for row in part.splitlines():
            if row.startswith("| Mode | Source row |"):
                kind = "ratings" if "Short (hit)" in row else "properties"
            elif row.startswith("| ") and kind and not row.startswith("| ---"):
                plain = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', locator, row)
                phrase = compact(plain.replace("|", "").replace("<br>", ""))
                found = pages.find(phrase, cursor)
                if found < 0:
                    raise ValueError(f"Missing printed {kind} row for {rule_id}: {plain}")
                cursor = found + len(phrase)
                ratings += kind == "ratings"
                properties += kind == "properties"
            elif not row.startswith("|"):
                kind = None
    if not ratings or ratings != properties:
        raise ValueError("Each attack mode needs both its ratings and its property row")
    return {"mode_ratings": ratings, "mode_properties": properties}


def check_deployment_table(folios, body):
    setup = json.loads((SOURCE.parent / "battle-slice.json").read_text())["setup"]
    board = setup["board"]
    n = folios["appendix-d-example--deployment"]
    text = compact(body[n - 1])
    expected = ["Unit pair Side A · x Side B · x Shared y"]
    for i, y in zip(setup["unit_numbers"], board["base_center_y_in_for_unit_numbers"], strict=True):
        expected.append(f"A{i} and B{i} {board['base_center_x_in']['A']} {board['base_center_x_in']['B']} {y}")
    expected.append("Objective x y")
    expected.extend(f"{i} {x} {y}" for i, (x, y) in enumerate(board["objective_container_centers_in"], 1))
    cursor = 0
    for row in expected:
        values = compact(row)
        match = text.find(values, cursor)
        if match < 0:
            raise ValueError(f"Missing or reordered deployment row on Book p. {n}: {row}")
        cursor = match + len(values)
    return {"page": n, "unit_pairs": len(setup["unit_numbers"]), "objectives": len(board["objective_container_centers_in"])}


def check_pdf(pdf, folios):
    with pdfium.PdfDocument(pdf) as doc:
        pages = []
        for i in range(len(doc)):
            with closing(doc[i]) as page, closing(page.get_textpage()) as text:
                pages.append(" ".join(text.get_text_bounded().split()))
        if f"Text edition {edition_id()}" not in pages[0]:
            raise ValueError("Cover text edition differs from the publication source")
        body = [re.sub(r'^ML GAME / REFERENCE LIBRARY Skirmish \d+ ', '', p) for p in pages]
        contents = [bm.get_dest().get_index() + 1 for bm in doc.get_toc() if bm.get_title() == "Contents"]
        if contents != [2] or not body[1].startswith("Contents "):
            raise ValueError("The Contents bookmark must open the contents immediately after the cover")
        front = " ".join(body[1:folios[CHAPTERS[0].stem]-1])
        routes = {"worked open-board encounter": "appendix-d-example",
                  "how to read and cite a rule": "contents--read-a-rule",
                  "roster price lists": "02-rosters--topic-97"}
        contents_links = internal_positions(doc, contents[0]-1)
        for label, target in routes.items():
            dest = raw.FPDF_GetNamedDestByName(doc, target.encode())
            if not dest or destination_position(doc, dest) not in contents_links:
                raise ValueError(f"Contents link does not reach its heading: {label}")
            if f"{label} (Book p. {folios[target]})" not in front:
                raise ValueError(f"The printed first-reader route is missing its destination: {label}")
        finished_pdf = {
            "contents_bookmark": contents[0],
            "reader_routes": {label: folios[target] for label, target in routes.items()},
            "dense_references": check_dense_references(folios, body),
            "attack_profiles": check_attack_profiles(folios, body),
            "deployment_coordinates": check_deployment_table(folios, body),
            "encounter_continuations": check_encounter_continuations(body, folios),
        }
        return finished_pdf, check_study(doc, require_edition=False)
