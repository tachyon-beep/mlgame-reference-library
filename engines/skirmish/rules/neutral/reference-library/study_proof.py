"""Check the Timing and Commitment reading route and its edition-specific citations."""
from contextlib import closing
import argparse
import re
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, SOURCE


def check_study(doc, *, require_edition):
    directory = HERE / "timing-and-commitment"
    chapter = directory / "01-which-container-moves-first.md"
    route = (directory / "README.md").read_text()
    text = chapter.read_text()
    stages = ["position", "prediction", "baseline", "policy", "handoff", "observation"]
    links = re.findall(r'\]\(' + re.escape(chapter.name) + r'#([\w-]+)\)', route)
    anchors = re.findall(r'^<a id="([\w-]+)"></a>\n\n## ', text, re.M)
    if links != stages or [name for name in anchors if name in stages] != stages:
        raise ValueError("The study needs a working first-reader route in replay order")

    edition = re.search(r'citations in this chapter refer to \*Skirmish\*, text edition `(SK-[0-9a-f]{12})`', text)
    if not edition:
        raise ValueError("Name the cited volume and text edition in the study")
    rule_links = re.findall(r'\]\((\.\./\.\./rulebook/[^)]+)\)', text)
    citations = re.findall(
        r'\]\((\.\./\.\./rulebook/[^)]+)\) \(`([\w.]+)`, Book p\. ([1-9]\d*)\)', text
    )
    if not rule_links or rule_links != [target for target, _, _ in citations]:
        raise ValueError("Each study rule citation needs a stable ID and printed folio")
    for target, rule, _ in citations:
        filename, _, anchor = target.partition("#")
        if anchor != rule or (directory / filename).resolve().parent != SOURCE:
            raise ValueError(f"Study citation and link disagree: {target} / {rule}")

    with closing(doc[0]) as page, closing(page.get_textpage()) as extract:
        cover = " ".join(extract.get_text_bounded().split())
    matches = "Skirmish Standard reference rulebook" in cover and f"Text edition {edition[1]}" in cover
    if require_edition and not matches:
        raise ValueError(f"Supply the cited Skirmish PDF, text edition {edition[1]}")
    if matches:
        for target, rule, folio in citations:
            chapter = Path(target.partition("#")[0]).stem
            dest = raw.FPDF_GetNamedDestByName(doc, f"{chapter}--{rule}".encode())
            if not dest or raw.FPDFDest_GetDestPageIndex(doc, dest) + 1 != int(folio):
                raise ValueError(f"The study link and printed folio disagree for {rule}")
            index = int(folio) - 1
            if not 0 <= index < len(doc):
                raise ValueError(f"Study folio outside the cited PDF: {folio}")
            with closing(doc[index]) as page, closing(page.get_textpage()) as extract:
                if f"{rule} · Source p" not in " ".join(extract.get_text_bounded().split()):
                    raise ValueError(f"Study citation {rule} does not reach its specification on p. {folio}")
    return {"volume": "Timing and Commitment", "route_stages": stages, "cited_volume": "Skirmish",
            "cited_edition": edition[1], "citation_occurrences": len(citations),
            "distinct_rules": len({rule for _, rule, _ in citations}),
            "cited_pdf_checked": matches}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="PDF of the Skirmish edition cited by the study")
    with pdfium.PdfDocument(parser.parse_args().pdf) as pdf:
        print(check_study(pdf, require_edition=True))
