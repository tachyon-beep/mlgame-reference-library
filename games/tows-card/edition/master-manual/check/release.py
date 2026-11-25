"""Verify and publish the two master manual grounds together."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manual/out"
RELEASE = ROOT.parents[3] / "print-and-play/The-One-Who-Stayed/master-manual"
NAME = "The-One-Who-Stayed-r10-Master-Manual"


def verify(doc, plate_pages, expected_images):
    if len(doc) != 91 or not doc.get_toc():
        raise ValueError("Expected the approved 91-page layout and a chapter outline")
    links = [link for page in doc for link in page.get_links()]
    internal = [link for link in links if link["kind"] in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED)]
    if not internal or any(not 0 <= link.get("page", -1) < len(doc) for link in internal):
        raise ValueError("Invalid internal navigation")
    for number, image in expected_images.items():
        page = doc[plate_pages[f"plate-{number:02}"] - 1]
        if not any(doc.extract_image(xref)["image"] == image for xref, *_ in page.get_images()):
            raise ValueError(f"Plate {number} missing or out of date on page {page.number + 1}")
    print(f"{len(doc)} pages, {len(internal)} internal links, {len(expected_images)} current plates")


def main():
    book = json.loads((ROOT / "manual/book.json").read_text())
    images = {int(n): (ROOT / "manual" / p["file"]).read_bytes() for n, p in book["plates"].items()}
    pages = json.loads((OUT / "pages.json").read_text())
    if pages["P23"] != pages["P22"] + 1:
        raise ValueError("The P22 panel and endings should fit on one page")
    files = [OUT / f"{NAME}{suffix}.pdf" for suffix in ("", "-print")]
    with ExitStack() as stack:
        texts = []
        for file in files:
            doc = stack.enter_context(pymupdf.open(file))
            verify(doc, pages, images)
            texts.append([page.get_text() for page in doc])
        if texts[0] != texts[1]:
            raise ValueError("The two grounds differ in text or pagination")
    RELEASE.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=RELEASE) as temp:
        stage = Path(temp)
        sums = []
        for file in files:
            shutil.copyfile(file, stage / file.name)
            sums.append(f"{sha256(file.read_bytes()).hexdigest()}  {file.name}\n")
        (stage / "SHA256SUMS.txt").write_text("".join(sums))
        for file in [*files, Path("SHA256SUMS.txt")]:
            (stage / file.name).replace(RELEASE / file.name)
    print(f"Published both grounds in {RELEASE}")


if __name__ == "__main__":
    main()
