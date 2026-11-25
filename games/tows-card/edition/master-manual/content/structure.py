"""Stage 2. items.json -> blocks.json: paragraphs, lists, tables, boxes (cards, friends, pieces), programmes.
Rejoins words hyphenated at line ends against the book's own vocabulary; anything it cannot decide is printed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import json, re, html, collections
from pdflines import runs_html, esc

items = json.load(open(paths.ITEMS))

# ---------- vocabulary for de-hyphenation
vocab = collections.Counter()
def toks(t): return re.findall(r"[A-Za-z][A-Za-z’'-]*[A-Za-z]|[A-Za-z]", t)
def feed(text_lines):
    for t in text_lines:
        ws = toks(t)
        if t.rstrip().endswith('-') and ws: ws = ws[:-1]
        for w in ws: vocab[w.lower()] += 1
for it in items:
    if it['kind'] == 'line': feed([it['text']])
    elif it['kind'] in ('box', 'tableseg'): feed([l['text'] for l in it['lines']])
for p in paths.VOCAB:
    feed(open(p).read().split('\n'))
words = set()
for p in ('/usr/share/dict/words', '/usr/share/dict/british-english'):
    if os.path.exists(p): words |= {w.strip().lower() for w in open(p)}
unresolved = []
def join_lines(lines_runs):
    """lines_runs: list of run lists. Returns one run list with line joins repaired."""
    out = []
    for runs in lines_runs:
        runs = [[f, t] for f, t in runs]
        if out:
            prev = out[-1][1].rstrip()
            first = next((r for r in runs if r[1].strip()), None)
            m = re.search(r"([A-Za-z’']+)-$", prev)
            m2 = re.match(r"\s*([a-z][A-Za-z’']*)", first[1]) if first else None
            if m and m2:
                a, b = m.group(1), m2.group(1)
                # the full word around the break (handles compounds like once-per-/Night elsewhere)
                pre = re.search(r"([A-Za-z’'-]+)-$", prev).group(1)
                solid = (a + b).lower(); hyph = (pre + '-' + b).lower()
                keep = None
                if vocab[solid] and not vocab[hyph]: keep = False
                elif vocab[hyph] and not vocab[solid]: keep = True
                elif solid in words: keep = False
                elif a.lower() in words and b.lower() in words and len(a) > 2: keep = True
                else: keep = False; unresolved.append(pre + '-|' + b)
                if not keep: out[-1][1] = prev[:-1]
                else: out[-1][1] = prev
                first[1] = first[1].lstrip()
                out.extend(runs); continue
            elif prev.endswith('-') and re.search(r'[A-Za-z0-9]-$', prev) and first and re.match(r'\s*[A-Z0-9]', first[1]):
                out[-1][1] = prev; first[1] = first[1].lstrip(); out.extend(runs); continue   # once-per-|Night, RD-|5
            out.append([out[-1][0], ' '])
        out.extend(runs)
    return out

blocks = []       # the book as blocks, each tagged with its source page
cur = None
def close():
    global cur
    if cur is None: return
    if cur['kind'] in ('p', 'li'):
        cur['html'] = runs_html(join_lines(cur.pop('lines')))
    cur = None
def add(b): blocks.append(b); return b

def table_from(seg_items):
    heads = [l for l in seg_items[0]['lines'] if l['head']]
    # header cells: lines above the mid rule, grouped by x0 (a header cell may wrap)
    hx = []
    for l in sorted(heads, key=lambda l: l['x0']):
        if hx and abs(l['x0'] - hx[-1]['x0']) < 4: hx[-1]['lines'].append(l); hx[-1]['x1'] = max(hx[-1]['x1'], l['x1'])
        else: hx.append({'x0': l['x0'], 'x1': l['x1'], 'lines': [l]})
    for h in hx: h['lines'].sort(key=lambda l: l['y'])
    def col(l):
        for i, h in enumerate(hx):
            if abs(l['x0'] - h['x0']) < 4: return i
        c = (l['x0'] + l['x1']) / 2
        return min(range(len(hx)), key=lambda i: abs(c - (hx[i]['x0'] + hx[i]['x1']) / 2)) if c > hx[0]['x1'] + 20 else 0
    rows = []; last = None
    for s in seg_items:
        for l in s['lines']:
            if l['head']: continue
            c = col(l)
            if last is None or c < last: rows.append([[] for _ in hx])
            rows[-1][c].append(l['runs']); last = c
    return {'kind': 'table', 'page': seg_items[0]['page'], 'cols': [round(h['x0']) for h in hx],
            'head': [runs_html(join_lines([l['runs'] for l in h['lines']])) for h in hx],
            'rows': [[runs_html(join_lines(c)) if c else '' for c in r] for r in rows]}

i = 0
prev_line = None
while i < len(items):
    it = items[i]; k = it['kind']
    if k == 'line':
        c = it['cls']
        if c in ('h1', 'h2', 'h3'):
            # multi-line headings: join consecutive heading lines of the same class
            if cur and cur['kind'] == c and cur['page'] == it['page'] and it['y'] - cur['_y'] < 34:
                cur['text'] += ' ' + it['text']; cur['_y'] = it['y']
            else:
                close(); cur = add({'kind': c, 'page': it['page'], 'text': it['text'], '_y': it['y']})
            prev_line = None; i += 1; continue
        t = it['text']; x0 = it['x0']
        newpage = prev_line is not None and prev_line['page'] != it['page']
        full = prev_line is not None and prev_line['x1'] >= 529
        gap = (it['y'] - prev_line['y']) if prev_line is not None and not newpage else None
        if cur and cur['kind'] in ('h1', 'h2', 'h3'): close()
        m_ol = re.match(r'^(\d+)\.\s+', t) if 66 <= x0 <= 78 else None
        if t.startswith('•'):
            close(); cur = add({'kind': 'li', 'list': 'ul', 'page': it['page'], 'lines': []})
            runs = [[f, s] for f, s in it['runs']]; runs[0][1] = runs[0][1].lstrip()[1:].lstrip(); cur['lines'].append(runs)
        elif m_ol:
            close(); cur = add({'kind': 'li', 'list': 'ol', 'n': int(m_ol.group(1)), 'page': it['page'], 'lines': []})
            runs = [[f, s] for f, s in it['runs']]
            rest = len(m_ol.group(0)); j = 0
            while rest > 0 and j < len(runs):
                take = min(rest, len(runs[j][1])); runs[j][1] = runs[j][1][take:]; rest -= take; j += 1
            cur['lines'].append(runs)
        elif cur and cur['kind'] == 'li' and x0 >= 80 and (newpage and full or (gap is not None and 0 < gap < 13.6)):
            cur['lines'].append(it['runs'])
        elif cur and cur['kind'] == 'p' and (x0 < 66) == (not cur['indent']) and ((gap is not None and 0 < gap < 13.6) or (newpage and full and not (re.search(r'[.?!”:]$', prev_line['text']) and re.match(r'[“A-Z0-9]', t)))):
            cur['lines'].append(it['runs'])
        else:
            close(); cur = add({'kind': 'p', 'page': it['page'], 'lines': [it['runs']], 'indent': x0 >= 80})
        prev_line = it; i += 1; continue
    # non-line items break paragraphs, except a figure or table segment in the middle of a page-crossing paragraph
    if k == 'figure':
        if not (cur and cur['kind'] in ('p', 'li') and prev_line is not None and prev_line['x1'] >= 529 and prev_line['page'] != it['page']):
            pass
        blocks.append({'kind': 'figure', 'page': it['page'], 'plate': it['plate'], 'caption': it['caption'], '_after_open_para': cur is not None and cur['kind'] in ('p', 'li')})
        i += 1; continue
    close(); prev_line = None
    if k == 'tableseg':
        group = [it]
        while i + 1 < len(items) and items[i + 1]['kind'] == 'tableseg':
            nxt = items[i + 1]
            h0 = ' '.join(l['text'] for l in it['lines'] if l['head']); h1 = ' '.join(l['text'] for l in nxt['lines'] if l['head'])
            if h0 == h1 and nxt['page'] == group[-1]['page'] + 1: group.append(nxt); i += 1
            else: break
        add(table_from(group))
    elif k == 'box':
        add({'kind': 'box', 'page': it['page'], 'lines': it['lines']})
    elif k == 'prog':
        add({'kind': 'prog', 'page': it['page'], 'lines': it['lines']})
    elif k == 'diagram':
        add({'kind': 'diagram', 'page': it['page'], 'text': it['text']})
    i += 1
close()
for b in blocks: b.pop('_y', None)

# ---------- boxes -> records
def parse_box(b):
    ls = b['lines']; rec = {'page': b['page']}
    foot = [l['text'] for l in ls if l['cls'] == 'boxfoot']
    rec['deck'] = foot[0] if foot else ''
    mono = [l for l in ls if l['cls'] == 'boxmono']
    title = [l for l in ls if l['cls'] == 'boxtitle']
    ty = min(l['y'] for l in title)
    above = [l for l in mono if l['y'] < ty]; below = [l for l in mono if l['y'] > ty]
    above.sort(key=lambda l: l['x0'])
    rec['id'] = above[0]['text'] if above else ''
    rec['cost_text'] = above[1]['text'] if len(above) > 1 else ''
    rec['title'] = ' '.join(l['text'] for l in title)
    rec['typeline'] = ' '.join(l['text'] for l in below)
    body = [l for l in ls if l['cls'] == 'boxbody']
    rules = [l for l in body if not all(r[0] == 'i' for r in l['runs'] if r[1].strip())]
    flav = [l for l in body if all(r[0] == 'i' for r in l['runs'] if r[1].strip())]
    # fields: a physical line that begins with a bold run starts a field
    fields = []; free = []
    for l in rules:
        first = next(r for r in l['runs'] if r[1].strip())
        if first[0] == 'B':
            k = l['runs'].index(first); label = ''
            while k < len(l['runs']) and (l['runs'][k][0] == 'B' or not l['runs'][k][1].strip()):
                label += l['runs'][k][1]; k += 1
            fields.append({'label': label.strip().rstrip(':'), 'lines': [[r for r in l['runs'][k:]]]})
        elif fields: fields[-1]['lines'].append(l['runs'])
        else: free.append(l['runs'])
    rec['fields'] = [{'label': f['label'], 'text': re.sub(r'<[^>]+>', '', runs_html(join_lines(f['lines'])))} for f in fields]
    rec['text'] = re.sub(r'<[^>]+>', '', runs_html(join_lines(free))) if free else ''
    rec['flavour'] = re.sub(r'<[^>]+>', '', runs_html(join_lines([l['runs'] for l in flav]))) if flav else ''
    return rec

ROM = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5}
def parse_prog(b):
    cols = [62, 238, 391]
    def col(x): return 0 if x < 200 else 1 if x < 360 else 2
    rows = []
    for l in b['lines']:
        if l['white']: continue
        t = l['text']; c = col(l['x0'])
        if c == 0 and l['x0'] < 70:
            m = re.match(r'^(I|II|III|IV|V)(?:\s+(.*))?$', t)
            assert m, t
            rows.append({'n': ROM[m.group(1)], 'cells': [[], [], []]}); t = m.group(2)
            if not t: continue
        rows[-1]['cells'][c].append(t)
    return rows

out_blocks = []
for b in blocks:
    if b['kind'] == 'box': out_blocks.append({'kind': 'card', **parse_box(b)})
    elif b['kind'] == 'prog': out_blocks.append({'kind': 'progtable', 'page': b['page'], 'rows': parse_prog(b)})
    else: out_blocks.append(b)
json.dump(out_blocks, open(paths.BLOCKS, 'w'), ensure_ascii=False, indent=0)
print(collections.Counter(b['kind'] for b in out_blocks))
print('unresolved hyphen joins:', sorted(set(unresolved)))
