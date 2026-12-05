"""Stage 1. Read the illustrated rules PDF in content-stream order and classify every line.
Output: content/items.json (lines, card boxes, table segments, programme tables, diagrams, figures).
The classifier is keyed to the r10 PDF's fonts and sizes (see classify); a re-typeset PDF needs those constants revisited."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import json, re, io, html, glob
import warnings; warnings.simplefilter('ignore')
import pymupdf
import numpy as np
from PIL import Image
import pdflines as T

SRC = T.SRC
doc = pymupdf.open(SRC)
RUST = (0.57, 0.23)

# ---- plates: match embedded images to the art library
arts = sorted(glob.glob(str(paths.PLATE_ORIGINALS / 'plate-[0-2][0-9].jpg')))
arts = [a for a in arts if int(a[-6:-4]) <= 26]  # plate-27 is the setting guides' basin map, not a rulebook plate
assert len(arts) == 26, 'expected the 26 plates in %s' % paths.PLATE_ORIGINALS
def sig(im): return np.asarray(im.convert('RGB').resize((24, 24)), dtype=float)
ASIG = [sig(Image.open(a)) for a in arts]
def plate_of(xref):
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n > 3: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    s = sig(Image.open(io.BytesIO(pix.tobytes('png'))))
    d = [float(((s - a) ** 2).mean()) for a in ASIG]
    k = int(np.argmin(d)); assert d[k] < 50, d[k]
    return k + 1

esc, runs_html = T.esc, T.runs_html

def rules_on(pg):
    rs = []
    for g in pg.get_drawings():
        r = g['rect']
        if r.width > 100 and r.height < 3 and 55 < r.y0 < 800:
            w = g.get('width') or r.height or 0
            rs.append((round(r.y0, 1), round(r.x0), round(r.x1), round(w, 2)))
    return sorted(set(rs))

def classify(l):
    f, sz = l['f'], l['sz']
    if l['y'] < 50 or l['y'] > 805: return 'furn'
    if f == 'M' and sz < 5: return 'boxfoot'
    if f == 'M' and 6 < sz < 7: return 'boxmono'
    if f == 'SB' and 8 <= sz < 8.3: return 'boxtitle'
    if abs(sz - 8.6) < 0.15 and f in ('r', 'B', 'i'): return 'boxbody'
    if f == 'SB' and sz >= 20: return 'h1'
    if f == 'SB' and 13 <= sz < 14.5: return 'h2'
    if f == 'SB' and abs(sz - 9.5) < 0.2 and tuple(l['col'][:2]) == RUST: return 'h3'
    if f == 's' and abs(sz - 9.5) < 0.2: return 'prog'
    if f in ('s', 'SB', 'm') and sz < 9: return 'diagram'
    if f == 'i' and abs(sz - 9.0) < 0.2 and all(r[0] == 'i' for r in l['runs'] if r[1].strip()): return 'caption'
    if f in ('r', 'B', 'i', 'Bi', 's', 'm') and sz in (10.0, 9.0): return 'body'
    return 'other:%s%s' % (f, sz)

items = []      # the whole book as a flat list of items in order
def emit(kind, **kw): kw['kind'] = kind; items.append(kw); return kw

for pn in range(3, doc.page_count + 1):
    pg = doc[pn - 1]
    ls = T.lines(pn)
    rules = rules_on(pg)
    # table segments: from a 0.8 rule to the next 0.8 rule (or page end); the 0.5 rule ends the header
    segs = []; i = 0
    heavy = [r for r in rules if r[3] >= 0.7]; light = [r for r in rules if r[3] < 0.7]
    k = 0
    while k < len(heavy):
        top = heavy[k]; bot = heavy[k + 1] if k + 1 < len(heavy) else None
        mids = [m for m in light if m[0] > top[0] and (bot is None or m[0] < bot[0])]
        if mids:
            segs.append({'y0': top[0], 'y1': bot[0] if bot else 806, 'mid': mids[0][0], 'x0': top[1], 'x1': top[2], 'closed': bot is not None})
            k += 2 if bot else 1
        else:
            k += 1
    figs = [{'y0': im['bbox'][1], 'y1': im['bbox'][3], 'x0': im['bbox'][0], 'plate': plate_of(im['xref']), 'cap': [], 'done': False} for im in pg.get_image_info(xrefs=True)]
    def seg_of(l):
        for s in segs:
            if s['y0'] - 1 < l['y'] < s['y1'] + 1 and l['x0'] >= s['x0'] - 3: return s
        return None
    cur_table = None; box = None; prog = None; diagram = None
    for l in ls:
        c = classify(l)
        if c == 'furn': continue
        for fg in figs:   # a figure enters the flow before the first line below its top
            if not fg['done'] and l['y'] > fg['y0'] - 2 and c != 'caption':
                fg['done'] = True; fg['item'] = emit('figure', page=pn, plate=fg['plate'], caption='')
        if c == 'caption':
            fg = min(figs, key=lambda g: abs((g['y0'] + g['y1']) / 2 - l['y'])) if figs else None
            if fg:
                if not fg['done']: fg['done'] = True; fg['item'] = emit('figure', page=pn, plate=fg['plate'], caption='')
                fg['item']['caption'] = (fg['item']['caption'] + ' ' + l['text']).strip()
            else: emit('line', page=pn, cls='body', x0=l['x0'], x1=l['x1'], y=l['y'], sz=l['sz'], runs=l['runs'], text=l['text'])
            continue
        if c in ('boxfoot', 'boxmono', 'boxtitle', 'boxbody'):
            if c == 'boxfoot' and not (box and box['page'] == pn and box['lines'] and box['lines'][-1]['cls'] == 'boxfoot' and abs(box['lines'][-1]['y'] - l['y']) < 1):
                box = emit('box', page=pn, lines=[], x=round(l['x0']))
            if box is None: box = emit('box', page=pn, lines=[], x=round(l['x0']))
            box['lines'].append({'cls': c, 'x0': l['x0'], 'x1': l['x1'], 'y': l['y'], 'runs': l['runs'], 'text': l['text'], 'white': l['col'][0] > 0.9})
            continue
        box = None
        s = seg_of(l) if c == 'body' else None
        if s is not None:
            if cur_table is None or cur_table['seg'] is not s:
                cur_table = emit('tableseg', page=pn, seg=s, lines=[])
            cur_table['lines'].append({'x0': l['x0'], 'x1': l['x1'], 'y': l['y'], 'runs': l['runs'], 'text': l['text'], 'head': l['y'] < s['mid']})
            continue
        cur_table = None
        if c == 'prog':
            if prog is None or prog['page'] != pn or items[-1] is not prog: prog = emit('prog', page=pn, lines=[])
            prog['lines'].append({'x0': l['x0'], 'y': l['y'], 'text': l['text'], 'white': l['col'][0] > 0.9})
            continue
        if c == 'diagram':
            if items and items[-1]['kind'] == 'diagram' and items[-1]['page'] == pn: items[-1]['text'].append(l['text'])
            else: emit('diagram', page=pn, text=[l['text']])
            continue
        last = items[-1] if items else None
        if (c == 'body' and last and last['kind'] == 'line' and last['cls'] == 'body' and last['page'] == pn and abs(last['y'] - l['y']) < 0.7
                and 0 < l['x0'] - last['x1'] < l['sz'] * 3.2):
            last['runs'] = last['runs'] + [[last['runs'][-1][0], ' ']] + l['runs']; last['x1'] = l['x1']; last['text'] += ' ' + l['text']   # a stretched sentence space, not a column gap
            continue
        emit('line', page=pn, cls=c, x0=l['x0'], x1=l['x1'], y=l['y'], sz=l['sz'], runs=l['runs'], text=l['text'])
    for fg in figs:
        if not fg['done']: emit('figure', page=pn, plate=fg['plate'], caption='')

for it in items:
    if it['kind'] == 'tableseg': it['seg'] = {k: it['seg'][k] for k in ('y0', 'y1', 'mid', 'closed')}
json.dump(items, open(paths.ITEMS, 'w'))
import collections
print(collections.Counter(i['kind'] if i['kind'] != 'line' else 'line:' + i['cls'] for i in items))
