"""Print the registered D23 control delta using the issued 0444Z book and cut sheets."""

import hashlib
import io
import json
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

import pikepdf as pdf
import pymupdf

from alice.build import BOOK, SHEETS, AIDS, edit_page, font_map
from webgame.build_stock import cards, read_door
from webgame.catalog import CONTROL, D23_RUNG1, ROOT


def revise_cell(page, x, y, old, new):
    # Match exact position and text: adjacent rows can print the same requirement.
    edited = 0
    for stream in (
        page.Contents if isinstance(page.Contents, pdf.Array) else [page.Contents]
    ):
        target = False
        ops = list(pdf.parse_content_stream(stream))
        for i, (args, op) in enumerate(ops):
            if str(op) == "BT":
                target = False
            elif str(op) == "Tm":
                target = (
                    abs(float(args[4]) - x) < 0.001 and abs(float(args[5]) - y) < 0.001
                )
            elif str(op) == "Tf":
                font = args[0]
            elif target and str(op) in ("TJ", "Tj"):
                cmap = font_map(page.Resources.Font[font])
                enc = {v: k for k, v in cmap.items()}
                run = args[0] if str(op) == "TJ" else args
                text = "".join(
                    cmap[int.from_bytes(bytes(a)[j : j + 2], "big")]
                    for a in run
                    if isinstance(a, pdf.String)
                    for j in range(0, len(bytes(a)), 2)
                )
                if text != old:
                    raise ValueError((text, old))
                data = b"".join(enc[c].to_bytes(2, "big") for c in new)
                ops[i] = ([pdf.String(data)], pdf.Operator("Tj"))
                edited += 1
        stream.write(pdf.unparse_content_stream(ops))
    if edited != 1:
        raise ValueError("Did not edit precisely one tagged cell")


def pdf_copy(raw, book):
    with pdf.open(io.BytesIO(raw)) as doc:
        if book:
            for n, prefix, suffix in [
                (1, "Playtest revision · Alice ", ""),
                (66, "ALICE ", "  /  USE WITH THE PRIZE-GIVING LEDGER"),
                (67, "SENTENCE FIRST  /  ALICE ", ""),
            ]:
                edit_page(
                    doc.pages[n - 1],
                    [
                        dict(
                            was=prefix + CONTROL + suffix,
                            now=prefix + D23_RUNG1 + suffix,
                        )
                    ],
                    D23_RUNG1,
                    None,
                )
            revise_cell(doc.pages[56], 158.833, 581.67, "2", "2 + Lessons 1")
        revise_cell(doc.pages[90 if book else 23], 58.16, 313.172, "Sm2", "Sm2 + Le1")
        doc.docinfo.Title = f"Sentence First | Alice {D23_RUNG1} | " + (
            "Illustrated rules" if book else "Replacement cards"
        )
        doc.docinfo.ModDate = "D:20261130125800Z"
        out = io.BytesIO()
        doc.save(out, deterministic_id=True)
        return out.getvalue()


def main():
    release = ROOT / "releases"
    source = release / f"Sentence-First-Playtest-Pack-{CONTROL}.zip"
    if (
        hashlib.sha256(source.read_bytes()).hexdigest()
        != "e096e595c63d09a049067225796bf0e8defaf5a6ba0f2fc3118115c98618fece"
    ):
        raise ValueError("Wrong control pack")
    with ZipFile(source) as z:
        files = {k: z.read(k) for k in z.namelist()}
    manifest = json.loads(files.pop("MANIFEST.json"))
    files[BOOK] = pdf_copy(files[BOOK], True)
    files[SHEETS] = pdf_copy(files[SHEETS], False)
    for name in (*AIDS, "READ-ME.md"):
        files[name] = files[name].replace(CONTROL.encode(), D23_RUNG1.encode())
    data = (ROOT / "webgame/data" / f"stock-{D23_RUNG1}.json").read_bytes()
    stock = json.loads(data)
    with pymupdf.open(stream=files[BOOK]) as b, pymupdf.open(stream=files[SHEETS]) as s:
        assert set(read_door(b, i)["id"] for i in range(33)) == set(stock["doors"])
        assert [read_door(b, i) for i in range(33)] == list(stock["doors"].values())
        assert cards(b) == (stock["cards"], stock["aspects"], stock["profiles"])
        assert "Small 2 + Lessons 1" in " ".join(b[56].get_text(sort=True).split())
        for i in range(27):
            assert b[67 + i].get_pixmap().digest == s[i].get_pixmap().digest
    manifest.update(
        alice=D23_RUNG1,
        source_alice=CONTROL,
        variant="D23-row-I-rung-1",
        stock_sha256=hashlib.sha256(data).hexdigest(),
        sha256={k: hashlib.sha256(v).hexdigest() for k, v in files.items()},
    )
    files["MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    with ZipFile(release / f"Sentence-First-Playtest-Pack-{D23_RUNG1}.zip", "w") as z:
        for name, raw in files.items():
            member = ZipInfo(name, (2026, 11, 30, 12, 58, 0))
            member.external_attr = 0o100644 << 16
            z.writestr(member, raw, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    main()
