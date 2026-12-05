"""Build the Alice playtest revision from the two checksum-pinned original PDFs."""
import argparse
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pikepdf as pdf
try:
    from alice.packs import pack as pack_path
except ModuleNotFoundError:  # run as a script from alice/
    from packs import pack as pack_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BOOK = "Sentence-First-Illustrated.pdf"
SHEETS = "Sentence-First-Replacement-Cards.pdf"
AIDS = ("Large-Type-Table-Reference.html", "attempt-strip.html", "prize-giving-ledger.html")
FIGURES = {
    36: "Alice sits on the bank facing the Mouse. Wet birds and other animals gather around them.",
    39: "Bill the Lizard flies out of a smoking chimney, his tail trailing below him.",
    46: "Alice stands beneath a tree and looks up at the Cheshire Cat on a branch.",
    56: "Alice stands between the Mock Turtle and the Gryphon on a rocky shore.",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plain(text):
    return unicodedata.normalize("NFKC", text)


def font_map(font):
    """Read the two-byte Identity-H mappings used by the pinned original."""
    require(str(font.Encoding) == "/Identity-H", "Unexpected font encoding")
    cmap = font.ToUnicode.read_bytes()
    mapping = {}
    for group in re.findall(rb"beginbfchar(.*?)endbfchar", cmap, re.S):
        for source, target in re.findall(rb"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>", group):
            if len(target) <= 5:
                char = chr(int(target, 16))
            else:
                char = bytes.fromhex(target.decode()).decode("utf-16-be")
            mapping[int(source, 16)] = char
    for group in re.findall(rb"beginbfrange(.*?)endbfrange", cmap, re.S):
        for start, stop, dest in re.findall(rb"<(\w+)>\s*<(\w+)>\s*<(\w+)>", group):
            low, high, first = (int(item, 16) for item in (start, stop, dest))
            for code in range(low, high + 1):
                mapping[code] = chr(first + code - low)
    return mapping


def edit_page(page, changes, version, edition_font, *, replace_ligatures=False):
    """Replace named complete text runs at their original baselines, inside their tags."""
    page_fonts = page.Resources.Font
    if any("font" in edit for edit in changes):
        page_fonts["/EditionSerif"] = edition_font
    mappings = {}
    wanted = {edit["was"]: edit for edit in changes}
    counts = Counter()
    streams = page.Contents if isinstance(page.Contents, pdf.Array) else [page.Contents]
    for stream in streams:
        ops = list(pdf.parse_content_stream(stream))
        replacements = []
        for index, (args, operator) in enumerate(ops):
            op = str(operator)
            if op == "BT":
                start, font, text, draws = index, None, [], []
            elif op == "Tf":
                font = str(args[0])
                if font not in mappings:
                    mappings[font] = font_map(page_fonts[font])
            elif op in ("Tj", "TJ"):
                draws.append(index)
                fragments = args if op == "Tj" else args[0]
                for part in fragments:
                    if isinstance(part, pdf.String):
                        raw = bytes(part)
                        text.extend(mappings[font].get(int.from_bytes(raw[k:k+2]), "\ufffd")
                                    for k in range(0, len(raw), 2))
            elif op == "ET":
                old = plain("".join(text))
                if old not in wanted:
                    continue
                edit = wanted[old]
                counts[old] += 1
                target = edit.get("font", font)
                if target not in mappings:
                    mappings[target] = font_map(page_fonts[target])
                encode = {plain(char): code for code, char in mappings[target].items()}
                new = edit["now"].format(alice=version)
                encoded = b"".join(encode[char].to_bytes(2) for char in new)
                prefix = []
                line_ops = ops[start:index]
                if replace_ligatures:
                    # Chromium wraps individual ligature glyphs in /ActualText.
                    # New lines spell out those letters with individual glyphs.
                    # Retain structural tags, and reject unfamiliar inline markup.
                    filtered = []
                    in_ligature = False
                    for operands, command in line_ops:
                        if str(command) == "BDC":
                            require(not in_ligature and str(operands[0]) == "/Span"
                                    and isinstance(operands[1], pdf.Dictionary)
                                    and set(operands[1].keys()) == {"/ActualText"}
                                    and str(operands[1].ActualText) in ("ff", "fi", "fl", "ffi", "ffl"),
                                    f"Unexpected inline tag in {old}")
                            in_ligature = True
                        elif str(command) == "EMC":
                            require(in_ligature, f"Unmatched inline tag in {old}")
                            in_ligature = False
                        else:
                            filtered.append((operands, command))
                    require(not in_ligature, f"Unclosed inline tag in {old}")
                    line_ops = filtered
                first_draw = next(i for i, (_, cmd) in enumerate(line_ops) if str(cmd) in ("Tj", "TJ"))
                for operands, command in line_ops[:first_draw]:
                    if str(command) == "Tf":
                        operands = [pdf.Name(target), operands[1]]
                    elif str(command) == "Tm" and "x" in edit:
                        operands = [*operands[:4], edit["x"], operands[5]]
                    prefix.append((operands, command))
                movable = {"Tj", "TJ", "Td"}
                require(all(str(cmd) in movable for _, cmd in line_ops[first_draw:]),
                        f"Complex text run requires manual review: {old}")
                prefix.append(([pdf.String(encoded)], pdf.Operator("Tj")))
                replacements.append((start, index, prefix))
        if replacements:
            for start, end, new_ops in reversed(replacements):
                ops[start:end] = new_ops
            stream.write(pdf.unparse_content_stream(ops))
    expected = Counter(wanted.keys())
    require(counts == expected,
            f"Unexpected text runs: {counts - expected}. Missing: {expected - counts}")


def struct_nodes(element):
    yield element
    children = element.get("/K")
    children = children if isinstance(children, pdf.Array) else [children]
    for child in children:
        if isinstance(child, pdf.Dictionary) and "/S" in child:
            yield from struct_nodes(child)


def repair_tags(book):
    tree = book.Root.StructTreeRoot
    nodes = list(struct_nodes(tree))
    page_numbers = {page.objgen: n for n, page in enumerate(book.pages, 1)}
    corrected = set()
    for node in nodes:
        page = node.get("/Pg")
        number = page_numbers.get(page.objgen) if page is not None else None
        if number in FIGURES and str(node.S) == "/Figure":
            require(str(node.Alt) == "Tenniel engraving", f"Unexpected art on page {number}")
            node.Alt = FIGURES[number]
            corrected.add(number)
    require(corrected == FIGURES.keys(), "Some description targets were missing")

    # The supplied visual fix drew the fourth column heading as a paragraph after the footer.
    # Reparent its existing MCID owner so the reverse ParentTree continues to resolve it.
    court = [node for node in nodes if "/Pg" in node and node.Pg.objgen == book.pages[61].objgen]
    tables = [node for node in court if str(node.S) == "/Table"]
    headers = [node for node in court if str(node.S) == "/P"
               and isinstance(node.K, int) and node.K in (77, 78, 79)]
    headers.sort(key=lambda header: header.K)
    require(len(tables) == len(headers) == 3, "Expected three Trial table header repairs")
    id_tree = pdf.NameTree(tree.IDTree)
    for number, (table, header) in enumerate(zip(tables, headers), 1):
        row, *body = [child for child in table.K if isinstance(child, pdf.Dictionary) and child.S == pdf.Name.TR]
        require(len(row.K) == 3 and len(body) == 3 and all(len(r.K) == 4 for r in body),
                "Trial table structure differs from the baseline")
        old_parent = header.P
        old_parent.K = pdf.Array([c for c in old_parent.K if c.objgen != header.objgen])
        header.P, header.S = row, pdf.Name.TH
        header.A = pdf.Dictionary(O=pdf.Name.Table, Scope=pdf.Name.Column)
        identifier = f"alice-trial-{number}-last-word"
        require(identifier not in id_tree, "Duplicate table header ID")
        header.ID = identifier
        id_tree[identifier] = header
        row.K.append(header)
        for body_row in body:
            attr = next(a for a in body_row.K[3].A if "/Headers" in a)
            require(len(attr.Headers) == 0, "Unexpected existing fourth-column association")
            attr.Headers.append(pdf.String(identifier))

    # The portable reference prints attempt cleanup between step 7 and Minute six.
    owners = pdf.NumberTree(tree.ParentTree)[book.pages[64].StructParents]
    cleanup, minute_six = owners[45], owners[35].P
    footer, body = cleanup.P, minute_six.P
    require(footer.K[-1].objgen == cleanup.objgen and body.objgen != footer.objgen and
            cleanup.S == pdf.Name.P, "Unexpected portable reference cleanup location")
    footer.K = pdf.Array([child for child in footer.K if child.objgen != cleanup.objgen])
    children = list(body.K)
    index = next(i for i, child in enumerate(children) if child.objgen == minute_six.objgen)
    require(children[index - 1].S == pdf.Name.L, "Expected numbered attempt before Minute six")
    children.insert(index, cleanup)
    cleanup.P, body.K = body, pdf.Array(children)


def revise_book(original, edition, changes):
    result = io.BytesIO()
    with pdf.Pdf.open(io.BytesIO(original)) as book:
        require(len(book.pages) == 94, "Unexpected page count")
        font = book.pages[8].Resources.Font["/F13"]
        for page, edits in changes.items():
            edit_page(book.pages[int(page) - 1], edits, edition["alice"], font)
        repair_tags(book)
        variants = [field for field in book.pages[65].Annots
                    if str(field.get("/T", "")) == "Four Doors v1 (separate sheet)"]
        require(len(variants) == 1, "Expected one Four Doors checkbox")
        variants[0].T = "Open placement"
        variants[0].TU = "Open placement variant (page 16)"
        for field in book.pages[65].Annots:
            label = str(field.get("/T", ""))
            if label.startswith("Chapter ") and ("income" in label.lower() or "notice" in label.lower()):
                field.TU = label + ". Record the payment breakdown in the Prize-Giving ledger."
        book.docinfo["/Title"] = f"Sentence First | Alice {edition['alice']} | Illustrated playtest revision"
        book.docinfo["/Subject"] = f"Two-player playtest | Docket {edition['docket']}"
        stamp = datetime.strptime(edition["alice"][5:], "%Y%m%dT%H%MZ")
        book.docinfo["/ModDate"] = stamp.strftime("D:%Y%m%d%H%M00Z")
        book.save(result, deterministic_id=True)
    return result.getvalue()


def build(output=None):
    edition = json.loads((HERE / "edition.json").read_text())
    changes = json.loads((HERE / "book-edits.json").read_text())
    if output is None:
        output = pack_path(edition['alice'])
    if output.resolve().is_relative_to(ROOT / "baseline"):
        raise ValueError("Choose an output location outside the issued baseline.")
    docket = ROOT / "baseline" / "docket" / f"card-engine-rules-{edition['docket']}.pdf"
    original = (ROOT / "baseline" / "alice" / "Sentence-First-Playtest-Pack.zip").read_bytes()
    require(digest(docket.read_bytes()) == edition["docket_pdf_sha256"], "Incorrect Docket input")
    require(digest(original) == edition["original_pack_sha256"], "Incorrect Alice input")
    with ZipFile(io.BytesIO(original)) as pack:
        book, sheets = pack.read(BOOK), pack.read(SHEETS)
    require(digest(book) == edition["original_book_sha256"] and
            digest(sheets) == edition["original_sheets_sha256"], "Incorrect source PDF")
    files = {BOOK: revise_book(book, edition, changes), SHEETS: sheets}
    for name in AIDS:
        files[name] = (HERE / "aids" / name).read_bytes()
    files["READ-ME.md"] = (HERE / "CHANGES.md").read_bytes()
    files["MANIFEST.json"] = (json.dumps({
        "alice": edition["alice"], "docket": edition["docket"],
        "status": "remediation candidate for playtest verification",
        "baseline": edition, "sha256": {name: digest(data) for name, data in files.items()},
    }, indent=2) + "\n").encode()
    timestamp = datetime.strptime(edition["alice"][5:], "%Y%m%dT%H%MZ").timetuple()[:6]
    output.parent.mkdir(parents=True, exist_ok=True)
    # Assemble and validate before replacing an existing candidate file.
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as pack:
        for name, data in files.items():
            info = ZipInfo(name, timestamp)
            info.create_system, info.external_attr = 3, 0o100644 << 16
            pack.writestr(info, data, compress_type=ZIP_DEFLATED)
    with NamedTemporaryFile(dir=output.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(buffer.getvalue())
            temporary.close()
            temporary_path.chmod(0o644)
            temporary_path.replace(output)
        finally:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?")
    build(parser.parse_args().output)
