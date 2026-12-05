"""Typeset the editable read-aloud manuscript and its matching A4 cut sheets."""

import argparse
import os
import re
import subprocess
from datetime import datetime, timezone
from collections import Counter
from contextlib import contextmanager
from functools import partial
from hashlib import sha256
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unicodedata import normalize
from zipfile import ZipFile

import pymupdf
from lxml import etree, html
from playwright.sync_api import sync_playwright

from .build import DESIGN, LABELS, ROOT
from .manuscript_reference import MD, assets, flow, reference_pages
from .manuscript_sheets import verify as verify_sheets
from .read_aloud_cards import faces, verify_copy

HERE = Path(__file__).resolve().parent
# The parent book is the issued 0001.20261202T1153Z manual. Git is the archive, so the
# build reads it from history rather than keeping a copy in the working tree.
PARENT_NAME = "Sentence-First-Manual-0001.20261202T1153Z"
PARENT_GIT = "35a00ed:games/sentence-first-card/releases/" + PARENT_NAME + ".pdf"
PARENT_SHA = "dcdcf966ca8b402fb40d9b42fe3275f7251b8201fbe56375dfaa3cab1e596663"
DEFAULT = HERE / "manual.md"
OUT = ROOT / "print-and-play"
# Numbered pages whose plates in the parent book were generated with AI (its
# credits say ten were). From 0001.20261204T1545Z the manual carries only
# John Tenniel's public-domain engravings, so these ten are left out.
AI_PLATES = frozenset({1, 5, 35, 37, 41, 47, 51, 57, 60, 64})
# Three Tenniel engravings from the design kit that the parent book never used.
# Each takes the place of an AI plate, at that plate's printed width.
TENNIEL_ADDED = {
    1: ("cover-alice-and-the-cards.png",
        "Alice among the flying cards at the end of the trial."),
    37: ("pool-of-tears-animals.png",
         "The birds and animals gather on the bank after the pool of tears."),
    47: ("hatter-at-tea.png", "The Hatter at the tea table."),
}
LABEL = re.compile(
    r"^(Still on the board at game end|Way In A/B|Make Sense A/B|Last Word A/B|"
    r"Left behind|Clean head start|Opener rounds|Stage Objection|Pet Peeve|Soft spot|"
    r"Call On|Contribution|Capabilities|Companion|Personage|Enter|Clean|Muddled|"
    r"Sentence|Objection|Carry|Bound|Use|Setup|Origin) (?=[^·])"
)


def serial(element):
    return html.tostring(element, encoding="unicode")


def guide_pages(text):
    labels = re.split(
        r"^## Leaf (\w+)\n", text.split("## Page 1\n")[0], flags=re.MULTILINE
    )
    if tuple(labels[1::2]) != LABELS:
        raise ValueError("Expected teaching leaves i–vii")
    for label, raw in zip(labels[1::2], labels[2::2], strict=True):
        eyebrow, body = raw.strip().split("\n\n", 1)
        body = body.replace("[Rulebook contents](#page-2)", "")
        section = html.fragment_fromstring(
            f'<section class="folio guide" id="leaf-{label}"><main><p class="eyebrow">'
            f"{escape(eyebrow)}</p>{MD.render(body)}</main><footer><span>Sentence First / First game</span>"
            f'<a href="#page-2">Rulebook contents</a><span>{label}</span></footer></section>'
        )
        main = section.find("main")
        if label == "i":
            art = etree.Element(
                "img",
                src="white-rabbit-herald.png",
                alt="The White Rabbit holds his scroll.",
            )
            art.set("class", "welcome")
            main.find("h3").addnext(art)
        if label == "iv":
            art = etree.Element(
                "img",
                src="alice-and-the-flamingo.png",
                alt="Alice holds a flamingo in the Queen’s garden.",
            )
            art.set("class", "garden")
            main.find("h3").addnext(art)
        for para in main.findall("p"):
            words = para.text_content()
            if words.startswith("Playtest manuscript "):
                para.set("class", "paper-id")
            for start, dest in (("ii–iii ", "ii"), ("iv–v ", "iv"), ("vi–vii ", "vi")):
                if words.startswith(start):
                    para.set("class", "guide-index")
                    para.text = None
                    etree.SubElement(para, "a", href=f"#leaf-{dest}").text = words
            if words.startswith("Beat ") and " · " in words:
                para.set("class", "case")
        yield serial(section)


def field(node, name, classes=""):
    element = etree.SubElement(
        node, "span", {"class": "field " + classes, "data-field": name}
    )
    return element


def table_record(text):
    eyebrow, raw = text.strip().split("\n\n", 1)
    raw = raw.replace("[Contents](#page-2)", "").replace("- [ ] ", "- ")
    section = html.fragment_fromstring(
        f'<section class="record folio" id="page-66"><main>'
        f'<p class="eyebrow">{escape(eyebrow)}</p>{MD.render(raw)}</main>'
        '<footer><span>Sentence First / Alice 0002</span><a href="#page-2">Contents</a><span>66</span></footer></section>'
    )
    main = section.find("main")
    main.find("h5").tag = "h3"
    for li, name in zip(
        main.xpath("./ul/li"), ("Base game", "Open placement", "Other"), strict=True
    ):
        checkbox = field(li, name, "checkfield")
        li.insert(0, checkbox)
        checkbox.tail, li.text = li.text, None
        if name == "Other":
            field(li, "Other version", "other")
    tables = main.findall("table")
    for table, names in zip(
        tables[:2],
        (
            ("Pair", "Alice", "Wonderland", "Date"),
            ("Teaching time (min)", "Playing time (min)", "Prior familiarity"),
        ),
        strict=True,
    ):
        for cell, name in zip(table.xpath(".//td"), names, strict=True):
            field(cell, name)
    for chapter, row in enumerate(tables[2].xpath("./tbody/tr"), 1):
        for cell, suffix in zip(
            row.findall("td")[1:], ("visit", "income", "score"), strict=True
        ):
            field(cell, f"Chapter {chapter} {suffix}")
    for heading in main.xpath("./p[strong and not(text()[normalize-space()])]"):
        prompt = heading.getnext()
        if prompt is None or prompt.tag != "p":
            raise ValueError("Missing playtest prompt after " + heading.text_content())
        name = heading.text_content().strip()
        group = etree.Element(
            "div",
            {
                "class": "prompt half"
                if name in ("A rules lookup", "Play again")
                else "prompt"
            },
        )
        heading.addprevious(group)
        group.extend((heading, prompt))
        field(group, name, "answer")
    return serial(section)


def card_fields(article, title):
    for para in article.findall("p"):
        words = para.text_content().strip()
        if words in {
            "Flustered",
            "Objection used",
            "Used",
            "Used this night",
            "Put the Clock Back used this Wandering",
            "Conceded this visit",
            "Wonderland voiced a Notion from hand tonight",
        }:
            para.set("class", "check")
        elif words in {
            "Objection used Pet Peeve fired",
            "Conceded this visit Wonderland voiced a Notion from hand tonight",
        }:
            left, right = (
                ("Objection used", "Pet Peeve fired")
                if words.startswith("Objection")
                else (
                    "Conceded this visit",
                    "Wonderland voiced a Notion from hand tonight",
                )
            )
            para.clear()
            for value in (left, right):
                etree.SubElement(para, "span", {"class": "check"}).text = value + " "
        elif re.fullmatch(
            r"(?:Temper |Turns left |Composure |Comfits |Objections left |Beat |Chapter )?(?:\d+ ){2,}\d+",
            words,
        ):
            para.clear()
            para.set("class", "track")
            for token in re.findall(r"^\D+|\d+", words):
                if token.isdigit():
                    etree.SubElement(para, "span", {"class": "number"}).text = token
                else:
                    etree.SubElement(para, "b").text = token
        elif title == "The Chapter" and words.startswith(
            ("Current stage ", "Trial booked ")
        ):
            labels = (
                ["Current stage", "Way In", "Make Sense", "Last Word"]
                if words.startswith("Current")
                else ["Trial booked", "T1", "T2", "T3", "Entered"]
            )
            para.clear()
            etree.SubElement(para, "b").text = labels[0] + " "
            for label in labels[1:]:
                etree.SubElement(para, "span", {"class": "check"}).text = label + " "
        elif words in {
            "Score",
            "Name",
            "Amount paid",
            "Name if revealed",
            "(or loose)",
        }:
            para.set("class", "write")
        elif para.text and (prefix := LABEL.match(para.text)) and not len(para):
            value = para.text[prefix.end() :]
            para.text = None
            etree.SubElement(para, "b").text = prefix[1]
            para[0].tail = " " + value


def sheet_page(n, text):
    title, cards, imprint = faces(text)
    expected = 4 if n >= 86 or n in (72, 77) else 9
    if len(cards) != expected:
        raise ValueError(f"Expected {expected} faces on p. {n}, found {len(cards)}")
    section = html.fragment_fromstring(
        f'<section class="sheet {"big" if n >= 86 else ""}" id="page-{n}">'
        f'<header>{escape(title)}</header><div class="grid"></div><footer><span>{escape(imprint)}</span>'
        f"<span>{n - 67}</span></footer></section>"
    )
    grid = section.find("div")
    for kind, name, body in cards:
        article = html.fragment_fromstring(
            f'<article><p class="kind">{escape(kind)}</p>'
            f"<h5>{escape(name)}</h5>{MD.render(body)}</article>"
        )
        card_fields(article, name)
        cell = etree.SubElement(grid, "div", {"class": "face"})
        cell.append(article)
    return serial(section)


@contextmanager
def local_assets(directory):
    """Serve only the temporary print assets over loopback for the renderer."""
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


def browser_pdf(source, parent, out, cards, work):
    number = reference_pages(source)
    css, art = assets(work, parent)
    # The AI plates are the parent's greyscale JPEGs; the Tenniel engravings are
    # transparent PNGs. Check both before leaving any plate out.
    for n, tag in art.items():
        if (n in AI_PLATES) != ('.jpeg"' in tag or '.jpg"' in tag):
            raise ValueError(f"Unexpected plate on page {n}: {tag[:60]}")
    if len(AI_PLATES & art.keys()) != 10:
        raise ValueError("Expected ten AI plates in the parent book")
    widths = {n: re.search(r'width="([\d.]+)"', art[n]).group(1) for n in TENNIEL_ADDED}
    art = {n: tag for n, tag in art.items() if n not in AI_PLATES}
    for n, (name, alt) in TENNIEL_ADDED.items():
        art[n] = f'<img class="plate" src="{name}" width="{widths[n]}" alt="{escape(alt)}">'
    with ZipFile(DESIGN) as design:
        for name in ("white-rabbit-herald.png", "alice-and-the-flamingo.png",
                     *(name for name, _ in TENNIEL_ADDED.values())):
            (work / name).write_bytes(
                design.read("Sentence First/assets/Illustrations/" + name)
            )
    pieces = list(guide_pages(source.read_text()))
    for n in range(1, 68):
        if n == 66:
            pieces.append(table_record(number[n]))
        else:
            body = flow(n, number[n], art.get(n, ""), "Sentence First / Alice 0002")
            body = body.replace(f'data-page="{n}"', f'data-page="{n}" id="page-{n}"')
            pieces.append(
                re.sub(r"https://manual.invalid/ref/0*(\d+)", r"#page-\1", body)
            )
    pieces.extend(sheet_page(n, number[n]) for n in range(68, 95))
    css += (HERE / "manuscript_reference.css").read_text() + (
        HERE / "read_aloud_print.css"
    ).read_text()
    layout = work / "proof.html"
    layout.write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Sentence First · Read-aloud edition</title>'
        "<style>" + css + "</style><body>" + "".join(pieces) + "</body></html>"
    )
    with local_assets(work) as asset_url, sync_playwright() as driver:
        executable = os.environ.get("CHROMIUM") or str(driver.chromium.executable_path)
        if not Path(executable).is_file():
            executable = str(
                next(
                    Path.home().glob(
                        ".cache/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell"
                    )
                )
            )
        browser = driver.chromium.launch(
            executable_path=executable,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        page.emulate_media(media="print")
        page.goto(f"{asset_url}/{layout.name}")
        page.evaluate("document.fonts.ready")
        # Keep the teaching guide's folio references clickable after it is reflowed.
        page.evaluate(r"""() => {
          for (const section of document.querySelectorAll('.guide')) {
            const walker = document.createTreeWalker(section, NodeFilter.SHOW_TEXT);
            const nodes = [];
            while (walker.nextNode()) nodes.push(walker.currentNode);
            for (const node of nodes) {
              if (node.parentElement.closest('a')) continue;
              const links = [...node.data.matchAll(/\bpp?\.\s*(\d+)(?:[–-]\d+)?/g)];
              if (!links.length) continue;
              const fragment = document.createDocumentFragment();
              let end = 0;
              for (const match of links) {
                fragment.append(node.data.slice(end,match.index));
                const a = document.createElement('a');
                a.href = '#page-' + match[1];
                a.textContent = match[0];
                fragment.append(a);
                end = match.index + match[0].length;
              }
              fragment.append(node.data.slice(end));
              node.replaceWith(fragment);
            }
          }
          for (const a of document.querySelectorAll('a[href^="#"]')) {
            if (!document.getElementById(a.hash.slice(1))) throw Error('Missing destination ' + a.hash);
          }
        }""")

        failures = page.evaluate("""() => {
          const failures = [];
          function fit(content, bottom, width, min) {
            let px = parseFloat(getComputedStyle(content).fontSize);
            while (content.getBoundingClientRect().bottom > bottom || content.scrollWidth > width+1) {
              if (px <= min) return false;
              px = Math.max(min, px-.22); content.style.fontSize = px+'px';
            }
            return true;
          }
          for (const section of document.querySelectorAll('section.folio')) {
            const main=section.querySelector('main'), bottom=section.querySelector('footer').getBoundingClientRect().top-10;
            if(main.getBoundingClientRect().bottom>bottom) section.classList.add('compact');
            if(!fit(main,bottom,main.clientWidth,11.9)) failures.push(section.id);
          }
          for (const face of document.querySelectorAll('.face')) {
            const article=face.querySelector('article');
            if(!fit(article,face.getBoundingClientRect().bottom-7,article.clientWidth,8.6))
              failures.push(face.closest('section').id+' '+face.querySelector('h5').textContent);
          }
          return failures;
        }""")
        if failures:
            raise ValueError(f"Text exceeds print area: {failures}")
        fields = page.locator("[data-field]").evaluate_all("""nodes=>nodes.map(node=>{
            const rect=node.getBoundingClientRect(), parent=node.closest('section').getBoundingClientRect();
            return [node.dataset.field,[(rect.left-parent.left)*.75,(rect.top-parent.top)*.75,
                    (rect.right-parent.left)*.75,(rect.bottom-parent.top)*.75]]
        })""")
        options = {
            "print_background": True,
            "prefer_css_page_size": True,
            "tagged": True,
            "outline": True,
        }
        page.pdf(path=str(out), **options)
        page.pdf(path=str(cards), page_ranges="75-101", **options)
        browser.close()
    return fields


def verify_text(source, pdf):
    def characters(text):
        return Counter(
            c for c in normalize("NFKC", text).casefold() if c.isalnum() or c in "♥×◆"
        )

    folios = re.split(
        r"^## (?:Leaf \w+|Page \d+)\n", source.read_text(), flags=re.MULTILINE
    )[1:]
    for n, (raw, page) in enumerate(zip(folios, pdf, strict=True), 1):
        rendered = html.fragment_fromstring(MD.render(raw), create_parent=True)
        missing = characters(rendered.text_content()) - characters(page.get_text())
        if missing:
            raise ValueError(f"Manuscript text missing on physical page {n}: {missing}")


def parent_pdf(work):
    """Write the parent book from git history into work and check its digest."""
    path = work / (PARENT_NAME + ".pdf")
    path.write_bytes(subprocess.run(["git", "show", PARENT_GIT], cwd=ROOT, check=True, capture_output=True).stdout)
    if sha256(path.read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError("Unexpected parent manual")
    return path


def build(source, manual, sheets, ident):
    """Typeset source, printing ident (name-serial-time) where it says @@BUILD@@."""
    if len({path.resolve() for path in (source, manual, sheets)}) != 3:
        raise ValueError("Choose separate paths for the sources, manual and cards")
    stamped = source.with_name(".build-" + source.name)
    stamped.write_text(source.read_text().replace("@@BUILD@@", ident))
    try:
        _build(stamped, manual, sheets)
    finally:
        stamped.unlink()


def _build(source, manual, sheets):
    verify_copy(reference_pages(source), HERE / (PARENT_NAME + ".md"))
    with TemporaryDirectory() as folder:
        work = Path(folder)
        PARENT = parent_pdf(work)
        draft, cut = work / "draft.pdf", work / "cards.pdf"
        fields = browser_pdf(source, PARENT, draft, cut, work)
        verify_sheets(reference_pages(source), cut)
        with (
            pymupdf.open(draft) as pdf,
            pymupdf.open(PARENT) as original,
            pymupdf.open(cut) as cards,
        ):
            if len(pdf) != 101 or len(cards) != 27:
                raise ValueError("Expected 101 manual pages and 27 standalone sheets")
            verify_text(source, pdf)
            pdf.set_page_labels(original.get_page_labels())
            parent_fields = {w.field_name: w for w in original[72].widgets()}
            if (
                len(fields) != len(parent_fields)
                or {name for name, _ in fields} != parent_fields.keys()
            ):
                raise ValueError("Playtest record fields changed")
            record = pdf[72]
            for name, rect in fields:
                old = parent_fields[name]
                widget = pymupdf.Widget()
                widget.field_name = name
                widget.field_label = old.field_label or name
                widget.field_type = old.field_type
                widget.field_flags = old.field_flags
                widget.rect = pymupdf.Rect(rect)
                widget.text_fontsize = 9
                record.add_widget(widget)
            for i, card in enumerate(cards):
                if pdf[74 + i].get_pixmap().digest != card.get_pixmap().digest:
                    raise ValueError(
                        f"Standalone sheet {i + 1} differs from bound copy"
                    )
            pdf.save(work / "manual.pdf", garbage=3, deflate=True)
        manual.write_bytes((work / "manual.pdf").read_bytes())
        sheets.write_bytes(cut.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("manuscript", type=Path, default=DEFAULT, nargs="?")
    parser.add_argument("--manual", type=Path)
    parser.add_argument("--cards", type=Path)
    args = parser.parse_args()
    # Built files are named sentence-first-card-<serial>-<UTC time>-<part>; SF_STAMP fixes the time.
    stamp = os.environ.get("SF_STAMP") or datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
    name = f"sentence-first-card-0002-{stamp}"
    manual = args.manual or OUT / f"{name}-manual.pdf"
    cards = args.cards or OUT / f"{name}-cards.pdf"
    if not (args.manual or args.cards):
        OUT.mkdir(exist_ok=True)
    build(args.manuscript, manual, cards, name)
    if not (args.manual or args.cards):
        # One current build: drop the files of earlier builds (git keeps them).
        for old in OUT.glob("sentence-first-card-*.pdf"):
            if not old.name.startswith(name):
                old.unlink()
