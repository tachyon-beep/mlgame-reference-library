"""Check card identities, printed quantities, rules and read-aloud lines shared with the reference."""

import re
from collections import defaultdict

from .manuscript_reference import reference_pages

FACE = re.compile(
    r"^([A-Z][A-Z0-9 ·/♥–,.#-]+(?:♥ from [IV]+)?)\n\n#{4,5} (.+)$", re.MULTILINE
)


def faces(text):
    body, imprint = text.strip().rsplit("\n\n", 1)
    header, body = body.split("\n\n", 1)
    matches = list(FACE.finditer(body))
    cards = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        cards.append((*match.groups(), body[match.end() : end].strip()))
    return header, cards, imprint


def rows(text):
    return [
        line.strip("|").strip().split(" | ")
        for line in text.splitlines()
        if line.startswith("| ")
    ]


def value(text, label):
    return next(
        line.removeprefix(label + " ")
        for line in text.splitlines()
        if line.startswith(label + " ")
    )


def check(equal, location):
    if not equal:
        raise ValueError(f"Card and rulebook differ at {location}")


def verify_copy(pages, base_manuscript):
    base = reference_pages(base_manuscript)
    index = defaultdict(list)
    identical = {}
    for n in range(68, 95):
        _, current, _ = faces(pages[n])
        _, previous, _ = faces(base[n])
        check(
            [(k, t) for k, t, _ in current] == [(k, t) for k, t, _ in previous],
            f"p. {n}, identities and order",
        )
        for (kind, title, body), (_, _, parent) in zip(current, previous, strict=True):
            check(rows(body) == rows(parent), f"p. {n}, {title}, printed grid")
            check(
                identical.setdefault((kind, title), body) == body,
                f"p. {n}, duplicate {title}",
            )
            index[title].append((n, kind, body))
    for first in (30, 32):
        total = 0
        for n in (first, first + 1):
            for row in rows(pages[n]):
                if len(row) != 4 or not row[1].isdigit():
                    continue
                name, count, price, rule = row
                drawn = [
                    (kind, body) for nn, kind, body in index[name] if 68 <= nn <= 77
                ]
                check(len(drawn) == int(count), f"p. {n}, {name}, copies")
                total += len(drawn)
                for kind, body in drawn:
                    check(re.search(rf"\b{price} COMFITS?\b", kind), f"{name}, price")
                    if not rule.startswith("Personage."):
                        check(rule in body.splitlines(), f"{name}, card text")
        check(total == 40, f"deck on pp. {first}–{first + 1}")
    for n in range(26, 29):
        for row in rows(pages[n]):
            for sheet, kind, body in index.get(row[0], []):
                lines = body.splitlines()
                if kind.startswith("PERSONAGE") or body.startswith("Personage "):
                    quarter, objection, peeve, soft = row[1:]
                    needs, caption = soft.split(" — ")
                    check(
                        all(
                            line in lines
                            for line in (
                                f"Personage {quarter}",
                                f"Objection {objection}",
                                f"Pet Peeve {peeve}",
                                f"Soft spot {needs}",
                            )
                        ),
                        row[0],
                    )
                    if sheet >= 78:
                        check(caption in lines, f"{row[0]}, soft spot caption")
                elif kind.startswith("FIGURE"):
                    check(
                        value(body, "Objection") == row[4]
                        and value(body, "Soft spot") == row[5],
                        row[0],
                    )
                    check(
                        f"Send Round — {row[3]} Comfit." in lines
                        and f"{row[2]} COMFIT" in kind,
                        row[0],
                    )
                elif kind == "ALICE · RIVERBANK":
                    check(
                        value(body, "Capabilities") == row[1] and row[2] in lines,
                        row[0],
                    )
                elif kind.startswith("ALICE PLACE"):
                    companion, cap = row[3].split(" · ")
                    check(
                        f"Call On {row[2]} Comfit" in body
                        and f"for {companion}." in body
                        and value(body, "Companion") == cap
                        and row[4] in lines,
                        row[0],
                    )
                    check(
                        any(
                            value(b, "Contribution") == cap
                            for _, k, b in index[companion]
                            if k.startswith("ALICE COMPANION")
                        ),
                        companion,
                    )
    for quarter, place, companion, uses in rows(pages[29]):
        if place not in index:
            continue
        for _, kind, body in index[companion]:
            check(
                kind == "BOUND COMPANION · " + quarter.upper() and uses + "." in body,
                companion,
            )
    for n in range(35, 62):
        ref = pages[n]
        title = value(ref, "###")
        ((_, kind, body),) = index[title]
        check(rows(ref) == rows(base[n]) and kind == ref.splitlines()[0], title)
        for stage, label in (
            ("Find the Way In", "Way In"),
            ("Make Sense of It", "Make Sense"),
            ("Have the Last Word", "Last Word"),
        ):
            routes = (
                value(ref, stage + ".").removeprefix("A · ").replace(" / B · ", " / ")
            )
            check(value(body, label + " A/B") == routes, f"{title}, {stage}")
        opening = next(
            line.strip("*")
            for line in ref.splitlines()
            if line.startswith("*") and not line.startswith("**")
        )
        check(
            value(body, "Enter") == opening
            and value(body, "Arrival") == value(ref, "Arrival"),
            title,
        )
        for source, dest in (
            ("Kept Her Head.", "Clean"),
            ("Muddled Through.", "Muddled"),
            ("Sentenced.", "Sentence"),
        ):
            check(
                dest + " " + value(ref, source) in body.splitlines(), f"{title}, {dest}"
            )
        for line in ref.splitlines():
            if line.startswith(
                (
                    "Tight from ",
                    "On rows II–IV",
                    "Clean finish —",
                    "If this Door is Sentenced",
                    "If Alice finishes an ordinary",
                )
            ):
                check(line.removesuffix(" See p. 13.") in body, title)
        clean, sentence, notice, final = re.search(
            r"Clean / Sentence (\d+)/(\d+) · Notice ([IV]+) · Sentence ([IV]+)", ref
        ).groups()
        check(
            f"Clean {clean} · Sentence {sentence} · Notice {notice} / Sentence {final}"
            in body,
            title,
        )
    for row in rows(pages[63]) + rows(pages[64]):
        name = row[0]
        if re.match(r"T[123] ", name):
            title, labels = (
                name[3:],
                (
                    "Enter",
                    "Clean",
                    "Muddled",
                    "Sentence",
                    "Still on the board at game end",
                ),
            )
        elif (
            re.match(r"O[123] ", name) and len(row) == 5 and not row[1].startswith("◆")
        ):
            title, labels = name, ("Enter", "Clean", "Muddled", "Left behind")
        else:
            continue
        ((_, _, body),) = index[title]
        for label, spoken in zip(labels, row[1:], strict=True):
            check(f"{label} {spoken}" in body.splitlines(), f"{title}, {label}")
