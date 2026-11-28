"""Build and validate the paginated ML Game Reference Library volumes."""
from contextlib import closing
from datetime import datetime
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, OUTPUT, SOURCE, VOLUME, build, edition_id
from pdf_proof import check_pdf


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


def validate_rule_citations(pdf):
    """A printed rule must open on the same page as its ID and source citation."""
    expected = {}
    for file in SOURCE.glob("[0-9]*.md"):
        for title, rule, citation in re.findall(
            r'^#### ([^\n]+)\n\n`(m\.\w+)` · (Source pp?\. [^\n]+)$',
            file.read_text(), re.M,
        ):
            expected[rule] = (title, citation)
    corpus = json.loads((SOURCE.parent / "mechanics.json").read_text())["mechanics"]
    if set(expected) != {record["id"] for record in corpus}:
        raise ValueError("Every rule heading must be followed by its ID and source citation")

    with pdfium.PdfDocument(pdf) as doc:
        headings = {}
        for bookmark in doc.get_toc():
            # Chromium can omit a space at a visual line break in a bookmark.
            title = "".join(bookmark.get_title().split())
            headings.setdefault(title, set()).add(bookmark.get_dest().get_index())
        pages = {}
        for rule, (title, citation) in expected.items():
            for index in headings.get("".join(title.split()), ()):
                if index not in pages:
                    with closing(doc[index]) as page, closing(page.get_textpage()) as text:
                        pages[index] = " ".join(text.get_text_bounded().split())
                if f"{rule} · {citation}" in pages[index]:
                    break
            else:
                raise ValueError(f"PDF rule heading and citation must share a page: {rule}")
    return len(expected)


def pdf_digest(pdf):
    with pdf.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verify_proof(pdf):
    record = json.loads(pdf.with_name("proof.json").read_text())
    if record["pdf"] != pdf.name or pdf_digest(pdf) != record["pdf_sha256"]:
        raise ValueError(f"PDF does not match the proof record: {pdf}")
    with pdfium.PdfDocument(pdf) as doc:
        with closing(doc[0]) as page, closing(page.get_textpage()) as text:
            cover = " ".join(text.get_text_bounded().split())
        if f'Text edition {record["text_edition"]}' not in cover or len(doc) != record["pages"]:
            raise ValueError("Proof record edition or page count differs from the PDF")
    return record


def paginate(master, pdf):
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
    return pages, count


def publish():
    subprocess.run([sys.executable, str(SOURCE.parent / "build_rulebook.py"), "--check"], check=True)
    with TemporaryDirectory(dir=HERE) as directory:
        stage = Path(directory) / "skirmish"
        master = Path(directory) / "print.html"
        pdf = stage / "ML Game - Skirmish.pdf"
        build(master, stage)
        validate_html(stage)
        pages, count = paginate(master, pdf)
        rules = validate_rule_citations(pdf)
        checks, study = check_pdf(pdf, pages)
        record = {
            "volume": VOLUME, "text_edition": edition_id(), "pdf": pdf.name,
            "automated_proof_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "pdf_sha256": pdf_digest(pdf), "pages": count,
            "browser_preflight": ["A4 table widths, headers and minimum type size",
                                 "topic folio clipping", "shared list labels and link/folio pairing"],
            "finished_pdf": {"distinct_destinations": len(pages), "rule_citations": rules, **checks},
            "companion_study": study,
        }
        (stage / "proof.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        verify_proof(pdf)
        OUTPUT.mkdir(exist_ok=True)
        for file in stage.iterdir():
            file.replace(OUTPUT / file.name)
        print(f"Published {count} pages with {len(pages)} verified folios and {rules} checked rule citations.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-proof", type=Path, metavar="PDF",
                        help="verify an existing PDF against the proof.json beside it")
    parser.add_argument("--volume", choices=("skirmish", "timing-and-commitment", "sample-factions"), default="skirmish")
    parser.add_argument("--cited-skirmish", type=Path,
                        help="Skirmish PDF cited by Timing and Commitment (defaults to the published copy)")
    args = parser.parse_args()
    if args.cited_skirmish and args.volume != "timing-and-commitment":
        parser.error("--cited-skirmish applies to the Timing and Commitment build")
    if args.verify_proof:
        record = verify_proof(args.verify_proof)
        print(f'Verified {record["text_edition"]}, {record["pages"]} pages, SHA-256 {record["pdf_sha256"]}')
    elif args.volume == "timing-and-commitment":
        from study_book import publish_study
        publish_study(paginate, pdf_digest, verify_proof, args.cited_skirmish)
    elif args.volume == "sample-factions":
        from faction_book import publish_factions
        publish_factions(paginate, pdf_digest, verify_proof)
    else:
        publish()
