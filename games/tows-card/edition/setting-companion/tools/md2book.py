"""World Guide markdown -> book.json for the TOWS manual renderer (lore layout)."""
import json, re, sys, html, os
from datetime import datetime

src, base_book, out = sys.argv[1:4]
edition = sys.argv[4] if len(sys.argv) > 4 else "Card Game Setting Guide"
if edition not in ("World Guide", "Card Game Setting Guide"):
    raise SystemExit("Expected World Guide or Card Game Setting Guide")
md = open(src, encoding='utf8').read().splitlines()
base = json.load(open(base_book, encoding='utf8'))
base['plates'].setdefault('27', {'n': 27, 'title': 'The Basin, a sketch', 'source': 'Sketch map', 'by': 'The One Who Stayed project', 'licence': 'CC BY 4.0', 'file': 'plates/plate-27.jpg'})

def slug(s):
    s = re.sub(r'<[^>]+>', '', s).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60]

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', s)
    s = s.replace('\\', '')
    return s

# plates placed after a given heading (chapter or section), with captions in the town's voice
PLATES = {
    'start here': (1, 'The station after closedown. Somebody left the set lit.'),
    'the story so far': (2, 'The Lantern Room set, as the children remember it.'),
    'where the station came from': (23, 'Same closing credits, every night since it came back.'),
    'the ordinary station': (17, 'Crates for the evening: most of the schedule arrives by van.'),
    'the voice after midnight': (15, 'Only waiting for the detective show.'),
    'the host and its desks': (13, 'Every desk keeps a count of something.'),
    'how each desk reaches into the world': (10, 'The weather loop runs on time.'),
    'what is at stake': (16, 'You know who has missed the bus before you know their name.'),
    'the first evening after a crew win': (21, 'Up for the goodnight.'),
    'the six friends': (6, 'After Vee’s goodbye.'),
    'the basin and its four towns': (4, 'Morrow Flat: one store, one counter, one doctor.'),
    'bellweather: the studio town': (12, 'Bellweather’s old cable counter is a laundromat now.'),
    'garnet crossing: the fire station and the all-clear': (3, 'The fire station before the all-clear.'),
    'alder landing: the co-op and the courtesy copy': (8, 'The back loading step, where people talk without the shop hearing.'),
    'morrow flat: the mine and the pickup book': (24, 'Room if you shift the shopping.'),
    'six small scenes from an ordinary week': (22, 'She just wishes it had been hers to tell.'),
    'where most games start: the last clean copy': (5, 'Two boxes, one label.'),
    'the lie of the land': (27, 'Four towns on one old wire. Not to scale.'),
    'how a program plays out': (14, 'Spares on the counter.'),
    "evening two: the night bus": (9, 'Before the bus.'),
    'evening four: the farewell jo never filmed': (11, 'One song tonight.'),
    'where the seams show': (7, 'Water in the edit suite.'),
    'one future: the station wins': (19, 'Did you see our boy?'),
    'beyond the game: if the count kept going': (20, 'The last address.'),
    'reference': (25, 'Episode two.'),
}
used = set()

chapters, ch, para = [], None, []
def flush_para():
    global para
    if para and ch is not None:
        ch['blocks'].append({'t': 'p', 'html': inline(' '.join(para))})
    para = []

def add_plate(title):
    key = re.sub(r'^\d+\.\s*', '', title).lower().replace(' (draft)', '')
    key = key.split(':')[0] if key.startswith('start here') else key
    if key in PLATES and PLATES[key][0] not in used:
        n, cap = PLATES[key]
        used.add(n)
        p = base['plates'][str(n)]
        ch['blocks'].append({'t': 'plate', 'plate': {'n': n, 'title': p['title'], 'caption': cap, 'size': 'wide', 'file': p['file']}})

i = 0
while i < len(md):
    l = md[i]
    if l.startswith('# '):
        i += 1; continue
    if re.match(r'^[A-Z][a-z]{2} \d+, \d{4} · @', l):   # date + byline chip line
        i += 1; continue
    if l.startswith('## '):
        flush_para()
        title = l[3:].strip()
        clean = re.sub(r'^\d+\.\s*', '', title)
        cid = 'using-this-book' if clean.lower().startswith('start here') else slug(clean)
        ch = {'id': cid, 'title': clean if cid != 'using-this-book' else 'Start here', 'layout': 'lore', 'running': clean.split(':')[0], 'blocks': []}
        chapters.append(ch)
        if cid != 'using-this-book':
            add_plate(title)
        i += 1; continue
    if l.startswith('### '):
        flush_para()
        t = l[4:].strip()
        ch['blocks'].append({'t': 'h2', 'text': inline(t).replace('&amp;', '&'), 'id': ch['id'] + '--' + slug(t), 'fresh': False})
        add_plate(t)
        i += 1; continue
    if l.startswith('|'):
        flush_para()
        rows = []
        while i < len(md) and md[i].startswith('|'):
            cells = [c.strip() for c in md[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
                rows.append([inline(c) for c in cells])
            i += 1
        ch['blocks'].append({'t': 'table', 'head': [re.sub('<[^>]+>', '', c) for c in rows[0]], 'rows': rows[1:]})
        continue
    if re.match(r'^(- |\d+\. )', l):
        flush_para()
        kind = 'ol' if re.match(r'^\d+\. ', l) else 'ul'
        items = []
        while i < len(md) and re.match(r'^(- |\d+\. )', md[i]):
            items.append({'html': inline(re.sub(r'^(- |\d+\. )', '', md[i]))})
            i += 1
        ch['blocks'].append({'t': kind, 'items': items})
        continue
    if l.startswith('> '):
        flush_para()
        ch['blocks'].append({'t': 'quote', 'html': inline(l[2:])})
        i += 1; continue
    if not l.strip():
        flush_para(); i += 1; continue
    para.append(l.strip()); i += 1
flush_para()

world_edition = edition == "World Guide"
# BOOK_STAMP (UTC, YYYYMMDDTHHMMZ) dates the build; it is the time in the PDF's file name.
_stamp = os.environ.get('BOOK_STAMP')
book_date = (lambda t: f"{t.day} {t:%B %Y}")(datetime.strptime(_stamp, '%Y%m%dT%H%MZ')) if _stamp else '1 December 2026'
# BOOK_ID is the build identity (bellweather-basin-0002-<time> or tows-card-0002-<time>);
_ident = os.environ.get('BOOK_ID')
book_rev = edition + ' / ' + _ident if _ident else edition + ' / Serial 0002'
cover_name = "Bellweather Basin" if world_edition else "The One Who Stayed"
book = {
    'meta': {'date': book_date, 'rev': book_rev, 'title': cover_name, 'world_cover': world_edition, 'subtitle': edition, 'pdf_title': cover_name + ': ' + edition + ' (' + (_ident or 'Serial 0002') + ')'},
    'chapters': chapters,
    'plates': base['plates'],
    'used_plates': sorted(used),
    'cards': base.get('cards', {}),
    'programmes': base.get('programmes', {}),
    'index': [],
}
json.dump(book, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(chapters), 'chapters', sum(len(c['blocks']) for c in chapters), 'blocks', 'plates', sorted(used))
