"""Revise the pinned 0820Z book and sheet text inside its existing PDF tags."""

from dataclasses import dataclass
from io import BytesIO

import pikepdf as pdf
import pymupdf

from alice.build import font_map, plain, require


VERSION = "0001.20261130T1200Z"
PREVIOUS = "0001.20261130T0820Z"
OVERRULED = (
    "Objection on a Try at Have the Last Word at an active heart Door. Announce Overruled. "
    "Alice may Retort. At step 5, choose and pay for contributions, then resolve payment Pet Peeves. "
    "If this Door’s heart is still active and Overruled! was not cancelled, end the Try before "
    "Speaking Up from contributions, the check or Let It Pass. Otherwise continue the Try. "
    "The Minute and payments stand."
)
OFFICERS = (
    "Make Sense of It only. Name a required capability a visiting Alice who isn’t leading could legally give. "
    "No visiting Alice except the one who leads may give it this Try."
)


@dataclass(frozen=True)
class Change:
    lines: tuple[str, ...] = ()
    # Distances use the unscaled PDF text coordinate system of the source run.
    line_step: float = 0
    shift_y: float = 0


def _wrap(page, resource, size, width, text, *, first_width=None):
    xref = next(x for x, *_, name, _ in page.get_fonts() if name == resource)
    font = pymupdf.Font(fontbuffer=page.parent.extract_font(xref)[3])
    lines = []
    current = ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        limit = (first_width or width) if not lines else width
        if current and font.text_length(candidate, size) > limit:
            lines.append(current)
            current = word
        else:
            current = candidate
    lines.append(current)
    return lines


def _reflow(old_lines, new_lines, line_step):
    """Keep the existing baselines and extend the final run if the new copy needs space."""
    require(
        len(new_lines) >= len(old_lines),
        "Source contains more baselines than revised paragraph",
    )
    return {
        old: Change(
            tuple(new_lines[i:] if i == len(old_lines) - 1 else [new_lines[i]]),
            line_step,
        )
        for i, old in enumerate(old_lines)
    }


def _replace(page, changes, *, after=None, until=None):
    """Change horizontal text runs without changing their surrounding MCID or the imposition."""
    streams = page.Contents if isinstance(page.Contents, pdf.Array) else [page.Contents]
    maps = {}
    enabled = after is None
    found = set()
    for stream in streams:
        ops = list(pdf.parse_content_stream(stream))
        replacements = []
        for index, (args, operator) in enumerate(ops):
            op = str(operator)
            if op == "BT":
                start = index
                chars = []
            elif op == "Tf":
                font = str(args[0])
                if font not in maps:
                    data = page.Resources.Font[font]
                    maps[font] = (
                        font_map(data) if str(data.Encoding) == "/Identity-H" else None
                    )
            elif op in ("TJ", "Tj"):
                for part in args if op == "Tj" else args[0]:
                    if isinstance(part, pdf.String):
                        raw = bytes(part)
                        if maps[font] is None:
                            chars.extend(raw.decode("latin1"))
                        else:
                            chars.extend(
                                maps[font].get(int.from_bytes(raw[i : i + 2]), "�")
                                for i in range(0, len(raw), 2)
                            )
            elif op == "ET":
                text = plain("".join(chars))
                if text == until:
                    enabled = False
                if enabled and text in changes:
                    require(text not in found, f"Ambiguous editorial run: {text}")
                    found.add(text)
                    change = changes[text]
                    run = ops[start:index]
                    if change.lines:
                        # The Chromium source spells some ligatures with inline /ActualText.
                        # Expand the replacement letters and keep the enclosing structural tag.
                        for a, cmd in run:
                            if str(cmd) == "BDC":
                                require(
                                    str(a[0]) == "/Span"
                                    and set(a[1].keys()) == {"/ActualText"},
                                    "Unexpected inline structural tag",
                                )
                        prefix = []
                        for a, cmd in run:
                            if str(cmd) in ("Tj", "TJ"):
                                break
                            if str(cmd) not in ("BDC", "EMC"):
                                prefix.append((a, cmd))
                        run = prefix
                        enc = (
                            {plain(c): n for n, c in maps[font].items()}
                            if maps[font]
                            else None
                        )
                        for i, line in enumerate(change.lines):
                            if i:
                                run.append(([0, change.line_step], pdf.Operator("Td")))
                            raw = (
                                b"".join(enc[c].to_bytes(2) for c in line)
                                if enc
                                else line.encode("latin1")
                            )
                            run.append(([pdf.String(raw)], pdf.Operator("Tj")))
                    if change.shift_y:
                        run = [
                            ([*a[:5], float(a[5]) + change.shift_y], cmd)
                            if str(cmd) == "Tm"
                            else (a, cmd)
                            for a, cmd in run
                        ]
                    replacements.append((start, index, run))
                if text == after:
                    enabled = True
        if replacements:
            for start, end, run in reversed(replacements):
                ops[start:end] = run
            stream.write(pdf.unparse_content_stream(ops))
    require(
        found == changes.keys(), f"Missing editorial runs: {changes.keys() - found}"
    )


def _edit_page(number, page, geometry):
    if number in (1, 66, 67, 70, 75):
        prefix = {
            1: "Playtest revision · Alice ",
            66: "ALICE ",
            67: "SENTENCE FIRST  /  ALICE ",
        }.get(number, "ALICE ")
        suffix = "  /  USE WITH THE PRIZE-GIVING LEDGER" if number == 66 else ""
        _replace(
            page, {prefix + PREVIOUS + suffix: Change((prefix + VERSION + suffix,))}
        )
    if number == 25:
        _replace(
            page,
            {
                "off-stage and is discarded if its host leaves play. Shooing a trimming leaves its host where it was. A": Change(
                    (
                        "off-stage and is discarded if its host leaves play. Shooing a trimming leaves its host where it was.",
                    )
                ),
                "trimming on a visiting Alice, if a card permits that host, returns with her even after a clean finish.": Change(
                    (
                        "A Ribbon for the Visit stays with its Alice. When she returns to the Riverbank, the Ribbon goes",
                    )
                ),
                "The printed Slate for the Jury takes a live Door as its host.": Change(
                    (
                        "with her, even after a clean finish. A Slate for the Jury attaches to a live Door.",
                    )
                ),
            },
        )
    elif number in (28, 80):
        if number == 28:
            old = [
                "Make Sense of It only. Name a required capability an",
                "eligible second could supply. No second may supply it this",
                "Try.",
            ]
            lines = _wrap(geometry, "F10", 9, 222, OFFICERS)
            require(len(lines) == 3, "Figure catalogue cell overfull")
            _replace(page, _reflow(old, lines, 0))
        else:
            old = [
                " Make Sense of It only. Name a",
                "required capability an eligible second could",
                "supply. No second may supply it this Try.",
            ]
            lines = _wrap(geometry, "F10", 8.0025, 161, OFFICERS, first_width=127)
            require(len(lines) == 4, "Figure face needs reproof")
            lines[0] = " " + lines[0]
            changes = _reflow(old, lines, -15)
            # Make room below the extra line. The first two runs use the original
            # Chromium CSS units, the price and both Send actions use PDF points.
            for line in ("Soft spot", " Manners 1 + Tall 1"):
                changes[line] = Change(shift_y=16)
            for line in (
                "To object, spend one Objection and pay 2",
                "Comfits.",
                "Send Round",
                "1 Comfit",
                "Send For",
                "2 Comfits at a Door with a",
                "Wonderland Place and a free support space.",
            ):
                changes[line] = Change(shift_y=-12)
            _replace(
                page,
                changes,
                after="The Officers of the Court",
                until="Objection used ",
            )
    elif number in (33, 75):
        if number == 33:
            old = [
                "Objection on a Try at Have the Last Word at an active heart Door. Announce Overruled. Alice may Retort. At step",
                "5 allocate and pay, then resolve payment Pet Peeves. If Overruled still applies, end the attempt. Keep the",
                "Minute and costs. Skip allocation Speaking Up, the check and Let It Pass.",
            ]
            new = _wrap(geometry, "sans", 10, 464, OVERRULED)
            _replace(page, _reflow(old, new, -13))
        else:
            old = [
                "Objection on a Try at Have the Last Word at an",
                "active heart Door. Announce Overruled. Alice",
                "may Retort. At step 5 allocate and pay, then",
                "resolve payment Pet Peeves. If Overruled still",
                "applies, end the attempt. Keep the Minute and",
                "costs. Skip allocation Speaking Up, the check",
                "and Let It Pass.",
            ]
            new = _wrap(geometry, "sans", 8.3, 162, OVERRULED)
            require(len(new) == 9, "Overruled face needs reproof")
            changes = _reflow(old, new, -11.3)
            for line in (
                "The King has crossed out the answer. Alice",
                "has already spent it.",
            ):
                changes[line] = Change(shift_y=-22.6)
            _replace(page, changes)
    elif number == 43:
        _replace(
            page,
            {
                "The Frog-Footman": Change(
                    (
                        "The Frog-Footman · On Sentence, Wonderland gains Duchess’s Kitchen.",
                    )
                )
            },
        )
    elif number == 88:
        _replace(
            page,
            {
                " 1 · Notice III / Sentence IV": Change(
                    (" 1 · Notice III / Sentence IV · ♥ FROM III",)
                ),
                "Arrival II: The Frog-Footman · ♥ active for card effects from row III": Change(
                    (
                        "Arrival II: The Frog-Footman · Sentence: Wonderland gains Duchess’s Kitchen",
                    )
                ),
            },
            after="The Fish-Footman’s Letter",
            until="D10 · WOOD · GRAND DOOR",
        )


def revise(data: bytes, book: bool) -> bytes:
    """Return the new reference or standalone sheets, with original tags and fields."""
    out = BytesIO()
    with pdf.open(BytesIO(data)) as doc, pymupdf.open(stream=data) as geometry:
        require(len(doc.pages) == (94 if book else 27), "Unexpected source page count")
        numbers = (
            (1, 25, 28, 33, 43, 66, 67, 70, 75, 80, 88) if book else (70, 75, 80, 88)
        )
        for n in numbers:
            index = n - (1 if book else 68)
            _edit_page(n, doc.pages[index], geometry[index])
        doc.docinfo.Title = f"Sentence First | Alice {VERSION} | " + (
            "Illustrated rules" if book else "Replacement cards"
        )
        doc.docinfo.ModDate = "D:20261130120000Z"
        doc.save(out, deterministic_id=True)
    return out.getvalue()
