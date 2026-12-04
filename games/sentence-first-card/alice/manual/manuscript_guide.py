"""Set the manuscript's seven teaching leaves in the illustrated first-game layout."""

import os
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from lxml import etree, html

from . import beats, build


def _plain(block):
    """Strip the small amount of Markdown used in the guide's prose."""
    return re.sub(r"^(?:#+ |\d+\. )", "", block.strip()).strip("*")


def _words(value):
    return "".join(value.split()).casefold()


def _door_table(figure, block):
    rows = [line.strip().strip("|").split("|") for line in block.splitlines()]
    headings, divider, *body = rows
    if not all(cell.strip() == "---" for cell in divider):
        raise ValueError("Expected a Markdown table on the opening board leaf")
    old = figure.find("div")
    figure.remove(old)
    table = etree.SubElement(figure, "table")
    for tag, lines in (("thead", [headings]), ("tbody", body)):
        group = etree.SubElement(table, tag)
        for line in lines:
            if len(line) != len(headings):
                raise ValueError("Ragged opening board table")
            row = etree.SubElement(group, "tr")
            for text in line:
                cell = etree.SubElement(row, "th" if tag == "thead" else "td")
                cell.text = text.strip()


def _set_blocks(section, raw, label):
    # Read the manuscript in order, retaining the template's semantic elements,
    # emphasis and page references wherever the text already matches.
    blocks = iter(raw.strip().split("\n\n"))
    footer = section.find("footer")
    section.remove(footer)
    fields = section.xpath(
        './/p|.//h1|.//h2|.//li|.//figure|.//div[@class="case"]'
        '|.//div[@class="contents"]/div|.//aside[not(p)]'
    )
    if label == "i":
        third = etree.Element("p")
        fields[4].addnext(third)
        fields.insert(5, third)
    for node in fields:
        value = _plain(next(blocks))
        if node.tag == "figure":
            if label == "iii":
                node.find("figcaption").text = value
                _door_table(node, next(blocks))
                continue
            # The three illustrated route boxes are printed as several blocks.
            value = " ".join([value] + [next(blocks) for _ in range(7)])
        existing = " ".join(node.itertext())
        if _words(existing) == _words(value):
            continue
        if node.xpath(".//a") or node.tag in ("figure", "div"):
            raise ValueError(f"Retypeset the changed structured block on leaf {label}: {value}")
        bold_opening = node.find("b")
        first = bold_opening.text if bold_opening is not None else None
        for child in list(node):
            node.remove(child)
        node.text = value
        if first and value.startswith(first):
            node.text = None
            bold = etree.SubElement(node, "b")
            bold.text = first
            bold.tail = value[len(first):]
    if list(blocks) != ["[Rulebook contents](#page-2)"]:
        raise ValueError(f"Page furniture no longer matches leaf {label}")
    section.append(footer)


def build_guide(manuscript: Path, parent: Path, output: Path):
    """Write the tagged guide PDF, retaining the bound book's link placeholders."""
    text = manuscript.read_text()
    leaves = re.split(r"^## Leaf (\w+)\n", text.partition("## Page 1\n")[0], flags=re.M)
    labels, contents = leaves[1::2], leaves[2::2]
    if tuple(labels) != build.LABELS:
        raise ValueError("Expected manuscript leaves i–vii")
    browser = os.environ.get("CHROMIUM") or shutil.which("chromium-headless-shell")
    if not browser:
        cached = sorted(Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell"))
        if not cached:
            raise RuntimeError("Set CHROMIUM to a Chromium headless-shell executable")
        browser = cached[-1]
    with TemporaryDirectory() as temporary:
        work = Path(temporary)
        reference = work / "cover-fonts.pdf"
        with pymupdf.open(parent) as issued, pymupdf.open() as fonts:
            fonts.insert_pdf(issued, from_page=7, to_page=7)
            fonts.save(reference)
        build.prepare(work, reference, manual_version=beats.VERSION)
        guide = work / "guide.html"
        doc = html.document_fromstring(guide.read_text())
        sections = doc.xpath("//section")
        for section, label, body in zip(sections, labels, contents, strict=True):
            _set_blocks(section, body, label)
        style = etree.SubElement(doc.find("head"), "style")
        style.text = """
          .route table { width:100%; table-layout:fixed; border-collapse:collapse;
            text-align:center; color:var(--claret-table-label); font:var(--text-table) }
          .route th,.route td { padding:0.7mm; border-inline:1px solid var(--rule-rose) }
          .route thead { background:var(--table-head); border-block:1px solid var(--rule-rose) }
          .route tbody { border-bottom:1px solid var(--rule-rose) }
        """
        guide.write_text("<!doctype html>\n" + html.tostring(doc, encoding="unicode"))
        rendered = build.render(browser, work, no_sandbox=True)
        shutil.copyfile(rendered, output)
