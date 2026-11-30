"""Extract stock from the pinned printable sheets. Runtime reads the checked-in catalogue."""

import json
import re
from pathlib import Path
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
CAPS = dict(
    Sm="Small", Cu="Curiosity", Le="Lessons", Ta="Tall", Ne="Nerve", Ma="Manners"
)
ROMAN = r"(IV|III|II|I)"


def clean(text):
    return " ".join(text.split())


def cards(doc):
    result, aspects, profiles = {}, {}, {}
    for page in range(68, 86):
        lines = [
            line
            for b in doc[page - 1].get_text("dict")["blocks"]
            for line in b.get("lines", [])
        ]
        for cell in range(9):
            x, y = 30 + 178.6 * (cell % 3), 47.5 + 249.75 * (cell // 3)
            runs = [
                line
                for line in lines
                if x <= line["bbox"][0] < x + 178 and y < line["bbox"][1] < y + 249
            ]
            fields, titles, heads, active = {}, [], [], "Rules"
            for line in runs:
                spans = line["spans"]
                text = clean("".join(s["text"] for s in spans))
                if re.fullmatch(r"ALICE 0001\.\d{8}T\d{4}Z", text):
                    continue
                if line["bbox"][1] < y + 15:
                    heads.append(text)
                elif any(s["font"] == "LibreCaslonText-Bold" for s in spans):
                    titles.append(text)
                else:
                    font = spans[0]["font"]
                    if font == "LibreCaslonText-Italic":
                        active = "Flavour"
                    elif font.endswith("Bold") and spans[0]["text"].strip():
                        active = spans[0]["text"].strip()
                        text = clean("".join(s["text"] for s in spans[1:]))
                    fields[active] = clean(fields.get(active, "") + " " + text)
            if not titles:
                continue
            name, heading = clean(" ".join(titles)), clean(" ".join(heads))
            if " DECK /" in heading:
                text = fields.get("Rules") or ". ".join(
                    f"{k}: {v}" for k, v in fields.items() if v and k != "Flavour"
                )
                kind = next(
                    (
                        k
                        for trigger, k in [
                            ("Personage:", "personage"),
                            ("Pocket thing.", "item"),
                            ("trimming.", "trimming"),
                            ("Daytime.", "daytime"),
                            ("Retort", "retort"),
                        ]
                        if trigger in (text[:30] if trigger != "Retort" else text[:40])
                    ),
                    "objection",
                )
                uid = f"c{page - 67:02d}-{cell + 1}"
                result[uid] = dict(
                    name=name,
                    side=heading.split()[0].lower(),
                    kind=kind,
                    text=text,
                    price=int(re.search(r"(\d+) COMFIT", heading)[1]),
                    flavour=fields.get("Flavour", ""),
                    page=page,
                )
            elif heading.startswith("ALICE ·"):
                aspects[name] = {
                    k: int(v)
                    for k, v in re.findall(
                        r"(" + "|".join(CAPS.values()) + r") (\d)",
                        fields["Capabilities"],
                    )
                }
            elif " · " in heading and any(
                k in heading for k in ("FIGURE", "PERSONAGE", "COMPANION", "PLACE")
            ):
                kind = next(
                    k.lower()
                    for k in ("FIGURE", "PERSONAGE", "COMPANION", "PLACE")
                    if k in heading
                )
                name = name.split(" (")[0]
                profiles[name] = dict(
                    kind=kind,
                    heading=heading,
                    fields={k: v for k, v in fields.items() if v},
                    page=page,
                )
    if (
        sum(c["side"] == "alice" for c in result.values()) != 40
        or len(result) != 80
        or len(aspects) != 6
    ):
        raise ValueError("Stock count differs from edition")
    return result, aspects, profiles


def read_door(doc, i):
    ordinary, trial = i < 27, 27 <= i < 30
    page = 86 + i // 4 if ordinary else (93 if trial else 94)
    cell = i % 4 if ordinary else (i - 27) % 3
    rect = pymupdf.Rect(
        [24, 302][cell % 2],
        [32, 425][cell // 2],
        [295, 572][cell % 2],
        [420, 814][cell // 2],
    )
    text = doc[page - 1].get_text(clip=rect, sort=True).strip()
    lines = text.splitlines()
    uid = f"D{i + 1:02d}" if ordinary else ("T" if trial else "O") + str(cell + 1)
    name = lines[1].strip().removeprefix(uid + " ")
    rows, row = {}, None
    for line in lines:
        m = re.match(
            r"^\s*(?:(IV|III|II|I)\s+)?(?:([AB])\s+)?((?:Sm|Cu|Le|Ta|Ne|Ma)\d.*)$", line
        )
        if not m or not (m[1] or m[2]):
            continue
        row = m[1] or row
        columns = re.findall(
            r"(?:Sm|Cu|Le|Ta|Ne|Ma)\d(?:\s*\+\s*(?:Sm|Cu|Le|Ta|Ne|Ma)\d)*", m[3]
        )
        if len(columns) != 3:
            raise ValueError((uid, line))
        rows.setdefault(row, {})[m[2] or "single"] = [
            {CAPS[k]: int(v) for k, v in re.findall(r"([A-Za-z]+)(\d)", col)}
            for col in columns
        ]
    labels = r"Way In A/B|Make Sense A/B|Last Word A/B|Reward on Sentence|Enter|Clean|Muddled|Sentence|Still on the board at game end|Left behind|Opener rounds"
    sections = re.split(r"(?m)^\s*(" + labels + r")\s+", text[text.index("Pos.") :])
    body = {k: clean(v) for k, v in zip(sections[1::2], sections[2::2])}
    awards = re.search(
        r"Clean (\d+) · Sentence (\d+) · Notice (\w+) / Sentence (\w+)", text
    )
    arr = re.search(r"Arrival " + ROMAN + r":? (.+?)(?: ·|\n)", text)
    heart = re.search(r"♥ (?:active for card effects from row |FROM )" + ROMAN, text)
    tight = re.search(r"Tight from " + ROMAN + r" · ([AB] / [AB] / [AB])", text)
    place = re.search(
        r"(?:Place gained on a clean finish: |Clean finish Alice gains )(.+?)(?: \(Place\)|\n)",
        text,
    )
    panel = (
        re.search(r"Ma Manners\n(.+?)\nWay In A/B", text, re.S) if ordinary else None
    )
    return dict(
        id=uid,
        name=name,
        pool="ordinary" if ordinary else ("Trial" if trial else "opener"),
        quarter=lines[0].split(" · ")[1].title()
        if ordinary
        else ("Court" if trial else "Hall"),
        size=("Grand" if "GRAND" in lines[0] else "Little"),
        guide_page=35 + i if ordinary else (62 if trial else 63),
        kit_page=page,
        entry=body["Enter"],
        rows=rows,
        clean=int(awards[1]) if awards else 0,
        sentence=int(awards[2]) if awards else 0,
        token_supply=int(awards[2]) if awards else 0,
        notice_row=awards[3] if awards else None,
        sentence_row=awards[4] if awards else None,
        heart_from=heart[1] if heart else None,
        arrivals=[{"row": arr[1], "piece": arr[2].split(" (")[0]}] if arr else [],
        clean_place=place[1][:1].upper() + place[1][1:] if place else None,
        tight_from=tight[1] if tight else None,
        tight_pattern=tight[2].split(" / ") if tight else None,
        captions=[
            dict(zip(("A", "B"), body[k].split(" / ")))
            for k in ("Way In A/B", "Make Sense A/B", "Last Word A/B")
        ]
        if ordinary
        else None,
        panel=clean(panel[1]) if panel else None,
        **(
            {
                "sentence_place_reward": body["Reward on Sentence"].split(
                    " (permanent Place)."
                )[0]
            }
            if "Reward on Sentence" in body
            else {}
        ),
        outcomes={
            k: body[v]
            for k, v in [
                ("Kept Her Head", "Clean"),
                ("Muddled Through", "Muddled"),
                ("Sentenced", "Sentence"),
                ("Still live", "Still on the board at game end"),
                ("Left behind", "Left behind"),
            ]
            if v in body
        },
    )


def main():
    ed = json.loads((ROOT / "alice/edition.json").read_text())
    with ZipFile(
        ROOT / "releases" / f"Sentence-First-Playtest-Pack-{ed['alice']}.zip"
    ) as pack:
        with pymupdf.open(stream=pack.read("Sentence-First-Illustrated.pdf")) as doc:
            stock, aspects, profiles = cards(doc)
            doors = {d["id"]: d for d in (read_door(doc, i) for i in range(33))}
    vectors = sum(
        len(ss) for d in doors.values() for r in d["rows"].values() for ss in r.values()
    )
    if any(
        set(doors[t]["outcomes"])
        != {"Kept Her Head", "Muddled Through", "Sentenced", "Still live"}
        for t in ("T1", "T2", "T3")
    ):
        raise ValueError("Trial ending missing")
    if vectors != 711:
        raise ValueError(f"Expected 711 stage routes, got {vectors}")
    data = dict(
        alice=ed["alice"],
        docket=ed["docket"],
        cards=stock,
        aspects=aspects,
        profiles=profiles,
        doors=doors,
    )
    (ROOT / "webgame/data/stock.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
