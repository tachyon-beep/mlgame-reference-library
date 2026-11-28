"""Read the probe pages at the end of a PDF: each probe link's text is an anchor id; its target is that anchor's page."""
import sys, json, warnings; warnings.simplefilter('ignore')
import pymupdf
d = pymupdf.open(sys.argv[1])
out = {}
for pg in d:
    words = None
    for l in pg.get_links():
        if l.get('kind') not in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED): continue
        r = pymupdf.Rect(l['from'])
        t = pg.get_textbox(r).strip()
        if not t or ' ' in t or '\n' in t: continue
        if r.height > 9: continue            # probe links are 6px type; real links in the book are larger
        target = l.get('page')
        if target is None or target < 0: continue
        out[t] = target + 1                  # folio = physical page (the cover is page 1)
print(json.dumps(out))
