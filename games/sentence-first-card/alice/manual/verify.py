"""Check paper components, navigation and forms in the bound player’s manual."""

import argparse
import io
from collections import Counter
from zipfile import ZipFile

import pikepdf
import pymupdf

from .build import LABELS, OUTPUT, PACK, VERSION
from .reading_edits import READING_EDITS


def links(page, offset=0):
    return [
        (
            item["kind"],
            item.get("page", -1) - offset if "page" in item else None,
            item.get("uri"),
            item.get("nameddest"),
            tuple(item["from"]),
        )
        for item in page.get_links()
    ]


def widgets(page):
    return [
        (w.field_name, w.field_type, w.field_value, tuple(w.rect))
        for w in page.widgets()
    ]


def page_streams(page):
    contents = page.Contents
    streams = contents if isinstance(contents, pikepdf.Array) else [contents]
    return [stream.read_bytes() for stream in streams]


def verify(path):
    with ZipFile(PACK) as stock:
        raw = stock.read("Sentence-First-Illustrated.pdf")
    with pymupdf.open(stream=raw) as source, pymupdf.open(path) as result:
        n = len(LABELS)
        if [p.get_label() for p in result] != [
            *LABELS,
            *(str(i + 1) for i in range(len(source))),
        ]:
            raise ValueError("Printed and logical folios differ")
        counts = Counter()
        edited_pages = []
        for index, original in enumerate(source):
            page = result[n + index]
            if (
                page.rect != original.rect
                or links(page, n) != links(original)
                or widgets(page) != widgets(original)
            ):
                raise ValueError(
                    f"Page geometry, links or form fields changed on p. {index + 1}"
                )
            counts["reference links"] += len(page.get_links())
            counts["form fields"] += len(widgets(page))
            if page.get_pixmap().digest != original.get_pixmap().digest:
                if not 3 <= index + 1 <= 65:
                    raise ValueError(
                        f"Unexpected visual change to preserved page {index + 1}"
                    )
                edited_pages.append(index + 1)
        expected_edits = set(READING_EDITS) | {34, 64}
        if result.metadata["title"].endswith(VERSION):
            from .terms_primary import TERMS as primary
            from .terms_reference import TERMS as reference

            for section in (primary, reference):
                expected_edits.update(section)
                for printed, pairs in section.items():
                    extract = " ".join(result[n + printed - 1].get_text().split())
                    for _, revised in pairs:
                        if " ".join(revised.split()) not in extract:
                            raise ValueError(
                                f"Missing revised wording on p. {printed}: {revised!r}"
                            )
        if set(edited_pages) != expected_edits:
            raise ValueError(
                f"Unexpected set of revised reference pages: {edited_pages}"
            )
        old_outline = [
            [level, title, target + n if target > 0 else target]
            for level, title, target in source.get_toc()
        ]
        if result.get_toc()[-len(old_outline) :] != old_outline:
            raise ValueError("A numbered reference bookmark changed destination")
        counts["bookmarks"] = len(result.get_toc())
        for page in result.pages(0, n):
            for link in page.get_links():
                if link["kind"] != pymupdf.LINK_GOTO or not 0 <= link["page"] < len(
                    result
                ):
                    raise ValueError(f"Unresolved teaching link on {page.get_label()}")
                counts["guide links"] += 1
        record = result[n + 65]
        field = next(w for w in record.widgets() if w.field_name == "Pair")
        field.field_value = "Manual proof"
        field.update()
        with pymupdf.open(stream=result.tobytes()) as reopened:
            record = reopened[n + 65]
            if (
                next(w for w in record.widgets() if w.field_name == "Pair").field_value
                != "Manual proof"
            ):
                raise ValueError("Table record did not survive saving and reopening")
    with pikepdf.open(path) as pdf, pikepdf.open(io.BytesIO(raw)) as pinned:
        if pdf.check_pdf_syntax() or not pdf.Root.MarkInfo.Marked:
            raise ValueError("PDF syntax or document tags failed")
        for printed in range(68, 95):
            if page_streams(pdf.pages[n + printed - 1]) != page_streams(
                pinned.pages[printed - 1]
            ):
                raise ValueError(f"Cut-sheet drawing commands changed on p. {printed}")
        ids = pikepdf.NameTree(pdf.Root.StructTreeRoot.IDTree)
        if not set(pikepdf.NameTree(pinned.Root.StructTreeRoot.IDTree).keys()) <= set(
            ids.keys()
        ):
            raise ValueError("Original table association IDs lost")
    print("Verified", dict(counts))
    print("Reference pages with visible editorial changes:", edited_pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="?", default=OUTPUT)
    verify(parser.parse_args().pdf)
