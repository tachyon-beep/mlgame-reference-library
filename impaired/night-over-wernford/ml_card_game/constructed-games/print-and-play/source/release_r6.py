# SPDX-License-Identifier: MIT
"""Rebuild the r6 Wernford release using the archived illustrated plates and print masters."""

import logging
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf as fitz
from bs4 import BeautifulSoup
from pypdf import PdfReader, PdfWriter
from pypdf.constants import PageLabelStyle
from pypdf.generic import NameObject as N
from weasyprint import CSS, HTML

logging.getLogger("weasyprint").setLevel(logging.ERROR)
source_dir = Path(__file__).resolve().parent
work = Path(sys.argv[1]).resolve()
work.mkdir(parents=True, exist_ok=True)
for builder, target in [("comprehensive.py", "base.html"), ("build.py", "kit")]:
    subprocess.run(
        [sys.executable, str(source_dir / builder), str(work / target)], check=True
    )
for paper in ("A4", "Letter"):
    dest = work / "printed" / paper
    dest.mkdir(parents=True, exist_ok=True)
    # CSS page counters use the actual destination after layout in each paper size.
    text = (work / "base.html").read_text().replace("<b>00</b>", "<b></b>")
    css = CSS(
        string="@page {size:"
        + paper
        + " !important} .entry b::after {content: target-counter(attr(data-target), page)} .columns>div{min-width:0} .unit table{width:100%} .profile{break-inside:auto} .profile-name{break-after:avoid}"
    )
    doc = BeautifulSoup(text, "html.parser")
    for a in doc.select("a.entry"):
        a.b["data-target"] = a["href"]
    pdf = HTML(string=str(doc)).render(stylesheets=[css])
    pdf.write_pdf(work / "base.pdf" if paper == "A4" else dest / "07-Rulebook.pdf")
    print(paper, len(pdf.pages), flush=True)
    for n in (
        "00-Start-here",
        "01-Troupe-deck",
        "05-Tokens-and-ledger",
        "06-Quick-reference",
    ):
        html = (work / "kit" / (n + ".html")).read_text()
        # The archived deck keeps its original fitted typography. Only the eight changed card faces will be taken from this proof.
        extra = (
            ".card::before{content:none !important}.card .fit{font-size:9pt !important}"
            if n.startswith("01")
            else ""
        )
        HTML(string=html).write_pdf(
            dest / (n + ".pdf"),
            stylesheets=[CSS(string="@page{size:" + paper + ";margin:6mm}" + extra)],
        )

root = source_dir.parent
release = work / "release"
release.mkdir(exist_ok=True)
prior = root.parents[1] / "archive/night-over-wernford/print-editions/2026-11-24"


def original(pattern):
    return next(prior.glob(pattern))


old = original("*Rules*11-24-A4.pdf")
proof = PdfReader(work / "base.pdf")
pages = {
    key: proof.get_destination_page_number(val) + 1
    for key, val in proof.named_destinations.items()
}
with fitz.open(work / "base.pdf") as numbered:
    pages["world-actions"] = next(
        pg.number + 1
        for pg in numbered
        if "World actions" in pg.get_text().splitlines()
    )


def page(*keys):
    for key in keys:
        if key in pages:
            return pages[key]
    raise KeyError(keys)


def span(a, b):
    return str(a) if a == b else f"{a}–{b}"


starts = [
    1,
    page("1-scoring-and-winning"),
    page("part-two-worked-examples"),
    page("part-three-card-reference", "the-decks"),
    page("timing-and-edge-cases"),
    page("setup--quick-reference"),
]
oldfolios = [0, 10, 41, 49, 80, 90]
labels = [
    "Cover",
    "Rules plate",
    "Examples plate",
    "Cards plate",
    "Timing plate",
    "Table plate",
]


def edit_spans(p, transform):
    edits = []
    for block in p.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for s in line["spans"]:
                replacement = transform(s["text"])
                if replacement != s["text"]:
                    rect = fitz.Rect(s["bbox"])
                    # Restrict redaction to the middle of the printed line.
                    band = fitz.Rect(
                        rect.x0,
                        rect.y0 + rect.height * 0.35,
                        rect.x1,
                        rect.y0 + rect.height * 0.65,
                    )
                    p.add_redact_annot(band, fill=False, cross_out=False)
                    edits.append((s, replacement, rect))
    if not edits:
        return
    p.apply_redactions(images=0, graphics=0)
    for s, t, r in edits:
        font = "hebo" if "bold" in s["font"].lower() else "helv"
        fs = min(
            s["size"],
            r.width / max(fitz.get_text_length(t, fontname=font, fontsize=1), 0.01),
        )
        color = tuple(v / 255 for v in fitz.sRGB_to_rgb(s["color"]))
        p.insert_text(s["origin"], t, fontsize=fs, fontname=font, color=color)


# Page labels refer to the numbered text proof; the six interleaved plates have their own labels.
sections = {
    "10–39": span(starts[1], starts[2] - 1),
    "40–46": span(starts[2], starts[3] - 1),
    "47–76": span(starts[3], starts[4] - 1),
    "77–79": span(starts[4], page("glossary") - 1),
    "28–30": span(page("10-aftermath"), page("11-factions-and-holdings") - 1),
    "20–22": str(page("the-challenge-step-by-step")),
    "25–26": str(page("7-powers")),
    "86–87": span(starts[5], page("credits-and-licence") - 1),
    "47–48": span(page("the-decks"), page("starting-troupe-crew") - 1),
    "49–60": span(page("starting-troupe-crew"), page("situations") - 1),
    "49–56": span(page("starting-troupe-crew"), page("world-specialists")),
    "56–60": span(page("world-specialists"), page("situations") - 1),
    "61–76": span(page("situations"), starts[4] - 1),
    "15–17": span(page("day"), page("4-night") - 1),
}


def replace_text(t):
    t = t.replace(
        "24 NOVEMBER 2026 PLAYTEST EDITION", "25 NOVEMBER 2026 PLAYTEST R6"
    ).replace("GUIDE R3", "GUIDE R6")
    t = re.sub("|".join(sections), lambda m: sections[m[0]], t)
    for oldpage, key in [
        ("88", "credits-and-licence"),
        ("80", "glossary"),
        ("77", "timing-and-edge-cases"),
        ("62", "levy-at-saint-orans-bridge"),
        ("17", "world-actions"),
    ]:
        if f"p. {oldpage}" in t:
            t = t.replace(f"p. {oldpage}", f"p. {page(key)}")
    return t


d = fitz.open(old)
for index in oldfolios:
    edit_spans(d[index], replace_text)
plates = PdfReader(BytesIO(d.tobytes()))
writer = PdfWriter(clone_from=proof)
for i, (folio, n, label) in enumerate(zip(oldfolios, starts, labels)):
    index = n - 1 + i
    writer.insert_page(plates.pages[folio], index)
# Apply all labels once all page insertions have taken place.
if "/PageLabels" in writer._root_object:
    del writer._root_object[N("/PageLabels")]
for i, (n, label) in enumerate(zip(starts, labels)):
    index = n - 1 + i
    writer.set_page_label(index, index, prefix=label)
    end = starts[i + 1] + i - 1 if i + 1 < len(starts) else len(writer.pages) - 1
    writer.set_page_label(index + 1, end, style=PageLabelStyle.DECIMAL, start=n)
for i, (n, label) in enumerate(zip(starts, labels)):
    writer.add_outline_item(label, n - 1 + i)
writer.write(work / "with-plates.pdf")
# Reuse the archived edition's outer-edge chapter tabs on the newly paginated text.
tab_sources = {}
for pg in d:
    if not pg.get_label().isdigit():
        continue
    for block in pg.get_text("blocks"):
        if block[0] < 15 or block[2] > pg.rect.width - 15:
            side = "left" if block[0] < 15 else "right"
            label = block[4].strip()
            clip = fitz.Rect(
                0 if side == "left" else pg.rect.width - 14,
                0,
                14 if side == "left" else pg.rect.width,
                pg.rect.height,
            )
            tab_sources.setdefault((label, side), (pg.number, clip))
book = fitz.open(work / "with-plates.pdf")
for pg in book:
    if not pg.get_label().isdigit():
        continue
    n = int(pg.get_label())
    ix = max(i for i, v in enumerate(starts) if v <= n)
    label = [
        "DISTRICT",
        "RULES OF PLAY",
        "EXAMPLES",
        "CARD REFERENCE",
        "TIMING",
        "TABLE AID",
    ][ix]
    if ix == 4 and n >= page("glossary"):
        label = "GLOSSARY"
    side = "right" if n % 2 else "left"
    if (label, side) not in tab_sources:
        continue
    src, clip = tab_sources[label, side]
    box = fitz.Rect(
        0 if side == "left" else pg.rect.width - 14,
        0,
        14 if side == "left" else pg.rect.width,
        pg.rect.height,
    )
    pg.insert_image(
        box,
        pixmap=d[src].get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip),
        keep_proportion=False,
    )
book.save(work / "illustrated.pdf", garbage=3, deflate=True)
guide = fitz.open(original("*Learn*11-24-A4.pdf"))
for p in guide:
    edit_spans(p, replace_text)
guide.save(work / "guide.pdf", deflate=True)
for paper in ["A4", "Letter"]:
    manual = (
        release / f"Night-Over-Wernford-Comprehensive-Rules-2026-11-25-r6-{paper}.pdf"
    )
    copyfile(
        work / "illustrated.pdf"
        if paper == "A4"
        else work / "printed" / paper / "07-Rulebook.pdf",
        manual,
    )
    updated_guide = release / "Night-Over-Wernford-Learn-to-Play-2026-11-25-r6-A4.pdf"
    if paper == "A4":
        copyfile(work / "guide.pdf", updated_guide)
    with (
        ZipFile(original(f"*11-24-{paper}.zip")) as before,
        ZipFile(
            release / f"Night-Over-Wernford-2026-11-25-r6-{paper}.zip",
            "w",
            ZIP_DEFLATED,
        ) as after,
    ):
        for name in before.namelist():
            if name == "07-Rulebook.pdf":
                data = manual.read_bytes()
            elif name == "00a-Learn-to-Play.pdf":
                data = updated_guide.read_bytes()
            elif name == "01-Troupe-deck.pdf":
                cards = fitz.open(stream=before.read(name), filetype="pdf")
                update = fitz.open(work / "printed" / paper / name)
                for j in range(32, 40):
                    pg = cards[j // 9]
                    new = update[j // 9]
                    # Header positions remain stable when the earlier faces are replaced.
                    h = new.search_for("TROUPE DECK")[j % 9]
                    left = h.x0 - 4
                    top = h.y0 - 3
                    box = fitz.Rect(left, top, left + 174, top + 244)
                    # Replace card interiors without disturbing the original cut marks.
                    pg.add_redact_annot(box, fill=(1, 1, 1))
                    pg.apply_redactions(images=0, graphics=0)
                    pg.show_pdf_page(box, update, j // 9, clip=box)
                data = cards.tobytes(garbage=3, deflate=True)
            elif name.startswith(("00-", "05-", "06-")):
                data = (work / "printed" / paper / name).read_bytes()
            else:
                data = before.read(name)
            after.writestr(name, data)
