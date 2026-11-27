"""Build the Skirmish reference edition from the reviewed chapters (markdown-it-py 3+)."""
import argparse
import hashlib
import json
import re
from html import escape
from pathlib import Path

from markdown_it import MarkdownIt

from table_layout import folio_link, format_tables

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "rulebook"
OUTPUT = HERE / "skirmish"
SERIES = "ML Game"
VOLUME = "Skirmish"
SUBTITLE = "Standard reference rulebook"
SOURCE_REVISION = json.loads((SOURCE.parent / "rulebook-edition.json").read_text())["revision_register"][0]["revision"]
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


def edition_id(files=FILES, prefix="SK"):
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return prefix + "-" + digest.hexdigest()[:12]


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
    <svg viewBox="-1 -5 {width+2} {depth+6}" role="img" aria-label="Starting positions of both crews and the two objectives. The unit and objective tables give exact coordinates." xmlns="http://www.w3.org/2000/svg">
    <rect width="{width}" height="{depth}" fill="none" stroke="currentColor" stroke-width=".25"/>
    <path d="M {divider} 0 v {depth}" stroke="currentColor" stroke-width=".2" stroke-dasharray="1 1"/>
    {''.join(marks)}</svg>
    <figcaption>Initial deployment, viewed from above. A faces right and B faces left. Circles mark bases and squares mark objectives. Unit numbers increase up the board from the lower-left origin.</figcaption></figure>"""


def cover():
    return f"""<header class="cover"><div class="series"><strong>{SERIES}</strong> Reference Library</div>
    <div class="titleblock"><h1>{VOLUME}</h1><p>{SUBTITLE}</p>
    <p class="purpose">Rules for tabletop play and reproducible machine learning experiments.</p></div>
    <dl class="imprint"><div><dt>Text edition</dt><dd><code>{edition_id()}</code></dd></div>
    <div><dt>Source compilation revision</dt><dd>{SOURCE_REVISION}</dd></div></dl></header>"""


def contents_list(match, combined):
    heading, items = match.groups()
    if combined:
        def row(item):
            dest, label = item.groups()
            return (f'<li><a href="#{dest}"><span>{label}</span>'
                    f'<span class="folio" data-folio="{dest}">0000</span></a></li>')

        items = re.sub(r'<li><a href="#([^"]+)">([^<]+)</a></li>', row, items)
    column_label = '<span class="column-label">Book p.</span>' if combined else ''
    return (f'<nav class="book-directory" aria-label="{heading}"><div class="directory-heading">'
            f'<h3>{heading}</h3>{column_label}</div><ul>{items}</ul></nav>')


def citation(combined):
    rule = next(r for r in json.loads((SOURCE.parent / "mechanics.json").read_text())["mechanics"]
                if r["id"] == "m.characteristic_check")
    target = url(SOURCE / "01-battle.md", combined, rule["id"])
    link = f'<a href="{target}">{escape(rule["label"])}</a>'
    source = rule["pages"]
    source_pages = (f"{source[0]}–{source[-1]}" if len(source) > 1 and source == list(range(source[0], source[-1]+1))
                    else ", ".join(map(str, source)))
    return f"""<section class="citation"><h3>Citation example</h3>
    <p><cite>{SERIES} Reference Library. {VOLUME}. {SUBTITLE}.</cite>
    Text edition <code>{edition_id()}</code>. Source compilation revision {SOURCE_REVISION}.
    {folio_link(link) if combined else link} · <code>{rule["id"]}</code> · Source {"pp." if len(source)>1 else "p."} {source_pages}.</p></section>"""


def print_references(block):
    """Supply locators in prose and in a rule's related-record list."""
    html = block[0]
    if html.startswith('<p class="refs">'):
        html = html.replace("<strong>Related rules</strong>", "<strong>Related rules · Book pages</strong>")
        def compact(link):
            return (f'<a href="#{link[1]}">{link[2]} '
                    f'<span class="page-reference">(<span data-folio="{link[1]}">0000</span>)</span></a>')
        return re.sub(r'<a href="#([^"]+)">([^<]+)</a>', compact, html)
    return re.sub(r'<a href="#[^"]+">[^<]+</a>', lambda link: folio_link(link[0]), html)


def render_chapter(path, combined):
    lines = path.read_text().splitlines()[1:]
    front = path == FILES[0]
    if not front:
        lines = [line for line in lines if line != "[Contents](README.md)"]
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
    body = format_tables(body, combined, path.stem[:2].isdigit())
    body = re.sub(r'<p><strong>([^<>]+)</strong></p>(?=\s*<div class="table-wrap">)',
                  r'<p class="table-intro"><strong>\1</strong></p>', body)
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
        begin = body.index(marker)
        end = body.index("</table></div>", begin) + len("</table></div>")
        board = body[begin:end]
        body = body[:begin] + '<div class="deployment-setup">' + deployment_plan() + board + "</div>" + body[end:]
        if combined:
            # Keep the decision, its fixed dice and the resulting state on the same page.
            first = body.index('<h2 id="appendix-d-example--fixed-replay">')
            end = body.index('<section class="boundary-examples">', first)
            replay = re.sub(r'(<h3>.*?)(?=<h3>|$)', r'<section class="replay-step">\1</section>',
                            body[first:end], flags=re.S)
            body = body[:first] + replay + body[end:]
    if front:
        title = cover()
        body = re.sub(r'<h3>(Chapters|Appendices)</h3>\s*<ul>(.*?)</ul>',
                      lambda m: contents_list(m, combined), body, flags=re.S)
        body += citation(combined)
    else:
        number, name = TITLES[path].split(" · ", 1)
        title = f'<header class="chapter"><div class="number">{escape(number)}</div><h1>{escape(name)}</h1></header>'
        body = re.sub(r'^<p>((?:<a href="[^"]+">[^<]+</a> · )*<a href="[^"]+">[^<]+</a>)</p>', r'<nav class="topics" aria-label="Chapter topics">\1</nav>', body, count=1)
        if combined:
            body = re.sub(r'<(p|li)\b[^>]*>.*?</\1>', print_references, body, flags=re.S)
            def topic_index(match):
                items = []
                for target, label in re.findall(r'<a href="#([^"]+)">([^<]+)</a>', match[2]):
                    items.append(f'<li><a href="#{target}">{label}</a><span class="folio">Book p. '
                                 f'<span data-folio="{target}">0000</span></span></li>')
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
        links = ['<a href="index.html#directory">Contents</a>']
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
