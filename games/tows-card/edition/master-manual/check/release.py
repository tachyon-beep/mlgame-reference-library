"""Verify the two grounds of the Comprehensive Rulebook and publish the document set."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import shutil
import sys
from zipfile import ZipFile, ZIP_DEFLATED

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import publish

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manual/out"
PUBLIC = ROOT.parents[1] / "print-and-play"
OLD = PUBLIC / "old-versions"
NAME = publish.kit.RULEBOOK

def verify(doc, plate_pages, expected_images):
    if len(doc) != 103 or not doc.get_toc():
        raise ValueError("Expected the approved 103-page layout and a chapter outline")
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
    book = json.loads((ROOT / "build/book.json").read_text())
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
    # Replace the intermediate A4 rules inside the play kit and rebuild its inner manifest.
    kit = ROOT / "build/kit"
    a4 = kit / f"{publish.kit.PRINT_KIT}-A4.zip"
    with TemporaryDirectory(dir=kit) as temp:
        revised = Path(temp) / a4.name
        with ZipFile(a4) as src, ZipFile(revised, "w", ZIP_DEFLATED) as dst:
            sums = []
            for item in src.infolist():
                if item.filename in ("SHA256SUMS.txt", "Master-manual-font-notices.txt"):
                    continue
                data = files[0].read_bytes() if item.filename == "09-Illustrated-rules.pdf" else src.read(item)
                dst.writestr(item, data)
                sums.append(f"{sha256(data).hexdigest()}  {item.filename}\n")
            notice = (ROOT / "design-system/fonts/LICENSE.txt").read_bytes()
            dst.writestr("Master-manual-font-notices.txt", notice)
            sums.append(f"{sha256(notice).hexdigest()}  Master-manual-font-notices.txt\n")
            dst.writestr("SHA256SUMS.txt", "".join(sums))
        revised.replace(a4)
    publish.previews(files[0])
    # The public folder holds exactly the current document set. The A4 proof in the kit
    # folder is an intermediate: its public form is the master manual checked above.
    proof = kit / f"{NAME}-A4.pdf"
    outputs = [*files, *(p for p in sorted(kit.iterdir())
                         if p != proof and p.suffix in (".pdf", ".zip", ".jpg"))]
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for p in PUBLIC.iterdir():
        # An earlier revision of a book in the set moves aside when a new one is published.
        revision = re.search(r"-(r\d+)[.-]", p.name)
        retired_rulebook = p.name.startswith("TOWS-") and revision and revision[1] != publish.kit.REVISION
        if p.is_file() and (retired_rulebook or p.name == "TOWS-Setting-Companion.pdf"):
            OLD.mkdir(exist_ok=True)
            p.replace(OLD / p.name)
    with TemporaryDirectory(dir=PUBLIC) as temp:
        for p in outputs:
            staged = Path(temp) / p.name
            shutil.copyfile(p, staged)
            staged.replace(PUBLIC / p.name)
    checks = sorted([*PUBLIC.glob("*.pdf"), *PUBLIC.glob("*.zip")])
    (PUBLIC / "SHA256SUMS.txt").write_text("".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in checks))
    print(f"Published the document set in {PUBLIC}")


if __name__ == "__main__":
    main()
