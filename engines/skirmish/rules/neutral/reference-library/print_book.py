"""Produce the paginated edition. Requires pypdfium2, Node and Playwright Chromium."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium

from build import CHAPTERS, HERE, OUTPUT, TITLES, build, key


def chapter_pages(pdf):
    headings = {TITLES[path].split(" · ")[0].upper(): key(path) for path in CHAPTERS}
    pages = {}
    with pdfium.PdfDocument(pdf) as doc:
        for index in range(len(doc)):
            page = doc[index]
            text = page.get_textpage()
            try:
                for line in text.get_text_range(0, min(220, text.count_chars())).splitlines()[:5]:
                    if line in headings:
                        chapter = headings[line]
                        if chapter in pages:
                            raise ValueError(f"Repeated chapter opening for {chapter}")
                        pages[chapter] = index + 1
            finally:
                text.close()
                page.close()
    if set(pages) != set(headings.values()):
        raise ValueError("Could not locate every chapter and appendix in print")
    return pages


def publish():
    with TemporaryDirectory(dir=HERE) as directory:
        master = Path(directory) / "print.html"
        pdf = Path(directory) / "book.pdf"
        build(master)
        command = ["node", str(HERE / "print.cjs"), str(master), str(pdf)]
        subprocess.run(command, check=True)
        pages = chapter_pages(pdf)
        body = re.sub(r'(data-folio="([^"]+)">)</span>',
                      lambda m: f"{m[1]}{pages[m[2]]}</span>", master.read_text())
        master.write_text(body)
        subprocess.run(command, check=True)
        if chapter_pages(pdf) != pages:
            raise ValueError("Final pagination differs from contents")
        pdf.replace(OUTPUT / "ML Game - Skirmish.pdf")


if __name__ == "__main__":
    publish()
