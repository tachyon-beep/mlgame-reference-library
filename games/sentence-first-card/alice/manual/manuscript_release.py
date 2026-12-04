"""Build and check the 1153Z manuscript, paper pack and its stock manifest."""
from collections import Counter
from datetime import datetime
import html
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf

from alice.build import BOOK, SHEETS, digest, plain, require
from .beats import VERSION as PREVIOUS
from .build import HERE, ROOT
from .manuscript_bind import VERSION, bind
from .manuscript_guide import build_guide
from .manuscript_reference import build_reference, reference_pages
from .manuscript_sheets import build_sheets
from .verify import widgets

RELEASES = ROOT / "releases"
MANUSCRIPT = HERE / f"Sentence-First-Manual-{VERSION}.md"
STOCK = ROOT / "webgame" / "data" / f"stock-{VERSION}.json"
PARENT = RELEASES / f"Sentence-First-Manual-{PREVIOUS}.pdf"
PARENT_PACK = RELEASES / f"Sentence-First-Playtest-Pack-{PREVIOUS}.zip"
PARENT_PACK_SHA = "500509de7f6918213ebf3ecae5372d45484637a7efbcd9a22ed2854cac426468"
LARGE_TYPE = "Large-Type-Table-Reference.html"


def verify_book(manual, sheets):
    pages = reference_pages(MANUSCRIPT)
    with pymupdf.open(manual) as book, pymupdf.open(sheets) as loose, pymupdf.open(PARENT) as original:
        require(len(book) == 101 and len(loose) == 27, "Incomplete book or card sheets")
        require(book.get_page_labels() == original.get_page_labels(), "Changed printed folios")
        require(book.get_toc() == original.get_toc(), "Changed bookmark destinations")
        require(widgets(book[72]) == widgets(original[72]), "Table record fields changed")
        require(VERSION in book[72].get_text(), "Stale edition on the table record")
        for n in range(1, 68):
            if n == 66:
                continue
            manuscript = re.sub(r'\]\([^)]+\)', ']', pages[n])
            def words(text):
                return Counter(re.findall(r"\w+|♥", plain(text).casefold()))
            missing = words(manuscript) - words(book[n + 6].get_text())
            require(not missing, f"Manuscript text missing on p. {n}: {missing}")
        for sheet, bound in zip(loose, list(book)[74:], strict=True):
            require(sheet.get_pixmap().digest == bound.get_pixmap().digest,
                    f"Sheet {sheet.number + 1} differs from its bound copy")
        for p in book:
            for link in p.get_links():
                require("manual.invalid" not in link.get("uri", ""), "Unbound navigation link")


def update_aids(files, stock):
    for name in list(files):
        if name.endswith((".html", ".md")):
            files[name] = files[name].decode().replace(PREVIOUS, VERSION).encode()
    reference = files[LARGE_TYPE].decode()
    start = reference.index("<section><h2>Experimental stock</h2>")
    end = reference.index("</section>", start)
    cards = [stock["cards"][uid] for uid in ("c08-7", "c03-6")]
    descriptions = "".join(
        f'<p><strong>{html.escape(card["name"])}</strong> · {card["price"]} '
        + ("Comfit" if card["price"] == 1 else "Comfits")
        + f'. {html.escape(card["text"])}</p>' for card in cards
    )
    d09 = reference.index("<p><strong>D09", start, end)
    reference = (reference[:start] + '<section><h2>Retorts, verdicts and rewards</h2>' +
                 descriptions + reference[d09:])
    files[LARGE_TYPE] = reference.encode()
    readme = files["READ-ME.md"].decode().replace(
        "This wording and layout revision uses the costs, routes and three stock experiments from Alice 0820Z.",
        "On D26 and D27, the ♥ affects cards from row III. A clean or muddled finish on either Door "
        "can book the first Trial from any row. Costs and route requirements carry forward from the Beat edition."
    )
    files["READ-ME.md"] = readme.encode()


def build():
    require(digest(PARENT_PACK.read_bytes()) == PARENT_PACK_SHA, "Unexpected parent pack")
    stock = json.loads(STOCK.read_bytes())
    require(stock["alice"] == VERSION, "Incorrect Alice stock")
    with TemporaryDirectory(dir=RELEASES) as temp, ZipFile(PARENT_PACK) as source:
        work = Path(temp)
        guide, reference, sheets = [work / f"{section}.pdf" for section in ("guide", "reference", "sheets")]
        manual = work / f"Sentence-First-Manual-{VERSION}.pdf"
        pack = work / f"Sentence-First-Playtest-Pack-{VERSION}.zip"
        build_guide(MANUSCRIPT, PARENT, guide)
        build_reference(MANUSCRIPT, PARENT, reference)
        build_sheets(MANUSCRIPT, PARENT, sheets)
        bind(PARENT, guide, reference, sheets, manual)
        verify_book(manual, sheets)

        files = {name: source.read(name) for name in source.namelist()}
        manifest = json.loads(files.pop("MANIFEST.json"))
        require(stock["docket"] == manifest["docket"], "Mismatched Docket pin")
        files[BOOK] = manual.read_bytes()
        files[SHEETS] = sheets.read_bytes()
        update_aids(files, stock)
        manifest.update(alice=VERSION, manual=VERSION, pack=VERSION, source_alice=PREVIOUS,
                        parent_pack_sha256=PARENT_PACK_SHA, source_pack_sha256=PARENT_PACK_SHA,
                        manuscript_sha256=digest(MANUSCRIPT.read_bytes()), stock_sha256=digest(STOCK.read_bytes()),
                        sha256={name: digest(data) for name, data in files.items()})
        files["MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        with ZipFile(pack, "w") as archive:
            for entry in source.infolist():
                entry.date_time = datetime.strptime(VERSION[5:], "%Y%m%dT%H%MZ").timetuple()[:6]
                archive.writestr(entry, files[entry.filename])
        with ZipFile(pack) as archive:
            require(archive.testzip() is None, "ZIP CRC check failed")
            for name, checksum in manifest["sha256"].items():
                require(digest(archive.read(name)) == checksum, f"Incorrect payload: {name}")
        for path in (manual, pack):
            path.replace(RELEASES / path.name)


if __name__ == "__main__":
    build()
