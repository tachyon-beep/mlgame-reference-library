"""Build the Skirmish reference edition from the reviewed chapters (markdown-it-py 3+)."""
import argparse
import hashlib
import json
import re
from html import escape
from pathlib import Path

from markdown_it import MarkdownIt

from table_layout import folio_link, format_table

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


def edition_id():
    digest = hashlib.sha256()
    for path in FILES:
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return "SK-" + digest.hexdigest()[:12]


def deployment_plan():
    setup = json.loads((SOURCE.parent / "battle-slice.json").read_text())["setup"]
    board = setup["board"]
    width, depth = board["width_in"], board["depth_in"]
    divider = board["divider_x_in"]
    marks = []
    for side, x in board["base_center_x_in"].items():
        marks.append(f'<text x="{x}" y="-1.5" text-anchor="middle">{escape(side)}</text>')
        for unit, y in zip(setup["unit_numbers"], board["base_center_y_in_for_unit_numbers"], strict=True):
            marks.append(f'<text x="{x-1.8}" y="{depth-y+.7}" text-anchor="end">{escape(side)}{unit}</text>')
            marks.append(f'<circle cx="{x}" cy="{depth-y}" r="{board["base_diameter_in"]/2}"/>')
    for x, y in board["objective_container_centers_in"]:
        marks.append(f'<rect x="{x-.5}" y="{depth-y-.5}" width="1" height="1"/>')
    return f"""<figure class="deployment">
    <svg viewBox="-1 -5 {width+2} {depth+6}" role="img" aria-label="Starting positions of both crews and the two objectives. Exact coordinates follow in the board table." xmlns="http://www.w3.org/2000/svg">
    <rect width="{width}" height="{depth}" fill="none" stroke="currentColor" stroke-width=".25"/>
    <path d="M {divider} 0 v {depth}" stroke="currentColor" stroke-width=".2" stroke-dasharray="1 1"/>
    {''.join(marks)}</svg>
    <figcaption>Initial deployment, viewed from above. A faces right and B faces left. Circles mark bases and squares mark objectives. Unit numbers increase up the board from the lower-left origin.</figcaption></figure>"""


def cover():
    return f"""<header class="cover"><div class="series"><strong>{SERIES}</strong> <span>Reference Library</span></div>
    <div class="titleblock"><h1>{VOLUME}</h1><p>Standard Reference Rulebook</p></div>
    <div class="imprint"><span>Reference edition for machine learning experiments</span>
    <span>Edition {edition_id()} · Source revision 7.03</span></div></header>"""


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
    body = re.sub(r'(?:<p>)?<a id="([^"]+)"></a>(?:</p>)?\s*<h([2345])>', heading, body)
    if path.stem.startswith(("appendix-b", "appendix-c")):
        def appendix_heading(match):
            level, title = match.groups()
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            prefix = key(path) + "--" if combined else ""
            return f'<h{level} id="{prefix}{slug}">{title}</h{level}>'
        body = re.sub(r'<h([23])>([^<>]+)</h[23]>', appendix_heading, body)
    # The card timing finder uses the same two-column print navigation as a chapter.
    body = re.sub(r'<p>(<a href="[^"]*#(?:[^"]*--)?card-window-crew-selection" title="Book page">.*?</a>)</p>',
                  lambda m: '<nav class="topics" aria-label="Play windows">'
                  + m[1].replace(' title="Book page"', '') + '</nav>', body)
    if combined:
        body = re.sub(r'<a id="([^"]+)">', lambda m: f'<a id="{key(path)}--{m[1]}">', body)
    # Authors can request a print folio on a normal Markdown destination.
    marked = r'<a href="([^"]+)" title="Book page">([^<]+)</a>'
    body = re.sub(marked, lambda m: folio_link(m[0].replace(' title="Book page"', ''))
                  if combined else m[0].replace(' title="Book page"', ''), body)
    body = body.replace('<h3>Specification</h3>', '<h3 class="spec">Specification</h3>')
    body = body.replace('<p><strong>Related rules</strong>', '<p class="refs"><strong>Related rules</strong>')
    body = body.replace('<p><code>', '<p class="identifier"><code>')
    body = re.sub(r'(?:<p><strong>([^<>]+)</strong></p>\s*)?<table>(.*?)</table>',
                  lambda m: format_table(m, combined), body, flags=re.S)
    if path.stem == "01-battle" and combined:
        body = re.sub(r'(<h2 id="01-battle--topic-21">.*?)(?=<h3 class="spec">)',
                      r'<section class="action-lookup">\1</section>', body, flags=re.S)
        body = re.sub(r'<a href="#01-battle--m.panic_move">cover move</a>',
                      lambda m: folio_link(m[0]), body, count=1)
    if path.stem == "09-historical" and combined:
        body = re.sub(
            r'(<h2 id="09-historical--topic-473">.*?<table class="reference-table boxed-setups">.*?</table></div>)',
            r'<section class="boxed-setup-lookup">\1</section>', body, flags=re.S,
        )
    if path.stem == "10-edition":
        body = body.replace("<h2>Specification · Revision register</h2>",
                            '<h2 class="revision-register">Specification · Revision register</h2>')
    if path.stem == "appendix-d-example":
        marker = '<div class="table-wrap"><table class="reference-table fields"><caption>Board</caption>'
        if body.count(marker) != 1:
            raise ValueError("Worked battle is missing its board table")
        body = body.replace(marker, deployment_plan() + marker)
        if combined:
            # Keep the decision, its fixed dice and the resulting state on the same page.
            first = body.index('<h2 id="appendix-d-example--fixed-replay">')
            end = body.index('<h2>Boundary examples</h2>', first)
            replay = re.sub(r'(<h3>.*?)(?=<h3>|$)', r'<section class="replay-step">\1</section>',
                            body[first:end], flags=re.S)
            body = body[:first] + replay + body[end:]
    if front:
        title = cover()
        body += f"""<section class="citation"><h2>Citing this edition</h2>
        <p><cite>ML Game Reference Library. Skirmish: Standard Reference Rulebook.</cite>
        Text edition <code>{edition_id()}</code>. Source compilation revision 7.03.</p>
        <p>For a ruling, append its stable identifier, for example <code>m.characteristic_check</code>.
        Contents and topic indexes give pages in this volume. Source references beside rules give pages in the compilation.</p></section>"""
        if combined:
            for chapter in CHAPTERS:
                link = f'<a href="{url(chapter, True)}">{TITLES[chapter]}</a>'
                body = body.replace(link, link + f'<span class="folio" data-folio="{key(chapter)}"></span>')
    else:
        number, name = TITLES[path].split(" · ", 1)
        title = f'<header class="chapter"><div class="number">{escape(number)}</div><h1>{escape(name)}</h1></header>'
        body = re.sub(r'^<p>((?:<a href="[^"]+">[^<]+</a> · )*<a href="[^"]+">[^<]+</a>)</p>', r'<nav class="topics" aria-label="Chapter topics">\1</nav>', body, count=1)
        if combined:
            def topic_index(match):
                items = []
                for target, label in re.findall(r'<a href="#([^"]+)">([^<]+)</a>', match[2]):
                    items.append(f'<li><a href="#{target}">{label}</a><span class="folio" data-folio="{target}">0000</span></li>')
                return f'<nav class="print-topics" aria-label="{match[1]}"><ul>' + "".join(items) + '</ul></nav>'
            body = re.sub(r'<nav class="topics" aria-label="([^"]+)">(.*?)</nav>', topic_index, body, flags=re.S)
    return f'<article id="{key(path)}">{title}{body}</article>'


def page(content, title, nav=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} | ML Game Reference Library</title>
<style>{STYLE}</style></head><body>{nav}<main>{content}</main></body></html>"""


def build(combined, output=OUTPUT):
    output.mkdir(exist_ok=True)
    for i, path in enumerate(FILES):
        links = ['<a href="index.html">Contents</a>']
        if not i:
            links = ['<a href="ML%20Game%20-%20Skirmish.pdf">Download PDF</a>']
        if i:
            links.append(f'<a href="{url(FILES[i-1], False)}">Previous</a>')
        if i + 1 < len(FILES):
            links.append(f'<a href="{url(FILES[i+1], False)}">Next</a>')
        nav = '<nav class="bar" aria-label="Book navigation"><b>ML Game <i>/</i> Skirmish</b><div>' + " ".join(links) + '</div></nav>'
        (output / url(path, False)).write_text(page(render_chapter(path, False), TITLES.get(path, VOLUME), nav))
    if combined:
        combined.write_text(page("".join(render_chapter(p, True) for p in FILES), VOLUME))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--combined", type=Path, help="also write the single-document print master")
    build(parser.parse_args().combined)
