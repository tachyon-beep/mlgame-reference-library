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


def format_table(match, combined=False):
    caption, body = match.groups()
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
    if headers[:2] == ["Attribute", "Commander"]:
        schema = "rank-profiles"
    budgets = [column_budget([header, *(row[i] for row in rows)])
               for i, header in enumerate(headers)]
    # Keep compact dice matrices together. Divide crowded matrices into bands,
    # keeping both page and profile where the page alone cannot identify a row.
    keys = [0, 1] if headers[:2] == ["Page", "Profile"] else [0]
    bands = []
    band = keys.copy()
    for col in range(len(keys), len(headers)):
        if len(band) > len(keys) and sum(budgets[i] for i in [*band, col]) > 94 and len(headers) >= 5 and schema != "boxed-setups":
            bands.append(band)
            band = keys.copy()
        band.append(col)
    bands.append(band)

    def panel(columns, records, number):
        label = caption
        if len(bands) > 1:
            label = ((caption + " · ") if caption else "") + f"Columns {number} of {len(bands)}"
        parts = [f'<div class="table-wrap"><table class="reference-table {schema}">']
        if label:
            parts.append(f"<caption>{label}</caption>")
        parts.append("<thead><tr>" + "".join(f'<th scope="col">{headers[i]}</th>' for i in columns) + "</tr></thead><tbody>")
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
