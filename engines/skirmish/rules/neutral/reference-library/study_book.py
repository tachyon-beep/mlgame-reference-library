"""Typeset the Timing and Commitment study with the series print renderer."""
import base64
from contextlib import closing
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, OUTPUT, PARSER, edition_id, page
from companion_links import REMOTE_PDF, SKIRMISH, link_uri, make_citations_portable
from study_proof import check_study
from pdf_proof import destination_position, internal_positions
from table_layout import folio_link, format_tables

DIRECTORY = HERE / "timing-and-commitment"
FRONT = DIRECTORY / "README.md"
CHAPTER = DIRECTORY / "01-which-container-moves-first.md"
PLAN = DIRECTORY / "starting-position.svg"
TITLE = "Timing and Commitment"
CITATION = re.compile(r'<a href="\.\./\.\./rulebook/[^"]+#([\w.]+)">([^<]+)</a> '
                      r'\(<code>([\w.]+)</code>, Book p\. (\d+)\)')


def render_master(edition, cited_edition):
    front = FRONT.read_text().split("\n\n")
    purpose = escape(front[1])
    intro = PARSER.render(front[3])
    route = PARSER.render("\n\n".join(front[4:]))
    route = route.replace(CHAPTER.name + "#", "#")
    route = re.sub(r'<a href="#[^"]+">[^<]+</a>', lambda m: folio_link(m[0]), route)
    chapter_title, chapter_text = CHAPTER.read_text().split("\n", 1)
    title = escape(chapter_title.removeprefix("# "))
    chapter = PARSER.render(chapter_text)
    headings = {}
    def heading(match):
        anchor, label = match.groups()
        headings[anchor] = label
        return f'<h2 id="{anchor}">{label}</h2>'
    chapter = re.sub(r'<p><a id="([^"]+)"></a></p>\s*<h2>([^<]+)</h2>', heading, chapter)
    image_data = base64.b64encode(PLAN.read_bytes()).decode()
    chapter = re.sub(r'<p><img src="starting-position.svg" alt="([^"]+)"\s*/?></p>',
                     lambda m: f'<figure class="study-board"><img src="data:image/svg+xml;base64,{image_data}" '
                     f'alt="{m[1]}"><figcaption>Starting position, viewed from above. North is up. '
                     'The two open circles mark the containers.</figcaption></figure>', chapter)
    citations = []
    def citation(match):
        anchor, label, rule, folio = match.groups()
        if anchor != rule:
            raise ValueError(f"Skirmish rule anchor differs from its printed identifier: {rule}")
        citations.append((label, rule, int(folio)))
        return (f'<a class="study-rule" href="{REMOTE_PDF}#page={folio}">{label} '
                f'(<code>{rule}</code>, <span class="page-reference">Skirmish, Book p. {folio}</span>)</a>')
    chapter = CITATION.sub(citation, chapter)
    chapter = chapter.replace('<p><a class="study-rule"', '<p class="study-citations"><a class="study-rule"')
    chapter = re.sub(r'<a href="#[\w-]+">[^<>]+</a>', lambda m: folio_link(m[0]), chapter)
    chapter = format_tables(chapter, True, False)
    first = folio_link(f'<a href="#worked-study">{title}</a>')
    body = f"""<div class="study"><article id="cover"><header class="cover">
    <div class="series"><strong>ML Game</strong> Reference Library</div>
    <div class="titleblock"><h1>{TITLE}</h1><p>A worked introduction</p>
    <p class="purpose">{purpose}</p></div>
    <dl class="imprint"><div><dt>Text edition</dt><dd><code>{edition}</code></dd></div>
    <div><dt>Cited Skirmish text edition</dt><dd><code>{cited_edition}</code></dd></div></dl>
    </header></article>
    <article id="contents"><h2 id="directory">Contents</h2>
    <nav class="book-directory" aria-label="Chapters"><div class="directory-heading"><h3>Chapters</h3>
    <span class="column-label">Book p.</span></div><ul><li><a href="#worked-study"><span>{title}</span>
    <span class="folio" data-folio="worked-study">0000</span></a></li></ul></nav>
    <h2>Where to begin</h2>{intro}{route}
    <section class="citation"><h3>Citing this study</h3><p><cite>ML Game Reference Library.
    {TITLE}.</cite> Text edition <code>{edition}</code>. {first}.</p>
    <p>Page references marked <em>Skirmish</em> lead to the companion rulebook,
    text edition <code>{cited_edition}</code>. Each citation includes the rule’s stable ID.</p></section></article>
    <article id="worked-study"><header class="chapter"><div class="number">Chapter I</div>
    <h1>{title}</h1></header>{chapter}</article></div>"""
    css = (HERE / "study.css").read_text()
    return page(body, TITLE).replace("</style>", css + "</style>", 1), headings, citations


def check_printed_study(pdf, pages, headings, citations, study):
    compact = lambda text: "".join(text.split())
    with pdfium.PdfDocument(pdf) as doc:
        text = []
        uris = []
        for index in range(len(doc)):
            with closing(doc[index]) as pg, closing(pg.get_textpage()) as extract:
                text.append(compact(extract.get_text_bounded()))
                for j in range(raw.FPDFPage_GetAnnotCount(pg)):
                    annot = raw.FPDFPage_GetAnnot(pg, j)
                    try:
                        link = raw.FPDFAnnot_GetLink(annot)
                        if link:
                            uri = link_uri(doc, link)
                            if uri:
                                uris.append(uri)
                    finally:
                        raw.FPDFPage_CloseAnnot(annot)
        bookmarks = {mark.get_title(): mark.get_dest().get_index()+1 for mark in doc.get_toc()}
        if bookmarks.get("Contents") != 2 or "Contents" not in text[1]:
            raise ValueError("Contents must follow the cover and have a working bookmark")
        contents_targets = internal_positions(doc, 1)
        previous = (0, 0)
        for anchor in study["route_stages"]:
            label = headings[anchor]
            n = pages[anchor]
            dest = raw.FPDF_GetNamedDestByName(doc, anchor.encode())
            position = text[n-1].find(compact(label))
            if (not dest or raw.FPDFDest_GetDestPageIndex(doc, dest)+1 != n or position < 0
                    or bookmarks.get(label) != n or destination_position(doc, dest) not in contents_targets
                    or (n, position) <= previous):
                raise ValueError(f"Unreachable or out-of-order printed stage: {label}")
            previous = (n, position)
        route = re.findall(r'\[([^\]]+)\]\([^)]*#([\w-]+)\)', FRONT.read_text())
        cursor = 0
        for label, anchor in route:
            phrase = compact(f"{label} (Book p. {pages[anchor]})")
            match = text[1].find(phrase, cursor)
            if match < 0:
                raise ValueError(f"Incorrect printed first-reader locator: {label}")
            cursor = match + len(phrase)
        # The observation page must support a reset with both paper folios and digital links.
        returns = re.findall(r'\[([^\]]+)\]\(#([\w-]+)\)', CHAPTER.read_text().split('id="observation"', 1)[1])
        if [anchor for _, anchor in returns] != ["position", "baseline", "policy", "handoff"]:
            raise ValueError("The comparison needs a return route to the position and all three replays")
        comparison = pages["observation"] - 1
        expected_returns = [destination_position(doc, raw.FPDF_GetNamedDestByName(doc, a.encode())) for _, a in returns]
        if internal_positions(doc, comparison) != expected_returns:
            raise ValueError("The comparison links must return to the four distinct headings in order")
        for label, anchor in returns:
            n = pages[anchor]
            if compact(f"{label} (Book p. {n})") not in text[comparison]:
                raise ValueError(f"Missing return route to {anchor}")
        table_rows = 0
        for anchor in ("position", "observation"):
            section = CHAPTER.read_text().split(f'id="{anchor}"', 1)[1].split('<a id=', 1)[0]
            cursor = 0
            for line in section.splitlines():
                if line.startswith("| ") and not line.startswith("| ---"):
                    row = compact(line.replace("|", ""))
                    match = text[pages[anchor]-1].find(row, cursor)
                    if match < 0:
                        raise ValueError(f"Missing printed study table row: {line}")
                    cursor = match + len(row)
                    table_rows += 1
        if len(citations) != study["citation_occurrences"]:
            raise ValueError("Missing cross-volume citation in the print master")
        expected_uris = [f"{REMOTE_PDF}#page={folio}" for _, _, folio in citations]
        # A wrapped Chromium link can have several consecutive annotation rectangles.
        if list(dict.fromkeys(uris)) != list(dict.fromkeys(expected_uris)) or any(uris.count(u) < expected_uris.count(u) for u in expected_uris):
            raise ValueError(f"Incorrect portable PDF links: {uris}")
        printed = "".join(text[2:])
        cursor = 0
        for label, rule, folio in citations:
            phrase = compact(f"{label} ({rule}, Skirmish, Book p. {folio})")
            match = printed.find(phrase, cursor)
            if match < 0:
                raise ValueError(f"Missing printed citation: {rule}")
            cursor = match + len(phrase)
    return {"contents_page": 2, "table_rows_with_headers": table_rows, "return_links": len(returns), "route": {a: pages[a] for a in study["route_stages"]},
            "citations": [{"rule": r, "skirmish_page": n} for _, r, n in citations]}


def publish_study(paginate, digest, verify, cited_pdf=None):
    cited_pdf = cited_pdf or OUTPUT / SKIRMISH
    with pdfium.PdfDocument(cited_pdf) as doc:
        study = check_study(doc, require_edition=True)
    edition = edition_id([FRONT, CHAPTER, PLAN], "TC")
    html, headings, citations = render_master(edition, study["cited_edition"])
    with TemporaryDirectory(dir=HERE) as temp:
        stage = Path(temp)
        master = stage / "print.html"
        master.write_text(html)
        draft = stage / "rendered.pdf"
        pages, count = paginate(master, draft)
        pdf = stage / f"ML Game - {TITLE}.pdf"
        make_citations_portable(draft, pdf)
        checks = check_printed_study(pdf, pages, headings, citations, study)
        record = {"volume": TITLE, "text_edition": edition, "pdf": pdf.name,
                  "automated_proof_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                  "pdf_sha256": digest(pdf), "pages": count,
                  "browser_preflight": ["A4 table widths, scoped headers, minimum type size"],
                  "finished_pdf": checks, "cited_volume": {**study, "pdf_sha256": digest(cited_pdf)}}
        proof = stage / "proof.json"
        proof.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        verify(pdf)
        pdf.replace(DIRECTORY / pdf.name)
        proof.replace(DIRECTORY / proof.name)
    print(f"Published {TITLE}, {edition}, {count} pages with {len(citations)} checked citations.")
