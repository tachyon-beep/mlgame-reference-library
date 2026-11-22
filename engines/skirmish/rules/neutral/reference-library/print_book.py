"""Build and validate the offline HTML and paginated Skirmish edition."""
from pathlib import Path
import json
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, OUTPUT, SOURCE, build


def folios(pdf, targets):
    with pdfium.PdfDocument(pdf) as doc:
        pages = {}
        for target in targets:
            dest = raw.FPDF_GetNamedDestByName(doc, target.encode())
            page = raw.FPDFDest_GetDestPageIndex(doc, dest)
            if not dest or not 0 <= page < len(doc):
                raise ValueError(f"Missing PDF destination: {target}")
            pages[target] = page + 1
        return pages, len(doc)


def validate_html(output):
    ids, links = {}, {}
    for file in output.glob("*.html"):
        body = file.read_text()
        anchors = re.findall(r' id="([^"]+)"', body)
        ids[file.name] = set(anchors)
        if len(ids[file.name]) != len(anchors):
            raise ValueError(f"Duplicate destination in {file.name}")
        links[file.name] = re.findall(r'<a href="([^"]+)"', body)
    for file, hrefs in links.items():
        for href in hrefs:
            if href == "ML%20Game%20-%20Skirmish.pdf":
                continue
            name, _, anchor = href.partition("#")
            dest = ids.get(name or file)
            if dest is None or (anchor and anchor not in dest):
                raise ValueError(f"Broken link in {file}: {href}")
    records = json.loads((SOURCE.parent / "mechanics.json").read_text())["mechanics"]
    missing = {record["id"] for record in records} - set.union(*ids.values())
    if missing:
        raise ValueError(f"Rules missing from edition: {sorted(missing)}")


def publish():
    subprocess.run([sys.executable, str(SOURCE.parent / "build_rulebook.py"), "--check"], check=True)
    with TemporaryDirectory(dir=HERE) as directory:
        stage = Path(directory) / "skirmish"
        master = Path(directory) / "print.html"
        pdf = stage / "ML Game - Skirmish.pdf"
        build(master, stage)
        validate_html(stage)
        template = master.read_text()
        pattern = re.compile(r'(data-folio="([^"]+)">)\d*</span>')
        targets = {match[2] for match in pattern.finditer(template)}
        previous = {}
        for _ in range(5):
            subprocess.run(["node", str(HERE / "print.cjs"), str(master), str(pdf)], check=True)
            pages, count = folios(pdf, targets)
            if pages == previous:
                break
            master.write_text(pattern.sub(lambda m: f"{m[1]}{pages[m[2]]}</span>", template))
            previous = pages
        else:
            raise ValueError("Print pagination did not stabilize")
        OUTPUT.mkdir(exist_ok=True)
        for file in stage.iterdir():
            file.replace(OUTPUT / file.name)
        print(f"Published {count} pages with {len(targets)} verified folios.")


if __name__ == "__main__":
    publish()
