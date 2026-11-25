"""Repair Chromium's duplicated heading fragments in the exported PDF outline."""
from pathlib import Path
import sys
from bs4 import BeautifulSoup
from pypdf import PdfWriter
from pypdf.generic import NameObject, TextStringObject

html, pdf = map(Path, sys.argv[1:])
doc = BeautifulSoup(html.read_text(), 'html.parser')
headings = {h.get_text(' ', strip=True) for h in doc.select('h1,h2,h3,h4,h5,h6')}
writer = PdfWriter(str(pdf), incremental=True)
def compact(text):
    return ''.join(text.split())
def repair(item):
    while item:
        label = str(item['/Title'])
        if label not in headings:
            text = compact(label)
            candidates = []
            for heading in headings:
                target = compact(heading)
                extra = len(text) - len(target)
                if 0 < extra <= len(target) and text == target[:extra] + target:
                    candidates.append(heading)
            if len(candidates) != 1:
                raise ValueError(f'Unrecognised outline title: {label}')
            item[NameObject('/Title')] = TextStringObject(candidates[0])
        if '/First' in item:
            repair(item['/First'])
        item = item['/Next'] if '/Next' in item else None
repair(writer.root_object['/Outlines']['/First'])
out = pdf.with_suffix('.bookmarks.pdf')
writer.write(str(out))
out.replace(pdf)
