# SPDX-License-Identifier: MIT
"""Render the card and quick references from the pack's editable tables."""
from pathlib import Path
import re
import subprocess
from edition_id import ID, ISSUED

ROOT = Path(__file__).resolve().parent
BREAK = "\n\n\\newpage\n\n"
CAPABILITIES = {"Wiring": "Wi", "Privacy": "Pr", "Voice": "Vo", "Hands": "Ha",
                "Memory": "Me", "Signal": "Si"}


def read(name):
    return (ROOT / name).read_text().strip()


def rows(source):
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in source.splitlines() if line.startswith("|")]


FACTIONS = ("Archive", "Booking Desk", "Engineering", "Viewers", "Night Shift",
            "Sponsors", "The Host", "Standards Office")


# The desk that drives each faction's fixtures, printed beside the faction code.
# Programs name their own desk in programmes.md, chosen by story.
DESKS = {"F1": "The Archive", "F8": "The Archive", "F2": "Booking", "F6": "Booking",
         "F3": "Engineering", "F4": "The Call-In Line", "F5": "The Call-In Line", "F7": "The Host"}
assert len(DESKS) == len(FACTIONS)


def desk_line(faction):
    return f"{DESKS[faction]} · {faction}"


def power_fields(heading, headers, row):
    """A directory row as (label, value) pairs. A power names its desk beside its faction code."""
    pairs = list(zip(headers[1:], row[1:]))
    if heading == "Fixtures":
        pairs = [("Desk", desk_line(value)) if key == "Faction" else (key, value) for key, value in pairs]
    return pairs


def public_programme_text(text):
    # A program's desk is chosen by its story; its faction stays the rules key (Home, S06).
    return re.sub(r"\*\*Faction:\*\* (F[1-8]) · \*\*Desk:\*\* ([^·]+?) · \*\*Sector:\*\* D\d+ · \*\*Detail:\*\* T\d+\.",
                  lambda m: f"**Desk:** {m[2]} · {m[1]}.", text)


def route_names(body):
    """'**Routes:** Approach A: …; B: …. Undertaking A: …. Securing A: …; B: ….' -> {stage: {letter: text}}."""
    line = re.search(r"^\*\*Routes:\*\* (.*)\.$", body, re.M)
    names = {}
    for part in line[1].split(". "):
        stage, _, rest = part.partition(" ")
        names[stage] = dict(one.split(": ", 1) for one in rest.split("; "))
    assert list(names) == ["Approach", "Undertaking", "Securing"], names
    return names


def supply_cost(cost):
    return cost + (" Supply" if cost == "1" else " Supplies")


PROGRAMME_KEY = ("★ marks the hard route. At tight positions use it unless a seal fixes the other route. "
                 "A struck-through route is normally closed. A bold clause rose since the row above. Wi Wiring · Pr Privacy · Vo Voice · Ha Hands · Me Memory · Si Signal.")


def _route_parts(cell):
    """'~~◆ A: Memory 2 AND Voice 1~~' -> (prefix, [clauses], closed)."""
    closed = cell.startswith("~~")
    body = cell.replace("~~", "")
    prefix, _, requirement = body.partition(": ")
    return prefix + ": ", requirement.split(" AND "), closed


def banded_rows(body, band=True):
    """Merge identical consecutive position rows into bands such as I–II.

    Each band is (label, [[route parts per stage]], positions). A clause that differs
    from the band before is flagged so renderers can print it in bold.
    """
    table = rows(body)[2:]
    bands = []
    for row in table:
        dial, *routes, _effect = row
        position = dial.split()[0]
        if band and bands and bands[-1]["routes"] == routes:
            bands[-1]["positions"].append(position)
            continue
        bands.append({"positions": [position], "routes": routes, "dial": dial})
    result = []
    previous = None
    for band in bands:
        stages = []
        for column, cell in enumerate(band["routes"]):
            parts = []
            for index, route in enumerate(cell.split("<br>")):
                prefix, clauses, closed = _route_parts(route.strip())
                flags = [False] * len(clauses)
                if previous is not None:
                    _, old, _ = _route_parts(previous[column].split("<br>")[index].strip())
                    caps = [c.rsplit(" ", 1)[0] for c in clauses]
                    old_caps = [c.rsplit(" ", 1)[0] for c in old]
                    flags = [clause not in old for clause in clauses] if caps == old_caps else [True] * len(clauses)
                parts.append((prefix, list(zip(clauses, flags)), closed))
            stages.append(parts)
        positions = band["positions"]
        label = positions[0] if len(positions) == 1 else f"{positions[0]}–{positions[-1]}"
        notes = re.findall(r"\(([^)]*)\)", band["dial"])
        if len(positions) > 1:
            notes = ["tight"] if "tight" in band["dial"] else []
        result.append((label + (f" ({notes[0]})" if notes else ""), stages, positions))
        previous = band["routes"]
    return result


def banded_markdown(body, bold="**", band=True):
    """Panel rows as Markdown table rows, with risen clauses in bold."""
    lines = []
    for label, stages, _ in banded_rows(body, band):
        cells = []
        label = label if band else label.split()[0]
        for parts in stages:
            routes = []
            for prefix, clauses, closed in parts:
                text = prefix.replace("◆", "★") + " + ".join(
                    (bold + clause + bold) if risen else clause for clause, risen in clauses)
                for name, short in CAPABILITIES.items():
                    text = text.replace(name + " ", short)
                routes.append(f"~~{text}~~" if closed else text)
            cells.append(" / ".join(routes))
        lines.append("| " + " | ".join([label, *cells]) + " |")
    return lines


def programme_entry(block):
    title, _, body = block.partition("\n")
    ident = title.split()[0]
    intro = public_programme_text(body.split("| Position")[0].strip())
    result = [f"## {title} {{#{ident}}}", intro,
              PROGRAMME_KEY,
              "| Dial | Approach | Undertaking | Securing |\n|---|---|---|---|"]
    # One row per position, as the manual's panels expect; a clause that rose since the row above is bold.
    result[-1] += "\n" + "\n".join(banded_markdown(body, band=False))
    effects = []
    for dial, *routes, effect in rows(body)[2:]:
        if effect != "—":
            effects.append(f"**{dial.split()[0]}.** {effect}")
    if effects:
        result.append("### Panel effects")
        result.extend(effects)
    return "\n\n".join(result)


def whole_entry(entry):
    return "```{=latex}\n\\begin{minipage}{\\linewidth}\n```\n\n" + entry + "\n\n```{=latex}\n\\end{minipage}\\par\\medskip\n```"


def profile_fiction():
    blocks = re.split(r"^### ([CWXSH]\d{2})[ \t]*$", read("profile-fiction.md"), flags=re.M)
    return {key: body.strip() for key, body in zip(blocks[1::2], blocks[2::2])}


def deck_power_text(directory):
    powers = directory.split("## Fixtures\n", 1)[1].split("\n## ", 1)[0]
    return {row[0].split()[0]: f"Fixture. Intervention: {row[2]} Drive: {row[3]}. Anchor: {row[4]}."
            for row in rows(powers)[2:] if row[0].startswith("W")}


def tex_block(text):
    return "\n\n```{=latex}\n" + text + "\n```\n\n"


def reference_face(ident, name, kind, body, band, cost="", crew=False):
    colour, ink, rule = ("paper", "ink", "signal") if crew else ("station", "white", "station")
    marker = ident.removeprefix("profile-") if not ident.islower() else "CREW"
    fields = (ident, marker, cost, colour, ink, rule, band)
    begin = r"\begin{DeskFace}" + "".join("{" + field + "}" for field in fields)
    return (tex_block(begin) + r"\textsf{\textbf{" + name + "}}" +
            tex_block(r"\DeskFaceType{" + kind.upper() + "}{" + rule + "}") +
            body + tex_block(r"\end{DeskFace}"))


def reference_group(entries, grid):
    if not grid:
        return "\n\n".join(map(whole_entry, entries))
    rows = []
    for i in range(0, len(entries), 3):
        row = tex_block(r"\begin{DeskRow}") + tex_block("&").join(entries[i:i + 3]) + tex_block(r"\end{DeskRow}")
        rows.append(row)
    # Keep a last singleton face on a page with its preceding row.
    if len(entries) % 3 == 1 and len(rows) >= 2:
        rows[-2:] = [tex_block(r"\noindent\begin{minipage}{\linewidth}") +
                     "".join(rows[-2:]) + tex_block(r"\end{minipage}")]
    return "".join(rows)


def card_reference(grid=False):
    fiction = profile_fiction()
    decks, directory, programmes = (read(n) for n in ("decks.md", "directory.md", "programmes.md"))
    power_text = deck_power_text(directory)
    groups = []
    names = []
    helpers = {}
    for heading, side in [("Crew deck • People Who Pick Up", "C"), ("World deck • Tonight on Channel 47", "W")]:
        cards = [r for r in rows(decks) if re.fullmatch(side + r"\d\d", r[0])]
        assert sum(int(r[2]) for r in cards) == 40
        entries = []
        for ident, name, count, cost, play in cards:
            names.append((name, ident))
            if play.startswith("Fixture."):
                play = power_text[ident]
            if grid:
                copies = count + (" copy" if count == "1" else " copies")
                kind = play.split(".", 1)[0].split(" ", 1)[0]
                if "attachment" in play.split(".", 1)[0].lower():
                    kind = "Attachment"
                elif kind not in {"Tool", "Fixture", "Broadcast", "Reply", "Day"}:
                    kind = "Plan"
                if ident == "W13":
                    play += " For preparation and recovery, see [Day](#rule-day) and [Sign-Off](#rule-aftermath)."
                body = f"{play}\n\n*{fiction[ident]}*"
                entries.append(reference_face(ident, name, f"{kind} · {copies}", body, "CREW DECK" if side == "C" else "WORLD DECK",
                                              supply_cost(cost), crew=side == "C"))
                continue
            entries.append(f"### {ident} · {name} {{#{ident}}}\n\n**{supply_cost(cost)} · {count} "
                           f"{'copy' if count == '1' else 'copies'}.** {play}\n\n*{fiction[ident]}*")
        groups.append("## " + heading + "\n\n" + reference_group(entries, grid))
    for group in directory.split("\n## ")[1:]:
        heading, _, body = group.partition("\n")
        intro, _, _ = body.partition("|")
        table = rows(body)
        headers = table[0]
        entries = []
        for row in table[2:]:
            label = row[0]
            if heading == "The six friends":
                ident = label.lower()
                names.append((label, ident))
            else:
                ident, name = label.split(" ", 1)
                if ident.startswith("H"):
                    helper = row[-1].split(",")[0]
                    helpers.setdefault(helper, ident)
                if ident.startswith("W"):
                    ident = "profile-" + ident
                else:
                    names.append((name, ident))
            attrs = [f"**{key}:** {value}" for key, value in power_fields(heading, headers, row)]
            story = fiction.get(ident, "")
            if grid:
                body_text = "  \n".join(attrs) + (f"\n\n*{story}*" if story else "")
                card_name = label if ident.islower() else name
                kind = {"The six friends": "Friend", "Fixtures": "Fixture", "Station specialists": "Specialist",
                        "Holdings and their helpers": "Holding"}[heading]
                entries.append(reference_face(ident, card_name, kind, body_text, "STATION DIRECTORY",
                                              crew=ident.islower()))
                continue
            entries.append(f"### {label} {{#{ident}}}\n\n" + "  \n".join(attrs) + (f"\n\n*{story}*" if story else ""))
        tail = body.splitlines()
        last = max(i for i,l in enumerate(tail) if l.startswith("|"))
        groups.append(f"## {heading}\n\n{intro.strip()}\n\n" + reference_group(entries, grid) + "\n\n" + "\n".join(tail[last+1:]))
    for block in programmes.split("\n## ")[1:]:
        title = block.splitlines()[0]
        ident, name = title.split(" — ", 1)
        names.append((name, ident))
        groups.append(programme_entry(block))
    # Each numbered destination must exist exactly once in the name index.
    expected = {f"{prefix}{n:02d}" for prefix, start, end in
                [("C", 1, 29), ("W", 1, 34), ("P", 1, 30), ("H", 1, 28), ("S", 1, 16), ("X", 0, 4)]
                for n in range(start, end + 1)}
    assert set(fiction) == {key for key in expected if not key.startswith("P")}
    actual = [key for _, key in names if key[:1].isupper()]
    assert len(actual) == len(expected) and set(actual) == expected
    assert {key for _, key in names if key.islower()} == {"heather", "devon", "nadia", "sam", "travis", "mara"}
    mentioned = set(re.findall(r"\b[CHPSWX]\d{2}\b", decks + directory + programmes))
    assert mentioned <= expected, mentioned - expected
    names.extend(helpers.items())
    index = ["# The One Who Stayed • Card Reference",
             f"{ID} · {ISSUED}. Look up the printed ID in its section, or use the alphabetical index below. The draw decks contain exactly 40 cards per seat, with at most two copies of any card. The six friends, starting fixture and reference tokens are outside those decks.",
             "The directory lists each holding's Ask cost and the helper it produces. Faction-only arrivals use F1/H02, F2/H01, F3/H05, F4/H03, F5/H04, F6/H07, F7/H06 or F8/H08. Keep a program's temporary holding separate from the helpers that arrive or are hired there.",
             "Cost is" + decks.splitlines()[2].split("Cost is", 1)[1], directory.splitlines()[2],
             "## Name index",
             "Page numbers lead to the complete entry. A helper leads to its holding profile. A name shared by a holding and a Plan has two entries."]
    ordered = sorted(names, key=lambda item: item[0].casefold().removeprefix("the "))
    # A two-column, top-to-bottom index. A unique LaTeX label accompanies each named entry.
    middle = (len(ordered)+1)//2
    index_table = ["| Name · ID | Page | Name · ID | Page |", "|---|---:|---|---:|"]
    for i in range(middle):
        cells = []
        for name, ident in ordered[i:i+1] + ordered[middle+i:middle+i+1]:
            display = name if ident.islower() else f"{name} · {ident}"
            cells += [f"[{display}](#{ident})", rf"\pageref{{{ident}}}"]
        index_table.append("| " + " | ".join((cells + ["", ""])[:4]) + " |")
    return "\n\n".join(index+["\n".join(index_table)]) + BREAK + BREAK.join(groups)


def render(source, name, out, toc=False, publish=True):
    md = out / (name + ".md")
    md.write_text(source)
    cmd = ["pandoc", str(md), "--pdf-engine=xelatex", "-V", "papersize:a4",
           "-V", "geometry:margin=16mm", "-V", "fontsize=10pt", "-V",
           "mainfont=DejaVu Sans", "-V", "colorlinks=true"]
    if toc:
        cmd += ["--toc", "--toc-depth=2"]
    subprocess.run(cmd + ["-o", str(out / (name+".pdf"))], check=True)
    if publish:
        (ROOT / (name+".pdf")).write_bytes((out / (name+".pdf")).read_bytes())


def build_references(out):
    render(card_reference(), "card-reference", out)
    render(read("quick-reference.md"), "quick-reference", out)
