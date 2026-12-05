"""Check an Alice release against its issued PDFs and editable sources."""

import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile

import pikepdf
import pymupdf

from build import AIDS, BOOK, FIGURES, HERE, ROOT, SHEETS, digest, plain, require, struct_nodes
try:
    from alice.packs import pack as pack_path
except ModuleNotFoundError:  # run as a script from alice/
    from packs import pack as pack_path


def page_links(page):
    # A PDF rewrite can renumber objects without changing link targets or hit areas.
    return [{k: v for k, v in link.items() if k != "xref"} for link in page.get_links()]


def verify_form(original, revised):
    before = list(original.widgets())
    after = list(revised.widgets())
    require(len(before) == len(after) == 47, "Record field count differs")
    for previous, current in zip(before, after):
        expected = previous.field_name
        if expected == "Four Doors v1 (separate sheet)":
            expected = "Open placement"
        require((current.field_name, current.field_type, current.rect, current.field_value) ==
                (expected, previous.field_type, previous.rect, previous.field_value),
                f"Unexpected change to field {expected}")
        if expected.startswith("Chapter ") and expected.endswith(" income"):
            require("Prize-Giving ledger" in current.field_label, expected)

    for field in after:
        if field.field_name == "Open placement":
            field.field_value = field.on_state()
            field.update()
        if field.field_name == "Chapter 1 income":
            field.field_value = "0 / 4"
            field.update()
    with pymupdf.open(stream=revised.parent.tobytes()) as filled:
        read_back = {w.field_name: w.field_value for w in filled[65].widgets()}
        require(read_back["Open placement"] not in ("", "Off") and
                read_back["Chapter 1 income"] == "0 / 4", "Record save/reopen failed")


def verify_tagging(candidate):
    with pikepdf.open(io.BytesIO(candidate)) as doc:
        require(not doc.check_pdf_syntax(), "PDF syntax check failed")
        tree = doc.Root.StructTreeRoot
        ids = pikepdf.NameTree(tree.IDTree)
        owners = pikepdf.NumberTree(tree.ParentTree)[doc.pages[61].StructParents]
        for i in range(3):
            name = f"alice-trial-{i + 1}-last-word"
            heading = ids[name]
            require(heading.S == pikepdf.Name.TH and heading.A.Scope == pikepdf.Name.Column
                    and heading.objgen == owners[77 + i].objgen, f"Invalid Trial header {name}")
            rows = [child for child in heading.P.P.K
                    if isinstance(child, pikepdf.Dictionary) and child.get("/S") == pikepdf.Name.TR]
            require(len(rows) == 4 and len(rows[0].K) == 4 and
                    rows[0].K[3].objgen == heading.objgen, f"Incorrect row for {name}")
            for row in rows[1:]:
                require(any(name in [str(v) for v in attr.get("/Headers", [])]
                            for attr in row.K[3].A), f"Unassociated data cell for {name}")
        nodes = list(struct_nodes(tree))
        for number, description in FIGURES.items():
            figures = [n for n in nodes if n.get("/S") == pikepdf.Name.Figure and
                       n.get("/Pg") is not None and n.Pg.objgen == doc.pages[number - 1].objgen]
            require(len(figures) == 1 and str(figures[0].Alt) == description,
                    f"Missing figure description on page {number}")
        ref = pikepdf.NumberTree(tree.ParentTree)[doc.pages[64].StructParents]
        order = [n.objgen for n in ref[35].P.P.K]
        index = order.index(ref[45].objgen)
        require(order[index - 1:index + 2] == [ref[32].P.P.objgen, ref[45].objgen, ref[35].P.objgen],
                "Attempt cleanup should precede Minute six in the reference reading order")


def verify_pages(original, revised, cards, changes, version):
    require(len(original) == len(revised) == 94 and len(cards) == 27, "Incorrect pagination")
    require(original.get_toc() == revised.get_toc(), "Bookmarks differ")
    changed = []
    links = 0
    for number, (before, after) in enumerate(zip(original, revised), 1):
        require(before.rect == after.rect, f"Page dimensions differ at {number}")
        current_links = page_links(after)
        require(page_links(before) == current_links, f"Links differ on page {number}")
        links += len(current_links)
        rendering = after.get_pixmap().digest
        if before.get_pixmap().digest != rendering:
            changed.append(str(number))
        if number >= 68:
            sheet = cards[number - 68]
            require(sheet.get_pixmap().digest == rendering and sheet.get_text() == after.get_text(),
                    f"Cut sheet differs from book page {number}")
        if str(number) in changes:
            spans = [s for block in after.get_text("dict")["blocks"]
                     for line in block.get("lines", []) for s in line["spans"]]
            for edit in changes[str(number)]:
                text = edit["now"].format(alice=version)
                matches = [s for s in spans if text in plain(s["text"])]
                require(len(matches) == 1, f"Revised line missing or repeated on {number}: {text}")
                left, top, right, bottom = matches[0]["bbox"]
                require(52 <= left < right <= after.rect.width - 52 and
                        0 <= top < bottom <= after.rect.height, f"Text exceeds margins: {text}")
    require(set(changed) == set(changes), f"Unexpected visual differences: {changed}")
    verify_form(original[65], revised[65])
    print(f"94 pages, 27 equivalent cut sheets, {links} links, "
          f"{len(revised.get_toc())} bookmarks and 47 form fields verified.")
    print(f"Visible edits confined to pages {', '.join(changed)}.")


def verify(output=None):
    edition = json.loads((HERE / "edition.json").read_text())
    changes = json.loads((HERE / "book-edits.json").read_text())
    version = edition["alice"]
    if output is None:
        output = pack_path(version)
    docket = ROOT / "baseline" / "docket" / f"card-engine-rules-{edition['docket']}.pdf"
    source = ROOT / "baseline" / "alice" / "Sentence-First-Playtest-Pack.zip"
    require(digest(docket.read_bytes()) == edition["docket_pdf_sha256"], "Docket pin differs")
    require(digest(source.read_bytes()) == edition["original_pack_sha256"], "Original ZIP differs")
    with ZipFile(source) as baseline, ZipFile(output) as pack:
        files = {name: pack.read(name) for name in pack.namelist()}
        names = {BOOK, SHEETS, *AIDS, "READ-ME.md", "MANIFEST.json"}
        require(len(pack.namelist()) == len(names) and set(files) == names, "Unexpected pack members")
        manifest = json.loads(files.pop("MANIFEST.json"))
        require(manifest["alice"] == version and manifest["docket"] == edition["docket"] and
                manifest["baseline"] == edition, "Manifest edition differs")
        require(manifest["sha256"] == {n: digest(data) for n, data in files.items()},
                "Manifest output hashes differ")
        for aid in AIDS:
            require(files[aid] == (HERE / "aids" / aid).read_bytes(), f"Stale aid: {aid}")
            require(all(pin.encode() in files[aid] for pin in (version, edition["docket"])),
                    f"Missing version in {aid}")
        require(files["READ-ME.md"] == (HERE / "CHANGES.md").read_bytes(), "Stale release notes")
        require(files[SHEETS] == baseline.read(SHEETS) and
                digest(files[SHEETS]) == edition["original_sheets_sha256"], "Replacement cards differ")
        original = baseline.read(BOOK)
        require(digest(original) == edition["original_book_sha256"], "Original book differs")
    with (pymupdf.open(stream=original) as old, pymupdf.open(stream=files[BOOK]) as new,
          pymupdf.open(stream=files[SHEETS]) as cards):
        verify_pages(old, new, cards, changes, version)
    verify_tagging(files[BOOK])
    print(f"Alice {version} on Docket {edition['docket']} passed. ZIP SHA-256 {digest(output.read_bytes())}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path)
    verify(parser.parse_args().output)
