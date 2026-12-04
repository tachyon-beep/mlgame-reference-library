"""Issue the proofed manual and matching pack for the 1200Z Alice stock."""

import argparse
from datetime import datetime
import io
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf

from alice.build import BOOK, edit_page, require
from alice.experiments.editorial import (
    MANUAL,
    PACK,
    RELEASES,
    VERSION as STOCK,
    checked,
    digest,
)

VERSION = "0001-20261130T1249Z"
WANDERING = "go if you have a Turn left. Two passes in a row end Wandering. "
PACK_DIGEST = "ae41a0cc496c4e324cd7e92675b77638dcafc4a6ca2a59e9b58e1cf7eab60da6"
# An inherited white paint operation crosses the bottom of the final body line.
# Remove only this exact, self-contained drawing from the pinned reference.
WHITE_RECT = (
    b"q\n53.96484 439.43998 464.27668 27.91501 re\nh\n1 1 1 RG\n1 1 1 rg\nB\nQ\n"
)


def apply_proof(book):
    edit_page(
        book.pages[6],
        [
            dict(
                was=WANDERING + "Lose any Turns you have left.",
                now=WANDERING + "Both players lose unused Turns.",
            )
        ],
        VERSION,
        None,
    )
    stream = book.pages[24].Contents
    data = stream.read_bytes()
    require(
        data.count(WHITE_RECT) == 1, "Expected one white rectangle on printed p. 25"
    )
    stream.write(data.replace(WHITE_RECT, b"", 1))


def verify_render(old, new):
    with pymupdf.open(stream=old) as before, pymupdf.open(stream=new) as after:
        # Only the guide identifier and the two reported pages may change on paper.
        changed = {
            p.get_label()
            for p, q in zip(after, before, strict=True)
            if p.get_pixmap().digest != q.get_pixmap().digest
        }
        require(changed == {"i", "7", "25"}, f"Unexpected rendered pages: {changed}")
        line = after[31].search_for(
            "Peeve now listens only at the Door where it actually stands."
        )
        require(len(line) == 1, "Missing final line on printed p. 25")
        # The old rectangle starts at y=374pt. The missing lower strokes must
        # actually print there; text extraction also succeeded on the broken PDF.
        lower = pymupdf.Rect(line[0].x0, 374.5, line[0].x1, line[0].y1 + 1)

        def ink(page):
            pix = page.get_pixmap(
                clip=lower, matrix=pymupdf.Matrix(3, 3), colorspace=pymupdf.csGRAY
            )
            return sum(value < 150 for value in pix.samples)

        require(
            ink(before[31]) == 0 and ink(after[31]) > 250, "Final line still covered"
        )


def build(browser, no_sandbox):
    from .assemble import merge
    from .build import prepare, render
    from .verify import verify

    source = checked(PACK, PACK_DIGEST)
    with (
        TemporaryDirectory(dir=RELEASES) as scratch,
        ZipFile(io.BytesIO(source)) as previous,
    ):
        work = Path(scratch)
        raw = prepare(work, manual_version=VERSION)
        guide = render(browser, work, no_sandbox)
        manual = work / MANUAL.name.replace(STOCK, VERSION)
        merge(guide, raw, manual, VERSION)
        verify(manual, raw)
        contents = {name: previous.read(name) for name in previous.namelist()}
        pdf = manual.read_bytes()
        verify_render(contents[BOOK], pdf)
        contents[BOOK] = pdf
        old = f"Alice and the player’s manual are **{STOCK}**."
        readme = contents["READ-ME.md"].decode()
        require(readme.count(old) == 1, "Missing edition in the pack readme")
        contents["READ-ME.md"] = readme.replace(
            old, f"Playtest manual and pack **{VERSION}** use Alice stock **{STOCK}**."
        ).encode()
        manifest = json.loads(contents.pop("MANIFEST.json"))
        manifest.update(
            manual=VERSION,
            pack=VERSION,
            parent_pack_sha256=PACK_DIGEST,
            sha256={k: digest(v) for k, v in contents.items()},
        )
        contents["MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        pack = work / PACK.name.replace(STOCK, VERSION)
        stamp = datetime.strptime(VERSION[5:], "%Y%m%dT%H%MZ").timetuple()[:6]
        with ZipFile(pack, "w") as result:
            for member in previous.infolist():
                member.date_time = stamp
                result.writestr(member, contents[member.filename])
        with ZipFile(pack) as result:
            require(
                result.testzip() is None and result.read(BOOK) == pdf,
                "Pack verification failed",
            )
        for path in (manual, pack):
            path.replace(RELEASES / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chromium", default=os.environ.get("CHROMIUM") or shutil.which("chromium")
    )
    parser.add_argument("--no-sandbox", action="store_true")
    args = parser.parse_args()
    if not args.chromium:
        parser.error("Supply the local Chromium executable with --chromium")
    build(args.chromium, args.no_sandbox)
