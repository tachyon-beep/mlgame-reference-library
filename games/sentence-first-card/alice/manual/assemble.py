"""Prepend a tagged teaching guide to the frozen Alice reference PDF."""

import argparse
import re
import sys
from pathlib import Path

import pikepdf as pdf

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


REFERENCE_LINK = re.compile(r"https://manual\.invalid/ref/([0-9]+)\Z")


def _document_element(root):
    child = root.K
    if isinstance(child, pdf.Array) and len(child) == 1:
        child = child[0]
    if not isinstance(child, pdf.Dictionary) or child.get("/S") != pdf.Name.Document:
        raise ValueError("Expected a tagged PDF with one Document structure element")
    return child


def _named_destinations(source):
    names = {str(key)[1:]: dest for key, dest in source.Root.get("/Dests", {}).items()}
    catalog_names = source.Root.get("/Names", {})
    if "/Dests" in catalog_names:
        names.update(pdf.NameTree(catalog_names["/Dests"]).items())
    return names


def _explicit_front_destination(owner, key, names):
    dest = owner.get(key)
    if isinstance(dest, (pdf.Name, pdf.String)):
        name = str(dest)[1:] if isinstance(dest, pdf.Name) else str(dest)
        resolved = names[name]
        owner[key] = resolved.D if isinstance(resolved, pdf.Dictionary) else resolved


def _outline_items(first):
    node = first
    while node is not None:
        yield node
        node = node.get("/Next")


def _resolve_outline_names(first, names):
    for node in _outline_items(first):
        _explicit_front_destination(node, "/Dest", names)
        action = node.get("/A")
        if action is not None and action.get("/S") == pdf.Name.GoTo:
            _explicit_front_destination(action, "/D", names)
        _resolve_outline_names(node.get("/First"), names)


def _prepend_bookmarks(book, front):
    root = book.Root.Outlines
    if "/Outlines" in front.Root and "/First" in front.Root.Outlines:
        guide = book.copy_foreign(front.Root.Outlines)
        first, last, visible = guide.First, guide.Last, guide.Count
    else:
        first = last = book.make_indirect(
            pdf.Dictionary(
                Title="Learn to play", Dest=pdf.Array([book.pages[0].obj, pdf.Name.Fit])
            )
        )
        visible = 1
    for node in _outline_items(first):
        node.Parent = root
    if "/First" in root:
        last.Next = root.First
        root.First.Prev = last
    else:
        root.Last = last
    root.First = first
    root.Count = root.get("/Count", 0) + visible


def _merge_structure(book, front_tree, offset, front_language):
    root = book.Root.StructTreeRoot
    incoming = book.copy_foreign(front_tree)
    # Keep the original Document and every original content element. A Part
    # groups the new front matter inside that same accessible reading order.
    document = _document_element(root)
    guide = _document_element(incoming)
    guide.S, guide.P = pdf.Name.Part, document
    if "/Lang" not in guide and front_language is not None:
        guide.Lang = str(front_language)
    children = document.K
    document.K = pdf.Array(
        [guide, *(children if isinstance(children, pdf.Array) else [children])]
    )
    parents = pdf.NumberTree(root.ParentTree)
    for index, value in pdf.NumberTree(incoming.ParentTree).items():
        parents[index + offset] = value
    root.ParentTreeNextKey = max(parents.keys()) + 1

    if "/IDTree" in incoming:
        if "/IDTree" not in root:
            root.IDTree = pdf.NameTree.new(book).obj
        ids = pdf.NameTree(root.IDTree)
        for tag_id, node in pdf.NameTree(incoming.IDTree).items():
            if tag_id in ids:
                # The teaching guide has no tables or ID-based header associations.
                # Refuse ambiguous source IDs so they cannot redirect an original tag.
                raise ValueError(
                    f"Duplicate structure ID in guide and reference: {tag_id}"
                )
            ids[tag_id] = node
    for attribute in ("/RoleMap", "/ClassMap"):
        if attribute not in incoming:
            continue
        if attribute not in root:
            root[attribute] = pdf.Dictionary()
        for key, value in incoming[attribute].items():
            if key in root[attribute] and root[attribute][key] != value:
                raise ValueError(f"Conflicting tag definition {attribute} {key}")
            root[attribute][key] = value


def merge(front_pdf, original_pdf, destination, manual_version):
    """Write the tagged manual, keeping the reference's logical pages starting at 1."""
    destination = Path(destination)
    if destination.resolve() in {Path(p).resolve() for p in (front_pdf, original_pdf)}:
        raise ValueError("The output must be separate from both source PDFs")
    with pdf.open(front_pdf) as front, pdf.open(original_pdf) as book:
        if not len(front.pages) or not len(book.pages):
            raise ValueError("Both sources must contain pages")
        from alice.manual.lookup_edits import apply_lookup_edits
        from alice.manual.reading_edits import apply_reading_edits

        from alice.manual.proof_candidate import VERSION as proof_version, STOCK, apply_proof

        from .beats import VERSION as beat_version, revise_pages
        proofed = manual_version in (proof_version, beat_version)
        reference_version = STOCK if proofed else manual_version
        apply_reading_edits(book, original_pdf, reference_version)
        apply_lookup_edits(book)
        if reference_version in {"0001.20261130T1111Z", STOCK}:
            from alice.build import edit_page
            from alice.manual.terms_primary import CAPTION_X
            from alice.manual.terms_primary import TERMS as primary
            from alice.manual.terms_reference import TERMS as reference

            sections = [primary, reference]
            if reference_version == STOCK:
                from alice.manual.court_edits import EDITS

                sections.append(EDITS)
            for section in sections:
                for page, pairs in section.items():
                    changes = [{"was": old, "now": new} for old, new in pairs]
                    for change in changes:
                        if (page, change["was"]) in CAPTION_X:
                            change["x"] = CAPTION_X[page, change["was"]]
                    edit_page(
                        book.pages[page - 1],
                        changes,
                        manual_version,
                        None,
                        replace_ligatures=True,
                    )
        if proofed:
            apply_proof(book)
        if manual_version == beat_version:
            revise_pages(book)
        front_tree = front.Root.StructTreeRoot
        original_tree = book.Root.StructTreeRoot
        _document_element(front_tree)
        _document_element(original_tree)
        size = len(front.pages)
        reference_pages = [page.obj for page in book.pages]
        names = _named_destinations(front)
        if "/Outlines" in front.Root:
            _resolve_outline_names(front.Root.Outlines.get("/First"), names)

        # ParentTree number keys identify both marked page content and individual
        # annotations. Renumber the source first, including tagged form XObjects.
        offset = max(pdf.NumberTree(original_tree.ParentTree).keys(), default=-1) + 1
        for obj in front.objects:
            if isinstance(obj, (pdf.Dictionary, pdf.Stream)):
                for key in ("/StructParents", "/StructParent"):
                    if key in obj:
                        obj[key] = int(obj[key]) + offset

        for index, page in enumerate(front.pages):
            for annot in page.get("/Annots", []):
                _explicit_front_destination(annot, "/Dest", names)
                action = annot.get("/A")
                if action is not None and action.get("/S") == pdf.Name.GoTo:
                    _explicit_front_destination(action, "/D", names)
            book.pages.insert(index, page)

        # Now all imported /Pg, bookmark and object-reference links resolve to
        # actual front pages and annotations in the destination page tree.
        _merge_structure(book, front_tree, offset, front.Root.get("/Lang"))
        _prepend_bookmarks(book, front)
        for page in list(book.pages)[:size]:
            for annot in page.get("/Annots", []):
                action = annot.get("/A")
                if action is None or action.get("/S") != pdf.Name.URI:
                    continue
                uri = str(action.get("/URI", ""))
                if not uri.startswith("https://manual.invalid/"):
                    continue
                target = REFERENCE_LINK.fullmatch(uri)
                if not target or not 1 <= int(target[1]) <= len(reference_pages):
                    raise ValueError(f"Invalid internal reference link {uri}")
                annot.Dest = pdf.Array(
                    [reference_pages[int(target[1]) - 1], pdf.Name.Fit]
                )
                del annot["/A"]
        book.Root.PageLabels = pdf.Dictionary(
            Nums=pdf.Array(
                [
                    0,
                    pdf.Dictionary(S=pdf.Name.r),
                    size,
                    pdf.Dictionary(S=pdf.Name.D),
                ]
            )
        )
        book.docinfo.Title = f"Sentence First | Player’s manual {manual_version}"
        stamp = re.fullmatch(r"[0-9]+[.-]([0-9]{8})T([0-9]{4})Z", manual_version)
        if stamp:
            book.docinfo.ModDate = f"D:{stamp[1]}{stamp[2]}00Z"
        book.save(destination, min_version="1.7", deterministic_id=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("front_pdf", "original_pdf", "destination", "manual_version"):
        parser.add_argument(argument)
    merge(**vars(parser.parse_args()))
