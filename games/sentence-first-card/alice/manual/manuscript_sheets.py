"""Impose the revised manuscript on the issued card faces, retaining their native art and grids."""

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pikepdf as pdf
import pymupdf

from alice.build import digest, font_map, plain, require, struct_nodes
from alice.manual.beats import _decode

PARENT_SHA = "65ee69b7aaae77e7cfe7858c2b7df00fdc4ee70db380a9acca4e783f4d918bdd"
FIRST, LAST = 68, 94


@dataclass(frozen=True)
class Run:
    text: str
    font: str = ""
    size: float = 0
    line_step: float = 0
    shift_y: float = 0


def line(body, prefix):
    return next(s for s in body.splitlines() if s.startswith(prefix))


def wrap(font, text, size, width):
    lines = [""]
    for word in text.split():
        candidate = (lines[-1] + " " + word).strip()
        if lines[-1] and font.text_length(candidate, size) > width:
            lines.append(word)
        else:
            lines[-1] = candidate
    return lines


def page_edits(n, body, face):
    """Derive changes from the new card text, against the frozen parent layout."""
    edits = {}
    if n in (70, 75):
        edits["ALICE 0001.20261130T2250Z"] = Run("")
    if n == 70:
        target = line(body, "Alice trimming. Set Out face up on a chosen")
        edits["on the Retort payment. The other visitor need"] = Run(
            re.search(r"on your Retort payment\. The other visitor need", target)[0]
        )
    if n == 75:
        target = line(body, "Objection on a Try at Have the Last Word at an active")
        edits["active heart Door. Announce Overruled. Alice"] = Run(
            re.search(r"active ♥ Door\. Announce Overruled\. Alice", target)[0]
        )
    for header, card in re.findall(
        r"^(D\d\d · [^\n]+)\n\n(.*?)(?=^D\d\d · |\Z)", body, re.MULTILINE | re.DOTALL
    ):
        if "♥" in header:
            edits[header.split(" · ♥")[0]] = Run(header)
        arrival = line(card, "Arrival ")
        if "Clean reward:" in arrival:
            if header[:3] in ("D03", "D07"):
                # These two parent arrivals span four independently positioned runs.
                piece, reward = arrival.split(": ", 1)[1].split(" · Clean reward: ")
                edits["Arrival II"] = Run(arrival, font="/F10")
                for old in (
                    piece + " ·",
                    "Clean finish",
                    "Alice gains " + reward + " (Place).",
                ):
                    edits[old] = Run("")
            else:
                edits[
                    arrival.replace("Clean reward:", "Place gained on a clean finish:")
                ] = Run(arrival)
        elif header[:3] == "D09":
            edits[arrival.replace("On Sentence,", "Sentence:").removesuffix(".")] = Run(
                arrival, size=7.55
            )
            edits[" 1 · Notice III / Sentence IV · ♥ FROM III"] = Run(
                " 1 · Notice III / Sentence IV"
            )
        elif header[:3] in ("D05", "D17", "D18", "D19", "D20"):
            edits[
                arrival + " · ♥ active for card effects from row " + header.split()[-1]
            ] = Run(arrival)
        if header[:3] in ("D26", "D27"):
            rule = line(card, "If Alice finishes this Door")
            # Keep the two original baselines.
            first, second = rule.split(" row, ")
            edits["♥ active from III. " + first] = Run(first)
            require(
                second
                == "Wonderland books a Trial at Prize-Giving step 3 if none has been booked.",
                "Reproof the second booking baseline on the printed Door",
            )
    if n == 93:
        target = line(body, "Discard trimmings on the Door")
        lines = wrap(face, target, 8.35, 257)
        require(len(lines) == 4, "Reproof the pack-up card")
        originals = (
            "Discard trimmings on the Door and its stationed Personage, Figures",
            "and Companions. Destroy the Wonderland Place there. Trimmings",
            "on visitors return with them. Return remaining point tokens.",
        )
        # The fourth line sits between the original last baseline and the following heading.
        for index, (old, new) in enumerate(
            zip(originals, [lines[0], lines[1], "\n".join(lines[2:])], strict=True)
        ):
            edits[old] = Run(new, line_step=-9.5, shift_y=1.75 * index)
    return edits


def punctuation(old):
    return (
        old.replace("Machine Learning - Game", "Machine Learning – Game")
        .replace("‐", "-")
        .replace("‑", "-")
        .replace("II-IV", "II–IV")
        .replace("guide pp. 4-5", "guide pp. 4–5")
        .replace("‘Tis", "’Tis")
        .replace("”Who are you", "“Who are you")
        .replace("”Where does", "“Where does")
        .replace("”EAT ME”", "“EAT ME”")
        .replace("”DRINK ME”", "“DRINK ME”")
    )


def revise(page, edits):
    """Rewrite only the named text runs, retaining their enclosing MCIDs."""
    maps = {}
    seen = set()

    def mapping(name):
        if name not in maps:
            font = page.Resources.Font[name]
            maps[name] = font_map(font) if str(font.Encoding) == "/Identity-H" else None
        return maps[name]

    streams = page.Contents if isinstance(page.Contents, pdf.Array) else [page.Contents]
    for stream in streams:
        ops = list(pdf.parse_content_stream(stream))
        changes = []
        for i, (args, op) in enumerate(ops):
            cmd = str(op)
            if cmd == "BT":
                start, old = i, ""
            elif cmd == "Tf":
                name = str(args[0])
            elif cmd in ("TJ", "Tj"):
                for part in args if cmd == "Tj" else args[0]:
                    if isinstance(part, pdf.String):
                        old += _decode(bytes(part), mapping(name))
            elif cmd == "ET":
                old = plain(old)
                revised = edits.get(old) or Run(punctuation(old))
                if old == revised.text:
                    continue
                seen.add(old)
                target = revised.font or name
                cmap = mapping(target)
                encoder = {plain(v): k for k, v in (cmap or {}).items()}
                # The overlay subset maps only the nonbreaking hyphen. The original
                # sheet embeds the same Source Sans 3 face with the complete map.
                if cmap and not set(revised.text.replace("\n", "")) <= encoder.keys():
                    require(
                        target == "/sfsans", f"Unexpected missing glyph in {target}"
                    )
                    target = "/F10"
                    cmap = mapping(target)
                    encoder = {plain(v): k for k, v in cmap.items()}
                prefix = []
                for a, c in ops[start:i]:
                    if str(c) in ("Tj", "TJ"):
                        break
                    if str(c) in ("BDC", "EMC"):
                        continue  # Old inline glyph-level ligature /ActualText.
                    if str(c) == "Tf":
                        a = [pdf.Name(target), revised.size or a[1]]
                    elif str(c) == "Tm" and revised.shift_y:
                        a = [*a[:5], float(a[5]) + revised.shift_y]
                    prefix.append((a, c))
                for j, new in enumerate(revised.text.splitlines()):
                    require(
                        not cmap or set(new) <= encoder.keys(),
                        f"Missing glyph in {target}: {set(new) - encoder.keys()} in {new}",
                    )
                    raw = (
                        b"".join(encoder[c].to_bytes(2) for c in new)
                        if cmap
                        else new.encode("latin1")
                    )
                    if j:
                        prefix.append(([0, revised.line_step], pdf.Operator("Td")))
                    prefix.append(([pdf.String(raw)], pdf.Operator("Tj")))
                changes.append((start, i, prefix))
        for start, stop, replacement in reversed(changes):
            ops[start:stop] = replacement
        if changes:
            stream.write(pdf.unparse_content_stream(ops))
    require(
        not (edits.keys() - seen), f"Missing parent sheet runs: {edits.keys() - seen}"
    )


def verify(manuscript_pages, output):
    """Compare every face's printed letters, numbers and suit marks to its manuscript."""

    def chars(s):
        return Counter(c for c in plain(s) if c.isalnum() or c in "♥♦♣♠×")

    with pymupdf.open(output) as book:
        require(len(book) == LAST - FIRST + 1, "Sheet count changed")
        for n, p in enumerate(book, FIRST):
            body = manuscript_pages[n]
            # The sheet number is running furniture on the imprint baseline.
            expected = chars(body + str(n - FIRST + 1))
            actual = chars(p.get_text())
            require(
                expected == actual,
                f"Sheet {n}: missing {expected - actual}, extra {actual - expected}",
            )
            # Verify the physical cut cells independently too. A misplaced heart or
            # two swapped cards can preserve the whole-sheet inventory.
            content = body.split("Machine Learning")[0]
            headers = list(
                re.finditer(
                    r"^[A-Z][A-Z0-9 ·/♥–,.#-]+(?:♥ from [IV]+)?(?=\n\n#{4,5} )",
                    content,
                    re.MULTILINE,
                )
            )
            columns = [28, 209, 388, 567] if n < 86 else [20, 297.5, 575]
            rows = [49, 295, 547, 792] if n < 86 else [28, 420, 815]
            expected_count = 4 if n in (72, 77) or n >= 86 else 9
            require(
                len(headers) == expected_count, f"Unexpected face count on sheet {n}"
            )
            for i, header in enumerate(headers):
                stop = headers[i + 1].start() if i + 1 < len(headers) else len(content)
                row, col = divmod(i, len(columns) - 1)
                frame = pymupdf.Rect(
                    columns[col], rows[row], columns[col + 1], rows[row + 1]
                )
                require(
                    chars(content[header.start() : stop])
                    == chars(p.get_text(clip=frame)),
                    f"Manuscript and physical face differ on sheet {n}, cut cell {i + 1}",
                )


def build_sheets(manuscript: Path, parent: Path, output: Path):
    require(digest(parent.read_bytes()) == PARENT_SHA, "Unexpected card sheet parent")
    bodies = {
        int(n): text
        for n, text in re.findall(
            r"^## Page (\d+)\n(.*?)(?=^## Page |\Z)",
            manuscript.read_text(),
            re.MULTILINE | re.DOTALL,
        )
    }
    # Keep the bound sheets' structure, table associations and marked content when
    # issuing them separately. Only their ancestors and index entries are needed.
    with pdf.open(parent) as sheets, pymupdf.open(parent) as geo:
        sample = geo[FIRST + 6]
        xref = next(f[0] for f in sample.get_fonts() if f[4] == "F10")
        face = pymupdf.Font(fontbuffer=geo.extract_font(xref)[3])
        for n in range(FIRST, LAST + 1):
            p = sheets.pages[n + 6]
            revise(p, page_edits(n, bodies[n], face))
        del sheets.pages[: FIRST + 6]
        page_ids = {p.objgen for p in sheets.pages}
        tree = sheets.Root.StructTreeRoot
        document = tree.K
        children = [
            node for node in document.K if "/Pg" in node and node.Pg.objgen in page_ids
        ]
        require(len(children) == len(sheets.pages), "Unexpected cut-sheet structure")
        document.K = pdf.Array(children)
        indexes = {p.StructParents for p in sheets.pages}
        parents = pdf.NumberTree(tree.ParentTree)
        for key in set(parents.keys()) - indexes:
            del parents[key]
        tree.ParentTreeNextKey = max(indexes) + 1
        ids = pdf.NameTree(tree.IDTree)
        retained = {node.objgen for node in struct_nodes(document)}
        for key, node in list(ids.items()):
            if node.objgen not in retained:
                del ids[key]
        for key in ("/Dests", "/Outlines", "/AcroForm", "/PageLabels"):
            del sheets.Root[key]
        version = re.search(r"0001\.\d{8}T\d{4}Z", manuscript.name)[0]
        issued = datetime.strptime(version.split(".")[1], "%Y%m%dT%H%MZ")
        sheets.docinfo["/ModDate"] = issued.strftime("D:%Y%m%d%H%M00Z")
        sheets.docinfo["/Title"] = (
            f"Sentence First | Alice {version} | Replacement cards"
        )
        sheets.save(output, deterministic_id=True)
    verify(bodies, output)
