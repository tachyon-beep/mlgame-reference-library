"""Render the one-page library guide against the destinations of the packaged PDFs."""
from contextlib import closing
from html import escape
import re
import subprocess
from urllib.parse import quote

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from build import HERE, PARSER, page
from companion_links import link_uri, make_citations_portable
from print_book import folios

GUIDE = "Start here.pdf"
MANUSCRIPT = HERE / "start-here.md"


def render_guide(stage, records):
    text = MANUSCRIPT.read_text()
    pattern = re.compile(r'\[([^\]]+)\]\(([\w-]+)#([\w-]+)\)')
    routes = pattern.findall(text)
    if set(volume for _, volume, _ in routes) != records.keys():
        raise ValueError("The library guide needs a reader route into every volume")
    pages, destinations = {}, {}
    for volume, record in records.items():
        pdf = HERE / volume / record["pdf"]
        pages[volume], _ = folios(pdf, {anchor for _, book, anchor in routes if book == volume})
    labels = []

    def link(match):
        label, volume, anchor = match.groups()
        record = records[volume]
        pdf = HERE / volume / record["pdf"]
        page_number = pages[volume][anchor]
        absolute = f"{pdf.as_uri()}#page={page_number}"
        destinations[absolute] = quote(pdf.relative_to(HERE).as_posix()) + f"#page={page_number}"
        locator = f'{record["volume"]}, Book p. {page_number}'
        labels.append(f"{label} {locator}")
        return f'<a href="{absolute}"><span>{escape(label)}</span><span class="page-reference">{escape(locator)}</span></a>'

    body = PARSER.render(pattern.sub(link, text))
    editions = "".join(f'<li>{escape(d["volume"])} · <code>{escape(d["text_edition"])}</code>'
                       f' · {d["pages"]:,} pages</li>' for d in records.values())
    content = ('<article class="guide"><p class="series"><strong>ML Game</strong> Reference Library</p>'
               + body + f'<footer><h2>Included editions</h2><ul>{editions}</ul></footer></article>')
    style = """
    .guide {border-top:5px solid var(--green)}
    .guide .series {display:block; margin:1.2em 0 1.2em}
    .guide h1 {font:40pt/1 "Liberation Serif",serif; margin:0 0 .35em}
    .guide h2 {font-size:17pt; margin:.9em 0 .3em; padding-top:.45em}
    .guide footer h2 {font:600 11pt "Liberation Sans",sans-serif}
    .guide footer ul {list-style:none; padding:0}
    .guide footer li {font:10pt/1.5 "Liberation Sans",sans-serif}
    .guide ul {list-style:none; padding:0; margin:.4em 0}
    .guide li a {display:flex; align-items:baseline; gap:.65em; padding:.16em 0; font:10pt/1.3 "Liberation Sans",sans-serif}
    .guide li a::after {content:""; order:1; flex:1; border-bottom:1px dotted var(--line)}
    .guide .page-reference {order:2; font-variant-numeric:tabular-nums}
    """
    master, draft, output = stage/"guide.html", stage/"guide-draft.pdf", stage/GUIDE
    master.write_text(page(content, "Start here").replace("</style>", style + "</style>", 1))
    subprocess.run(["node", str(HERE/"print.cjs"), str(master), str(draft)], check=True)
    make_citations_portable(draft, output, uri_map=destinations)
    with pdfium.PdfDocument(output) as doc:
        if len(doc) != 1:
            raise ValueError("Keep the library guide on one A4 page")
        with closing(doc[0]) as pg, closing(pg.get_textpage()) as tp:
            extracted = "".join(tp.get_text_bounded().split())
            for label in labels:
                if "".join(label.split()) not in extracted:
                    raise ValueError(f"Missing printed guide locator: {label}")
            found = set()
            for i in range(raw.FPDFPage_GetAnnotCount(pg)):
                annot = raw.FPDFPage_GetAnnot(pg, i)
                try:
                    action = raw.FPDFAnnot_GetLink(annot)
                    if action:
                        found.add(link_uri(doc, action))
                finally:
                    raw.FPDFPage_CloseAnnot(annot)
            if found != set(destinations.values()):
                raise ValueError("Published guide links do not match the packaged volumes")
    return output
