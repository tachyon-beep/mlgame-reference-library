"""Build the Skirmish reference edition from the reviewed chapters (markdown-it-py 3+)."""
import argparse
import re
from html import escape
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "rulebook"
OUTPUT = HERE / "skirmish"
SERIES = "ML Game"
VOLUME = "Skirmish"
PARSER = MarkdownIt("commonmark", {"html": True}).enable("table")
STYLE = (HERE / "book.css").read_text()
CHAPTERS = sorted(p for p in SOURCE.glob("*.md") if p.stem != "README")
FILES = [SOURCE / "README.md", *CHAPTERS]
TITLES = {p: p.read_text().splitlines()[0].removeprefix("# ") for p in CHAPTERS}


def key(path):
    return "contents" if path.stem == "README" else path.stem


def url(path, combined, anchor=""):
    if combined:
        return "#" + key(path) + ("--" + anchor if anchor else "")
    return ("index" if path.stem == "README" else path.stem) + ".html" + ("#" + anchor if anchor else "")


def cover():
    return f"""<header class="cover"><div class="series"><strong>{SERIES}</strong> <span>Reference Library</span></div>
    <div class="titleblock"><h1>{VOLUME}</h1><p>Standard Reference Rulebook</p></div>
    <div class="imprint"><span>Reference edition for machine learning experiments</span>
    <span>Source revision 7.03</span></div></header>"""


def render_chapter(path, combined):
    lines = path.read_text().splitlines()
    front = path == FILES[0]
    if front:
        lines = lines[4:]
    else:
        lines = [line for line in lines[1:] if line != "[Contents](README.md)"]
    body = PARSER.render("\n".join(lines))
    def rewrite(match):
        filename, anchor = match.groups()
        target = SOURCE / filename if filename else path
        return 'href="' + url(target, combined, anchor or "") + '"'
    body = re.sub(r'href="([^"#]*?\.md|)(?:#([^"]+))?"', rewrite, body)
    # Put each stable destination on its heading so a page break keeps them together.
    def heading(match):
        anchor, level = match.groups()
        return f'<h{level} id="{key(path) + "--" if combined else ""}{anchor}">'
    body = re.sub(r'(?:<p>)?<a id="([^"]+)"></a>(?:</p>)?\s*<h([234])>', heading, body)
    if path.stem.startswith(("appendix-b", "appendix-c")):
        def appendix_heading(match):
            level, title = match.groups()
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            prefix = key(path) + "--" if combined else ""
            return f'<h{level} id="{prefix}{slug}">{title}</h{level}>'
        body = re.sub(r'<h([23])>([^<>]+)</h[23]>', appendix_heading, body)
    if combined:
        body = re.sub(r'<a id="([^"]+)">', lambda m: f'<a id="{key(path)}--{m[1]}">', body)
    body = body.replace('<h3>Specification</h3>', '<h3 class="spec">Specification</h3>')
    body = body.replace('<p><strong>Related rules</strong>', '<p class="refs"><strong>Related rules</strong>')
    body = body.replace('<p><code>', '<p class="identifier"><code>')
    def table(match):
        columns = match[0].count("<th>")
        return f'<div class="table-wrap"><table class="{"wide" if columns >= 7 else "ordinary"}">' + match[0][7:]
    body = re.sub(r'<table>\s*<thead>.*?</thead>', table, body, flags=re.S).replace('</table>', '</table></div>')
    if front:
        title = cover()
        if combined:
            for chapter in CHAPTERS:
                link = f'<a href="{url(chapter, True)}">{TITLES[chapter]}</a>'
                body = body.replace(link, link + f'<span class="folio" data-folio="{key(chapter)}"></span>')
    else:
        number, name = TITLES[path].split(" · ", 1)
        title = f'<header class="chapter"><div class="number">{escape(number)}</div><h1>{escape(name)}</h1></header>'
        body = re.sub(r'<p>(<a href="[^"]*topic-.*?</a>)</p>', r'<nav class="topics" aria-label="Chapter topics">\1</nav>', body, count=1)
    return f'<article id="{key(path)}">{title}{body}</article>'


def page(content, title, nav=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} | ML Game Reference Library</title>
<style>{STYLE}</style></head><body>{nav}<main>{content}</main></body></html>"""


def build(combined):
    OUTPUT.mkdir(exist_ok=True)
    for i, path in enumerate(FILES):
        links = ['<a href="index.html">Contents</a>']
        if not i:
            links = ['<a href="ML%20Game%20-%20Skirmish.pdf">Download PDF</a>']
        if i:
            links.append(f'<a href="{url(FILES[i-1], False)}">Previous</a>')
        if i + 1 < len(FILES):
            links.append(f'<a href="{url(FILES[i+1], False)}">Next</a>')
        nav = '<nav class="bar" aria-label="Book navigation"><b>ML Game <i>/</i> Skirmish</b><div>' + " ".join(links) + '</div></nav>'
        (OUTPUT / url(path, False)).write_text(page(render_chapter(path, False), TITLES.get(path, VOLUME), nav))
    if combined:
        combined.write_text(page("".join(render_chapter(p, True) for p in FILES), VOLUME))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--combined", type=Path, help="also write the single-document print master")
    build(parser.parse_args().combined)
