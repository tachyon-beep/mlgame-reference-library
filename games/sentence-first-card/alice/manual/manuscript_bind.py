"""Bind the revised typesetting into the annotated, bookmarked playtest manual."""

from pathlib import Path

import pikepdf as pdf

from alice.build import edit_page
from .assemble import _document_element, _explicit_front_destination, _named_destinations, REFERENCE_LINK
from .beats import VERSION as PARENT_VERSION

VERSION = "0001.20261202T1153Z"
GUIDE_SIZE = 7
RECORD = GUIDE_SIZE + 65
FIRST_SHEET = GUIDE_SIZE + 67


def _children(node):
    """Walk structure elements, including marked-content and annotation references."""
    yield node
    kids = node.get("/K")
    for child in (kids if isinstance(kids, pdf.Array) else [kids]):
        if isinstance(child, pdf.Dictionary):
            yield from _children(child)


def _attribute_ids(value, prefix):
    if isinstance(value, pdf.Array):
        for entry in value:
            _attribute_ids(entry, prefix)
    if isinstance(value, pdf.Dictionary) and "/Headers" in value:
        value.Headers = pdf.Array([pdf.String(prefix + str(header)) for header in value.Headers])


def _prepare_tags(source, offset, prefix):
    # Each Chromium export starts its parent keys and generated HTML table IDs
    # afresh. Give the incoming document its own namespace before importing it.
    for obj in source.objects:
        if not isinstance(obj, (pdf.Dictionary, pdf.Stream)):
            continue
        for key in ("/StructParents", "/StructParent"):
            if key in obj:
                obj[key] = int(obj[key]) + offset
    root = source.Root.StructTreeRoot
    for node in _children(_document_element(root)):
        if "/ID" in node:
            node.ID = pdf.String(prefix + str(node.ID))
        _attribute_ids(node.get("/A"), prefix)


def _relink(annotation, imported_pages, originals):
    if "/P" in annotation and annotation.P.objgen in imported_pages:
        annotation.P = imported_pages[annotation.P.objgen]
    action = annotation.get("/A")
    if action is not None and action.get("/S") == pdf.Name.URI:
        url = str(action.URI)
        if url.startswith("https://manual.invalid/"):
            match = REFERENCE_LINK.fullmatch(url)
            if not match or not 1 <= int(match[1]) <= len(originals) - GUIDE_SIZE:
                raise ValueError(f"Unknown bound reference: {url}")
            annotation.Dest = pdf.Array([originals[GUIDE_SIZE + int(match[1]) - 1], pdf.Name.Fit])
            del annotation["/A"]
            return
    dest = annotation.get("/Dest")
    if action is not None and action.get("/S") == pdf.Name.GoTo:
        dest = action.D
    if isinstance(dest, pdf.Array) and dest[0].objgen in imported_pages:
        dest[0] = imported_pages[dest[0].objgen]


def _replace_pages(book, source, start, originals, sections, trees, prefix):
    names = _named_destinations(source)
    for page in source.pages:
        for annotation in page.get("/Annots", []):
            _explicit_front_destination(annotation, "/Dest", names)
            action = annotation.get("/A")
            if action is not None and action.get("/S") == pdf.Name.GoTo:
                _explicit_front_destination(action, "/D", names)
    offset = max(trees, default=-1) + 1
    _prepare_tags(source, offset, prefix)
    tree = source.Root.StructTreeRoot
    for key in ("/RoleMap", "/ClassMap"):
        if key in tree:
            raise ValueError(f"Review incoming nonstandard tag definitions: {key}")
    # Register all source pages first so /Pg and /OBJR references imported
    # through the tag tree resolve to the same annotation and page objects.
    n = len(originals)
    book.pages.extend(source.pages)
    imported = list(book.pages)[n:]
    transfers = {p.objgen: originals[start + i] for i, p in enumerate(imported)}
    incoming = book.copy_foreign(tree)
    page_sections = _document_element(incoming).K
    for i, (new, section) in enumerate(zip(imported, page_sections, strict=True)):
        index = start + i
        if index == RECORD:
            continue
        target = originals[index]
        for key in ("/MediaBox", "/CropBox", "/Rotate", "/Contents", "/Resources", "/Annots", "/StructParents", "/Tabs"):
            if key in new.obj:
                target[key] = new.obj[key]
            elif key in target:
                del target[key]
        for annotation in target.get("/Annots", []):
            _relink(annotation, transfers, originals)
        for node in _children(section):
            if "/Pg" in node:
                node.Pg = transfers[node.Pg.objgen]
        sections[index] = section
    for key, value in pdf.NumberTree(incoming.ParentTree).items():
        trees[key + offset] = value
    del book.pages[n:]


def _finish_tags(book, sections, trees):
    root = book.Root.StructTreeRoot
    doc = _document_element(root)
    doc.K = pdf.Array(sections)
    live = set()
    ids = pdf.NameTree.new(book)
    for section in sections:
        section.P = doc
        for node in _children(section):
            live.add(node.objgen)
            if "/ID" in node:
                name = str(node.ID)
                if name in ids:
                    raise ValueError(f"Duplicate live structure ID: {name}")
                ids[name] = node
    parents = pdf.NumberTree.new(book)
    for key, value in trees.items():
        children = value if isinstance(value, pdf.Array) else [value]
        if any(node is not None and node.objgen in live for node in children):
            parents[key] = value
    root.ParentTree = parents.obj
    root.ParentTreeNextKey = max(parents.keys()) + 1
    root.IDTree = ids.obj


def bind(parent: Path, guide: Path, reference: Path, sheets: Path, output: Path):
    """Write a complete 101-page manual; retain the 47 editable observer fields."""
    inputs = (parent, guide, reference, sheets)
    if Path(output).resolve() in {Path(path).resolve() for path in inputs}:
        raise ValueError("Choose a separate output file")
    with pdf.open(parent) as book, pdf.open(guide) as front, pdf.open(reference) as rules, pdf.open(sheets) as cards:
        if tuple(map(lambda d: len(d.pages), (book, front, rules, cards))) != (101, 7, 67, 27):
            raise ValueError("Expected 7 teaching leaves, 67 reference pages and 27 cut sheets")
        originals = [p.obj for p in book.pages]
        root = book.Root.StructTreeRoot
        # The issued book groups the seven teaching leaves in a Part followed
        # by one section per numbered page. Keep the native form and card tags.
        parts = _document_element(root).K
        sections = [*parts[0].K, *list(parts)[1:]]
        if len(sections) != len(originals):
            raise ValueError("Unexpected structure of the issued book")
        trees = dict(pdf.NumberTree(root.ParentTree).items())
        _replace_pages(book, front, 0, originals, sections, trees, "guide-")
        _replace_pages(book, rules, GUIDE_SIZE, originals, sections, trees, "rules-")
        _finish_tags(book, sections, trees)
        label = "ALICE {}  /  USE WITH THE PRIZE-GIVING LEDGER"
        edit_page(book.pages[RECORD], [{"was": label.format(PARENT_VERSION), "now": label.format(VERSION)}], VERSION, None)
        for target, sheet in zip(originals[FIRST_SHEET:], cards.pages, strict=True):
            if target.MediaBox != sheet.MediaBox:
                raise ValueError("Cut sheet size differs from issued page")
            for key in ("/Contents", "/Resources"):
                target[key] = book.copy_foreign(cards.make_indirect(sheet.obj[key]))
        book.docinfo.Title = f"Sentence First | Player’s manual {VERSION}"
        book.docinfo.ModDate = "D:20261202115300Z"
        book.save(output, min_version="1.7", deterministic_id=True)
