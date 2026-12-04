"""Verify the editorial release from its packaged components and frozen predecessors."""

import io
import json
from collections import Counter
from html import unescape
from pathlib import Path
from zipfile import ZipFile

import pikepdf
import pymupdf

from alice.build import AIDS, BOOK, SHEETS
from alice.experiments.verify import art, digest, insist, plain, untagged_text
from webgame.build_stock import cards, read_door

ROOT = Path(__file__).resolve().parents[2]
RELEASES = ROOT / "releases"
VERSION = "0001.20261130T1200Z"
PRIOR = "0001.20261130T0820Z"
DOCKET = "0001.20261128T1215Z"
OFFICERS = "The Officers of the Court"

# Changed ink on the sheets is restricted to the Ribbon's edition stamp,
# Overruled!, the Officers and the top left Door card on sheet 21.
SHEET_EDITS = {
    3: (394, 518, 499, 534),
    8: (35, 545, 208, 787),
    13: (211, 545, 385, 787),
    21: (24, 32, 296, 417),
}


def verify_archive():
    docket = ROOT / "baseline/docket" / f"card-engine-rules-{DOCKET}.pdf"
    previous = RELEASES / f"Sentence-First-Playtest-Pack-{PRIOR}.zip"
    old_manual = RELEASES / "Sentence-First-Manual-0001.20261130T1111Z.pdf"
    catalogue = ROOT / "webgame/data"
    previous_stock = catalogue / f"stock-{PRIOR}.json"
    pins = {
        docket: "f78ec954a575d44198443d2819e9dfd415cd026c7f5645b1b96c78428b1f76f6",
        previous: "55eadbb01ab49c8ef98e436d12d4f1024f1d2b1b190b9bbc2b02b304e2efdb22",
        previous_stock: "7ed2599ce8ef2b908a10837a74c9455c64174ff7c5111dbc0478f12276ea9b6e",
        old_manual: "64f84d74bbfc9f86bc1efec54cca1a07bf3d15aa660bff78eab3f417ef474448",
    }
    for path, pin in pins.items():
        insist(
            digest(path.read_bytes()) == pin, f"Previous release changed: {path.name}"
        )
    pack_path = RELEASES / f"Sentence-First-Playtest-Pack-{VERSION}.zip"
    keys = (BOOK, SHEETS, *AIDS, "READ-ME.md", "PLAYTEST-NOTES.md", "MANIFEST.json")
    with ZipFile(pack_path) as pack:
        insist(
            Counter(pack.namelist()) == Counter(keys),
            "Unexpected or missing pack member",
        )
        files = {key: pack.read(key) for key in keys}
    manifest = json.loads(files.pop("MANIFEST.json"))
    digital = (catalogue / f"stock-{VERSION}.json").read_bytes()
    checks = {
        "alice": VERSION,
        "manual": VERSION,
        "docket": DOCKET,
        "source_alice": PRIOR,
        "control_alice": "0001.20261130T0444Z",
        "source_pack_sha256": pins[previous],
        "docket_sha256": pins[docket],
        "stock_sha256": digest(digital),
        "sha256": {key: digest(value) for key, value in files.items()},
    }
    for key, expected in checks.items():
        insist(manifest.get(key) == expected, f"Manifest mismatch: {key}")
    manual = RELEASES / f"Sentence-First-Manual-{VERSION}.pdf"
    insist(manual.read_bytes() == files[BOOK], "ZIP and standalone manuals differ")
    return (
        files,
        old_manual,
        json.loads(digital),
        json.loads(previous_stock.read_bytes()),
    )


def verify_stock(old, current, book):
    # Permit exactly two wording changes and an edition stamp. Everything else,
    # including all prices, routes, gifts, timings and quantities, must compare equal.
    updated_card = current["cards"]["c08-7"]["text"]
    updated_profile = current["profiles"][OFFICERS]["fields"]["Objection"]
    insist(
        updated_card != old["cards"]["c08-7"]["text"],
        "Overruled wording did not change",
    )
    old_officers = old["profiles"][OFFICERS]["fields"]
    insist(
        updated_profile != old_officers["Objection"], "Officers wording did not change"
    )
    old["alice"] = VERSION
    old["cards"]["c08-7"]["text"] = updated_card
    old_officers["Objection"] = updated_profile
    insist(current == old, "Catalogue drift outside the two wording changes")
    printed = list(book.pages(7))
    deck, aspects, profiles = cards(printed)
    doors = {door["id"]: door for door in (read_door(printed, i) for i in range(33))}
    actual = dict(
        alice=VERSION,
        docket=DOCKET,
        cards=deck,
        aspects=aspects,
        profiles=profiles,
        doors=doors,
    )
    insist(
        actual == current,
        "Printed rules or card costs diverge from the digital catalogue",
    )
    for n, rule in ((28, updated_profile), (33, updated_card)):
        page = plain(printed[n - 1].get_text())
        insist(
            plain(rule) in page,
            f"Card catalogue on printed p. {n} diverges from its face",
        )
    for clause in (
        "required capability",
        "visiting Alice who isn’t leading could legally give",
        "No visiting Alice except the one who leads",
        "this Try",
    ):
        insist(
            clause in updated_profile,
            f"Officers: missing eligibility or scope ({clause})",
        )
    for clause in (
        "Have the Last Word",
        "active heart Door",
        "Retort",
        "contributions",
        "payment Pet Peeves",
        "still active",
        "Speaking Up",
        "Let It Pass",
    ):
        insist(
            clause in updated_card,
            f"Overruled!: missing timing or condition ({clause})",
        )


def verify_sheets(book, old_manual, cuts):
    insist(len(book) == 101 and len(cuts) == 27, "Wrong extent for book or sheets")
    insist(
        [p.get_label() for p in book] == [p.get_label() for p in old_manual],
        "Page labels changed",
    )
    matrix = pymupdf.Matrix(2, 2)
    for i, cut in enumerate(cuts, 1):
        page = book[73 + i]
        old = old_manual[73 + i]
        insist(cut.rect == page.rect == old.rect, f"Sheet {i}: unexpected paper size")
        image = page.get_pixmap(matrix=matrix)
        insist(
            image.digest == cut.get_pixmap(matrix=matrix).digest
            and page.get_text() == cut.get_text(),
            f"Sheet {i}: standalone and bound copies differ",
        )
        original = old.get_pixmap(matrix=matrix)
        if i in SHEET_EDITS:
            insist(image.digest != original.digest, f"Sheet {i}: expected edit missing")
            mask = (pymupdf.Rect(SHEET_EDITS[i]) * matrix).irect
            for pixmap in (image, original):
                pixmap.set_rect(mask, (255, 255, 255))
        insist(image.digest == original.digest, f"Sheet {i}: unexpected changed ink")


def verify_tags(old_path, raw):
    with pikepdf.open(old_path) as old, pikepdf.open(io.BytesIO(raw)) as new:
        insist(
            not new.check_pdf_syntax() and new.Root.MarkInfo.Marked,
            "PDF structure or syntax failed",
        )
        before = pikepdf.NumberTree(old.Root.StructTreeRoot.ParentTree)
        after = pikepdf.NumberTree(new.Root.StructTreeRoot.ParentTree)
        for n in (15, 23, 25, 28, 33, 43, 65, 70, 75, 80, 88):
            insist(
                untagged_text(new.pages[n + 6], after)
                <= untagged_text(old.pages[n + 6], before),
                f"New untagged text on printed p. {n}",
            )


def verify():
    files, old_path, current, prior = verify_archive()
    with (
        pymupdf.open(stream=files[BOOK]) as book,
        pymupdf.open(old_path) as old,
        pymupdf.open(stream=files[SHEETS]) as cuts,
    ):
        verify_stock(prior, current, book)
        verify_sheets(book, old, cuts)
        for i in range(7, len(book)):
            insist(
                art(book[i]) == art(old[i]), f"Artwork changed on printed p. {i - 6}"
            )
        for i in (0, 7, 72, 73, 76, 81):
            insist(
                VERSION in book[i].get_text(),
                f"Missing edition stamp on {book[i].get_label()}",
            )
        insist(
            "prize-giving-ledger.html" in plain(book[6].get_text()).lower(),
            "Missing ledger filename on leaf vii",
        )
        trimming = plain(book[31].get_text())
        for term in (
            "A Ribbon for the Visit",
            "Riverbank",
            "Slate for the Jury",
            "live Door",
            "clean finish",
        ):
            insist(term in trimming, f"Printed p. 25: trimming example missing {term}")
        card = cuts[20]
        door = pymupdf.Rect(24, 32, 295, 420)
        arrival = card.search_for("The Frog-Footman", clip=door)[0]
        grid = card.search_for("Pos.", clip=door)[0]
        rewards = card.search_for("Duchess’s Kitchen", clip=door)
        insist(
            any(arrival.y0 - 2 <= reward.y0 < grid.y0 for reward in rewards),
            "Sheet 21: missing Kitchen cue beside Arrival before the grid",
        )
    for published, source in (
        ("READ-ME.md", "editorial-readme.md"),
        ("PLAYTEST-NOTES.md", "playtest-notes.md"),
    ):
        insist(
            files[published] == (Path(__file__).parent / source).read_bytes(),
            f"{published} differs from the edited source",
        )
    for aid in AIDS:
        text = unescape(files[aid].decode())
        insist(VERSION in text and DOCKET in text, f"Edition missing on {aid}")
        insist(
            "If Overruled still applies" not in text, f"{aid} omits the heart recheck"
        )
    notes = plain(files["PLAYTEST-NOTES.md"].decode()).casefold()
    for term in (
        "ribbon",
        "opening hand",
        "instead",
        "comfits actually paid",
        "comfits saved by ribbon",
        "d09",
        "before she chooses",
        "what on the table",
        "first answer",
        "wonderland",
    ):
        insist(term in notes, f"Playtest notes missing {term}")
    verify_tags(old_path, files[BOOK])
    print(
        f"{VERSION}: packaged manual matches standalone, all 27 sheets match at 144 dpi, "
        "80 deck cards, 6 Alices, all profiles and 33 Doors match digital stock."
    )


if __name__ == "__main__":
    verify()
