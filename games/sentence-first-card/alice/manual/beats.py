"""Issue the Beat vocabulary on the proofed Alice stock and its cut sheets."""

import argparse
import io
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pikepdf as pdf
import pymupdf

from alice.build import BOOK, SHEETS, digest, font_map, require
from alice.experiments.editorial import DATA, RELEASES
from alice.experiments.editorial import VERSION as PREVIOUS
from alice.manual.proof_candidate import VERSION as PARENT
from alice.packs import pack as pack_path

VERSION = "0001.20261130T2250Z"
PARENT_SHA = "33a656583818ff244cfd849b67fe59a6beb41328ca9cc304632d8487cb54cbf0"
COUNTER = re.compile(r"\bMinute(s?)\b")


def wording(text):
    return COUNTER.sub(r"Beat\1", text).replace(PREVIOUS, VERSION)


def guide_text(html):
    first = "The Alice player has six Minutes to clear three stages. Read across row I on the “EAT ME” opener. At each stage choose route A or route B."
    require(html.count(first) == 1, "Missing the first teaching example")
    return wording(
        html.replace(
            first,
            "Alice has six moves, called <b>Beats</b>, to clear three stages. Take your time. On row I of “EAT ME”, choose route A or B at each stage.",
        )
    )


def _decode(raw, mapping):
    if mapping is None:
        return raw.decode("latin1")
    return "".join(
        mapping.get(int.from_bytes(raw[i : i + 2]), "�") for i in range(0, len(raw), 2)
    )


def _revise_stream(stream, resources, fonts):
    ops = list(pdf.parse_content_stream(stream))
    draws = []
    changed = False
    mapping = None

    def flush():
        nonlocal changed
        if not draws:
            return
        text = "".join(value for _, value in draws)
        revised = wording(text)
        if text != revised:
            encoder = {v: k for k, v in mapping.items()} if mapping else None
            raw = (
                b"".join(encoder[c].to_bytes(2) for c in revised)
                if encoder
                else revised.encode("latin1")
            )
            # Chromium positions some letters one at a time. Draw the
            # revised line once, retaining the position of the next run.
            for i, (index, _) in enumerate(draws):
                ops[index] = (
                    [pdf.String(raw if i == 0 else b"")],
                    pdf.Operator("Tj"),
                )
            changed = True
        draws.clear()

    for index, (args, op) in enumerate(ops):
        cmd = str(op)
        if cmd in ("Tj", "TJ"):
            values = args if cmd == "Tj" else args[0]
            chunks = [bytes(v) for v in values if isinstance(v, pdf.String)]

            draws.append((index, "".join(_decode(raw, mapping) for raw in chunks)))
        elif cmd not in ("Td", "TD") or args[1] != 0:
            flush()
            if cmd == "Tf":
                font = resources[str(args[0])]
                if font.objgen not in fonts:
                    fonts[font.objgen] = (
                        font_map(font) if str(font.Encoding) == "/Identity-H" else None
                    )
                mapping = fonts[font.objgen]
    flush()
    if changed:
        stream.write(pdf.unparse_content_stream(ops))


def revise_pages(book):
    """Retain the original tags, fonts, baselines and card imposition."""
    fonts = {}
    for page in book.pages:
        contents = page.Contents
        streams = contents if isinstance(contents, pdf.Array) else [contents]
        for stream in streams:
            _revise_stream(stream, page.Resources.Font, fonts)


def verify_pages(old, new, guide=0):
    from .verify import links, widgets

    def compact(text):
        return "".join(text.split())

    with pymupdf.open(stream=old) as source, pymupdf.open(stream=new) as result:
        require(len(source) == len(result), "Page count changed")
        if guide:
            require(
                [p.get_label() for p in source] == [p.get_label() for p in result],
                "Folio changed",
            )
            require(
                [
                    [level, wording(title), page]
                    for level, title, page in source.get_toc()
                ]
                == result.get_toc(),
                "Bookmark changed",
            )
            require(
                "six moves, called Beats" in result[1].get_text(),
                "Missing first-use explanation",
            )
        for i, (before, after) in enumerate(zip(source, result, strict=True)):
            if i < guide:
                require(
                    not COUNTER.search(after.get_text()),
                    f"Old term on guide leaf {i + 1}",
                )
                require(
                    [l["page"] for l in before.get_links()]
                    == [l["page"] for l in after.get_links()],
                    "Guide link destination changed",
                )
                continue

            # Ignore only layout whitespace between separately positioned text spans.
            require(
                compact(wording(before.get_text())) == compact(after.get_text()),
                f"Unexpected printed text on {before.get_label()} (page {i + 1})",
            )
            require(
                before.rect == after.rect
                and links(before) == links(after)
                and widgets(before) == widgets(after),
                f"Geometry or navigation changed on {i + 1}",
            )
            if wording(before.get_text()) == before.get_text():
                require(
                    before.get_pixmap().digest == after.get_pixmap().digest,
                    f"Unrelated visual change on {i + 1}",
                )


def build(browser, no_sandbox):
    from .assemble import merge
    from .build import prepare, render

    parent = pack_path(PARENT)
    require(digest(parent.read_bytes()) == PARENT_SHA, "Incorrect parent pack")
    with TemporaryDirectory(dir=RELEASES) as temp, ZipFile(parent) as source:
        work = Path(temp)
        raw = prepare(work, manual_version=VERSION)
        guide = render(browser, work, no_sandbox)
        manual = work / f"Sentence-First-Manual-{VERSION}.pdf"
        merge(guide, raw, manual, VERSION)
        files = {n: source.read(n) for n in source.namelist()}
        verify_pages(files[BOOK], manual.read_bytes(), guide=7)
        files[BOOK] = manual.read_bytes()
        with pdf.open(io.BytesIO(files[SHEETS])) as sheets:
            revise_pages(sheets)
            out = io.BytesIO()
            sheets.save(out, deterministic_id=True)
        verify_pages(files[SHEETS], out.getvalue())
        files[SHEETS] = out.getvalue()
        for name, payload in files.items():
            if name.endswith((".md", ".html")):
                files[name] = (
                    wording(payload.decode()).replace(PARENT, VERSION).encode()
                )
        with (
            pymupdf.open(stream=files[BOOK]) as book,
            pymupdf.open(stream=files[SHEETS]) as sheets,
        ):
            for page, bound in zip(sheets, list(book)[-len(sheets) :], strict=True):
                require(
                    page.get_pixmap().digest == bound.get_pixmap().digest,
                    f"Sheet {page.number + 1} differs from the manual",
                )
        stock = wording((DATA / f"stock-{PREVIOUS}.json").read_text()).encode()
        manifest = json.loads(files.pop("MANIFEST.json"))
        manifest.update(
            alice=VERSION,
            manual=VERSION,
            pack=VERSION,
            source_alice=PREVIOUS,
            parent_pack_sha256=PARENT_SHA,
            source_pack_sha256=PARENT_SHA,
            stock_sha256=digest(stock),
            sha256={k: digest(v) for k, v in files.items()},
        )
        files["MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        pack_file = work / pack_path(VERSION).name
        with ZipFile(pack_file, "w") as out:
            for member in source.infolist():
                member.date_time = datetime.strptime(
                    VERSION[5:], "%Y%m%dT%H%MZ"
                ).timetuple()[:6]
                out.writestr(member, files[member.filename])
        with ZipFile(pack_file) as out:
            require(
                out.testzip() is None and out.read(BOOK) == manual.read_bytes(),
                "Pack verification failed",
            )
        (DATA / f"stock-{VERSION}.json").write_bytes(stock)
        for path in (manual, pack_file):
            path.replace(RELEASES / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chromium",
        default=shutil.which("chromium"),
        required=not shutil.which("chromium"),
    )
    parser.add_argument("--no-sandbox", action="store_true")
    opts = parser.parse_args()
    build(opts.chromium, opts.no_sandbox)
