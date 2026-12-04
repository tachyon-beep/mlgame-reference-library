"""Independently verify the experimental paper release against its frozen control."""

import argparse
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import unicodedata
from zipfile import ZipFile

import pikepdf
import pymupdf as fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE.parent)]
from alice.build import AIDS, BOOK, SHEETS  # noqa: E402
from alice.verify import page_links, verify_form, verify_tagging  # noqa: E402

# Bounds enclose only the edition lines, counts, new prose, or altered printed cell.
# All ink outside these rectangles must match at 144 dpi, including neighbouring cards.
REGIONS = {
    1: [(305, 699, 443, 728)],
    15: [(370, 648, 540, 669)],
    30: [(144, 707, 157, 724)],
    31: [(55, 348, 529, 444)],
    33: [(144, 160, 157, 180), (55, 455, 529, 560)],
    43: [(55, 634, 532, 703)],
    66: [(50, 39, 540, 60)],
    67: [(50, 39, 540, 60)],
    70: [(393, 297, 566, 536)],
    75: [(35, 545, 208, 787)],
    88: [(24, 369, 290, 411)],
}
CARD_PAGES = {"c03-6": (31, 70), "c08-7": (33, 75)}
TAG_PAGES = (30, 31, 33, 43, 70, 75, 88)


def insist(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def plain(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def text(page, clip=None):
    return plain(page.get_text(clip=fitz.Rect(clip) if clip else None))


def untagged_text(page, parent_tree):
    parents = parent_tree[page.StructParents]
    tags = []
    uncategorized = 0
    for args, operator in pikepdf.parse_content_stream(page):
        op = str(operator)
        if op in ("BDC", "BMC"):
            props = args[-1]
            mcid = (
                int(props.MCID)
                if isinstance(props, pikepdf.Dictionary) and "/MCID" in props
                else None
            )
            if mcid is not None:
                insist(
                    0 <= mcid < len(parents) and parents[mcid] is not None,
                    f"Orphaned marked-content identifier {mcid}",
                )
            tags.append(mcid)
        elif op == "EMC":
            tags.pop()
        elif op in ("Tj", "TJ", "'", '"') and all(x is None for x in tags):
            uncategorized += 1
    insist(not tags, "Unclosed marked content")
    return uncategorized


def verify_semantics(control_bytes, candidate_bytes):
    with (
        pikepdf.open(io.BytesIO(control_bytes)) as old,
        pikepdf.open(io.BytesIO(candidate_bytes)) as new,
    ):
        a = pikepdf.NumberTree(old.Root.StructTreeRoot.ParentTree)
        b = pikepdf.NumberTree(new.Root.StructTreeRoot.ParentTree)
        for n in TAG_PAGES:
            old_count = untagged_text(old.pages[n - 1], a)
            new_count = untagged_text(new.pages[n - 1], b)
            insist(
                new_count <= old_count,
                f"Page {n}: additional text outside the accessibility structure ({old_count} → {new_count})",
            )


def art(page):
    return [
        (im["bbox"], im["transform"], im["digest"])
        for im in page.get_image_info(hashes=True)
    ]


def verify_pages(old, new, cuts):
    insist(len(old) == len(new) == 94 and len(cuts) == 27, "Unexpected page counts")
    insist(old.get_toc() == new.get_toc(), "Bookmarks differ")
    links = 0
    for n, (before, after) in enumerate(zip(old, new), 1):
        insist(
            before.rect == after.rect and art(before) == art(after),
            f"Page {n}: page dimensions or artwork changed",
        )
        page_bookmarks = page_links(after)
        insist(
            page_bookmarks == page_links(before),
            f"Page {n}: link area or destination changed",
        )
        links += len(page_bookmarks)
        if n not in REGIONS:
            insist(text(before) == text(after), f"Page {n}: unexpected text change")
        scale = fitz.Matrix(2, 2)
        a = before.get_pixmap(matrix=scale)
        b = after.get_pixmap(matrix=scale)
        insist(
            (a.digest != b.digest) == (n in REGIONS),
            f"Page {n}: unexpected render change or missing edit",
        )
        if n >= 68:
            sheet = cuts[n - 68]
            insist(
                sheet.get_text() == after.get_text()
                and sheet.get_pixmap(matrix=scale).digest == b.digest,
                f"Page {n}: standalone cut sheet differs",
            )
        for bounds in REGIONS.get(n, ()):
            masked = (fitz.Rect(bounds) * scale).irect
            a.set_rect(masked, (255, 255, 255))
            b.set_rect(masked, (255, 255, 255))
        insist(
            a.digest == b.digest,
            f"Page {n}: unexpected change outside permitted region",
        )
    verify_form(old[65], new[65])
    return links


def row_number(page, label):
    (match,) = page.search_for(label)
    entries = [
        w[4]
        for w in page.get_text("words")
        if 145 < w[0] < 156 and abs(w[1] - match.y0) < 4
    ]
    (number,) = entries
    return number


def verify_wording(book, spec, files):
    release, control = spec["alice"], spec["control"]
    for n in (1, 66, 67):
        insist(
            release in text(book[n - 1]) and control not in text(book[n - 1]),
            f"Page {n}: edition mismatch",
        )
    for aid in AIDS:
        html = plain(files[aid].decode())
        insist(
            release in html and control not in html and spec["docket"] in html,
            f"{aid}: edition mismatch",
        )
        insist(
            "No piece in this set causes Overruled" not in html,
            f"{aid}: obsolete Overruled statement",
        )
    for uid, (reference, physical) in CARD_PAGES.items():
        change = spec["cards"][uid]
        printed = text(book[physical - 1], REGIONS[physical][0])
        reference_text = text(book[reference - 1])
        for phrase in (change["name"], change["text"]):
            insist(
                phrase in printed and phrase in reference_text,
                f"{uid}: missing name or rules text",
            )
        insist(
            change["flavour"] in printed and change["was"] not in printed,
            f"{uid}: flavour or predecessor mismatch",
        )
        insist(
            f"1 copy · {change['price']} Comfit" in reference_text,
            f"{uid}: wrong deck list count or price",
        )
        insist(
            change["name"] in files[AIDS[0]].decode(),
            f"{uid}: missing large-type reference",
        )
    insist(
        row_number(book[29], "A Clean Pocket")
        == row_number(book[32], "The Witness Must")
        == "1",
        "Retained card has incorrect multiplicity",
    )
    insist(
        "See Overruled! on p. 33" in text(book[14]),
        "Missing Overruled cross-reference on p. 15",
    )
    insist(
        "No piece in this set causes Overruled" not in " ".join(text(p) for p in book),
        "Book retains obsolete stock statement",
    )
    insist(
        spec["door"]["text"] in text(book[42], REGIONS[43][0]),
        "D09 guide reward is absent or changed",
    )
    card_reward = text(book[87], REGIONS[88][0])
    for phrase in (
        "Duchess’s Kitchen (permanent Place)",
        "After departures",
        "empty surviving Place space",
        "off-stage if none",
        "even if unpaid",
        "No Footman arrives",
    ):
        insist(phrase in card_reward, f"D09 print card lacks {phrase}")


def verify(candidate=None):
    spec = json.loads((HERE / "stock-edits.json").read_text())
    control = ROOT / "releases" / f"Sentence-First-Playtest-Pack-{spec['control']}.zip"
    candidate = (
        candidate
        or ROOT / "releases" / f"Sentence-First-Playtest-Pack-{spec['alice']}.zip"
    )
    insist(
        digest(control.read_bytes()) == spec["control_pack_sha256"],
        "Incorrect control ZIP",
    )
    with ZipFile(control) as frozen, ZipFile(candidate) as pack:
        insist(
            Counter(pack.namelist()) == Counter(frozen.namelist()),
            "Unexpected or duplicate pack member",
        )
        old_book = frozen.read(BOOK)
        files = {k: pack.read(k) for k in pack.namelist()}
    manifest = json.loads(files.pop("MANIFEST.json"))
    for key in ("alice", "docket", "docket_sha256", "control_pack_sha256"):
        insist(manifest[key] == spec[key], f"Manifest {key} differs")
    insist(
        manifest["sha256"] == {k: digest(v) for k, v in files.items()},
        "Manifest payload digest differs",
    )
    stock = ROOT / "webgame/data" / f"stock-{spec['alice']}.json"
    insist(
        digest(stock.read_bytes()) == manifest["stock_sha256"],
        "Digital content digest differs",
    )
    insist(
        files["READ-ME.md"] == (HERE / "README.md").read_bytes(), "Release notes differ"
    )
    with (
        fitz.open(stream=old_book) as previous,
        fitz.open(stream=files[BOOK]) as book,
        fitz.open(stream=files[SHEETS]) as sheets,
    ):
        verify_wording(book, spec, files)
        links = verify_pages(previous, book, sheets)
        bookmarks = len(book.get_toc())
    verify_tagging(files[BOOK])
    verify_semantics(old_book, files[BOOK])
    print(
        f"{spec['alice']}: 94 pages, 27 cut sheets, {links} links, {bookmarks} bookmarks, 47 fields. "
        f"144-dpi render changes confined to the specified areas on {len(REGIONS)} pages; artwork and form round trip verified."
    )
    print(f"Archive SHA-256 {digest(candidate.read_bytes())}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    verify(parser.parse_args().candidate)
