"""Lay out the tables emitted by the chapter Markdown renderer."""
from html import unescape
import re


def column_budget(cells):
    # Approximate average glyph widths. The browser retains final control over
    # column widths and may wrap between words, including in long descriptions.
    texts = [unescape(re.sub("<[^>]+>", "", cell)) for cell in cells]
    longest_word = max((len(word) for text in texts for word in text.split()), default=1)
    return max(longest_word, min(33, max(map(len, texts)))) + 2


def folio_link(link, only_number=False):
    target, label = re.fullmatch(r'<a href="#([^"]+)">([^<]+)</a>', link).groups()
    number = f'<span data-folio="{target}">0000</span>'
    content = number if only_number else f'{label} <span class="page-reference">(Book p. {number})</span>'
    return f'<a href="#{target}">{content}</a>'


def format_tables(body, combined, chapter):
    """Associate each general-purpose specification table with its enclosing ruling."""
    owner = ""
    pattern = (r"<h(?P<level>[2-5])\b[^>]*>(?P<heading>.*?)</h(?P=level)>"
               r"|(?:<p><strong>(?P<caption>[^<>]+)</strong></p>\s*)?<table>(?P<table>.*?)</table>")

    def render(match):
        nonlocal owner
        if match["heading"] is not None:
            if chapter and match["heading"] != "Specification":
                owner = re.sub("<[^>]+>", "", match["heading"])
            return match[0]
        return format_table(match["caption"], match["table"], combined, owner)

    return re.sub(pattern, render, body, flags=re.S)


def format_table(caption, body, combined, owner):
    headers = re.findall(r"<th>(.*?)</th>", body, re.S)
    rows = [re.findall(r"<td>(.*?)</td>", row, re.S)
            for row in re.findall(r"<tr>(.*?)</tr>", body.split("</thead>", 1)[1], re.S)]
    if any(len(row) != len(headers) for row in rows):
        raise ValueError(f"Inconsistent row width for table {headers}")
    caption = caption[:1].upper() + caption[1:] if caption else ""
    schema = {
        "Field": "fields", "Stage": "stages", "Role": "roles", "Face": "faces",
        "At the table": "stages", "Revision": "revisions", "Source revision": "revisions",
    }.get(headers[0], "")
    if headers[:2] == ["Source p., row", "Board limit"]:
        schema = "deck-lookup"
    if headers[:3] == ["Initial", "Terms", "Relationships"]:
        schema = "glossary-finder"
    if headers == ["Page", "Row", "Restriction", "Effect"]:
        schema = "cards"
    if headers[0] == "Roster" and headers[1:4] == ["Profiles", "Skills", "Founding prices"]:
        schema = "roster-finder"
        if combined:
            for i in range(1, 4):
                headers[i] += " · Book p."
                for row in rows:
                    row[i] = folio_link(row[i], only_number=True)
    if headers[0] == "Encounter sequence":
        schema = "encounter-finder"
        if combined:
            schema = "encounter-finder print-finder"
            headers.insert(1, "Setup · Book p.")
            for row in rows:
                row.insert(1, folio_link(row[0], only_number=True))
    if headers[0] == "Posture at declaration":
        schema = "action-menu"
        if combined:
            for row in rows:
                row[2] = re.sub(r'<a href="[^"]+">Stand up</a>', lambda m: folio_link(m[0]), row[2])
    if headers[:2] == ["D6", "Starting crews"]:
        schema = "boxed-setups"
    if headers[:2] in (["Unit pair", "Side A · x"], ["Objective", "x"]):
        schema = "deployment-coordinates"
    if headers[:2] == ["Replay", "First activation"]:
        schema = "replay-traces"
    if headers[:3] == ["Replay", "Handoff", "Defender policy"]:
        schema = "replay-counts"
    if headers[:2] == ["Mode", "Source row"]:
        schema = "attack-ratings" if "Supply" in headers else "attack-properties"
    if headers[:3] == ["Item and mode", "Short", "Long"]:
        schema = "equipment-modes"
    if headers[0] == "Issued item":
        schema = "issued-equipment"
    if headers[0] == "Attribute":
        schema = "rank-profiles"
    if combined:
        for row in rows:
            printed = set(re.findall(r'data-folio="([^"]+)"', " ".join(row)))
            for i, cell in enumerate(row):
                row[i] = re.sub(r'<a href="#([^"]+)">([^<]+)</a>',
                                lambda m: m[0] if m[1] in printed else folio_link(m[0]), cell)
    budgets = [column_budget([header, *(row[i] for row in rows)])
               for i, header in enumerate(headers)]
    # A local row number cannot identify an item on another page.
    keys = [0]
    if headers[:2] == ["Source p.", "Profile"]:
        keys.append(1)
    elif headers[0] == "Entry":
        for item in ("Item", "Item id"):
            if item in headers:
                keys.append(headers.index(item))
                break
    bands = []
    band = keys.copy()
    for col in range(len(headers)):
        if col in keys:
            continue
        if len(band) > len(keys) and sum(budgets[i] for i in [*band, col]) > 94 and len(headers) >= 5 and schema not in {"boxed-setups", "rank-profiles", "issued-equipment", "equipment-modes", "attack-ratings", "attack-properties", "replay-traces", "replay-counts"}:
            bands.append(band)
            band = keys.copy()
        band.append(col)
    bands.append(band)
    if len(bands) == 1:
        bands[0] = list(range(len(headers)))

    def panel(columns, records, number):
        label = caption
        if len(bands) > 1:
            label = ((caption + " · ") if caption else "") + f"Column group {number} of {len(bands)}"
        contextual = combined and owner and (headers[0] in {"Field", "Entry", "Source p."} or len(bands) > 1
                                              or schema in {"attack-ratings", "attack-properties"})
        parts = [f'<div class="table-wrap"><table class="reference-table {schema}">']
        if contextual:
            label = owner + (" · " + label if label and label != owner else "")
            parts.append("<colgroup>" + "<col>" * len(columns) + "</colgroup><thead>")
            parts.append(f'<tr class="table-context"><th scope="colgroup" colspan="{len(columns)}">{label}</th></tr>')
        else:
            if label:
                parts.append(f"<caption>{label}</caption>")
            parts.append("<thead>")
        parts.append("<tr>" + "".join(f'<th scope="col">{headers[i]}</th>' for i in columns) + "</tr></thead><tbody>")
        for row in records:
            parts.append("<tr>" + "".join(f"<td>{row[i]}</td>" for i in columns) + "</tr>")
        parts.append("</tbody></table></div>")
        return "".join(parts)

    blocks = []
    chunk = 6 if len(bands) > 1 else max(1, len(rows))
    for start in range(0, max(1, len(rows)), chunk):
        for number, columns in enumerate(bands, 1):
            blocks.append(panel(columns, rows[start:start + chunk], number))
    return "\n".join(blocks)
