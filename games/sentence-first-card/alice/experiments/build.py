"""Build the three-card playtest from the checksum-pinned 0444Z control."""

import argparse
import hashlib
from html import escape
import io
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pikepdf
import pymupdf as fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from alice.build import AIDS, BOOK, SHEETS, edit_page  # noqa: E402
from webgame.build_stock import cards, read_door  # noqa: E402
from alice.experiments.paper_tags import tag_book  # noqa: E402

SPEC = json.loads((HERE / "stock-edits.json").read_text())
VERSION = SPEC["alice"]
CONTROL = SPEC["control"]
DOCKET = SPEC["docket"]
CARD_CHANGES = SPEC["cards"]
REWARD = SPEC["door"]
RELEASE = ROOT / "releases"
FILENAME = f"Sentence-First-Playtest-Pack-{VERSION}.zip"
DIGITAL = ROOT / "webgame/data" / f"stock-{VERSION}.json"
CLARET = (0.443, 0.204, 0.278)
INK = (0.125, 0.133, 0.145)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def checked(path, expected):
    data = path.read_bytes()
    require(sha(data) == expected, f"Unexpected source digest for {path}")
    return data


def pin_book(data):
    # Preserve the existing marked text and form page structure on all edition lines.
    out = io.BytesIO()
    with pikepdf.open(io.BytesIO(data)) as doc:
        for n, line in (
            (1, "Playtest revision · Alice " + CONTROL),
            (66, f"ALICE {CONTROL}  /  USE WITH THE PRIZE-GIVING LEDGER"),
            (67, "SENTENCE FIRST  /  ALICE " + CONTROL),
            (
                15,
                "contributions and the check. Neither allows a concession. No piece in this set causes Overruled.",
            ),
        ):
            new = line.replace(CONTROL, VERSION).replace(
                "No piece in this set causes Overruled.", "See Overruled! on p. 33."
            )
            edit_page(doc.pages[n - 1], [dict(was=line, now=new)], VERSION, None)
        doc.docinfo["/Title"] = (
            f"Sentence First | Alice {VERSION} | Three stock experiments"
        )
        doc.docinfo["/ModDate"] = "D:20261130082000Z"
        doc.save(out, deterministic_id=True)
    return out.getvalue()


def wrap(
    page, text, x, y, width, bottom, *, font="sans", size=10, leading=13, color=INK
):
    """Wrap using the source PDF's embedded typeface, checking every line fits the cell."""
    xref = next((f[0] for f in page.get_fonts() if f[4] == font), None)
    if xref is None:
        family = {
            "casBold": "LibreCaslonText-Bold",
            "casItalic": "LibreCaslonText-Italic",
            "sans": "SourceSans3-Regular",
            "sansBold": "SourceSans3-Bold",
        }[font]
        xref = next(
            f[0]
            for other in page.parent
            for f in other.get_fonts()
            if f[3].split("+")[-1] == family
        )
        page.insert_font(fontname=font, fontbuffer=page.parent.extract_font(xref)[3])
    measure = fitz.Font(fontbuffer=page.parent.extract_font(xref)[3])
    words = text.split()
    line = ""
    for word in [*words, None]:
        test = f"{line} {word}".strip()
        if word is None or (line and measure.text_length(test, size) > width):
            require(y + size * 0.3 < bottom, f"Text exceeds its frame: {text}")
            page.insert_text((x, y), line, fontsize=size, fontname=font, color=color)
            y += leading
            line = word or ""
        else:
            line = test
    return y


def clear_text(page, rect):
    page.add_redact_annot(rect, fill=False, cross_out=False)
    page.apply_redactions(images=0, graphics=0)


def one_copy(page, label):
    # Only the printed multiplier in this row changes. The adjacent price stays intact.
    row = page.search_for(label)
    require(len(row) == 1, f"Missing deck row: {label}")
    y = row[0].y0
    cell = fitz.Rect(145, y + 3, 156, y + 9)
    require(
        any(
            w[4] == "2" and fitz.Rect(w[:4]).intersects(cell)
            for w in page.get_text("words")
        ),
        "Copy count differs",
    )
    clear_text(page, cell)
    page.insert_text(
        (147.7266, y + 9.73), "1", fontname="sans", fontsize=9.5, color=INK
    )


def print_card(page, uid, record):
    # Same 3 × 3 imposition, cut lines, type families and ink as the control.
    slot = int(uid.split("-")[1]) - 1
    x = 38.6 + (slot % 3) * 178.6
    top = 47.5 + (slot // 3) * 249.75
    rect = fitz.Rect(x - 2, top + 2, x + 166, top + 235)
    require(
        record["was"] in " ".join(page.get_textbox(rect).split()),
        f"Wrong sheet cell {uid}",
    )
    clear_text(page, rect)
    side = "ALICE" if uid == "c03-6" else "WONDERLAND"
    price = record["price"]
    header = f"{side} DECK / {price} COMFIT" + ("S" if price != 1 else "")
    wrap(
        page, header, x, top + 15, 164, top + 25, font="sansBold", size=7, color=CLARET
    )
    y = wrap(
        page,
        record["name"],
        x,
        top + 31,
        164,
        top + 63,
        font="casBold",
        size=10.5,
        leading=14,
    )
    y = wrap(page, record["text"], x, y + 6, 162, top + 190, size=8.3, leading=11.3)
    y = wrap(
        page,
        record["flavour"],
        x,
        y + 4,
        162,
        top + 216,
        font="casItalic",
        size=7.5,
        leading=10,
        color=CLARET,
    )
    page.insert_text(
        (x, top + 232), f"ALICE {VERSION}", fontname="helv", fontsize=6.8, color=CLARET
    )


def revised_pdf(data, book):
    with fitz.open(stream=pin_book(data) if book else data) as doc:
        offset = 1 if book else 68
        if book:
            one_copy(doc[29], "A Clean Pocket")
            one_copy(doc[32], "The Witness Must")
            for n, uid, y in [(31, "c03-6", 368), (33, "c08-7", 476)]:
                record = CARD_CHANGES[uid]
                y = wrap(
                    doc[n - 1],
                    record["name"],
                    60,
                    y,
                    460,
                    y + 28,
                    font="casBold",
                    size=12,
                    color=CLARET,
                )
                y = wrap(
                    doc[n - 1],
                    f"1 copy · {record['price']} Comfit"
                    + ("s" if record["price"] != 1 else ""),
                    60,
                    y + 3,
                    470,
                    y + 34,
                    font="sansBold",
                )
                wrap(doc[n - 1], record["text"], 60, y + 4, 464, 760)
            y = wrap(
                doc[42],
                "Sentence reward",
                63,
                651,
                460,
                680,
                font="casBold",
                size=11,
                color=CLARET,
            )
            wrap(doc[42], REWARD["text"], 63, y + 3, 461, 770)
        print_card(doc[70 - offset], "c03-6", CARD_CHANGES["c03-6"])
        print_card(doc[75 - offset], "c08-7", CARD_CHANGES["c08-7"])
        wrap(
            doc[88 - offset],
            "Reward on Sentence Duchess’s Kitchen (permanent Place). After departures, place it in an empty surviving Place space or off-stage if none. It is gained even if unpaid. No Footman arrives.",
            29,
            379,
            255,
            418,
            size=7.8,
            leading=10,
        )
        if not book:
            meta = doc.metadata
            meta.update(
                title=f"Sentence First replacement cards | Alice {VERSION}",
                modDate="D:20261130082000Z",
            )
            doc.set_metadata(meta)
        data = doc.tobytes(garbage=1, deflate=True, no_new_id=True)
        return tag_book(data) if book else data


def build():
    control = checked(
        RELEASE / f"Sentence-First-Playtest-Pack-{CONTROL}.zip",
        SPEC["control_pack_sha256"],
    )
    checked(
        ROOT / "baseline/docket" / f"card-engine-rules-{DOCKET}.pdf",
        SPEC["docket_sha256"],
    )
    stock = json.loads(
        checked(ROOT / "webgame/data/stock.json", SPEC["control_stock_sha256"])
    )
    with ZipFile(io.BytesIO(control)) as pack:
        files = {name: pack.read(name) for name in (BOOK, SHEETS, *AIDS)}
    for name in (BOOK, SHEETS):
        files[name] = revised_pdf(files[name], name == BOOK)
    for name in AIDS:
        text = files[name].decode().replace(CONTROL, VERSION)
        if name == "Large-Type-Table-Reference.html":
            text = text.replace(
                "No piece in this set causes Overruled (p. 15).",
                "Overruled! can cause this ending on a last-stage Try at an active heart Door (p. 33).",
            )
            section = (
                "<section><h2>Experimental stock</h2>"
                + "".join(
                    f"<p><strong>{escape(card['name'])}</strong> · {card['price']} Comfit(s). {escape(card['text'])}</p>"
                    for card in CARD_CHANGES.values()
                )
                + f"<p><strong>D09 · The Fish-Footman’s Letter.</strong> {escape(REWARD['text'])}</p></section>"
            )
            require("</main>" in text, "Missing reference landmark")
            text = text.replace("</main>", section + "</main>")
        files[name] = text.encode()
    with (
        fitz.open(stream=files[BOOK]) as book,
        fitz.open(stream=files[SHEETS]) as sheets,
    ):
        result, aspects, profiles = cards(book)
        doors = {d["id"]: d for d in (read_door(book, i) for i in range(33))}
        rebuilt = dict(
            alice=VERSION,
            docket=DOCKET,
            cards=result,
            aspects=aspects,
            profiles=profiles,
            doors=doors,
        )
        stock["alice"] = VERSION
        for uid, values in CARD_CHANGES.items():
            require(
                stock["cards"][uid]["name"] == values["was"], "Missing control card"
            )
            stock["cards"][uid].update({k: v for k, v in values.items() if k != "was"})
        stock["doors"]["D09"]["sentence_place_reward"] = REWARD["sentence_place_reward"]
        require(
            result == stock["cards"],
            f"Draw-deck difference: {[(k, result.get(k)) for k in stock['cards'] if result.get(k) != stock['cards'][k]]}",
        )
        require(
            rebuilt == stock,
            "Printed Door, profile, aspect, or edition differs from candidate specification",
        )
        for i in range(27):
            require(
                book[67 + i].get_pixmap().digest == sheets[i].get_pixmap().digest
                and book[67 + i].get_text() == sheets[i].get_text(),
                f"Sheet {i + 1} differs from book",
            )
    digital = (json.dumps(stock, ensure_ascii=False, indent=2) + "\n").encode()
    files["READ-ME.md"] = (HERE / "README.md").read_bytes()
    files["MANIFEST.json"] = (
        json.dumps(
            dict(
                alice=VERSION,
                docket=DOCKET,
                control_alice=CONTROL,
                control_pack_sha256=sha(control),
                docket_sha256=SPEC["docket_sha256"],
                stock_sha256=sha(digital),
                variant="emmy-stock-experiments",
                sha256={k: sha(v) for k, v in files.items()},
            ),
            indent=2,
        )
        + "\n"
    ).encode()
    from datetime import datetime

    stamp = datetime.strptime(VERSION[5:], "%Y%m%dT%H%MZ").timetuple()[:6]
    with NamedTemporaryFile(dir=RELEASE, delete=False) as temp:
        dest = Path(temp.name)
    try:
        with ZipFile(dest, "w") as output:
            for name, data in files.items():
                info = ZipInfo(name, stamp)
                info.external_attr = 0o100644 << 16
                output.writestr(info, data, compress_type=ZIP_DEFLATED)
        dest.chmod(0o644)
        dest.replace(RELEASE / FILENAME)
    finally:
        dest.unlink(missing_ok=True)
    DIGITAL.write_bytes(digital)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
