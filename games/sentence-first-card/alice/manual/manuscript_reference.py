"""Typeset the numbered reference from the editable, folio-labelled manuscript."""
import html
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
import pikepdf
import pymupdf

from .build import DESIGN

HERE = Path(__file__).resolve().parent
FOLIO = re.compile(r"^## Page (\d+)\n", re.M)
LINK = re.compile(r'\(#page-(\d+)\)')
BACK = re.compile(r'^\[(Door index|Contents)\]\(#page-(\d+)\)$', re.M)
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def reference_pages(manuscript):
    chunks = FOLIO.split(manuscript.read_text())
    pages = {int(i): text.strip() for i, text in zip(chunks[1::2], chunks[2::2], strict=True)}
    if list(pages) != list(range(1, 95)):
        raise ValueError("Expected the 94 numbered folios in printed order")
    return pages


def image_descriptions(parent):
    descriptions = {}
    with pikepdf.open(parent) as book:
        def walk(node, page=None):
            if isinstance(node, pikepdf.Array):
                for child in node:
                    walk(child, page)
            if isinstance(node, pikepdf.Dictionary):
                page = node.get("/Pg", page)
                if "/Alt" in node and page is not None:
                    descriptions[book.pages.index(page) - 6] = str(node.Alt)
                if "/K" in node:
                    walk(node.K, page)
        walk(book.Root.StructTreeRoot.K)
    return descriptions


def assets(work, parent):
    with ZipFile(DESIGN) as design:
        css = design.read("Sentence First/tokens.css").decode()
    # Embed the issued book's fonts and illustrations, including their alt text.
    descriptions = image_descriptions(parent)
    illustrations = {}
    with pymupdf.open(parent) as book:
        used = set()
        for page in list(book)[7:74]:
            for xref, _, _, name, *_ in page.get_fonts():
                face = name.split("+")[-1]
                match = re.fullmatch(r"(LibreCaslonText|SourceSans3)-(Regular|Italic|Bold|SemiBold)", face)
                if not match or face in used:
                    continue
                used.add(face)
                family = {"LibreCaslonText": "Libre Caslon Text", "SourceSans3": "Source Sans 3"}[match[1]]
                weight = {"SemiBold": 600, "Bold": 700}.get(match[2], 400)
                style = "italic" if match[2] == "Italic" else "normal"
                (work / f"{face}.ttf").write_bytes(book.extract_font(xref)[3])
                css += f"\n@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};src:url('{face}.ttf')}}"
            n = page.number - 6
            for img in page.get_image_info(xrefs=True):
                xref = img["xref"]
                data = book.extract_image(xref)
                filename = f"plate-{n}.{data['ext']}"
                if data["smask"]:
                    base = pymupdf.Pixmap(book, xref)
                    if base.alpha:
                        base = pymupdf.Pixmap(base, 0)
                    picture = pymupdf.Pixmap(base, pymupdf.Pixmap(book, data["smask"]))
                    filename = f"plate-{n}.png"
                    picture.save(work / filename)
                else:
                    (work / filename).write_bytes(data["image"])
                width = img["bbox"][2] - img["bbox"][0]
                illustrations[n] = (f'<img class="plate" src="{filename}" width="{width / .75:.1f}" '
                                    f'alt="{html.escape(descriptions[n], quote=True)}">')
    return css, illustrations


def flow(n, text, illustration, imprint="Sentence First / Alice 0001"):
    backs = BACK.findall(text)
    text = BACK.sub("", text)
    # The editable source follows physical extraction order. Put the Tight rule
    # next to its route table, so it is visible before either route is chosen.
    if 35 <= n <= 61:
        tight = re.search(r'^Tight from .+$', text, re.M)
        if tight:
            text = text.replace(tight[0], "").replace("| Row | Route |", tight[0] + "\n\n| Row | Route |", 1)
    blocks = text.strip().split("\n\n")
    eyebrow = ""
    if n in {1, 2, 34, 66, 67} or 35 <= n <= 61:
        eyebrow = '<p class="eyebrow">' + html.escape(blocks.pop(0)) + '</p>'
    text = LINK.sub(r'(https://manual.invalid/ref/\1)', "\n\n".join(blocks))
    body = MD.render(text)
    # Promote the principal title on pages with compact heading levels in the transcription.
    if n in (34, 66, 67):
        body = re.sub(r'<h5>(.*?)</h5>', r'<h3>\1</h3>', body, count=1)
    if n in (3, 67):
        body = body.replace("</h3>", "</h3>" + illustration, 1)
    elif n == 1:
        body = body.replace("</em></p>", "</em></p>" + illustration, 1)
    else:
        body += illustration
    if 35 <= n <= 61:
        body = body.replace("<p>Clean / Sentence", '<p class="stat">Clean / Sentence')
        body = body.replace("<p>Arrival ", '<p class="stat">Arrival ')
        body = body.replace("Jury-Box A clean", "Jury-Box</p><p class='stat'>A clean")
        body = body.replace("<p>Tight from", '<p class="tight">Tight from')
        body = re.sub(r'<p>(Find the Way In|Make Sense of It|Have the Last Word|Kept Her Head|Muddled Through|Sentenced)\.', r'<p class="line"><b>\1.</b>', body)
    # Keep the original table and Door indices usable with a keyboard and in print.
    if n == 34:
        body = re.sub(r'(Down the Rabbit-Hole openers, p\. 63|The three Trials, p\. 62)', lambda m:
                      f'<a href="https://manual.invalid/ref/{m[0][-2:]}">{m[0]}</a>', body)
        body = body.replace('<h5>Hall</h5>', '<div class="index"><h5>Hall</h5>') + '</div>'
    if n == 66:
        # Binding retains the original record with its 47 interactive fields.
        body = "<h3>Your table record</h3>"
    nav = "".join(f'<a href="https://manual.invalid/ref/{dest}">{label}</a>' for label, dest in backs)
    return (f'<section class="folio p{n}" data-page="{n}"><main>{eyebrow}{body}</main>'
            f'<footer><span>{imprint}</span>{nav}<span>{n}</span></footer></section>')


def build_reference(manuscript: Path, parent: Path, output: Path):
    pages = reference_pages(manuscript)
    with TemporaryDirectory() as scratch, sync_playwright() as playwright:
        work = Path(scratch)
        css, illustrations = assets(work, parent)
        body = "".join(flow(n, pages[n], illustrations.get(n, "")) for n in range(1, 68))
        (work / "reference.html").write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>Sentence First</title><style>' +
            css + (HERE / "manuscript_reference.css").read_text() + '</style><body>' + body + '</body></html>'
        )
        cached = sorted(Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell"))
        chrome = os.environ.get("CHROMIUM") or shutil.which("chromium") or (
            str(cached[-1]) if cached else playwright.chromium.executable_path
        )
        browser = playwright.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--allow-file-access-from-files"])
        page = browser.new_page()
        page.emulate_media(media="print")
        page.goto((work / "reference.html").as_uri())
        page.evaluate("document.fonts.ready")
        fits = page.evaluate("""() => Array.from(document.querySelectorAll('section'), section => {
          const main = section.querySelector('main'), footer = section.querySelector('footer');
          const fits = () => main.getBoundingClientRect().bottom < footer.getBoundingClientRect().top - 10;
          let size = 14;
          if (!fits()) section.classList.add('compact');
          while (!fits() && size > 12) {size -= .15; main.style.fontSize = size + 'px'}
          return [section.dataset.page, fits(), size, main.scrollWidth <= main.clientWidth + 1];
        })""")
        failed = [item for item in fits if not item[1] or not item[3]]
        if failed:
            raise ValueError(f"Reference content exceeds its printable area: {failed}")
        page.pdf(path=str(output), print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
        browser.close()
    with pymupdf.open(output) as book:
        if len(book) != 67:
            raise ValueError(f"Rendered {len(book)} reference folios, expected 67")
