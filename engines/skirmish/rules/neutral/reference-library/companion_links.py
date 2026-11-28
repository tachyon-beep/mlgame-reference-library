"""Keep links to the cited Skirmish PDF portable between local libraries."""
import ctypes
from contextlib import closing
import re
from urllib.parse import quote, urlsplit

import pypdfium2 as pdfium
import pypdfium2.raw as raw

SKIRMISH = "ML Game - Skirmish.pdf"
REMOTE_PDF = "../skirmish/" + quote(SKIRMISH)


def link_uri(doc, link):
    action = raw.FPDFLink_GetAction(link)
    if not action or raw.FPDFAction_GetType(action) != raw.PDFACTION_URI:
        return None
    size = raw.FPDFAction_GetURIPath(doc, action, None, 0)
    buf = ctypes.create_string_buffer(size)
    raw.FPDFAction_GetURIPath(doc, action, buf, size)
    return buf.value.decode()


def make_citations_portable(source, pdf, *, uri_map=None):
    # Chromium resolves local HTML links against the temporary print master.
    # Store sibling-volume URIs relative to the published document instead.
    with pdfium.PdfDocument(source) as doc:
        for i in range(len(doc)):
            with closing(doc[i]) as pg:
                for j in range(raw.FPDFPage_GetAnnotCount(pg)):
                    annot = raw.FPDFPage_GetAnnot(pg, j)
                    try:
                        link = raw.FPDFAnnot_GetLink(annot)
                        uri = link_uri(doc, link) if link else None
                        if uri is None:
                            continue
                        if uri_map is None:
                            parts = urlsplit(uri)
                            if (parts.scheme != "file" or not parts.path.endswith(REMOTE_PDF[2:])
                                    or not re.fullmatch(r"page=[1-9]\d*", parts.fragment)):
                                raise ValueError(f"Unexpected companion link: {uri}")
                            relative = f"{REMOTE_PDF}#{parts.fragment}"
                        else:
                            if uri not in uri_map:
                                raise ValueError(f"Unexpected library link: {uri}")
                            relative = uri_map[uri]
                        if not raw.FPDFAnnot_SetURI(annot, relative.encode()):
                            raise ValueError("Could not write portable PDF link")
                    finally:
                        raw.FPDFPage_CloseAnnot(annot)
        doc.save(pdf)
