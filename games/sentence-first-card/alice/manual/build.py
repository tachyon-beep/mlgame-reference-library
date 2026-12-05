"""Typeset the editable first-game guide and bind it to the pinned illustrated rules."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERSION = "0001.20261130T1200Z"
DESIGN = HERE / "Sentence First design system.zip"
OUTPUT = ROOT / "print-and-play" / f"sentence-first-card-{VERSION.replace('.', '-', 1)}-manual.pdf"
LABELS = ("i", "ii", "iii", "iv", "v", "vi", "vii")


def check_file(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input edition: {path.name}")


def load_reference(path=None):
    if path is not None:
        return Path(path).read_bytes()
    from alice.experiments.editorial import reference_book

    return reference_book()


def prepare(work, reference=None, *, manual_version=VERSION):
    check_file(
        DESIGN, "fa016ca68f31cd9d37e4a899a8a783da43d6905ade561b6ba0283a14c776fcf0"
    )
    original = work / "original.pdf"
    original.write_bytes(load_reference(reference))
    content = "\n".join(
        (HERE / f"{name}.html").read_text()
        for name in ("welcome", "opening", "night", "closing")
    )
    from .beats import VERSION as beat_version, guide_text
    if manual_version == beat_version:
        content = guide_text(content)
    content = content.replace("{{manual_version}}", manual_version)
    with ZipFile(DESIGN) as design:
        prefix = "Sentence First/"
        css = design.read(prefix + "tokens.css").decode()
        (work / "art").mkdir()
        for asset in set(re.findall(r'src="art/([\w-]+\.png)"', content)):
            (work / "art" / asset).write_bytes(
                design.read(prefix + "assets/Illustrations/" + asset)
            )
    # The issued book embeds these families. Reuse its exact fonts with the design kit's fallback stack.
    families = {"LibreCaslonText": "Libre Caslon Text", "SourceSans3": "Source Sans 3"}
    with pymupdf.open(original) as book:
        for xref, *_ in book[0].get_fonts():
            face, _, _, binary = book.extract_font(xref)
            family, _, style = face.split("+")[-1].partition("-")
            if family not in families:
                continue
            fname = f"{family}-{style}.ttf"
            (work / fname).write_bytes(binary)
            weight = {"SemiBold": 600, "Bold": 700}.get(style, 400)
            slant = "italic" if style == "Italic" else "normal"
            css += f"\n@font-face {{font-family:'{families[family]}';src:url('{fname}');font-weight:{weight};font-style:{slant}}}"
    if content.count("</section>") != len(LABELS):
        raise ValueError("Each teaching leaf needs a printed page label")
    folios = iter(LABELS)

    def footer(_):
        return (
            f'<footer><span>Sentence First / First game</span><a href="https://manual.invalid/ref/02">'
            f"Rulebook contents</a><span>{next(folios)}</span></footer></section>"
        )

    content = re.sub("</section>", footer, content)
    html = (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Sentence First · Your first game</title>"
        + "<style>"
        + css
        + (HERE / "manual.css").read_text()
        + "</style></head><body>"
        + content
        + "</body></html>"
    )
    (work / "guide.html").write_text(html)
    return original


def render(browser, work, no_sandbox):
    guide = work / "guide.pdf"
    args = [
        str(browser),
        "--disable-gpu",
        "--disable-background-networking",
        "--no-pdf-header-footer",
        "--export-tagged-pdf",
        "--generate-pdf-document-outline",
        f"--user-data-dir={work / 'profile'}",
        f"--print-to-pdf={guide}",
        (work / "guide.html").as_uri(),
    ]
    if no_sandbox:
        args.insert(1, "--no-sandbox")
    subprocess.run(args, check=True, timeout=60)
    with pymupdf.open(guide) as doc:
        if len(doc) != len(LABELS):
            raise ValueError(
                f"Expected {len(LABELS)} teaching leaves, rendered {len(doc)}"
            )
        for p, label in zip(doc, LABELS, strict=True):
            blocks = p.get_text("blocks", sort=True)
            footer = blocks[-1]
            bottom_edges = [b[3] for b in blocks[:-1]]
            bottom_edges.extend(img["bbox"][3] for img in p.get_image_info())
            if label != footer[4].split()[-1].lower() or any(
                bottom > footer[1] - 4 for bottom in bottom_edges
            ):
                raise ValueError(f"Unclear or overlapping footer on leaf {label}")
    return guide


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chromium", default=os.environ.get("CHROMIUM") or shutil.which("chromium")
    )
    parser.add_argument(
        "--reference", type=Path, help="Revised 94-page stock reference"
    )
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument(
        "--no-sandbox",
        action="store_true",
        help="For a trusted local proof on a host without a Chromium sandbox",
    )
    parser.add_argument(
        "--guide-only",
        action="store_true",
        help="Write the teaching section alone for proofing",
    )
    args = parser.parse_args()
    if not args.chromium:
        parser.error(
            "Supply an installed Chromium executable with --chromium or CHROMIUM"
        )
    with tempfile.TemporaryDirectory() as scratch:
        work = Path(scratch)
        original = prepare(work, args.reference)
        guide = render(args.chromium, work, args.no_sandbox)
        if args.guide_only:
            shutil.copyfile(guide, args.output)
        else:
            from alice.manual.assemble import merge

            merge(guide, original, args.output, VERSION)
    print(args.output)


if __name__ == "__main__":
    main()
