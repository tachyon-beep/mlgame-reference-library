"""Connect candidate PDF text to the control book's tagged reading order."""

from itertools import groupby
import io
import re

import pikepdf as pdf


def add_sibling(doc, page, after, role, mcid):
    parent = after.P
    node = doc.make_indirect(
        pdf.Dictionary(
            Type=pdf.Name.StructElem,
            S=pdf.Name("/" + role),
            P=parent,
            Pg=page.obj,
            K=mcid,
        )
    )
    children = list(parent.K) if isinstance(parent.K, pdf.Array) else [parent.K]
    index = next(
        i
        for i, child in enumerate(children)
        if isinstance(child, pdf.Dictionary) and child.objgen == after.objgen
    )
    children.insert(index + 1, node)
    parent.K = pdf.Array(children)
    return node


def tag_book(data):
    """Reuse the affected printed cells and insert new paragraphs next to their source."""
    buffer = io.BytesIO()
    with pdf.open(io.BytesIO(data)) as doc:
        tree = pdf.NumberTree(doc.Root.StructTreeRoot.ParentTree)
        for number in (30, 31, 33, 43, 70, 75, 88):
            page = doc.pages[number - 1]
            owners = tree[page.StructParents]
            streams = list(page.Contents)
            # Each inserted line is a separate text stream; original page streams keep their tags.
            new = [s for s in streams if s.read_bytes().startswith(b"\nq\nBT\n")]
            existing_ids = {
                int(args[1].MCID)
                for args, op in pdf.parse_content_stream(page)
                if str(op) == "BDC"
                and isinstance(args[1], pdf.Dictionary)
                and "/MCID" in args[1]
            }

            def font(stream):
                return re.search(rb"/(\w+) [\d.]+ Tf", stream.read_bytes())[1]

            groups = [list(lines) for _, lines in groupby(new, key=font)]
            # MCIDs below belong to the checksum-verified control only.
            reuse = {
                30: [73],
                31: [],
                33: [35],
                43: [],
                70: [29, 31, 32, 33],
                75: [114, 116, 117, 118],
                88: [],
            }[number]
            roles = {
                30: [],
                31: ["H3", "P", "P"],
                33: ["H3", "P", "P"],
                43: ["H3", "P"],
                70: ["P"],
                75: ["P"],
                88: ["P"],
            }[number]
            if len(groups) != len(reuse) + len(roles):
                raise ValueError(f"Unexpected candidate text groups on page {number}")
            if number in (31, 33):
                # Follow the deck reference table, above the running footer.
                anchor = owners[45 if number == 31 else 69].P.P.P
            elif number in (43, 70, 75, 88):
                anchor = owners[{43: 95, 70: 33, 75: 118, 88: 90}[number]].P
            for i, lines in enumerate(groups):
                if i < len(reuse):
                    mcid = reuse[i]
                    owner = owners[mcid]
                    if mcid in existing_ids:
                        # The original marked section can still own decorative remnants.
                        extra = len(owners)
                        owner.K = pdf.Array([owner.K, extra])
                        owners.append(owner)
                        mcid = extra
                    role = "Span"
                else:
                    role = roles[i - len(reuse)]
                    mcid = len(owners)
                    anchor = add_sibling(doc, page, anchor, role, mcid)
                    owners.append(anchor)
                content = b"".join(line.read_bytes() for line in lines)
                lines[0].write(
                    f"/{role} <</MCID {mcid}>> BDC\n".encode() + content + b"\nEMC\n"
                )
                for line in lines[1:]:
                    line.write(b"")
        doc.save(buffer, deterministic_id=True)
    return buffer.getvalue()
